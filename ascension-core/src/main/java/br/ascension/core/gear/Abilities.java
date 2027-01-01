package br.ascension.core.gear;

import com.mojang.serialization.Codec;
import java.util.*;
import net.minecraft.core.component.*;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.entity.living.*;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;

final class Abilities {
    private static final java.util.function.Supplier<DataComponentType<Long>> SHIELD =
        Charge.COMPONENTS.registerComponentType("shield_recovery", b -> b.persistent(Codec.LONG));
    private static final Map<ServerPlayer,MobEffectInstance> VISION = new WeakHashMap<>();
    private static final String AIR_TIME="ascensioncore:flight_ticks";
    private static final String SHIELD_RECOVERY="ascensioncore:shield_recovery";
    private static final List<EquipmentSlot> SLOTS = List.of(EquipmentSlot.HEAD,EquipmentSlot.CHEST,
        EquipmentSlot.LEGS,EquipmentSlot.FEET,EquipmentSlot.MAINHAND);

    static void register() {
        NeoForge.EVENT_BUS.addListener(Abilities::tick);
        NeoForge.EVENT_BUS.addListener(Abilities::jump);
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> endVision(e.getEntity()));
        NeoForge.EVENT_BUS.addListener((PlayerEvent.PlayerChangedDimensionEvent e) -> endVision(e.getEntity()));
    }

    private static boolean pay(ItemStack stack, String group) {
        var spec = Modules.active(stack,group);
        return spec!=null && Charge.spend(stack,spec.cost());
    }

    private static void jump(LivingEvent.LivingJumpEvent event) {
        if (event.getEntity() instanceof ServerPlayer player && player.isShiftKeyDown()
            && player.level().dimension()==Level.OVERWORLD) {
            var boots=player.getItemBySlot(EquipmentSlot.FEET);
            if (Modules.active(boots,"dash")!=null) Accessories.dash(player,boots);
        }
    }

    static int reserve(ItemStack chest, Modules.Spec shield, long now) {
        return reserve(shield,now,Math.max(now,chest.getOrDefault(SHIELD,0L)));
    }

    private static int reserve(Modules.Spec shield, long now, long deadline) {
        int max=shield.tier()==5 ? 10 : 6;
        return max-(int)Math.min(max,Math.ceil((deadline-now)/40.0));
    }

    static boolean damage(LivingDamageEvent.Pre event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player instanceof FakePlayer
            || event.getSource().is(DamageTypeTags.BYPASSES_INVULNERABILITY)
            || event.getSource().is(DamageTypeTags.BYPASSES_EFFECTS)) return false;
        float amount=event.getNewDamage();
        if (!(amount>0) || !Float.isFinite(amount)) return false;
        var chest=player.getItemBySlot(EquipmentSlot.CHEST);
        if (event.getSource().is(DamageTypeTags.IS_FALL) && pay(player.getItemBySlot(EquipmentSlot.FEET),"fall")) {
            event.setNewDamage(amount-Math.min(6,amount*.5f));
            return true;
        }
        if (event.getSource().is(DamageTypeTags.IS_FIRE) && pay(chest,"heat")) {
            event.setNewDamage(amount*.6f);
            return true;
        }
        var shield=Modules.active(chest,"shield");
        if (shield==null || player.getCooldowns().isOnCooldown(chest.getItem())) return false;
        long now=player.level().getGameTime();
        // One point of deficit recharges every 40 ticks, including while unequipped.
        // Debt follows both the item and the wearer. Neither lending the chestplate
        // nor changing into a freshly charged one replenishes the same pool.
        var data=player.getPersistentData();
        long deadline=Math.max(now,Math.max(chest.getOrDefault(SHIELD,0L),data.getLong(SHIELD_RECOVERY)));
        int max=shield.tier()==5 ? 10 : 6;
        int available=reserve(shield,now,deadline);
        float absorb=Math.min(available,amount*(max==10 ? .45f : .35f));
        int units=(int)Math.ceil(absorb);
        if (units>0 && Charge.spend(chest,units*shield.cost())) {
            chest.set(SHIELD,deadline+40L*units);
            data.putLong(SHIELD_RECOVERY,deadline+40L*units);
            event.setNewDamage(amount-absorb);
            return true;
        }
        return false;
    }

    private static void flight(ServerPlayer player, ItemStack chest) {
        if (player.onGround()) {
            player.getPersistentData().remove(AIR_TIME);
            return;
        }
        var jet=Modules.active(chest,"flight");
        if (jet==null || !player.isSprinting() || player.getXRot()>-20 || player.isPassenger()
            || player.isInWater() || player.isFallFlying() || player.getAbilities().flying
            || player.level().dimension()!=Level.OVERWORLD || !player.server.isFlightAllowed()) return;
        int used=Math.max(0,player.getPersistentData().getInt(AIR_TIME));
        var next=player.blockPosition().above(2);
        if (used >= (jet.tier()==5 ? 120 : 20) || !player.level().isInWorldBounds(next)
            || !PoweredTool.isLoaded(player.serverLevel(),next) || !ClaimAccess.canEdit(player,next)
            || !Charge.spend(chest,jet.cost())) return;
        player.getPersistentData().putInt(AIR_TIME,used+1);
        var motion=player.getDeltaMovement();
        player.setDeltaMovement(motion.x, Math.min(.38, Math.max(0,motion.y)+.12), motion.z);
        player.hurtMarked=true;
        player.fallDistance=0;
    }

    private static boolean ownsVision(ServerPlayer player, MobEffectInstance effect) {
        return effect!=null && effect==VISION.get(player) && effect.isAmbient() && !effect.isVisible()
            && !effect.showIcon() && !effect.isInfiniteDuration() && effect.getAmplifier()==0 && effect.getDuration()<=320;
    }

    private static void endVision(net.minecraft.world.entity.player.Player subject) {
        if (subject instanceof ServerPlayer player && VISION.containsKey(player)) {
            if (ownsVision(player,player.getEffect(MobEffects.NIGHT_VISION)))
                player.removeEffect(MobEffects.NIGHT_VISION);
            VISION.remove(player);
        }
    }

    private static void vision(ServerPlayer player, ItemStack head) {
        var current=player.getEffect(MobEffects.NIGHT_VISION);
        if (current!=null && !ownsVision(player,current)) {
            VISION.remove(player);
            return;
        }
        if (!player.isAlive() || player.isSpectator() || Modules.active(head,"vision")==null
            || Charge.level(head)==0 || (player.tickCount%20==0 && !pay(head,"vision"))) {
            endVision(player);
            return;
        }
        if (player.tickCount%20==0 && (current==null || current.getDuration()<240)) {
            var effect=new MobEffectInstance(MobEffects.NIGHT_VISION,320,0,true,false,false);
            if (player.addEffect(effect)) VISION.put(player,player.getEffect(MobEffects.NIGHT_VISION));
        }
    }

    private static void feed(ServerPlayer player, ItemStack chest) {
        if (player.getFoodData().getFoodLevel()>14 || player.isUsingItem() || Modules.active(chest,"food")==null) return;
        for (var stack : player.getInventory().items) {
            var food=stack.getFoodProperties(player);
            if (food==null || food.nutrition()<=0 || !food.effects().isEmpty() || food.usingConvertsTo().isPresent()
                || stack.hasCraftingRemainingItem() || !stack.isComponentsPatchEmpty()) continue;
            if (pay(chest,"food")) player.eat(player.level(),stack,food);
            return;
        }
    }

    private static void tick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player instanceof FakePlayer) return;
        var head=player.getItemBySlot(EquipmentSlot.HEAD);
        vision(player,head);
        if (!player.isAlive() || player.isSpectator()) return;
        var chest=player.getItemBySlot(EquipmentSlot.CHEST);
        flight(player,chest);
        if (player.tickCount%20!=0) return;
        var legs=player.getItemBySlot(EquipmentSlot.LEGS);
        if (player.getTicksFrozen()>0 && pay(legs,"cold")) player.setTicksFrozen(Math.max(0,player.getTicksFrozen()-60));
        if (player.isUnderWater() && player.getAirSupply()<player.getMaxAirSupply() && pay(head,"aquatic"))
            player.setAirSupply(Math.min(player.getMaxAirSupply(),player.getAirSupply()+30));
        if (player.tickCount%80==0) {
            if (player.getHealth()<player.getMaxHealth() && pay(chest,"regeneration")) player.heal(1);
            if (!player.isCreative()) feed(player,chest);
        }
        boolean share=Modules.active(chest,"synthesis")!=null;
        for (var slot : SLOTS) {
            var item=player.getItemBySlot(slot);
            if (Modules.limit(item)==0) continue;
            if (item.isDamaged() && (Modules.naturalRepair(item) || Modules.active(item,"repair")!=null)
                && Charge.spend(item,240)) item.setDamageValue(item.getDamageValue()-1);
            if (share && slot!=EquipmentSlot.CHEST && slot!=EquipmentSlot.MAINHAND)
                Charge.transfer(chest,item,512);
        }
    }
}
