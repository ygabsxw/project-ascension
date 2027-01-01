package br.ascension.core.survey;

import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.levelgen.placement.PlacementContext;
import net.minecraft.world.level.levelgen.placement.PlacementFilter;
import net.minecraft.world.level.levelgen.placement.PlacementModifierType;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

import java.util.Set;

public final class MineralPlacement extends PlacementFilter {
    private static final MapCodec<MineralPlacement> CODEC = RecordCodecBuilder.mapCodec(instance ->
            instance.group(ResourceLocation.CODEC.listOf().fieldOf("dimensions")
                    .forGetter(placement -> placement.dimensions.stream().sorted().toList()))
                    .apply(instance, dimensions -> new MineralPlacement(Set.copyOf(dimensions))));
    private static final DeferredRegister<PlacementModifierType<?>> TYPES =
            DeferredRegister.create(Registries.PLACEMENT_MODIFIER_TYPE, "ascensioncore");
    private static final PlacementModifierType<MineralPlacement> TYPE = () -> CODEC;

    static {
        TYPES.register("in_dimension", () -> TYPE);
    }

    private final Set<ResourceLocation> dimensions;

    private MineralPlacement(Set<ResourceLocation> dimensions) {
        this.dimensions = dimensions;
    }

    public static void register(IEventBus bus) {
        TYPES.register(bus);
    }

    @Override
    protected boolean shouldPlace(PlacementContext context, RandomSource random, BlockPos position) {
        return dimensions.contains(context.getLevel().getLevel().dimension().location());
    }

    @Override
    public PlacementModifierType<?> type() {
        return TYPE;
    }
}
