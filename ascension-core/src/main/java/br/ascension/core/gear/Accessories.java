package br.ascension.core.gear;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Set;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.entity.EntityTypeTest;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;

final class Accessories {
    private static final int MAGNET_RANGE = 4;
    private static final int DASH_COST = 8_000;
    private static final TagKey<Item> MAGNET_EXCLUDED = TagKey.create(Registries.ITEM, Gear.id("magnetizer_excluded"));
    private static final AttributeModifier VITAL_EFFECT = Gear.modifier("vital_core", 4);
    private static final AttributeModifier ORBITAL_EFFECT = Gear.modifier("orbital_amulet", 2);
    private static final AttributeModifier THERMAL_EFFECT = Gear.modifier("thermal_stabilizer", -0.25);

    enum Family {
        ENERGY("energy_ring", 256_000),
        ORBITAL("orbital_amulet", 0),
        MAGNET("magnetizer", 0),
        VITAL("vital_core", 0),
        THERMAL("thermal_stabilizer", 0),
        DIMENSIONAL("dimensional_ring", 128_000);

        final String id;
        final int capacity;

        Family(String id, int capacity) {
            this.id = id;
            this.capacity = capacity;
        }
    }

    private Accessories() {}

    static void register() {
        for (Family family : Family.values()) {
            Gear.item(family.id, () -> new Accessory(family));
        }
    }

    static void tick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player instanceof FakePlayer || player.tickCount % 10 != 0) {
            return;
        }
        EnumMap<Family, ItemStack> equipped = new EnumMap<>(Family.class);
        if (!player.isSpectator() && player.isAlive()) {
            addEquipped(equipped, player.getOffhandItem());
            if (ModList.get().isLoaded("curios")) {
                CuriosCompat.addEquipped(player, equipped);
            }
        }
        attribute(player, Attributes.MAX_HEALTH, VITAL_EFFECT, equipped.containsKey(Family.VITAL));
        attribute(player, Attributes.SAFE_FALL_DISTANCE, ORBITAL_EFFECT, equipped.containsKey(Family.ORBITAL));
        attribute(player, Attributes.BURNING_TIME, THERMAL_EFFECT, equipped.containsKey(Family.THERMAL));

        if (equipped.containsKey(Family.ENERGY)) {
            recharge(equipped.get(Family.ENERGY), player.getMainHandItem());
        }
        ItemStack magnet = equipped.get(Family.MAGNET);
        if (magnet != null && Charge.enabled(magnet)) {
            collect(player);
        } else {
            var tool = player.getMainHandItem();
            var magnetModule = Modules.active(tool,"magnet");
            if (magnetModule!=null && Charge.level(tool)>=Charge.price(tool,magnetModule.cost()) && collect(player))
                Charge.spend(tool,magnetModule.cost());
        }
    }

    static boolean hasThermalProtection(ServerPlayer player) {
        return player.isAlive() && !player.isSpectator()
            && (isFamily(player.getOffhandItem(), Family.THERMAL)
                || ModList.get().isLoaded("curios") && CuriosCompat.hasEquipped(player, Family.THERMAL));
    }

    static boolean isFamily(ItemStack stack, Family family) {
        return stack.getItem() instanceof Accessory accessory && accessory.family == family;
    }

    static void addEquipped(EnumMap<Family, ItemStack> equipped, ItemStack stack) {
        if (stack.getItem() instanceof Accessory accessory) {
            equipped.merge(accessory.family, stack, (first, second) -> switch (accessory.family) {
                case ENERGY -> Charge.level(second) > Charge.level(first) ? second : first;
                case MAGNET -> Charge.enabled(second) && !Charge.enabled(first) ? second : first;
                default -> first;
            });
        }
    }

    private static void attribute(ServerPlayer player, Holder<Attribute> attribute, AttributeModifier modifier, boolean active) {
        AttributeInstance instance = player.getAttribute(attribute);
        if (instance == null || instance.hasModifier(modifier.id()) == active) {
            return;
        }
        if (active) {
            instance.addTransientModifier(modifier);
        } else {
            instance.removeModifier(modifier.id());
            if (attribute.equals(Attributes.MAX_HEALTH) && player.getHealth() > player.getMaxHealth()) {
                player.setHealth(player.getMaxHealth());
            }
        }
    }

    private static void recharge(ItemStack ring, ItemStack tool) {
        if (Gear.chargeCapacity(tool.getItem()) == 0 || (tool.getItem() instanceof Accessory accessory
            && accessory.family != Family.DIMENSIONAL)) {
            return;
        }
        Charge.transfer(ring,tool,512);
    }

    private static boolean collect(ServerPlayer player) {
        List<ItemEntity> nearby = new ArrayList<>(8);
        player.serverLevel().getEntities(EntityTypeTest.forClass(ItemEntity.class), player.getBoundingBox().inflate(MAGNET_RANGE),
            item -> item.isAlive() && !item.hasPickUpDelay() && item.getAge() > 30
                && (item.getTarget() == null || item.getTarget().equals(player.getUUID()))
                && player.distanceToSqr(item) <= MAGNET_RANGE * MAGNET_RANGE && !item.getItem().is(MAGNET_EXCLUDED),
            nearby, 8);
        boolean moved = false;
        for (ItemEntity item : nearby) {
            if (player.hasLineOfSight(item) && ClaimAccess.canCollect(player, item)) {
                int count = item.getItem().getCount();
                item.playerTouch(player);
                moved |= !item.isAlive() || item.getItem().getCount()<count;
            }
        }
        return moved;
    }

    static boolean dash(ServerPlayer player, ItemStack ring) {
        if (player instanceof FakePlayer || player.isSpectator() || !player.onGround() || player.isPassenger()
            || player.getCooldowns().isOnCooldown(br.ascension.core.Core.item("dimensional_ring"))
            || player.getCooldowns().isOnCooldown(ring.getItem()) || Charge.level(ring) < Charge.price(ring,DASH_COST)) {
            return false;
        }
        ServerLevel level = player.serverLevel();
        Direction facing = player.getDirection();
        Vec3 start = player.position();
        Vec3 destination = start;
        Vec3 increment = new Vec3(facing.getStepX() * 0.5, 0, facing.getStepZ() * 0.5);
        for (int i = 1; i <= 8; i++) {
            Vec3 candidate = start.add(increment.scale(i));
            AABB box = player.getBoundingBox().move(candidate.subtract(start));
            BlockPos feet = BlockPos.containing(candidate);
            if (!canCross(player, box) || !level.getWorldBorder().isWithinBounds(box)
                || !level.noCollision(player, box) || level.containsAnyLiquid(box)) {
                break;
            }
            if (level.loadedAndEntityCanStandOnFace(feet.below(), player, Direction.UP)) {
                destination = candidate;
            }
        }
        if (destination.distanceToSqr(start) < 1 || !player.teleportTo(level, destination.x, destination.y, destination.z,
            Set.of(), player.getYRot(), player.getXRot())) {
            return false;
        }
        Charge.spend(ring, DASH_COST);
        player.getCooldowns().addCooldown(br.ascension.core.Core.item("dimensional_ring"), 20 * 20);
        level.playSound(null, player.blockPosition(), SoundEvents.ENDERMAN_TELEPORT, SoundSource.PLAYERS, 0.6F, 1.4F);
        return true;
    }

    private static boolean canCross(ServerPlayer player, AABB box) {
        // The destination must fit inside allowed terrain even across a chunk boundary.
        for (double x : new double[] {box.minX, Math.nextDown(box.maxX)}) {
            for (double z : new double[] {box.minZ, Math.nextDown(box.maxZ)}) {
                BlockPos corner = BlockPos.containing(x, box.minY, z);
                if (!PoweredTool.isLoaded(player.serverLevel(), corner) || !ClaimAccess.canEdit(player, corner)) {
                    return false;
                }
            }
        }
        return true;
    }

    static final class Accessory extends Item implements Charge.Cell {
        private final Family family;

        Accessory(Family family) {
            super(new Properties().stacksTo(1).fireResistant());
            this.family = family;
        }

        Family family() { return family; }

        @Override public int capacity() { return family.capacity; }

        @Override
        public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
            ItemStack stack = player.getItemInHand(hand);
            if (family == Family.MAGNET && player.isShiftKeyDown()) {
                if (!level.isClientSide()) {
                    player.displayClientMessage(Gear.hint(Charge.toggle(stack) ? "magnet.enabled" : "magnet.disabled"), true);
                }
                return InteractionResultHolder.sidedSuccess(stack, level.isClientSide());
            }
            if (family == Family.DIMENSIONAL && player.isShiftKeyDown()) {
                if (level.isClientSide()) {
                    return InteractionResultHolder.success(stack);
                }
                if (player instanceof ServerPlayer server && dash(server, stack)) {
                    return InteractionResultHolder.consume(stack);
                }
                player.displayClientMessage(Gear.hint("dash.unavailable"), true);
                return InteractionResultHolder.fail(stack);
            }
            return super.use(level, player, hand);
        }

        @Override
        public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> notes, TooltipFlag flag) {
            notes.add(Gear.hint("accessory." + family.id));
            if (family != Family.DIMENSIONAL) {
                notes.add(Gear.hint("accessory.wear"));
            }
            if (family == Family.MAGNET) {
                notes.add(Gear.hint(Charge.enabled(stack) ? "magnet.enabled" : "magnet.disabled"));
            }
            if (capacity() > 0) {
                notes.add(Component.translatable("gear.ascensioncore.charge", Charge.level(stack), capacity()).withStyle(ChatFormatting.AQUA));
            }
        }
    }
}
