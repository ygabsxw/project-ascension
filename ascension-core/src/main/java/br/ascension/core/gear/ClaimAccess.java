package br.ascension.core.gear;

import dev.ftb.mods.ftbchunks.api.FTBChunksAPI;
import dev.ftb.mods.ftbchunks.api.Protection;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.neoforged.fml.ModList;

final class ClaimAccess {
    private ClaimAccess() {}

    static boolean canEdit(ServerPlayer player, BlockPos pos) {
        return player.mayInteract(player.serverLevel(), pos) && (!ModList.get().isLoaded("ftbchunks")
            || FtbRules.canEdit(player, pos));
    }

    static boolean canCollect(ServerPlayer player, Entity entity) {
        return player.mayInteract(player.serverLevel(), entity.blockPosition()) && (!ModList.get().isLoaded("ftbchunks")
            || FtbRules.canCollect(player, entity));
    }

    private static final class FtbRules {
        static boolean canEdit(ServerPlayer player, BlockPos pos) {
            return FTBChunksAPI.api().isManagerLoaded() && !FTBChunksAPI.api().getManager()
                .shouldPreventInteraction(player, InteractionHand.MAIN_HAND, pos, Protection.EDIT_BLOCK, null);
        }

        static boolean canCollect(ServerPlayer player, Entity entity) {
            return FTBChunksAPI.api().isManagerLoaded() && !FTBChunksAPI.api().getManager()
                .shouldPreventInteraction(player, InteractionHand.MAIN_HAND, entity.blockPosition(), Protection.INTERACT_ENTITY, entity);
        }
    }
}
