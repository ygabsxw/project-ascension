package br.ascension.core;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;

/** Offsets are measured from the control panel, looking into the machine. */
public record Assembly(List<Part> parts, Part upgrade) {
    public record Part(String id, int right, int y, int back) {
        public BlockPos position(BlockPos origin, Direction front) {
            return origin.relative(front.getCounterClockWise(), right).above(y).relative(front.getOpposite(), back);
        }

        private Block block() {
            return BuiltInRegistries.BLOCK.getOptional(Core.id(id)).orElseThrow();
        }

        private BlockPos origin(BlockPos part, Direction front) {
            return part.relative(front.getClockWise(), right).below(y).relative(front, back);
        }

        boolean installed(Level level, BlockPos origin, Direction front) {
            BlockPos pos = position(origin, front);
            return level.isLoaded(pos) && level.getBlockState(pos).is(block());
        }

        public Component name() {
            return block().getName();
        }

        Component diagnostic(BlockPos origin, Direction front) {
            BlockPos pos = position(origin, front);
            return help("missing_at", name(), pos.getX(), pos.getY(), pos.getZ());
        }
    }

    enum Formation { READY, UNLOADED, MISSING, MISALIGNED }

    record Inspection(Formation formation, Part part, Direction expected, boolean upgraded) {
        Component diagnostic(BlockPos origin, Direction front) {
            return switch (formation) {
                case READY -> help("ready");
                case UNLOADED -> help("unloaded");
                case MISSING -> part.diagnostic(origin, front);
                case MISALIGNED -> help("misaligned", Component.translatable("machine.ascensioncore.face." + expected.getName()));
            };
        }
    }

    private static final String CASING = "precision_casing";
    private static final String RETORT = "sealed_retort";
    private static final String HEAD = "assembly_head";
    private static final String RESONANT = "resonant_casing";
    private static final String COIL = "induction_coil";

    static final Assembly REFINERY = new Assembly(List.of(
        new Part(RETORT,0,-1,0), new Part(CASING,1,-1,0), new Part(CASING,-1,-1,0),
        new Part(CASING,0,-1,1), new Part(CASING,0,-1,-1),
        new Part(CASING,-1,-1,1), new Part(CASING,1,-1,1),
        new Part(RETORT,-1,0,1), new Part(RETORT,1,0,1),
        new Part(RETORT,-1,1,1), new Part(RETORT,1,1,1)),
        new Part(RETORT,0,0,1));

    static final Assembly LINE = new Assembly(List.of(
        new Part(CASING,0,-1,0), new Part(CASING,0,-1,1),
        new Part(CASING,0,-1,2), new Part(CASING,0,-1,3),
        new Part(CASING,-1,-1,1), new Part(CASING,1,-1,1),
        new Part(CASING,-1,-1,3), new Part(CASING,1,-1,3),
        new Part(HEAD,0,0,1), new Part(HEAD,-1,0,3)),
        new Part(HEAD,0,0,2));

    static final Assembly RING = ring();

    private static Assembly ring() {
        var parts = new ArrayList<Part>();
        for (int x=-1; x<=1; x++) {
            for (int z=-1; z<=1; z++) {
                if (x == 0 && z == 0) continue;
                parts.add(new Part(RESONANT,x,-1,z));
                if (x*z != 0) parts.add(new Part(COIL,x,0,z));
            }
        }
        for (int side : new int[]{-1,1}) {
            parts.add(new Part(RESONANT,2*side,-1,0));
            parts.add(new Part(COIL,side,1,1));
            parts.add(new Part(RESONANT,side,2,1));
        }
        parts.add(new Part(RESONANT,0,2,1));
        return new Assembly(List.copyOf(parts), null);
    }

    public static Assembly forMachine(String machine) {
        return switch (machine) {
            case Controller.REFINERY -> REFINERY;
            case Controller.ASSEMBLER -> LINE;
            case Controller.FABRICATOR -> RING;
            default -> throw new IllegalArgumentException(machine);
        };
    }

    Inspection inspect(Level level, BlockPos origin, Direction front) {
        Part missing = null;
        for (Part part : parts) {
            BlockPos target = part.position(origin, front);
            if (!level.isLoaded(target)) return new Inspection(Formation.UNLOADED, part, front, false);
            if (missing == null && !level.getBlockState(target).is(part.block())) missing = part;
        }
        if (missing == null)
            return new Inspection(Formation.READY, null, front, upgrade != null && upgrade.installed(level, origin, front));

        for (Direction direction : Direction.Plane.HORIZONTAL)
            if (direction != front && parts.stream().allMatch(part -> part.installed(level, origin, direction)))
                return new Inspection(Formation.MISALIGNED, null, direction, false);
        return new Inspection(Formation.MISSING, missing, front, false);
    }

    void partChanged(Level level, BlockPos pos, String id) {
        for (Part part : parts) if (part.id().equals(id)) refreshPanel(level, pos, part);
        if (upgrade != null && upgrade.id().equals(id)) refreshPanel(level, pos, upgrade);
    }

    private void refreshPanel(Level level, BlockPos pos, Part offset) {
        for (Direction front : Direction.Plane.HORIZONTAL) {
            BlockPos origin = offset.origin(pos, front);
            if (level.isLoaded(origin) && level.getBlockEntity(origin) instanceof Processor panel
                    && panel.assembly == this && panel.front() == front)
                panel.invalidateAssembly();
        }
    }

    static Component help(String name, Object... args) {
        return Component.translatable("machine.ascensioncore." + name, args);
    }
}
