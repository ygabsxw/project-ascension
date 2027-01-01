package br.ascension.core;

import java.util.*;
import net.minecraft.core.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.*;
import net.minecraft.world.item.*;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.neoforged.neoforge.energy.EnergyStorage;
import net.neoforged.neoforge.items.*;

/** The controller owns all inventory and FE. Losing a passive part never moves either. */
final class Processor extends BlockEntity implements MenuProvider {
    static final int OUT = 10, RESIDUE = 11, CAPACITY = 2_000_000;
    final String machine;
    final Assembly assembly;
    private final RecipeIndex recipeIndex;

    private record Recipe(Batch batch, List<Item> inputs, Item sample,
                          ItemStack singleOutput, ItemStack doubleOutput, ItemStack residue) {
        Recipe(Batch batch) {
            this(batch, batch.inputs().stream().map(Batch::item).toList(),
                batch.sample()==null ? null : Batch.item(batch.sample()),
                batch.output(), batch.output().copyWithCount(batch.count()*2), batch.byproduct());
        }

        ItemStack output(int copies) {
            return copies==2 ? doubleOutput : singleOutput;
        }
    }

    private record RecipeIndex(List<Recipe> recipes, Set<Item> allowed) {
        // Controllers are created after registration. These fixed recipes contain no world state.
        static final Map<String,RecipeIndex> BY_MACHINE = build();

        private static Map<String,RecipeIndex> build() {
            Map<String,RecipeIndex> all = new HashMap<>();
            for (String machine : Controller.MACHINES) {
                var recipes = Batch.ALL.stream().filter(b -> b.machine().equals(machine) && b.available())
                    .map(Recipe::new).toList();
                Set<Item> allowed = new HashSet<>();
                for (Recipe recipe : recipes) {
                    allowed.addAll(recipe.inputs());
                    if (recipe.sample()!=null) allowed.add(recipe.sample());
                }
                all.put(machine, new RecipeIndex(recipes, Set.copyOf(allowed)));
            }
            return Map.copyOf(all);
        }
    }

    final class InventoryHandler extends ItemStackHandler {
        InventoryHandler() { super(RESIDUE+1); }

        @Override protected void onContentsChanged(int slot) {
            touch(slot);
        }

        // Match insertItem's item/component comparison and limits without allocating a remainder.
        boolean canFit(int slot, ItemStack result) {
            if (result.isEmpty()) return true;
            var existing = getStackInSlot(slot);
            return (existing.isEmpty() || ItemStack.isSameItemSameComponents(result, existing))
                && getStackLimit(slot, result) - existing.getCount() >= result.getCount();
        }
    }
    final InventoryHandler inventory = new InventoryHandler();

    // There is no comparator output. The default notification also reads a second
    // neighbour through conducting blocks and can request an unloaded chunk.
    @Override public void setChanged() {
        if (level!=null && !isRemoved()) level.blockEntityChanged(worldPosition);
    }

    void touch(int slot) {
        if (slot < OUT) dirty = true;
        setChanged();
    }
    private boolean dirty = true;
    private Recipe running;
    private Status pending = Status.WAITING;
    private int elapsed;
    // Transient client time. The completion flash outlives LIT on the last batch.
    long refinedAt=-1;
    private int copies = 1;
    private String batchId = "";

    final class Buffer extends EnergyStorage {
        Buffer() { super(CAPACITY, 8192, 0); }
        @Override public int receiveEnergy(int amount, boolean simulate) {
            if (isRemoved()) return 0;
            int accepted = super.receiveEnergy(Math.max(0, amount), simulate);
            if (accepted > 0 && !simulate) setChanged();
            return accepted;
        }
        void consume(int amount) { energy -= amount; }
        void restore(int amount) { energy = Math.clamp(amount, 0, capacity); }
    }
    final Buffer energy = new Buffer();

    private final class Port implements IItemHandler {
        final boolean insert, extract;
        Port(boolean insert, boolean extract) { this.insert=insert; this.extract=extract; }
        public int getSlots() { return RESIDUE+1; }
        public int getSlotLimit(int slot) { return 64; }
        public ItemStack getStackInSlot(int slot) {
            return !isRemoved() && slot >= 0 && slot <= RESIDUE && (slot >= OUT ? extract : insert) ? inventory.getStackInSlot(slot) : ItemStack.EMPTY;
        }
        public boolean isItemValid(int slot, ItemStack stack) {
            return insert && accepts(slot, stack);
        }
        public ItemStack insertItem(int slot, ItemStack stack, boolean simulate) {
            return isItemValid(slot, stack) ? inventory.insertItem(slot, stack, simulate) : stack;
        }
        public ItemStack extractItem(int slot, int amount, boolean simulate) {
            return !isRemoved() && extract && slot >= OUT && slot <= RESIDUE && amount>0
                ? inventory.extractItem(slot, amount, simulate) : ItemStack.EMPTY;
        }
    }
    private final Port input = new Port(true,false), output = new Port(false,true), internal = new Port(true,true);

    Processor(BlockPos pos, BlockState state) {
        super(Controller.TYPE.get(), pos, state);
        machine = ((Controller)state.getBlock()).machine;
        assembly = Assembly.forMachine(machine);
        recipeIndex = RecipeIndex.BY_MACHINE.get(machine);
    }

    Direction front() { return getBlockState().getValue(BlockStateProperties.HORIZONTAL_FACING); }

    IItemHandler port(Direction side) {
        if (side == null) return internal;
        if (side == front().getClockWise()) return input;
        if (side == front().getCounterClockWise()) return output;
        return null;
    }

    boolean accepts(int slot, ItemStack stack) {
        if (isRemoved() || slot < 0 || slot >= OUT || stack.isEmpty() || !recipeIndex.allowed().contains(stack.getItem())) return false;
        // Keep one slot per ingredient, including when a pipe retries every slot.
        for (int i=0; i<OUT; i++)
            if (i != slot && inventory.getStackInSlot(i).is(stack.getItem())) return false;
        return true;
    }

    private void select() {
        dirty = false;
        Set<Item> present = new HashSet<>();
        for (int i=0; i<OUT; i++) {
            ItemStack stack = inventory.getStackInSlot(i);
            if (!stack.isEmpty()) present.add(stack.getItem());
        }
        running = null;
        pending = present.isEmpty() ? Status.WAITING : Status.INVALID;
        for (Recipe recipe : recipeIndex.recipes()) {
            Item sample = recipe.sample();
            boolean complete = present.containsAll(recipe.inputs());
            boolean hasSample = sample == null || present.contains(sample);
            if (complete && !hasSample)
                pending = Status.SAMPLE;
            else if (pending == Status.INVALID && present.stream().allMatch(item -> recipe.inputs().contains(item) || item == sample))
                pending = Status.WAITING;
            if (complete && hasSample) {
                // Inputs for the next batch may arrive before this one finishes.
                // Keep the paid cycle, even across reload, while it is still valid.
                boolean current = recipe.batch().id().equals(batchId);
                if (running == null || current) running = recipe;
                if (elapsed == 0 || current) break;
            }
        }
        String selected = running==null ? "" : running.batch().id();
        if (!batchId.equals(selected)) {
            batchId = selected;
            elapsed = 0;
            copies = 1;
            setChanged();
        }
        if (running != null && elapsed >= running.batch().ticks()) elapsed = 0;
        if (running != null && assembly == Assembly.LINE && copies == 2 && !hasPair()) {
            copies = 1;
            elapsed = 0;
            setChanged();
        }
    }

    private boolean hasPair() {
        for (Item input : running.inputs()) {
            boolean found = false;
            for (int slot = 0; slot < OUT; slot++) {
                ItemStack stack = inventory.getStackInSlot(slot);
                if (stack.getCount() >= 2 && stack.is(input)) {
                    found = true;
                    break;
                }
            }
            if (!found) return false;
        }
        return true;
    }

    private boolean fits(int copies) {
        return inventory.canFit(OUT, running.output(copies)) && inventory.canFit(RESIDUE, running.residue());
    }

    enum Status { MISSING, UNLOADED, MISALIGNED, PAUSED, WAITING, SAMPLE, INVALID, FULL, RESERVE, ENERGY, MODULE, RUNNING }
    private Assembly.Inspection inspection;
    private long inspectedUntil;
    private Direction inspectedFront;
    private List<BlockPos> requiredChunks = List.of();
    int power;

    void invalidateAssembly() {
        inspection = null;
    }

    private Assembly.Inspection inspect(boolean refresh) {
        long now = level.getGameTime();
        Direction front = front();
        boolean turned = inspectedFront != front;
        if (turned) {
            Map<Long,BlockPos> chunks = new HashMap<>();
            for (var part : assembly.parts()) {
                BlockPos pos = part.position(worldPosition, front);
                chunks.putIfAbsent(ChunkPos.asLong(pos), pos);
            }
            requiredChunks = List.copyOf(chunks.values());
            inspectedFront = front;
        }
        if (refresh || inspection == null || turned || now >= inspectedUntil) {
            inspection = assembly.inspect(level, worldPosition, front);
            inspectedUntil = now + 10;
        }
        return inspection;
    }

    private Status evaluate(boolean refresh) {
        if (dirty) select();
        var structure = inspect(refresh);
        if (running != null && assembly == Assembly.LINE && elapsed == 0)
            copies = structure.upgraded() && fits(2) && hasPair() ? 2 : 1;
        power = running == null ? 0 : running.batch().power() * copies;
        if (assembly == Assembly.REFINERY && structure.upgraded()) power = power * 3 / 4;
        if (structure.formation() == Assembly.Formation.MISSING) return Status.MISSING;
        if (structure.formation() == Assembly.Formation.MISALIGNED) return Status.MISALIGNED;
        // Check chunk availability even while the structure pattern is cached.
        // Redstone may read through one neighbour into an adjacent chunk.
        if (structure.formation() == Assembly.Formation.UNLOADED
                || requiredChunks.stream().anyMatch(pos -> !level.isLoaded(pos))
                || !level.isAreaLoaded(worldPosition, 2))
            return Status.UNLOADED;
        if (level.hasNeighborSignal(worldPosition)) return Status.PAUSED;
        if (running == null) return pending;
        if (assembly == Assembly.LINE && copies == 2 && !structure.upgraded()) return Status.MODULE;
        if (!fits(copies)) return Status.FULL;
        if (assembly == Assembly.RING && elapsed == 0 && energy.getEnergyStored() < running.batch().ticks() * power)
            return Status.RESERVE;
        return energy.getEnergyStored() < power ? Status.ENERGY : Status.RUNNING;
    }

    void tick() {
        if (dirty) select();
        // A fresh validation on the commit tick keeps the output tied to a complete, loaded structure.
        boolean processing = running != null && energy.getEnergyStored() > 0
            && evaluate(elapsed + 1 >= running.batch().ticks()) == Status.RUNNING;
        BlockState state = getBlockState();
        if (processing != state.getValue(BlockStateProperties.LIT))
            level.setBlock(worldPosition, state.setValue(BlockStateProperties.LIT, processing), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
        if (!processing) return;
        energy.consume(power);
        if (++elapsed >= running.batch().ticks()) {
            // All inputs, output capacity and FE are checked together on the server thread.
            Set<Item> remaining = new HashSet<>(running.inputs());
            for (int i=0; i<OUT; i++) {
                ItemStack stack = inventory.getStackInSlot(i);
                if (!stack.isEmpty() && remaining.remove(stack.getItem())) inventory.extractItem(i,copies,false);
            }
            // The handler may take ownership of the stack, so only insert copies.
            inventory.insertItem(OUT,running.output(copies).copy(),false);
            if (!running.residue().isEmpty()) inventory.insertItem(RESIDUE,running.residue().copy(),false);
            if (assembly==Assembly.REFINERY)
                level.blockEvent(worldPosition,state.getBlock(),Controller.REFINED,0);
            elapsed = 0;
        }
        setChanged();
    }

    void describe(Player player) {
        player.sendSystemMessage(Component.translatable("machine.ascensioncore."+machine));
        player.sendSystemMessage(Component.translatable("machine.ascensioncore.ports"));
        player.sendSystemMessage(inspect(true).diagnostic(worldPosition, front()));
    }

    @Override public Component getDisplayName() { return getBlockState().getBlock().getName(); }
    @Override public IndustrialMenu createMenu(int id, Inventory inventory, Player player) {
        return new IndustrialMenu(id, inventory, worldPosition, this);
    }

    void sync(IndustrialMenu menu) {
        Status status = evaluate(false);
        menu.sync(status, running == null ? null : running.batch(), elapsed, power, copies, inspection);
    }

    void eject() {
        for (int i=0; i<=RESIDUE; i++) {
            ItemStack stack = inventory.extractItem(i,Integer.MAX_VALUE,false);
            if (!stack.isEmpty()) Containers.dropItemStack(level,worldPosition.getX(),worldPosition.getY(),worldPosition.getZ(),stack);
        }
    }

    @Override protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag,registries);
        tag.put("Inventory", inventory.serializeNBT(registries));
        tag.putInt("Energy",energy.getEnergyStored());
        tag.putString("Batch",batchId);
        tag.putInt("Elapsed",elapsed);
        tag.putInt("Copies",copies);
    }

    @Override protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag,registries);
        if (tag.contains("Inventory")) {
            var contents=tag.getCompound("Inventory").copy();
            // V2 used slots 0..10. Keep their indices and append the gangue outlet.
            contents.putInt("Size",RESIDUE+1);
            inventory.deserializeNBT(registries,contents);
        }
        energy.restore(tag.getInt("Energy"));
        batchId = tag.getString("Batch");
        elapsed = Math.max(0,tag.getInt("Elapsed"));
        copies = assembly==Assembly.LINE && tag.getInt("Copies")==2 ? 2 : 1;
        dirty = true;
    }
}
