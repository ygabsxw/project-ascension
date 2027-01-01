package br.ascension.core;

import java.util.List;
import java.util.function.Supplier;
import br.ascension.core.gear.Modules;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.core.*;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.Player;
import net.neoforged.neoforge.common.extensions.IMenuTypeExtension;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.*;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.entity.*;
import net.minecraft.world.level.block.state.*;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.capabilities.*;
import net.neoforged.neoforge.registries.DeferredRegister;

final class Controller extends Block implements EntityBlock {
    static final String REFINERY = "exotic_refinery", ASSEMBLER = "precision_assembler", FABRICATOR = "ascension_fabricator";
    static final List<String> MACHINES = List.of(REFINERY, ASSEMBLER, FABRICATOR);
    private static final DeferredRegister<BlockEntityType<?>> TYPES =
        DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, Core.ID);
    private static final DeferredRegister<MenuType<?>> MENUS = DeferredRegister.create(Registries.MENU, Core.ID);
    static final Supplier<MenuType<IndustrialMenu>> MENU = MENUS.register("processor",
        () -> IMenuTypeExtension.create((id, inv, data) -> new IndustrialMenu(id, inv, data.readBlockPos(), null)));
    private static final Supplier<Controller> REF = Core.BLOCKS.register(REFINERY, () -> new Controller(REFINERY));
    private static final Supplier<Controller> ASM = Core.BLOCKS.register(ASSEMBLER, () -> new Controller(ASSEMBLER));
    private static final Supplier<Controller> FAB = Core.BLOCKS.register(FABRICATOR, () -> new Controller(FABRICATOR));
    static final Supplier<BlockEntityType<Processor>> TYPE = TYPES.register("processor",
        () -> BlockEntityType.Builder.of(Processor::new, REF.get(), ASM.get(), FAB.get()).build(null));

    static void register(IEventBus bus) {
        Core.ITEMS.registerSimpleBlockItem(REFINERY, REF);
        Core.ITEMS.registerSimpleBlockItem(ASSEMBLER, ASM);
        Core.ITEMS.registerSimpleBlockItem(FABRICATOR, FAB);
        TYPES.register(bus);
        MENUS.register(bus);
        bus.addListener(Controller::capabilities);
    }

    private static void capabilities(RegisterCapabilitiesEvent event) {
        event.registerBlockEntity(Capabilities.EnergyStorage.BLOCK, TYPE.get(), (p, side) ->
            side == null || side.getAxis().isVertical() || side == p.front().getOpposite() ? p.energy : null);
        event.registerBlockEntity(Capabilities.ItemHandler.BLOCK, TYPE.get(), Processor::port);
    }

    final String machine;
    private Controller(String machine) {
        super(Properties.of().pushReaction(PushReaction.BLOCK).strength(5, 12).sound(SoundType.METAL)
            .requiresCorrectToolForDrops().noOcclusion()
            .lightLevel(state -> state.getValue(BlockStateProperties.LIT) ? (machine.equals(FABRICATOR) ? 5 : 2) : 0));
        this.machine = machine;
        registerDefaultState(defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.NORTH)
            .setValue(BlockStateProperties.LIT, false));
    }

    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block,BlockState> builder) {
        builder.add(BlockStateProperties.HORIZONTAL_FACING, BlockStateProperties.LIT);
    }

    @Override public BlockState getStateForPlacement(BlockPlaceContext context) {
        return defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, context.getHorizontalDirection().getOpposite());
    }

    @Override public void onBlockStateChange(LevelReader world, BlockPos pos, BlockState previous, BlockState current) {
        if (world instanceof Level level && previous.is(this) && current.is(this)
                && previous.getValue(BlockStateProperties.HORIZONTAL_FACING)!=current.getValue(BlockStateProperties.HORIZONTAL_FACING))
            level.invalidateCapabilities(pos);
    }

    @Override protected BlockState rotate(BlockState state, Rotation rotation) {
        return state.setValue(BlockStateProperties.HORIZONTAL_FACING, rotation.rotate(state.getValue(BlockStateProperties.HORIZONTAL_FACING)));
    }

    @Override protected BlockState mirror(BlockState state, Mirror mirror) {
        return rotate(state, mirror.getRotation(state.getValue(BlockStateProperties.HORIZONTAL_FACING)));
    }

    @Override public void appendHoverText(ItemStack stack, Item.TooltipContext context, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("machine.ascensioncore.hint"));
        lines.add(Component.translatable("machine.ascensioncore.ports"));
    }

    static final int REFINED=1;

    @Override protected boolean triggerEvent(BlockState state,Level level,BlockPos pos,int event,int value) {
        if (event!=REFINED || !machine.equals(REFINERY) || !(level.getBlockEntity(pos) instanceof Processor processor))
            return super.triggerEvent(state,level,pos,event,value);
        if (level.isClientSide) processor.refinedAt=level.getGameTime();
        return true;
    }

    @Override public void animateTick(BlockState state, Level level, BlockPos pos, net.minecraft.util.RandomSource random) {
        if (machine.equals(REFINERY) || !state.getValue(BlockStateProperties.LIT)) return;
        var front=state.getValue(BlockStateProperties.HORIZONTAL_FACING);
        var center=pos.getCenter().relative(front,0.53);
        var effect=switch(machine) {
            case ASSEMBLER -> net.minecraft.core.particles.ParticleTypes.ELECTRIC_SPARK;
            default -> net.minecraft.core.particles.ParticleTypes.END_ROD;
        };
        level.addParticle(effect,center.x,center.y,center.z,0,.012,0);
    }

    // Emit short, alternating exhaust pulses from the two column caps.
    // The panel already synchronizes LIT, including redstone and power pauses.
    private static void steam(Level level, BlockPos pos, BlockState state, BlockEntity ignored) {
        if (!state.getValue(BlockStateProperties.LIT)) return;
        int phase=(int)(level.getGameTime()%32);
        if (phase%16>=6 || phase%2!=0) return;
        var front=state.getValue(BlockStateProperties.HORIZONTAL_FACING);
        var side=phase<16 ? front.getClockWise() : front.getCounterClockWise();
        if (phase%16==0 && level.getBlockState(pos.above()).isAir()) {
            var pipe=pos.getCenter().relative(front,.29).relative(side,.344);
            level.addParticle(net.minecraft.core.particles.ParticleTypes.WHITE_SMOKE,
                pipe.x,pipe.y+.46,pipe.z,front.getStepX()*.01,.035,front.getStepZ()*.01);
        }
        var vent=pos.above().relative(front.getOpposite())
            .relative(side);
        if (!level.isLoaded(vent.above()) || !level.getBlockState(vent.above()).isAir()) return;
        var random=level.getRandom();
        level.addParticle(net.minecraft.core.particles.ParticleTypes.CLOUD,
            vent.getX()+.5,vent.getY()+1.02,vent.getZ()+.5,
            (random.nextDouble()-.5)*.035,.095+random.nextDouble()*.035,(random.nextDouble()-.5)*.035);
    }

    @Override public BlockEntity newBlockEntity(BlockPos pos, BlockState state) {
        return new Processor(pos, state);
    }

    @Override public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level world,
            BlockState state, BlockEntityType<T> type) {
        if (type != TYPE.get()) return null;
        if (world.isClientSide) return machine.equals(REFINERY) ? Controller::steam : null;
        return (w, p, s, be) -> ((Processor)be).tick();
    }

    @Override protected InteractionResult useWithoutItem(BlockState state, Level level,
            BlockPos pos, Player player, BlockHitResult hit) {
        if (player instanceof ServerPlayer server && player.isAlive() && !player.isSpectator()
                && player.mayBuild() && Modules.canEdit(server,pos)
                && level.getBlockEntity(pos) instanceof Processor processor) {
            if (player.isShiftKeyDown()) processor.describe(player);
            else player.openMenu(processor, pos);
        }
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    @Override protected void onRemove(BlockState state, Level level, BlockPos pos,
            BlockState next, boolean moving) {
        if (!next.is(this) && !level.isClientSide && level.getBlockEntity(pos) instanceof Processor machine)
            machine.eject();
        super.onRemove(state, level, pos, next, moving);
    }
}
