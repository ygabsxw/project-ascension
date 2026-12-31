package br.ascension.core;

import java.util.function.Supplier;
import net.minecraft.core.*;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.entity.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.capabilities.*;
import net.neoforged.neoforge.registries.DeferredRegister;

final class Controller extends Block implements EntityBlock {
    static final String REFINERY = "exotic_refinery", FABRICATOR = "ascension_fabricator";
    private static final DeferredRegister<BlockEntityType<?>> TYPES =
        DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, Core.ID);
    private static final Supplier<Controller> REF = Core.BLOCKS.register(REFINERY, () -> new Controller(REFINERY));
    private static final Supplier<Controller> FAB = Core.BLOCKS.register(FABRICATOR, () -> new Controller(FABRICATOR));
    static final Supplier<BlockEntityType<Processor>> TYPE = TYPES.register("processor",
        () -> BlockEntityType.Builder.of(Processor::new, REF.get(), FAB.get()).build(null));

    static void register(IEventBus bus) {
        Core.ITEMS.registerSimpleBlockItem(REFINERY, REF);
        Core.ITEMS.registerSimpleBlockItem(FABRICATOR, FAB);
        TYPES.register(bus);
        bus.addListener(Controller::capabilities);
    }

    private static void capabilities(RegisterCapabilitiesEvent event) {
        event.registerBlockEntity(Capabilities.EnergyStorage.BLOCK, TYPE.get(), (p, side) -> p.energy);
        event.registerBlockEntity(Capabilities.ItemHandler.BLOCK, TYPE.get(), (p, side) -> p.port);
    }

    final String machine;
    private Controller(String machine) {
        super(Properties.of().pushReaction(PushReaction.BLOCK).strength(5, 12).sound(SoundType.METAL).requiresCorrectToolForDrops());
        this.machine = machine;
    }

    @Override public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new Processor(pos, state);
    }

    @Override public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level world,
            BlockState state, BlockEntityType<T> type) {
        if (world.isClientSide || type != TYPE.get()) return null;
        return (w, p, s, be) -> ((Processor)be).tick();
    }

    @Override protected ItemInteractionResult useItemOn(ItemStack stack, BlockState state,
            Level level, BlockPos pos, Player player, InteractionHand hand, BlockHitResult hit) {
        if (stack.isEmpty()) return ItemInteractionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        if (!level.isClientSide && level.getBlockEntity(pos) instanceof Processor machine)
            machine.use(player, stack);
        return ItemInteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override protected InteractionResult useWithoutItem(BlockState state, Level level,
            BlockPos pos, Player player, BlockHitResult hit) {
        if (!level.isClientSide && level.getBlockEntity(pos) instanceof Processor machine)
            machine.use(player, ItemStack.EMPTY);
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override protected void onRemove(BlockState state, Level level, BlockPos pos,
            BlockState next, boolean moving) {
        if (!next.is(this) && !level.isClientSide && level.getBlockEntity(pos) instanceof Processor machine)
            machine.eject();
        super.onRemove(state, level, pos, next, moving);
    }
}
