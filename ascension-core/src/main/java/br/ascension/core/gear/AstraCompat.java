package br.ascension.core.gear;

import earth.terrarium.adastra.common.items.armor.SpaceSuitItem;
import java.util.List;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;

final class AstraCompat {
    private AstraCompat() {}

    static Item lunarChestplate(Holder<ArmorMaterial> material, Item.Properties properties, int durability) {
        // Ad Astra consumes one mB every 12 ticks in an unbreathable atmosphere.
        return new SpaceSuitItem(material, ArmorItem.Type.CHESTPLATE, 2400, properties, durability) {
            @Override
            public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> notes, TooltipFlag flag) {
                super.appendHoverText(stack, context, notes, flag);
                notes.add(Gear.hint("armor.lunar"));
            }
        };
    }
}
