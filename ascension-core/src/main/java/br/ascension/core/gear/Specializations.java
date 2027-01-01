package br.ascension.core.gear;

import net.minecraft.ChatFormatting;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.PickaxeItem;
import net.minecraft.world.item.ShovelItem;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.level.block.Block;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

final class Specializations {
    private static final TagKey<Block> DEEP_STONE = TagKey.create(Registries.BLOCK, Gear.id("tools/deep_stone"));
    private static final TagKey<Block> HOT_ROCK = TagKey.create(Registries.BLOCK, Gear.id("tools/hot_rock"));
    private static final TagKey<Block> ICE = TagKey.create(Registries.BLOCK, Gear.id("tools/ice"));

    private Specializations() {}

    static void miningSpeed(PlayerEvent.BreakSpeed event) {
        ItemStack tool = event.getEntity().getMainHandItem();
        Gear.Family family = Gear.classicFamily(tool.getItem());
        if (family == null || !tool.isCorrectToolForDrops(event.getState())) {
            return;
        }
        float multiplier = switch (family) {
            case ASCENDIUM -> event.getState().is(DEEP_STONE) ? 1.25F : 1;
            case SOLAR -> event.getState().is(HOT_ROCK) ? 1.25F : 1;
            case CRYOGENIC -> event.getState().is(ICE) ? 1.40F : 1;
            default -> 1;
        };
        if (multiplier > 1) {
            event.setNewSpeed(event.getNewSpeed() * multiplier);
        }
    }

    static void serviceTool(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player instanceof FakePlayer || player.isSpectator()
            || !player.isAlive() || !player.isShiftKeyDown() || player.tickCount % 10 != 0) {
            return;
        }
        ItemStack held = player.getMainHandItem();
        Gear.Family family = Gear.classicFamily(held.getItem());
        int cost = family == Gear.Family.ASTRAL && player.tickCount % 20 == 0 ? 256
            : family == Gear.Family.ASCENSION ? 480 : 0;
        if (cost > 0 && held.isDamaged() && Charge.spend(held, cost)) {
            held.setDamageValue(held.getDamageValue() - 1);
        }
    }

    static void mitigateDamage(LivingDamageEvent.Pre event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player instanceof FakePlayer
            || event.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)
            || event.getSource().is(DamageTypeTags.BYPASSES_EFFECTS)
            || !Float.isFinite(event.getNewDamage()) || event.getNewDamage() <= 0) {
            return;
        }
        if (Abilities.damage(event)) return;
        ItemStack chest = player.getItemBySlot(EquipmentSlot.CHEST);
        Gear.Family family = chest.getItem() instanceof Gear.ExpeditionArmor armor ? armor.family : null;
        boolean freezing = event.getSource().is(DamageTypeTags.IS_FREEZING);
        boolean fire = event.getSource().is(DamageTypeTags.IS_FIRE);
        if (freezing && Accessories.hasThermalProtection(player)) {
            event.setNewDamage(event.getNewDamage() * 0.75F);
        } else if (freezing && family == Gear.Family.INTERPLANETARY) {
            event.setNewDamage(event.getNewDamage() * 0.85F);
        } else if (fire && family == Gear.Family.SOLAR) {
            event.setNewDamage(event.getNewDamage() * 0.80F);
        } else if ((family == Gear.Family.ASTRAL || family == Gear.Family.ASCENSION)
            && (event.getSource().is(DamageTypeTags.IS_EXPLOSION) || family == Gear.Family.ASCENSION && (fire || freezing))
            && !player.getCooldowns().isOnCooldown(chest.getItem())) {
            float absorbed = Math.min(event.getNewDamage() * 0.20F, 4.0F);
            int energy = (int) Math.ceil(absorbed * (family == Gear.Family.ASTRAL ? 400 : 800));
            if (Charge.spend(chest, energy)) {
                event.setNewDamage(event.getNewDamage() - absorbed);
                // Shared per item type on the player. Swapping a charged copy cannot reset it.
                player.getCooldowns().addCooldown(chest.getItem(), family == Gear.Family.ASTRAL ? 40 : 60);
            }
        }
    }

    static void addTooltip(ItemTooltipEvent event) {
        ItemStack stack = event.getItemStack();
        Gear.Family family = Gear.classicFamily(stack.getItem());
        if (family == null) {
            return;
        }
        if (stack.getItem() instanceof SwordItem) {
            event.getToolTip().add(Gear.hint("blade." + family.id));
        } else if (switch (family) {
            case ASCENDIUM, SOLAR -> stack.getItem() instanceof PickaxeItem;
            case CRYOGENIC -> stack.getItem() instanceof PickaxeItem || stack.getItem() instanceof ShovelItem;
            default -> true;
        }) {
            event.getToolTip().add(Gear.hint("classic." + family.id));
        }
        if (family.toolCapacity() > 0 && stack.isDamageableItem()) {
            event.getToolTip().add(Gear.hint("service." + family.id));
        }
    }
}
