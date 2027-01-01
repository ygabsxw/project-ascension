package br.ascension.core.gear;

import java.util.EnumMap;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import top.theillusivec4.curios.api.CuriosApi;
import top.theillusivec4.curios.api.SlotResult;
import top.theillusivec4.curios.api.type.capability.ICuriosItemHandler;

final class CuriosCompat {
    private CuriosCompat() {}

    static void addEquipped(ServerPlayer player, EnumMap<Accessories.Family, ItemStack> equipped) {
        CuriosApi.getCuriosInventory(player).ifPresent(inventory -> {
            for (var result : inventory.findCurios(stack -> stack.getItem() instanceof Accessories.Accessory)) {
                if (activeSlot(inventory, result)) {
                    Accessories.addEquipped(equipped, result.stack());
                }
            }
        });
    }

    static boolean hasEquipped(ServerPlayer player, Accessories.Family family) {
        return CuriosApi.getCuriosInventory(player).map(inventory -> inventory
            .findCurios(stack -> Accessories.isFamily(stack, family)).stream()
            .anyMatch(result -> activeSlot(inventory, result))).orElse(false);
    }

    private static boolean activeSlot(ICuriosItemHandler inventory, SlotResult result) {
        var slot = result.slotContext();
        return !slot.cosmetic() && inventory.isSlotActive(slot.identifier(), slot.index());
    }
}
