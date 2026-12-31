package br.ascension.core.gear;

import br.ascension.core.Core;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.entity.EquipmentSlotGroup;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterial;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.DiggerItem;
import net.minecraft.world.item.HoeItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.PickaxeItem;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.ShovelItem;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tier;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.ItemAttributeModifiers;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.level.block.Block;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.capabilities.RegisterCapabilitiesEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class Gear {
    private static final String MOD = "ascensioncore";
    private static final DeferredRegister<ArmorMaterial> ARMOR = DeferredRegister.create(Registries.ARMOR_MATERIAL, MOD);

    private Gear() {}

    public static void register(IEventBus bus) {
        ARMOR.register(bus);
        Charge.registerComponents(bus);
        bus.addListener(Gear::registerEnergy);
        NeoForge.EVENT_BUS.addListener(Accessories::tick);
        NeoForge.EVENT_BUS.addListener(Accessories::protectAgainstCold);

        AlloyTier ascendium = new AlloyTier("ascendium_alloy", 2420, 10.5F, 4.5F, 14);
        AlloyTier abyssal = new AlloyTier("abyssal_alloy", 2280, 10.5F, 4.0F, 15);
        AlloyTier lunar = new AlloyTier("lunasteel", 2660, 12.0F, 4.5F, 15);
        AlloyTier interplanetary = new AlloyTier("interplanetary_alloy", 2900, 12.5F, 5.5F, 14);
        AlloyTier astral = new AlloyTier("astral_alloy", 3300, 14.0F, 6.5F, 16);
        AlloyTier ascension = new AlloyTier("ascension_alloy", 4200, 17.0F, 8.0F, 18);

        item("ascendium_pickaxe", () -> new PickaxeItem(ascendium, tool(ascendium, 1, -2.8F)));
        item("ascendium_axe", () -> new AxeItem(ascendium, tool(ascendium, 5, -3.0F)));
        item("ascendium_shovel", () -> new ShovelItem(ascendium, tool(ascendium, 1.5F, -3.0F)));
        item("ascendium_hoe", () -> new HoeItem(ascendium, tool(ascendium, -4.5F, 0.0F)));
        item("ascendium_sword", () -> new SwordItem(ascendium, blade(ascendium, 3.0F, -2.4F)));
        item("abyssal_salvage_pick", () -> new PickaxeItem(abyssal, tool(abyssal, 1, -2.8F)
            .attributes(DiggerItem.createAttributes(abyssal, 1, -2.8F)
                .withModifierAdded(Attributes.SUBMERGED_MINING_SPEED, modifier("salvage_pick", 0.24), EquipmentSlotGroup.MAINHAND))));
        item("lunar_pickaxe", () -> new PickaxeItem(lunar, tool(lunar, 1, -2.7F)));
        item("lunar_shovel", () -> new ShovelItem(lunar, tool(lunar, 1.5F, -2.9F)));

        item("interplanetary_drill", () -> new PoweredTool(interplanetary, BlockTags.MINEABLE_WITH_PICKAXE, false,
            tool(interplanetary, 1.5F, -2.8F), 160_000, 320));
        item("interplanetary_excavator", () -> new PoweredTool(interplanetary, BlockTags.MINEABLE_WITH_SHOVEL, false,
            tool(interplanetary, 1.5F, -3.0F), 160_000, 256));
        item("astral_multitool", () -> new PoweredTool(astral, BlockTags.MINEABLE_WITH_PICKAXE, true,
            tool(astral, 2.0F, -2.6F), 384_000, 240));
        item("ascension_multitool", () -> new PoweredTool(ascension, BlockTags.MINEABLE_WITH_PICKAXE, true,
            tool(ascension, 2.5F, -2.5F).rarity(Rarity.EPIC), 640_000, 192));

        item("astral_sword", () -> new ResonantSword(astral, blade(astral, 4.0F, -2.4F).rarity(Rarity.RARE), false));
        item("ascension_sword", () -> new ResonantSword(ascension, blade(ascension, 5.0F, -2.4F).rarity(Rarity.EPIC), true));

        suit("ascendium", ascendium, 40, 3.2F, 0.10F, 3, 8, 6, 3);
        suit("abyssal", abyssal, 37, 2.5F, 0.05F, 3, 7, 6, 3);
        suit("lunar", lunar, 43, 3.0F, 0.06F, 3, 8, 6, 3);
        suit("interplanetary", interplanetary, 46, 3.5F, 0.09F, 3, 8, 6, 3);
        suit("astral", astral, 52, 4.0F, 0.10F, 4, 8, 6, 3);
        suit("ascension", ascension, 61, 4.5F, 0.12F, 4, 9, 7, 4);

        item("ascension_insignia", () -> new Item(new Item.Properties().fireResistant().rarity(Rarity.EPIC)));
        Accessories.register();
    }

    static void item(String id, Supplier<? extends Item> factory) {
        Core.ITEMS.register(id, factory);
    }

    static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MOD, path);
    }

    static Component hint(String key) {
        return Component.translatable("gear.ascensioncore." + key).withStyle(ChatFormatting.GRAY);
    }

    static AttributeModifier modifier(String path, double amount) {
        return new AttributeModifier(id(path), amount, AttributeModifier.Operation.ADD_VALUE);
    }

    private static Item.Properties tool(Tier tier, float attack, float attackSpeed) {
        return new Item.Properties().fireResistant().attributes(DiggerItem.createAttributes(tier, attack, attackSpeed));
    }

    private static Item.Properties blade(Tier tier, float attack, float attackSpeed) {
        return new Item.Properties().fireResistant().attributes(SwordItem.createAttributes(tier, attack, attackSpeed));
    }

    private static void registerEnergy(RegisterCapabilitiesEvent event) {
        for (String id : List.of("interplanetary_drill", "interplanetary_excavator", "astral_multitool", "ascension_multitool",
            "energy_ring", "dimensional_ring")) {
            event.registerItem(Capabilities.EnergyStorage.ITEM, (stack, context) -> new Charge(stack), Core.item(id));
        }
    }

    private static void suit(String id, AlloyTier tier, int durability, float toughness, float knockback,
                             int helmet, int chestplate, int leggings, int boots) {
        Holder<ArmorMaterial> material = ARMOR.register(id, () -> new ArmorMaterial(
            Map.of(ArmorItem.Type.HELMET, helmet, ArmorItem.Type.CHESTPLATE, chestplate, ArmorItem.Type.LEGGINGS, leggings,
                ArmorItem.Type.BOOTS, boots, ArmorItem.Type.BODY, chestplate),
            tier.getEnchantmentValue(), SoundEvents.ARMOR_EQUIP_NETHERITE, tier::getRepairIngredient,
            List.of(new ArmorMaterial.Layer(id(id))), toughness, knockback));
        for (ArmorItem.Type type : List.of(ArmorItem.Type.HELMET, ArmorItem.Type.CHESTPLATE, ArmorItem.Type.LEGGINGS, ArmorItem.Type.BOOTS)) {
            item(id + "_" + type.getName(), () -> {
                Item.Properties properties = new Item.Properties().durability(type.getDurability(durability)).fireResistant();
                if (id.equals("ascension")) {
                    properties.rarity(Rarity.EPIC);
                }
                if (id.equals("lunar") && type == ArmorItem.Type.CHESTPLATE && ModList.get().isLoaded("ad_astra")) {
                    return AstraCompat.lunarChestplate(material, properties, durability);
                }
                return new ExpeditionArmor(material, type, properties, id);
            });
        }
    }

    record AlloyTier(String repair, int uses, float speed, float attack, int enchantment) implements Tier {
        @Override public int getUses() { return uses; }
        @Override public float getSpeed() { return speed; }
        @Override public float getAttackDamageBonus() { return attack; }
        @Override public int getEnchantmentValue() { return enchantment; }
        @Override public TagKey<Block> getIncorrectBlocksForDrops() { return BlockTags.INCORRECT_FOR_NETHERITE_TOOL; }
        @Override public Ingredient getRepairIngredient() { return Ingredient.of(Core.item(repair)); }
    }

    private static final class ExpeditionArmor extends ArmorItem {
        private final String suit;

        private ExpeditionArmor(Holder<ArmorMaterial> material, Type type, Properties properties, String suit) {
            super(material, type, properties);
            this.suit = suit;
        }

        @Override
        public ItemAttributeModifiers getDefaultAttributeModifiers() {
            ItemAttributeModifiers modifiers = super.getDefaultAttributeModifiers();
            if (suit.equals("abyssal")) {
                return switch (getType()) {
                    case HELMET -> add(modifiers, Attributes.OXYGEN_BONUS, 1.5);
                    case CHESTPLATE -> add(modifiers, Attributes.SUBMERGED_MINING_SPEED, 0.12);
                    case LEGGINGS -> add(modifiers, Attributes.WATER_MOVEMENT_EFFICIENCY, 0.20);
                    case BOOTS -> add(modifiers, Attributes.WATER_MOVEMENT_EFFICIENCY, 0.14);
                    default -> modifiers;
                };
            }
            if (suit.equals("interplanetary") && getType() == Type.CHESTPLATE) {
                return add(modifiers, Attributes.BURNING_TIME, -0.25);
            }
            if ((suit.equals("lunar") || suit.equals("interplanetary")) && getType() == Type.BOOTS) {
                return add(modifiers, Attributes.SAFE_FALL_DISTANCE, 2);
            }
            if (getType() == Type.BOOTS && (suit.equals("astral") || suit.equals("ascension"))) {
                return add(modifiers, Attributes.MOVEMENT_SPEED, suit.equals("ascension") ? 0.015 : 0.010);
            }
            return modifiers;
        }

        private ItemAttributeModifiers add(ItemAttributeModifiers modifiers, Holder<Attribute> attribute, double amount) {
            return modifiers.withModifierAdded(attribute, modifier(suit + "_" + getType().getName(), amount),
                EquipmentSlotGroup.bySlot(getEquipmentSlot()));
        }

        @Override
        public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> notes, TooltipFlag flag) {
            if (!suit.equals("ascendium")) {
                notes.add(hint("armor." + suit));
            }
        }
    }
}
