package br.ascension.core.gear;

import earth.terrarium.adastra.api.systems.OxygenApi;
import earth.terrarium.adastra.common.config.AdAstraConfig;
import earth.terrarium.adastra.common.items.armor.SpaceSuitItem;
import java.util.List;
import java.util.function.Consumer;
import net.minecraft.core.Holder;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.api.distmarker.OnlyIn;
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions;

final class AstraCompat {
    private AstraCompat() {}

    static Item lunarChestplate(Holder<ArmorMaterial> material, Item.Properties properties, int durability) {
        return new SpaceSuitItem(material, ArmorItem.Type.CHESTPLATE, 2400, properties, durability) {
            @Override public boolean isRepairable(ItemStack stack) {
                return super.isRepairable(stack) && !Modules.protectedGear(stack);
            }

            @Override
            @OnlyIn(Dist.CLIENT)
            public void initializeClient(Consumer<IClientItemExtensions> extensions) {
                // The Core's client event registers the model. Suppress Ad Astra's inherited registration.
            }

            @Override
            public void inventoryTick(ItemStack stack, Level level, Entity entity, int slot, boolean selected) {
                // Keep Ad Astra's tank and cadence. A pressure leak or a breathable room leaves the valve closed.
                if (!level.isClientSide() && !AdAstraConfig.disableOxygen && entity instanceof LivingEntity wearer && wearer.isAlive()
                    && !(wearer instanceof Player player && (player.isCreative() || player.isSpectator()))
                    && wearer.getItemBySlot(EquipmentSlot.CHEST) == stack && wearer.tickCount % 12 == 0
                    && hasFullSet(wearer) && hasOxygen(wearer) && !OxygenApi.API.hasOxygen(wearer)) {
                    var regulator = Modules.active(stack,"oxygen");
                    if (regulator==null || wearer.tickCount % 24 == 0 || !Charge.spend(stack,regulator.cost()))
                        consumeOxygen(stack, 1);
                }
            }

            @Override
            public ResourceLocation getArmorTexture(ItemStack stack, Entity wearer, EquipmentSlot slot,
                                                    ArmorMaterial.Layer layer, boolean inner) {
                return layer.texture(inner);
            }

            @Override
            public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> notes, TooltipFlag flag) {
                super.appendHoverText(stack, context, notes, flag);
                notes.add(Gear.hint("armor.lunar.oxygen"));
            }
        };
    }
}
