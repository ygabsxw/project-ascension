package br.ascension.core.survey;

import java.util.List;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.chunk.LevelChunk;

public final class Prospector extends Item {
    private static final int RADIUS = 16;
    private static final int COOLDOWN = 100;
    private static final String TEXT = "item.ascensioncore.prospector.";
    private static final TagKey<Block> ORES = TagKey.create(Registries.BLOCK,
            ResourceLocation.fromNamespaceAndPath("ascensioncore", "prospectable_ores"));

    public Prospector() {
        super(new Properties().stacksTo(1));
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (player.getCooldowns().isOnCooldown(this)) {
            return InteractionResultHolder.fail(stack);
        }
        if (level instanceof ServerLevel server) {
            player.getCooldowns().addCooldown(this, COOLDOWN);
            player.displayClientMessage(survey(server, player.blockPosition()), true);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide());
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatableWithFallback(TEXT + "tooltip",
                "Use to detect exotic ore within 16 blocks. Scans loaded chunks only."));
    }

    private static Component survey(ServerLevel level, BlockPos origin) {
        BlockPos nearest = null;
        Block nearestOre = null;
        int bestDistanceSquared = RADIUS * RADIUS + 1;
        int minY = Math.max(level.getMinBuildHeight(), origin.getY() - RADIUS);
        int maxY = Math.min(level.getMaxBuildHeight() - 1, origin.getY() + RADIUS);

        int minX = origin.getX() - RADIUS;
        int maxX = origin.getX() + RADIUS;
        int minZ = origin.getZ() - RADIUS;
        int maxZ = origin.getZ() + RADIUS;

        for (int cx = minX >> 4; cx <= (maxX >> 4); cx++) {
            for (int cz = minZ >> 4; cz <= (maxZ >> 4); cz++) {
                LevelChunk chunk = level.getChunkSource().getChunkNow(cx, cz);
                if (chunk == null) {
                    continue;
                }
                int chunkX = cx << 4;
                int chunkZ = cz << 4;
                for (int sy = minY >> 4; sy <= (maxY >> 4); sy++) {
                    var section = chunk.getSection(chunk.getSectionIndexFromSectionY(sy));
                    if (!section.maybeHas(state -> state.is(ORES))) {
                        continue;
                    }
                    int sectionY = sy << 4;
                    for (int y = Math.max(minY, sectionY); y <= Math.min(maxY, sectionY + 15); y++) {
                        for (int x = Math.max(0, minX - chunkX); x <= Math.min(15, maxX - chunkX); x++) {
                            for (int z = Math.max(0, minZ - chunkZ); z <= Math.min(15, maxZ - chunkZ); z++) {
                                int dx = chunkX + x - origin.getX();
                                int dz = chunkZ + z - origin.getZ();
                                int dy = y - origin.getY();
                                int distanceSquared = dx * dx + dy * dy + dz * dz;
                                if (distanceSquared >= bestDistanceSquared) {
                                    continue;
                                }
                                var state = section.getBlockState(x, y - sectionY, z);
                                if (state.is(ORES)) {
                                    bestDistanceSquared = distanceSquared;
                                    nearest = new BlockPos(chunkX + x, y, chunkZ + z);
                                    nearestOre = state.getBlock();
                                }
                            }
                        }
                    }
                }
            }
        }
        if (nearest == null) {
            return Component.translatableWithFallback(TEXT + "empty", "No nearby exotic ore detected.");
        }
        int dy = nearest.getY() - origin.getY();
        return Component.translatableWithFallback(TEXT + "signal", "%1$s detected %2$s, %3$s.",
                nearestOre.getName(), bearing(nearest.getX() - origin.getX(), nearest.getZ() - origin.getZ()),
                depthBand(dy));
    }

    private static Component bearing(int dx, int dz) {
        if (Math.abs(dx) <= 2 && Math.abs(dz) <= 2) {
            return Component.translatableWithFallback(TEXT + "near", "nearby");
        }
        if (Math.abs(dx) > Math.abs(dz)) {
            return dx > 0 ? Component.translatableWithFallback(TEXT + "east", "to the east")
                    : Component.translatableWithFallback(TEXT + "west", "to the west");
        }
        return dz > 0 ? Component.translatableWithFallback(TEXT + "south", "to the south")
                : Component.translatableWithFallback(TEXT + "north", "to the north");
    }

    private static Component depthBand(int dy) {
        if (dy > 2) {
            return Component.translatableWithFallback(TEXT + "above", "%s blocks above", dy);
        }
        if (dy < -2) {
            return Component.translatableWithFallback(TEXT + "below", "%s blocks below", -dy);
        }
        return Component.translatableWithFallback(TEXT + "level", "near this depth");
    }
}
