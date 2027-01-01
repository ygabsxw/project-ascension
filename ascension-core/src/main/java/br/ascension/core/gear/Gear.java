package br.ascension.core.gear;

import br.ascension.core.Core;
import java.util.IdentityHashMap;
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
import net.minecraft.world.entity.LivingEntity;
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
import net.neoforged.neoforge.event.AnvilUpdateEvent;
import net.neoforged.neoforge.event.GrindstoneEvent;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class Gear {
    private static final String MOD = "ascensioncore";
    private static final DeferredRegister<ArmorMaterial> ARMOR = DeferredRegister.create(Registries.ARMOR_MATERIAL, MOD);
    private static final Map<Item, Family> CLASSIC_TOOLS = new IdentityHashMap<>();
    private static final List<ArmorItem.Type> PIECES = List.of(ArmorItem.Type.HELMET, ArmorItem.Type.CHESTPLATE,
        ArmorItem.Type.LEGGINGS, ArmorItem.Type.BOOTS);

    enum Family {
        ASCENDIUM("ascendium", "ascendium_alloy", 2560, 9.5F, 4.0F, 14, 40, 3.4F, 0.12F, 3, 8, 6, 3),
        ABYSSAL("abyssal", "abyssal_alloy", 2280, 9.0F, 3.5F, 17, 37, 2.4F, 0.05F, 3, 7, 5, 3),
        LUNAR("lunar", "lunasteel", 4500, 8.5F, 3.8F, 16, 50, 3.0F, 0.06F, 3, 7, 6, 3),
        SOLAR("solar", "solar_alloy", 2360, 9.2F, 4.5F, 14, 40, 2.8F, 0.09F, 3, 8, 5, 3),
        CRYOGENIC("cryogenic", "cryogenic_alloy", 2040, 8.5F, 4.0F, 17, 39, 2.6F, 0.07F, 3, 7, 6, 3),
        VOID("void", "void_alloy", 2460, 9.5F, 4.0F, 15, 42, 2.8F, 0.05F, 3, 7, 6, 3),
        ASTRAL("astral", "astral_alloy", 3300, 12.0F, 5.5F, 16, 52, 3.8F, 0.10F, 3, 8, 6, 3),
        ASCENSION("ascension", "ascension_alloy", 4200, 13.5F, 6.0F, 18, 61, 4.5F, 0.12F, 4, 8, 7, 4),
        INTERPLANETARY("interplanetary", "interplanetary_alloy", 2900, 12.5F, 5.5F, 14,
            46, 3.5F, 0.09F, 3, 8, 6, 3);

        final String id;
        final AlloyTier tier;
        final int armorDurability;
        final float toughness;
        final float knockback;
        final Map<ArmorItem.Type, Integer> defense;

        Family(String id, String alloy, int uses, float speed, float attack, int enchantment, int armorDurability,
               float toughness, float knockback, int helmet, int chestplate, int leggings, int boots) {
            this.id = id;
            tier = new AlloyTier(alloy, uses, speed, attack, enchantment);
            this.armorDurability = armorDurability;
            this.toughness = toughness;
            this.knockback = knockback;
            defense = Map.of(ArmorItem.Type.HELMET, helmet, ArmorItem.Type.CHESTPLATE, chestplate,
                ArmorItem.Type.LEGGINGS, leggings, ArmorItem.Type.BOOTS, boots, ArmorItem.Type.BODY, chestplate);
        }

        int toolCapacity() {
            return switch (this) {
                case ASTRAL -> 64_000;
                case ASCENSION -> 96_000;
                default -> 0;
            };
        }

        int chestCapacity() {
            return switch (this) {
                case ASTRAL -> 80_000;
                case ASCENSION -> 120_000;
                default -> 0;
            };
        }
    }

    private enum Tool {
        PICKAXE(1, -2.8F), AXE(4.5F, -3.0F), SWORD(3, -2.4F), SHOVEL(1.5F, -3.0F), HOE(0, 0);
        final float damage;
        final float speed;

        Tool(float damage, float speed) {
            this.damage = damage;
            this.speed = speed;
        }

        String itemId(Family family) {
            return family == Family.ABYSSAL && this == PICKAXE
                ? "abyssal_salvage_pick"
                : family.id + "_" + name().toLowerCase(java.util.Locale.ROOT);
        }
    }

    private Gear() {}

    public static void register(IEventBus bus) {
        ARMOR.register(bus);
        Modules.registerComponents(bus);
        NeoForge.EVENT_BUS.addListener(Modules::tooltip);
        // The anvil copies the left stack. Never sacrifice a loaded right stack.
        NeoForge.EVENT_BUS.addListener((AnvilUpdateEvent event) -> {
            if (event.getLeft().is(event.getRight().getItem()) && Modules.protectedGear(event.getRight()))
                event.setCanceled(true);
        });
        NeoForge.EVENT_BUS.addListener((GrindstoneEvent.OnPlaceItem event) -> {
            var top = event.getTopItem();
            var bottom = event.getBottomItem();
            if (!top.isEmpty() && !bottom.isEmpty() && top.is(bottom.getItem())
                && (Modules.protectedGear(top) || Modules.protectedGear(bottom)))
                event.setCanceled(true);
        });
        Abilities.register();
        Mining.register();
        bus.addListener(Gear::registerEnergy);
        NeoForge.EVENT_BUS.addListener(Accessories::tick);
        NeoForge.EVENT_BUS.addListener(Specializations::mitigateDamage);
        NeoForge.EVENT_BUS.addListener(Specializations::miningSpeed);
        NeoForge.EVENT_BUS.addListener(Specializations::serviceTool);
        NeoForge.EVENT_BUS.addListener(Specializations::addTooltip);

        for (Family family : Family.values()) {
            if (family != Family.INTERPLANETARY) {
                for (Tool tool : Tool.values()) {
                    item(tool.itemId(family), () -> createTool(family, tool));
                }
            }
            suit(family);
        }

        AlloyTier interplanetary = Family.INTERPLANETARY.tier;
        AlloyTier astral = Family.ASTRAL.tier;
        AlloyTier ascension = Family.ASCENSION.tier;
        item("interplanetary_drill", () -> new PoweredTool(interplanetary, BlockTags.MINEABLE_WITH_PICKAXE, false,
            tool(interplanetary, 1.5F, -2.8F), 160_000, 320));
        item("interplanetary_excavator", () -> new PoweredTool(interplanetary, BlockTags.MINEABLE_WITH_SHOVEL, false,
            tool(interplanetary, 1.5F, -3.0F), 160_000, 256));
        item("astral_multitool", () -> new PoweredTool(astral, BlockTags.MINEABLE_WITH_PICKAXE, true,
            Modules.defaults(tool(astral, 2.0F, -2.6F), Family.ASTRAL), 384_000, 240));
        item("ascension_multitool", () -> new PoweredTool(ascension, BlockTags.MINEABLE_WITH_PICKAXE, true,
            Modules.defaults(tool(ascension, 2.5F, -2.5F).rarity(Rarity.EPIC), Family.ASCENSION), 640_000, 192));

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

    static Family classicFamily(Item item) {
        return CLASSIC_TOOLS.get(item);
    }

    static int chargeCapacity(Item item) {
        if (item instanceof Charge.Cell cell) {
            return cell.capacity();
        }
        Family family = classicFamily(item);
        if (family != null) {
            return Math.max(24_000, family.toolCapacity());
        }
        if (item instanceof ExpeditionArmor armor && armor.getType() == ArmorItem.Type.CHESTPLATE) {
            return Math.max(48_000, armor.family.chestCapacity());
        }
        return Modules.armorCapacity(item);
    }

    private static Item.Properties tool(Tier tier, float attack, float attackSpeed) {
        return new Item.Properties().fireResistant().attributes(DiggerItem.createAttributes(tier, attack, attackSpeed));
    }

    private static Item createTool(Family family, Tool tool) {
        Tier tier = family.tier;
        float attack = switch (tool) {
            case HOE -> -tier.getAttackDamageBonus();
            case SWORD -> family == Family.ASCENSION ? 4.0F : tool.damage;
            case AXE -> family == Family.ASCENDIUM ? 5.0F : tool.damage;
            default -> tool.damage;
        };
        float speed = tool.speed;
        if (family == Family.LUNAR && tool == Tool.PICKAXE) {
            speed = -2.7F;
        } else if (family == Family.LUNAR && tool == Tool.SHOVEL) {
            speed = -2.9F;
        }
        ItemAttributeModifiers attributes = tool == Tool.SWORD ? SwordItem.createAttributes(tier, attack, speed)
            : DiggerItem.createAttributes(tier, attack, speed);
        if (family == Family.ABYSSAL && tool != Tool.SWORD) {
            attributes = attributes.withModifierAdded(Attributes.SUBMERGED_MINING_SPEED,
                modifier("abyssal_tool", 0.24), EquipmentSlotGroup.MAINHAND);
        } else if (family == Family.VOID && tool != Tool.SWORD) {
            attributes = attributes.withModifierAdded(Attributes.BLOCK_INTERACTION_RANGE,
                modifier("void_tool", 0.5), EquipmentSlotGroup.MAINHAND);
        } else if (family == Family.VOID) {
            attributes = attributes.withModifierAdded(Attributes.ENTITY_INTERACTION_RANGE,
                modifier("void_blade", 0.25), EquipmentSlotGroup.MAINHAND);
        }
        Item.Properties properties = new Item.Properties().fireResistant().attributes(attributes);
        if (family == Family.ASCENSION) {
            properties.rarity(Rarity.EPIC);
        } else if (family == Family.ASTRAL && tool == Tool.SWORD) {
            properties.rarity(Rarity.RARE);
        }
        Modules.defaults(properties, family);
        Item result = switch (tool) {
            case PICKAXE -> new PickaxeItem(tier, properties) {
                @Override public boolean isRepairable(ItemStack stack) {
                    return super.isRepairable(stack) && !Modules.protectedGear(stack);
                }
            };
            case AXE -> new AxeItem(tier, properties) {
                @Override public boolean isRepairable(ItemStack stack) {
                    return super.isRepairable(stack) && !Modules.protectedGear(stack);
                }
            };
            case SHOVEL -> new ShovelItem(tier, properties) {
                @Override public boolean isRepairable(ItemStack stack) {
                    return super.isRepairable(stack) && !Modules.protectedGear(stack);
                }
            };
            case HOE -> new HoeItem(tier, properties) {
                @Override public boolean isRepairable(ItemStack stack) {
                    return super.isRepairable(stack) && !Modules.protectedGear(stack);
                }
            };
            case SWORD -> new ResonantSword(tier, properties, family);
        };
        CLASSIC_TOOLS.put(result, family);
        return result;
    }

    private static void registerEnergy(RegisterCapabilitiesEvent event) {
        for (String id : List.of("interplanetary_drill", "interplanetary_excavator", "astral_multitool", "ascension_multitool",
            "energy_ring", "dimensional_ring")) {
            event.registerItem(Capabilities.EnergyStorage.ITEM, (stack, context) -> new Charge(stack), Core.item(id));
        }
        for (Family family : Family.values()) {
            for (int i=0; i<PIECES.size(); i++) {
                String part = PIECES.get(i).getName();
                Item item = Core.item(family.id+"_"+part);
                Modules.register(item,family,i,part);
                event.registerItem(Capabilities.EnergyStorage.ITEM, (stack, context) -> new Charge(stack),item);
            }
            if (family != Family.INTERPLANETARY) {
                for (Tool tool : Tool.values()) {
                    Item item = Core.item(tool.itemId(family));
                    Modules.register(item,family,4,"tool");
                    event.registerItem(Capabilities.EnergyStorage.ITEM, (stack, context) -> new Charge(stack),item);
                }
            }
        }
        Modules.register(Core.item("interplanetary_drill"),Family.INTERPLANETARY,5,"tool");
        Modules.register(Core.item("interplanetary_excavator"),Family.INTERPLANETARY,5,"tool");
        Modules.register(Core.item("astral_multitool"),Family.ASTRAL,5,"tool");
        Modules.register(Core.item("ascension_multitool"),Family.ASCENSION,5,"tool");
    }

    private static void suit(Family family) {
        Holder<ArmorMaterial> material = ARMOR.register(family.id, () -> new ArmorMaterial(
            family.defense, family.tier.getEnchantmentValue(), SoundEvents.ARMOR_EQUIP_NETHERITE,
            family.tier::getRepairIngredient, List.of(new ArmorMaterial.Layer(id(family.id))),
            family.toughness, family.knockback));
        for (ArmorItem.Type type : PIECES) {
            item(family.id + "_" + type.getName(), () -> {
                Item.Properties properties = new Item.Properties().durability(type.getDurability(family.armorDurability))
                    .fireResistant();
                if (family == Family.ASCENSION) {
                    properties.rarity(Rarity.EPIC);
                }
                Modules.defaults(properties, family);
                if (family == Family.LUNAR && type == ArmorItem.Type.CHESTPLATE && ModList.get().isLoaded("ad_astra")) {
                    return AstraCompat.lunarChestplate(material, properties, family.armorDurability);
                }
                return new ExpeditionArmor(material, type, properties, family);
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

    static final class ExpeditionArmor extends ArmorItem {
        final Family family;

        @Override public boolean isRepairable(ItemStack stack) {
            return super.isRepairable(stack) && !Modules.protectedGear(stack);
        }

        private ExpeditionArmor(Holder<ArmorMaterial> material, Type type, Properties properties, Family family) {
            super(material, type, properties);
            this.family = family;
        }

        @Override
        public ItemAttributeModifiers getDefaultAttributeModifiers() {
            ItemAttributeModifiers modifiers = super.getDefaultAttributeModifiers();
            return switch (family) {
                case ASCENDIUM -> getType() == Type.CHESTPLATE
                    ? add(modifiers, Attributes.MINING_EFFICIENCY, 1) : modifiers;
                case ABYSSAL -> switch (getType()) {
                    case HELMET -> add(modifiers, Attributes.OXYGEN_BONUS, 1.5);
                    case CHESTPLATE -> add(modifiers, Attributes.SUBMERGED_MINING_SPEED, 0.12);
                    case LEGGINGS -> add(modifiers, Attributes.WATER_MOVEMENT_EFFICIENCY, 0.20);
                    case BOOTS -> add(modifiers, Attributes.WATER_MOVEMENT_EFFICIENCY, 0.14);
                    default -> modifiers;
                };
                case LUNAR -> getType() == Type.BOOTS ? add(modifiers, Attributes.SAFE_FALL_DISTANCE, 2) : modifiers;
                case SOLAR -> getType() == Type.CHESTPLATE ? add(modifiers, Attributes.BURNING_TIME, -0.25) : modifiers;
                case CRYOGENIC -> modifiers;
                case VOID -> switch (getType()) {
                    case LEGGINGS -> add(modifiers, Attributes.SNEAKING_SPEED, 0.09);
                    case BOOTS -> add(modifiers, Attributes.MOVEMENT_EFFICIENCY, 0.35);
                    default -> modifiers;
                };
                case ASTRAL -> getType() == Type.BOOTS ? add(modifiers, Attributes.MOVEMENT_SPEED, 0.010) : modifiers;
                case ASCENSION -> switch (getType()) {
                    case CHESTPLATE -> add(modifiers, Attributes.MINING_EFFICIENCY, 1);
                    case BOOTS -> add(modifiers, Attributes.SAFE_FALL_DISTANCE, 1);
                    default -> modifiers;
                };
                case INTERPLANETARY -> switch (getType()) {
                    case CHESTPLATE -> add(modifiers, Attributes.BURNING_TIME, -0.15);
                    case BOOTS -> add(modifiers, Attributes.SAFE_FALL_DISTANCE, 1);
                    default -> modifiers;
                };
            };
        }

        @Override
        public boolean canWalkOnPowderedSnow(ItemStack stack, LivingEntity wearer) {
            return family == Family.CRYOGENIC && getType() == Type.BOOTS;
        }

        private ItemAttributeModifiers add(ItemAttributeModifiers modifiers, Holder<Attribute> attribute, double amount) {
            return modifiers.withModifierAdded(attribute, modifier(family.id + "_" + getType().getName(), amount),
                EquipmentSlotGroup.bySlot(getEquipmentSlot()));
        }

        @Override
        public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> notes, TooltipFlag flag) {
            Type piece = getType();
            boolean hasAbility = switch (family) {
                case ASCENDIUM, SOLAR -> piece == Type.CHESTPLATE;
                case ABYSSAL -> true;
                case LUNAR, ASTRAL -> piece == Type.BOOTS;
                case VOID -> piece == Type.LEGGINGS || piece == Type.BOOTS;
                case CRYOGENIC, INTERPLANETARY, ASCENSION -> piece == Type.CHESTPLATE || piece == Type.BOOTS;
            };
            if (hasAbility) {
                notes.add(hint("armor." + family.id + "." + piece.getName()));
            }
            if (ModList.get().isLoaded("ad_astra") && (family == Family.SOLAR || family == Family.CRYOGENIC)) {
                notes.add(hint("armor." + family.id + ".planetary"));
            }
            if (piece == Type.CHESTPLATE && family.chestCapacity()>0) {
                notes.add(hint("field." + family.id));

            }
        }
    }
}
