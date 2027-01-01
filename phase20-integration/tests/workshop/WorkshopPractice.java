package br.ascension.workshopqa;

import appeng.api.config.Actionable;
import appeng.api.config.LockCraftingMode;
import appeng.api.config.Settings;
import appeng.api.crafting.PatternDetailsHelper;
import appeng.api.networking.IGrid;
import appeng.api.networking.IGridNode;
import appeng.api.networking.crafting.CalculationStrategy;
import appeng.api.networking.crafting.ICraftingPlan;
import appeng.api.networking.crafting.ICraftingSimulationRequester;
import appeng.api.networking.security.IActionSource;
import appeng.api.stacks.AEItemKey;
import appeng.api.stacks.GenericStack;
import appeng.api.stacks.KeyCounter;
import appeng.block.crafting.PatternProviderBlock;
import appeng.block.crafting.PushDirection;
import appeng.blockentity.crafting.PatternProviderBlockEntity;
import appeng.blockentity.networking.EnergyCellBlockEntity;
import appeng.blockentity.storage.DriveBlockEntity;
import br.ascension.core.gear.Modules;
import com.gabinx.chapters.api.ChaptersAPI;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.List;
import java.util.concurrent.Future;
import java.util.stream.StreamSupport;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingRecipe;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.item.crafting.ShapedRecipe;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DropperBlock;
import net.minecraft.world.level.block.HopperBlock;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.items.IItemHandler;
import owmii.powah.block.energizing.EnergizingOrbTile;
import owmii.powah.block.energizing.EnergizingRodTile;

@Mod("ascensionworkshopqa")
public final class WorkshopPractice {
    static final boolean ENABLED = Files.isRegularFile(Path.of("F21_DISPOSABLE"));
    private static final boolean DEDICATED = Files.isRegularFile(Path.of("F21_WORKSHOP_DEDICATED"));
    static volatile String result;

    private static final IActionSource SOURCE = IActionSource.empty();
    private static final BlockPos PROVIDER = new BlockPos(8, 200, 8);
    private static final BlockPos PROCESSOR = PROVIDER.west(2);
    private static final BlockPos CLOCK = PROCESSOR.below().west();
    private static final String SOLARITE = "ascensioncore:solarite_ingot";
    private static final String SPIRITED = "powah:crystal_spirited";
    private static final String DRILL = "create:mechanical_drill";
    private static final Direction[] ROD_SIDES = {Direction.NORTH, Direction.EAST, Direction.SOUTH, Direction.WEST};

    private record Orb(BlockPos pos, String recipe, String output, int count, long energy, List<String> input) {}
    private final Orb nativeOrb = new Orb(new BlockPos(4, 250, 4), "powah:energizing/spirited_crystal",
        SPIRITED, 1, 1_000_000, List.of("minecraft:emerald"));
    private final Orb batchOrb = new Orb(new BlockPos(4, 270, 4), "ascensioncore:workshop_spirited_batch",
        SPIRITED, 3, 2_500_000, List.of(SOLARITE, "minecraft:emerald", "minecraft:emerald"));
    private final Orb nitroOrb = new Orb(new BlockPos(4, 290, 4), "powah:energizing/nitro_crystal",
        "powah:crystal_nitro", 16, 20_000_000, List.of("powah:blazing_crystal_block", "ascensioncore:solar_alloy",
            "minecraft:redstone_block", "minecraft:redstone_block", "minecraft:nether_star"));
    private final Orb networkOrb = new Orb(PROCESSOR.south(), batchOrb.recipe(),
        SPIRITED, 3, batchOrb.energy(), batchOrb.input());
    private final List<Orb> standalone = List.of(nativeOrb, batchOrb, nitroOrb);
    private final long[] rodBefore = new long[3];
    private final boolean[] orbPassed = new boolean[3];
    private int ticks;
    private IGrid grid;
    private Future<ICraftingPlan> planning;
    private boolean submitted;
    private AEItemKey fixture;
    private boolean processing;
    private int nextPlan;
    private int deliveryDeadline;
    private boolean networkDone;
    private String networkFailure;

    public WorkshopPractice() {
        if (ENABLED) {
            if (!DEDICATED) WorkshopJei.install();
            NeoForge.EVENT_BUS.addListener(this::tick);
        }
    }

    private void tick(ServerTickEvent.Post event) {
        if (result != null || (!DEDICATED && (!event.getServer().isSingleplayer()
            || event.getServer().getPlayerList().getPlayers().isEmpty()))) return;
        var level = event.getServer().overworld();
        try {
            if (ticks++ == 0) {
                if (DEDICATED) {
                    level.setChunkForced(0, 0, true);
                } else {
                    var player = event.getServer().getPlayerList().getPlayers().getFirst();
                    player.setGameMode(GameType.CREATIVE);
                    for (int era = 2; era <= 10; era++) ChaptersAPI.addStage(player, ResourceLocation.parse("ascension:era_" + era));
                    player.teleportTo(level, 11.5, 203, 10.5, 135, 30);
                    level.setBlockAndUpdate(BlockPos.containing(11, 202, 10), Blocks.STONE.defaultBlockState());
                }
            }
            if (ticks == 40) build(level);
            if (ticks == 80) start(level);
            if (ticks > 80) {
                if (processing && ticks % 12 == 0) level.setBlockAndUpdate(CLOCK, Blocks.REDSTONE_BLOCK.defaultBlockState());
                if (processing && ticks % 12 == 6) level.removeBlock(CLOCK, false);
                verifyOrbs(level);
                if (!networkDone && networkFailure == null) {
                    try {
                        verifyNetwork(level);
                    } catch (Exception failure) {
                        failure.printStackTrace();
                        networkFailure = failure.toString();
                    }
                }
                if (allOrbsPassed() && (networkDone || networkFailure != null)) {
                    finish(event, networkFailure == null ? "OK" : "FAIL " + networkFailure);
                }
            }
            require(ticks < 2400, "timeout orbs=" + Arrays.toString(orbPassed)
                + " processing=" + processing + " submitted=" + submitted);
        } catch (Exception failure) {
            failure.printStackTrace();
            finish(event, "FAIL " + failure);
        }
    }

    private boolean allOrbsPassed() {
        for (boolean passed : orbPassed) if (!passed) return false;
        return true;
    }

    private static void finish(ServerTickEvent.Post event, String status) {
        result = status;
        if (DEDICATED) {
            System.out.println("WORKSHOP COMPLETE " + status);
            event.getServer().halt(false);
        }
    }

    private void build(ServerLevel level) {
        for (var orb : List.of(nativeOrb, batchOrb, nitroOrb, networkOrb)) place(level, orb.pos(), "powah:energizing_orb");
        for (var orb : standalone) for (Direction direction : ROD_SIDES) {
            var pos = rodPos(orb, direction);
            level.setBlockAndUpdate(pos.below(), Blocks.STONE.defaultBlockState());
            place(level, pos, "powah:energizing_rod_nitro");
        }
        place(level, networkOrb.pos().south(2), "powah:energizing_rod_nitro");
        place(level, PROVIDER, "ae2:pattern_provider");
        place(level, PROVIDER.east(), "ae2:molecular_assembler");
        place(level, PROVIDER.north(), "ae2:drive");
        place(level, PROVIDER.south(), "ae2:1k_crafting_storage");
        place(level, PROVIDER.west(), "ae2:dense_energy_cell");
        place(level, PROCESSOR, "ae2:pattern_provider");
        var state = level.getBlockState(PROCESSOR).setValue(PatternProviderBlock.PUSH_DIRECTION, PushDirection.SOUTH);
        level.setBlockAndUpdate(PROCESSOR, state);
        // The hopper pulls from the bottom of the Orb. A pulsed dropper returns
        // the crystals to the same provider that locked when it delivered the batch.
        level.setBlockAndUpdate(PROCESSOR.below(), Blocks.DROPPER.defaultBlockState().setValue(DropperBlock.FACING, Direction.UP));
        var hopper = Blocks.HOPPER.defaultBlockState().setValue(HopperBlock.FACING, Direction.NORTH);
        level.setBlockAndUpdate(networkOrb.pos().below(), hopper);
    }

    private void start(ServerLevel level) {
        for (int i = 0; i < standalone.size(); i++) {
            var setup = standalone.get(i);
            for (Direction direction : ROD_SIDES) chargeRod(level, rodPos(setup, direction), setup.pos());
            rodBefore[i] = energy(level, setup);
            var handler = handler(level, setup);
            for (String id : setup.input()) {
                ItemStack remainder = item(id);
                for (int slot = 1; slot < handler.getSlots(); slot++) remainder = handler.insertItem(slot, remainder, false);
                require(remainder.isEmpty(), "Orb rejected " + id);
            }
            var orb = (EnergizingOrbTile) level.getBlockEntity(setup.pos());
            require(orb.containRecipe() && orb.currRecipe().id().toString().equals(setup.recipe()), "wrong recipe " + setup);
        }
        chargeRod(level, networkOrb.pos().south(2), networkOrb.pos());
        var drive = (DriveBlockEntity) level.getBlockEntity(PROVIDER.north());
        drive.getInternalInventory().setItemDirect(0, item("ae2:item_storage_cell_1k"));
        var power = (EnergyCellBlockEntity) level.getBlockEntity(PROVIDER.west());
        power.injectAEPower(power.getAEMaxPower(), Actionable.MODULATE);
        grid = power.getMainNode().getGrid();
        require(grid != null, "AE2 grid missing");
    }

    private void verifyOrbs(ServerLevel level) {
        for (int i = 0; i < standalone.size(); i++) {
            if (orbPassed[i]) continue;
            var setup = standalone.get(i);
            var handler = handler(level, setup);
            if (handler.getStackInSlot(0).isEmpty()) continue;
            var output = handler.extractItem(0, 64, false);
            require(output.is(item(setup.output()).getItem()) && output.getCount() == setup.count(), "wrong Orb output " + output);
            require(rodBefore[i] - energy(level, setup) == setup.energy(), "wrong Orb energy " + setup.recipe());
            for (int slot = 0; slot < handler.getSlots(); slot++)
                require(handler.getStackInSlot(slot).isEmpty(), "Orb left input in slot " + slot);
            orbPassed[i] = true;
            System.out.println("WORKSHOP POWAH OK " + setup.recipe() + " -> " + output + " at " + setup.energy() + " FE");
        }
    }

    private void verifyNetwork(ServerLevel level) throws Exception {
        if (ticks == 120) {
            prepareCraftingPattern(level);
            return;
        }
        var service = grid.getCraftingService();
        if (nextPlan > 0 && ticks >= nextPlan) {
            var output = key(processing ? SPIRITED : DRILL);
            require(!service.getCraftingFor(output).isEmpty(), "AE2 has not registered the pattern for " + output);
            nextPlan = 0;
            IGridNode node = provider(level, PROVIDER).getMainNode().getNode();
            require(node != null, "AE2 requester is disconnected");
            var requester = new ICraftingSimulationRequester() {
                @Override public IActionSource getActionSource() { return SOURCE; }
                @Override public IGridNode getGridNode() { return node; }
            };
            planning = service.beginCraftingCalculation(level, requester, output,
                processing ? 6 : 8, CalculationStrategy.REPORT_MISSING_ITEMS);
        }
        if (planning == null || !planning.isDone()) return;
        if (!submitted) {
            var plan = planning.get();
            require(!plan.simulation(), "AE2 plan missing " + StreamSupport.stream(plan.missingItems().spliterator(), false)
                .map(entry -> entry.getLongValue() + " x " + entry.getKey()).toList() + " processing=" + processing);
            var submit = service.submitJob(plan, null, null, false, SOURCE);
            require(submit.successful(), "AE2 rejected job " + submit.errorCode() + " " + submit.errorDetail());
            submitted = true;
            deliveryDeadline = 0;
            return;
        }
        if (service.getCpus().stream().anyMatch(cpu -> cpu.isBusy())) return;
        var stock = grid.getStorageService().getInventory().getAvailableStacks();
        if (deliveryDeadline == 0) deliveryDeadline = ticks + 60;
        if (!processing) {
            // The CPU can finish as soon as it receives the product. The
            // Molecular Assembler ejects the last remainder on a later tick.
            if ((stock.get(key(DRILL)) < 8 || stock.get(fixture) < 1) && ticks < deliveryDeadline) return;
            require(stock.get(key(DRILL)) == 8 && stock.get(fixture) == 1 && stock.size() == 2,
                "AE2 consumed/changed the pickaxe or left unexpected stock " + stock.keySet());
            System.out.println("WORKSHOP AE2 CRAFTING OK 8 drills, 1 unchanged pickaxe returned");
            processing = true;
            submitted = false;
            planning = null;
            prepareProcessingPattern(level);
        } else {
            if (stock.get(key(SPIRITED)) < 6 && ticks < deliveryDeadline) return;
            require(stock.get(key(SPIRITED)) == 6 && stock.get(key(SOLARITE)) == 0
                && stock.get(key("minecraft:emerald")) == 0, "AE2-Powah processing output or inputs incorrect");
            System.out.println("WORKSHOP AE2 PROCESSING OK 2 batches, 6 Spirited crystals returned by hopper");
            networkDone = true;
        }
    }

    private void prepareCraftingPattern(ServerLevel level) {
        @SuppressWarnings("unchecked")
        var holder = (RecipeHolder<CraftingRecipe>) level.getRecipeManager()
            .byKey(ResourceLocation.parse("ascensioncore:workshop_drill_batch")).orElseThrow();
        var recipe = (ShapedRecipe) holder.value();
        var slots = recipe.getIngredients().stream().map(ingredient -> ingredient.isEmpty() ? ItemStack.EMPTY
            : ingredient.getItems()[0].copy()).toArray(ItemStack[]::new);
        var pickaxe = slots[4];
        require(pickaxe.is(item("ascensioncore:ascendium_pickaxe").getItem()), "pickaxe missing from pattern");
        pickaxe.set(DataComponents.CUSTOM_NAME, Component.literal("Gabarito de oficina"));
        pickaxe.setDamageValue(33);
        var battery = Modules.module(item("ascensioncore:module_battery"));
        Modules.apply(pickaxe, Modules.state(pickaxe).edit(-1, battery, true));
        require(pickaxe.getCapability(Capabilities.EnergyStorage.ITEM).receiveEnergy(8192, false) == 8192, "fixture charge");
        fixture = AEItemKey.of(pickaxe);

        var needed = new KeyCounter();
        for (ItemStack stack : slots)
            if (!stack.isEmpty()) needed.add(AEItemKey.of(stack), stack == pickaxe ? 1 : 2);
        for (var entry : needed) insert((AEItemKey) entry.getKey(), entry.getLongValue());
        var pattern = PatternDetailsHelper.encodeCraftingPattern(holder, slots, item(DRILL).copyWithCount(4), false, false);
        var decoded = PatternDetailsHelper.decodePattern(pattern, level);
        require(decoded != null && Arrays.stream(decoded.getInputs())
            .anyMatch(input -> fixture.equals(input.getRemainingKey(fixture))), "AE2 pattern lost the reusable pickaxe remainder");
        provider(level, PROVIDER).getLogic().getPatternInv().setItemDirect(0, pattern);
        nextPlan = ticks + 20;
    }

    private void prepareProcessingPattern(ServerLevel level) {
        insert(key(SOLARITE), 2);
        insert(key("minecraft:emerald"), 4);
        var pattern = PatternDetailsHelper.encodeProcessingPattern(
            List.of(new GenericStack(key(SOLARITE), 1), new GenericStack(key("minecraft:emerald"), 2)),
            List.of(new GenericStack(key(SPIRITED), 3)));
        var provider = provider(level, PROCESSOR).getLogic();
        provider.getConfigManager().putSetting(Settings.LOCK_CRAFTING_MODE, LockCraftingMode.LOCK_UNTIL_RESULT);
        provider.getPatternInv().setItemDirect(0, pattern);
        nextPlan = ticks + 20;
    }

    private void insert(AEItemKey key, long count) {
        require(grid.getStorageService().getInventory().insert(key, count, Actionable.MODULATE, SOURCE) == count,
            "ME drive rejected " + key);
    }

    private static PatternProviderBlockEntity provider(ServerLevel level, BlockPos pos) {
        return (PatternProviderBlockEntity) level.getBlockEntity(pos);
    }

    private static IItemHandler handler(ServerLevel level, Orb orb) {
        return level.getCapability(Capabilities.ItemHandler.BLOCK, orb.pos(), Direction.UP);
    }

    private static BlockPos rodPos(Orb orb, Direction direction) { return orb.pos().relative(direction, 2); }

    private static void chargeRod(ServerLevel level, BlockPos rodPos, BlockPos orb) {
        if (!(level.getBlockEntity(rodPos) instanceof EnergizingRodTile rod) || rod.getEnergy().getCapacity() == 0)
            throw new IllegalStateException("Uninitialized test rod at " + rodPos);
        rod.setOrbPos(orb);
        rod.getEnergy().setStored(rod.getEnergy().getCapacity());
    }

    private static long energy(ServerLevel level, Orb orb) {
        return Arrays.stream(ROD_SIDES).mapToLong(direction ->
            ((EnergizingRodTile) level.getBlockEntity(rodPos(orb, direction))).getEnergy().getStored()).sum();
    }

    private static void place(ServerLevel level, BlockPos pos, String id) {
        var block = BuiltInRegistries.BLOCK.getOptional(ResourceLocation.parse(id)).orElseThrow();
        level.setBlockAndUpdate(pos, block.defaultBlockState());
    }

    static ItemStack item(String id) {
        return BuiltInRegistries.ITEM.getOptional(ResourceLocation.parse(id)).orElseThrow().getDefaultInstance();
    }

    private static AEItemKey key(String id) { return AEItemKey.of(item(id)); }

    static void require(boolean condition, String message) {
        if (!condition) throw new IllegalStateException(message);
    }
}
