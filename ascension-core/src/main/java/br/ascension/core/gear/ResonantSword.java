package br.ascension.core.gear;

import java.util.List;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.tags.TagKey;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tier;
import net.minecraft.world.item.TooltipFlag;

final class ResonantSword extends SwordItem {
    private static final TagKey<EntityType<?>> VOID_ORIGIN = TagKey.create(Registries.ENTITY_TYPE, Gear.id("void_origin"));
    private final boolean supreme;

    ResonantSword(Tier tier, Properties properties, boolean supreme) {
        super(tier, properties);
        this.supreme = supreme;
    }

    @Override
    public float getAttackDamageBonus(Entity target, float damage, DamageSource source) {
        return super.getAttackDamageBonus(target, damage, source) + (!supreme && target.getType().is(VOID_ORIGIN) ? 3.0F : 0);
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> notes, TooltipFlag flag) {
        notes.add(Gear.hint(supreme ? "sword.ascension" : "sword.astral"));
    }
}
