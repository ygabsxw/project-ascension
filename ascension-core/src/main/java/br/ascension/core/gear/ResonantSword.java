package br.ascension.core.gear;

import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.EntityTypeTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tier;
import net.neoforged.neoforge.common.Tags;
import net.neoforged.neoforge.common.util.FakePlayer;

final class ResonantSword extends SwordItem {
    private static final TagKey<EntityType<?>> VOID_ORIGIN = TagKey.create(Registries.ENTITY_TYPE, Gear.id("void_origin"));
    private final Gear.Family family;

    @Override public boolean isRepairable(ItemStack stack) {
        return super.isRepairable(stack) && !Modules.protectedGear(stack);
    }

    ResonantSword(Tier tier, Properties properties, Gear.Family family) {
        super(tier, properties);
        this.family = family;
    }

    @Override
    public float getAttackDamageBonus(Entity target, float damage, DamageSource source) {
        float bonus = switch (family) {
            case ABYSSAL -> source.getDirectEntity() instanceof LivingEntity attacker && attacker.isUnderWater() ? 2 : 0;
            case SOLAR -> target.isOnFire() ? 2 : 0;
            case ASTRAL -> target.getType().is(VOID_ORIGIN) ? 3 : 0;
            default -> 0;
        };
        return super.getAttackDamageBonus(target, damage, source) + bonus;
    }

    @Override
    public boolean hurtEnemy(ItemStack stack, LivingEntity target, LivingEntity attacker) {
        boolean result = super.hurtEnemy(stack, target, attacker);
        if (family == Gear.Family.CRYOGENIC && attacker instanceof ServerPlayer player && !(player instanceof FakePlayer)
            && target instanceof Mob && target.isAlive() && !target.getType().is(Tags.EntityTypes.BOSSES)
            && !target.getType().is(EntityTypeTags.FREEZE_IMMUNE_ENTITY_TYPES) && !player.getCooldowns().isOnCooldown(this)
            && target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 50, 0), player)) {
            player.getCooldowns().addCooldown(this, 120);
        }
        return result;
    }
}
