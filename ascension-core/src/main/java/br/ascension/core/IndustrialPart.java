package br.ascension.core;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Refreshes nearby control panels on changes to a part used by their layout. */
final class IndustrialPart extends Block {
    private static final BooleanProperty ABOVE = BooleanProperty.create("stack_above");
    private static final BooleanProperty BELOW = BooleanProperty.create("stack_below");
    private static final BooleanProperty EAST_WEST = BooleanProperty.create("rail_x");
    private static final BooleanProperty NORTH_SOUTH = BooleanProperty.create("rail_z");
    private static final VoxelShape LOW_COIL = box(1,0,1,15,10,15);
    private final String id;

    IndustrialPart(String id, Properties properties) {
        super(properties);
        this.id = id;
        registerDefaultState(defaultBlockState().setValue(ABOVE,false).setValue(BELOW,false)
            .setValue(EAST_WEST,false).setValue(NORTH_SOUTH,false));
    }

    @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block,BlockState> builder) {
        builder.add(ABOVE, BELOW, EAST_WEST, NORTH_SOUTH);
    }

    private boolean same(LevelAccessor level, BlockPos pos) {
        return level.hasChunk(SectionPos.blockToSectionCoord(pos.getX()), SectionPos.blockToSectionCoord(pos.getZ()))
            && level.getBlockState(pos).is(this);
    }

    private BlockState join(BlockState state, LevelAccessor level, BlockPos pos) {
        return switch (id) {
            case "sealed_retort", "induction_coil" -> state
                .setValue(ABOVE, same(level, pos.above())).setValue(BELOW, same(level, pos.below()));
            case "precision_casing", "resonant_casing" -> state
                .setValue(EAST_WEST, same(level,pos.east()) || same(level,pos.west()))
                .setValue(NORTH_SOUTH, same(level,pos.north()) || same(level,pos.south()));
            default -> state;
        };
    }

    @Override protected BlockState updateShape(BlockState state, Direction side, BlockState neighbour,
            LevelAccessor level, BlockPos pos, BlockPos neighbourPos) {
        return join(state, level, pos);
    }

    @Override protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        if (id.equals("induction_coil") && !state.getValue(ABOVE) && !state.getValue(BELOW)) return LOW_COIL;
        return super.getShape(state,level,pos,context);
    }

    @Override protected void onPlace(BlockState current, Level level, BlockPos pos, BlockState previous, boolean moved) {
        super.onPlace(current, level, pos, previous, moved);
        if (!previous.is(this) && !level.isClientSide) {
            BlockState joined = join(current, level, pos);
            if (joined != current) level.setBlock(pos, joined, Block.UPDATE_ALL);
            refresh(level, pos);
        }
    }

    @Override protected void onRemove(BlockState previous, Level level, BlockPos pos, BlockState current, boolean moved) {
        super.onRemove(previous, level, pos, current, moved);
        if (!current.is(this)) refresh(level, pos);
    }

    private void refresh(Level level, BlockPos pos) {
        if (level.isClientSide) return;
        for (String machine : Controller.MACHINES) Assembly.forMachine(machine).partChanged(level, pos, id);
    }
}
