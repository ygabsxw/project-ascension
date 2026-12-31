package br.ascension.core.gear;

import java.util.EnumMap;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import top.theillusivec4.curios.api.CuriosApi;

final class CuriosCompat {
    private CuriosCompat() {}

    static void addEquipped(ServerPlayer player, EnumMap<Accessories.Family, ItemStack> equipped) {
        CuriosApi.getCuriosInventory(player).ifPresent(inventory -> {
            for (var result : inventory.findCurios(stack -> stack.getItem() instanceof Accessories.Accessory)) {
                Accessories.addEquipped(equipped, result.stack());
            }
        });
    }
}
