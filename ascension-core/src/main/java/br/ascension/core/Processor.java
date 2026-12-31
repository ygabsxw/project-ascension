package br.ascension.core;

import java.util.*;
import net.minecraft.core.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.Containers;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.energy.EnergyStorage;
import net.neoforged.neoforge.items.*;

/** Ten distinct inputs (including the reusable sample), one extract-only output. */
final class Processor extends BlockEntity {
    private static final int OUT = 10;
    private final boolean advanced;
    private final List<Batch> recipes;
    private final Set<String> allowed = new HashSet<>();
    private final ItemStackHandler inventory = new ItemStackHandler(OUT+1) {
        @Override protected void onContentsChanged(int slot) {
            if (slot != OUT) dirty = true;
            setChanged();
        }
    };
    private boolean dirty = true;
    private Batch running;
    private int elapsed;
    private String batchId = "";

    final class Buffer extends EnergyStorage {
        Buffer() { super(2_000_000, 8192, 0); }
        @Override public int receiveEnergy(int amount, boolean simulate) {
            int accepted = super.receiveEnergy(Math.max(0, amount), simulate);
            if (accepted > 0 && !simulate) setChanged();
            return accepted;
        }
        void consume(int amount) { energy -= amount; }
        void restore(int amount) { energy = Math.clamp(amount, 0, capacity); }
    }
    final Buffer energy = new Buffer();

    final IItemHandler port = new IItemHandler() {
        public int getSlots() { return OUT+1; }
        public int getSlotLimit(int slot) { return 64; }
        public ItemStack getStackInSlot(int slot) { return inventory.getStackInSlot(slot); }
        public boolean isItemValid(int slot, ItemStack stack) {
            return slot < OUT && !stack.isEmpty() && allowed.contains(id(stack));
        }
        public ItemStack insertItem(int slot, ItemStack stack, boolean simulate) {
            if (isRemoved() || !isItemValid(slot, stack)) return stack;
            // Keep one slot per ingredient even with pipes that always try the first hole.
            for (int i=0; i<OUT; i++)
                if (i != slot && inventory.getStackInSlot(i).is(stack.getItem())) return stack;
            return inventory.insertItem(slot, stack, simulate);
        }
        public ItemStack extractItem(int slot, int amount, boolean simulate) {
            return !isRemoved() && slot == OUT && amount>0
                ? inventory.extractItem(slot, amount, simulate) : ItemStack.EMPTY;
        }
    };

    Processor(BlockPos pos, BlockState state) {
        super(Controller.TYPE.get(), pos, state);
        String machine = ((Controller)state.getBlock()).machine;
        advanced = Controller.FABRICATOR.equals(machine);
        recipes = Batch.ALL.stream().filter(b -> b.machine().equals(machine) && b.available()).toList();
        for (Batch recipe : recipes) {
            allowed.addAll(recipe.inputs());
            if (recipe.sample()!=null) allowed.add(recipe.sample());
        }
    }

    private static String id(ItemStack stack) {
        return BuiltInRegistries.ITEM.getKey(stack.getItem()).toString();
    }

    private boolean assembled() {
        Block casing = BuiltInRegistries.BLOCK.get(Core.id(advanced ? "resonant_casing" : "precision_casing"));
        for (int dx=-1; dx<=1; dx++) for (int dz=-1; dz<=1; dz++) {
            if (advanced ? dx==0 && dz==0 : Math.abs(dx)+Math.abs(dz)!=1) continue;
            BlockPos p = worldPosition.offset(dx,-1,dz);
            if (!level.hasChunkAt(p) || !level.getBlockState(p).is(casing)) return false;
        }
        return true;
    }

    private void select() {
        dirty = false;
        Set<String> present = new HashSet<>();
        for (int i=0; i<OUT; i++) {
            ItemStack stack = inventory.getStackInSlot(i);
            if (!stack.isEmpty()) present.add(id(stack));
        }
        running = null;
        for (Batch b : recipes) {
            if (present.containsAll(b.inputs()) && (b.sample()==null || present.contains(b.sample()))) {
                running = b;
                break;
            }
        }
        String selected = running==null ? "" : running.id();
        if (!batchId.equals(selected)) {
            batchId = selected;
            elapsed = 0;
            setChanged();
        }
    }

    void tick() {
        if (dirty) select();
        if (running==null || energy.getEnergyStored()<running.power()) return;
        if (!inventory.insertItem(OUT, running.output(), true).isEmpty()) return;
        if (!assembled() || level.hasNeighborSignal(worldPosition)) return;
        energy.consume(running.power());
        if (++elapsed >= running.ticks()) {
            // Only commit on the server thread, after checking the whole output fits.
            for (int i=0; i<OUT; i++) {
                ItemStack stack = inventory.getStackInSlot(i);
                if (!stack.isEmpty() && running.inputs().contains(id(stack))) inventory.extractItem(i,1,false);
            }
            inventory.insertItem(OUT,running.output(),false);
            elapsed = 0;
        }
        setChanged();
    }

    void use(Player player, ItemStack held) {
        if (player.isSpectator() || !player.mayBuild()) return;
        if (!held.isEmpty()) {
            for (int i=0; i<OUT; i++) {
                if (port.insertItem(i,held.copyWithCount(1),false).isEmpty()) {
                    held.shrink(1);
                    break;
                }
            }
        } else if (player.isShiftKeyDown()) {
            for (int i=OUT-1; i>=0; i--) {
                ItemStack returned = inventory.extractItem(i,64,false);
                if (!returned.isEmpty()) {
                    player.getInventory().placeItemBackInInventory(returned);
                    break;
                }
            }
        } else {
            player.getInventory().placeItemBackInInventory(port.extractItem(OUT,64,false));
        }
        if (dirty) select();
        Component state;
        if (!assembled()) state = Component.translatable("machine.ascensioncore."+(advanced?"ring":"cross"));
        else if (level.hasNeighborSignal(worldPosition)) state = Component.translatable("machine.ascensioncore.paused");
        else if (running==null) state = Component.translatable("machine.ascensioncore.waiting");
        else if (!inventory.insertItem(OUT,running.output(),true).isEmpty())
            state = Component.translatable("machine.ascensioncore.full");
        else state = Component.literal((100*elapsed/running.ticks())+"% • "+running.power()+" FE/t • ")
            .append(running.output().getHoverName());
        player.displayClientMessage(Component.literal(energy.getEnergyStored()+" FE • ").append(state),true);
        if (held.isEmpty()) {
            var contents = Component.empty();
            for (int i=0; i<=OUT; i++) {
                ItemStack stack = inventory.getStackInSlot(i);
                if (!stack.isEmpty()) contents.append(i==OUT?" → ":" · ").append(stack.getCount()+"× ").append(stack.getHoverName());
            }
            if (!contents.getString().isEmpty()) player.sendSystemMessage(contents);
        }
    }

    void eject() {
        for (int i=0; i<=OUT; i++) {
            ItemStack stack = inventory.extractItem(i,64,false);
            if (!stack.isEmpty()) Containers.dropItemStack(level,worldPosition.getX(),worldPosition.getY(),worldPosition.getZ(),stack);
        }
    }

    @Override protected void saveAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.saveAdditional(tag,registries);
        tag.put("Inventory", inventory.serializeNBT(registries));
        tag.putInt("Energy",energy.getEnergyStored());
        tag.putString("Batch",batchId);
        tag.putInt("Elapsed",elapsed);
    }

    @Override protected void loadAdditional(CompoundTag tag, HolderLookup.Provider registries) {
        super.loadAdditional(tag,registries);
        if (tag.contains("Inventory")) inventory.deserializeNBT(registries, tag.getCompound("Inventory"));
        energy.restore(tag.getInt("Energy"));
        batchId = tag.getString("Batch");
        elapsed = Math.max(0,tag.getInt("Elapsed"));
        dirty = true;
    }
}
