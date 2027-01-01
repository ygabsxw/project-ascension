package br.ascension.qa;

import br.ascension.core.Core;
import br.ascension.core.gear.Modules;
import com.mojang.authlib.GameProfile;
import earth.terrarium.adastra.api.systems.OxygenApi;
import earth.terrarium.adastra.common.items.armor.SpaceSuitItem;
import earth.terrarium.adastra.common.tags.ModItemTags;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ClientInformation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.inventory.AnvilMenu;
import net.minecraft.world.inventory.GrindstoneMenu;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.AxeItem;
import net.minecraft.world.item.HoeItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.PickaxeItem;
import net.minecraft.world.item.ShovelItem;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.TieredItem;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.ShapedRecipe;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.PowderSnowBlock;
import net.minecraft.world.level.material.Fluid;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.damagesource.DamageContainer;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.fluids.FluidStack;
import top.theillusivec4.curios.api.CuriosApi;

public final class GearCheck {
    private static final Map<String, String> ALLOYS = Map.of(
        "ascendium", "ascendium_alloy", "abyssal", "abyssal_alloy", "lunar", "lunasteel",
        "solar", "solar_alloy", "cryogenic", "cryogenic_alloy", "void", "void_alloy",
        "astral", "astral_alloy", "ascension", "ascension_alloy");
    private static final Map<String, Class<? extends TieredItem>> TOOLS = Map.of(
        "pickaxe", PickaxeItem.class, "axe", AxeItem.class, "sword", SwordItem.class,
        "shovel", ShovelItem.class, "hoe", HoeItem.class);
    private static final Map<String, EquipmentSlot> PIECES = Map.of(
        "helmet", EquipmentSlot.HEAD, "chestplate", EquipmentSlot.CHEST,
        "leggings", EquipmentSlot.LEGS, "boots", EquipmentSlot.FEET);

    private GearCheck() {}

    public static void run(ServerLevel level) {
        for (var family : ALLOYS.entrySet()) {
            Item repair = Core.item(family.getValue());
            String prefix = family.getKey();
            for (var tool : TOOLS.entrySet()) {
                String id = prefix.equals("abyssal") && tool.getKey().equals("pickaxe") ? "abyssal_salvage_pick"
                    : prefix + "_" + tool.getKey();
                ItemStack stack = checkRecipe(level, id, repair, prefix.equals("ascension"));
                require(tool.getValue().isInstance(stack.getItem()), "tool type " + id);
                TieredItem item = (TieredItem) stack.getItem();
                require(item.getTier().getIncorrectBlocksForDrops().equals(BlockTags.INCORRECT_FOR_NETHERITE_TOOL)
                    && item.getEnchantmentValue() > 0, "tool tier " + id);
                require(hasModifier(stack, EquipmentSlot.MAINHAND, Attributes.ATTACK_DAMAGE), "attack modifier " + id);
                if (prefix.equals("astral") || prefix.equals("ascension")) {
                    verifyCharge(stack, prefix.equals("astral") ? 64_000 : 96_000);
                }
            }
            checkSuit(level, prefix, repair);
        }
        Item expeditionAlloy = Core.item("interplanetary_alloy");
        checkSuit(level, "interplanetary", expeditionAlloy);
        verifyCharge(checkRecipe(level, "interplanetary_drill", expeditionAlloy, false), 160_000);
        verifyCharge(checkRecipe(level, "interplanetary_excavator", expeditionAlloy, false), 160_000);
        verifyCharge(checkRecipe(level, "astral_multitool", Core.item("astral_alloy"), false), 384_000);
        verifyCharge(checkRecipe(level, "ascension_multitool", Core.item("ascension_alloy"), true), 640_000);
        testSpecializations(level);
        testModules(level);
        testSocketSafety(level);
        testRepairSafety(level);
        testModuleMatrix();
        if (ModList.get().isLoaded("apotheosis")) RadialTest.run();
        testAccessories(level);
        if (ModList.get().isLoaded("ad_astra")) {
            testAstraIntegration(level);
        }
        System.out.println("F20 gear OK 80 registered, crafted and wear rules checked; tested tier, niches, energy and cooldowns");
    }

    private static void checkSuit(ServerLevel level, String prefix, Item repair) {
        for (var piece : PIECES.entrySet()) {
            String id = prefix + "_" + piece.getKey();
            ItemStack stack = checkRecipe(level, id, repair, prefix.equals("ascension"));
            require(stack.getItem() instanceof ArmorItem armor && armor.getEquipmentSlot() == piece.getValue(),
                "armor slot " + id);
            require(hasModifier(stack, piece.getValue(), Attributes.ARMOR), "armor modifier " + id);
            require(stack.getItem().getEnchantmentValue() > 0, "armor enchantability " + id);
        }
    }

    private static ItemStack checkRecipe(ServerLevel level, String id, Item material, boolean postStar) {
        var holder = level.getRecipeManager().byKey(Core.id(id)).orElseThrow(() -> new AssertionError("missing recipe " + id));
        require(holder.value() instanceof ShapedRecipe, "shaped recipe " + id);
        ShapedRecipe recipe = (ShapedRecipe) holder.value();
        List<ItemStack> craftingSlots = recipe.getIngredients().stream().map(GearCheck::selectIngredient).toList();
        CraftingInput input = CraftingInput.of(recipe.getWidth(), recipe.getHeight(), craftingSlots);
        require(recipe.matches(input, level), "matches " + id);
        ItemStack translated = recipe.assemble(input, level.registryAccess());
        require(translated.is(Core.item(id)) && translated.getCount() == 1, "crafting output " + id);
        boolean permanent = id.startsWith("astral_") || id.startsWith("ascension_");
        require(translated.isDamageableItem()!=permanent && translated.getMaxDamage() > 0
                && translated.getItem().isValidRepairItem(translated, new ItemStack(material)), "valid repair " + id);
        require(craftingSlots.stream().anyMatch(stack -> stack.is(material)), "family ingredient " + id);
        if (postStar) {
            require(craftingSlots.stream().filter(stack -> stack.is(Core.item("ascension_insignia"))).count() == 1,
                "post-star gate " + id);
        }
        return translated;
    }

    private static ItemStack selectIngredient(Ingredient ingredient) {
        var options = ingredient.getItems();
        return options.length == 0 ? ItemStack.EMPTY : options[0].copy();
    }

    public static int workshop(ServerLevel level) {
        record Batch(String recipe, String result, int count, String fixture) {}
        var batches = List.of(
            new Batch("drill_batch", "create:mechanical_drill", 4, "ascendium_pickaxe"),
            new Batch("scuba_upgrade", "pneumaticcraft:scuba_upgrade", 1, "abyssal_helmet"),
            new Batch("wireless_boosters", "ae2:wireless_booster", 4, "orbital_amulet"),
            new Batch("eclipse_template", "justdirethings:template_eclipsealloy", 1, ""),
            new Batch("mekasuit_helmet", "mekanism:mekasuit_helmet", 1, "abyssal_helmet"),
            new Batch("mekasuit_bodyarmor", "mekanism:mekasuit_bodyarmor", 1, "lunar_chestplate"),
            new Batch("mekasuit_pants", "mekanism:mekasuit_pants", 1, "solar_leggings"),
            new Batch("mekasuit_boots", "mekanism:mekasuit_boots", 1, "cryogenic_boots"),
            new Batch("quantum_rings", "ae2:quantum_ring", 2, "dimensional_ring")
        );
        for (var batch : batches) {
            var id = Core.id("workshop_" + batch.recipe());
            var holder = level.getRecipeManager().byKey(id).orElseThrow();
            require(holder.value() instanceof ShapedRecipe, "shaped workshop recipe " + id);
            var recipe = (ShapedRecipe) holder.value();
            var slots = recipe.getIngredients().stream().map(GearCheck::selectIngredient).toList();
            ItemStack fixture = batch.fixture().isEmpty() ? ItemStack.EMPTY : slots.stream()
                .filter(stack -> stack.is(Core.item(batch.fixture()))).findFirst().orElseThrow();
            if (!fixture.isEmpty()) {
                fixture.set(DataComponents.CUSTOM_NAME, Component.literal("Gabarito de teste"));
                if (fixture.isDamageableItem()) {
                    var battery = Modules.module(stack("module_battery"));
                    Modules.apply(fixture, Modules.state(fixture).edit(-1, battery, true));
                    fixture.setDamageValue(33);
                }
                if (!batch.fixture().equals("orbital_amulet")) {
                    var cell = fixture.getCapability(Capabilities.EnergyStorage.ITEM);
                    require(cell != null && cell.receiveEnergy(8192, false) == 8192, "charge fixture " + id);
                }
            }
            var input = CraftingInput.of(recipe.getWidth(), recipe.getHeight(), slots);
            var before = fixture.copy();
            require(recipe.matches(input, level), "match workshop recipe " + id);
            var output = recipe.assemble(input, level.registryAccess());
            require(BuiltInRegistries.ITEM.getKey(output.getItem()).toString().equals(batch.result())
                && output.getCount() == batch.count(), "output workshop recipe " + id);
            var returned = recipe.getRemainingItems(input).stream().filter(stack -> !stack.isEmpty()).toList();
            require(before.isEmpty() ? returned.isEmpty() :
                returned.size() == 1 && ItemStack.matches(returned.getFirst(), before)
                    && ItemStack.matches(fixture, before), "preserve exactly one fixture " + id);
            var missing = CraftingInput.of(recipe.getWidth(), recipe.getHeight(), slots.stream()
                .map(stack -> stack == fixture ? ItemStack.EMPTY : stack).toList());
            if (!before.isEmpty()) require(!recipe.matches(missing, level), "fixture required " + id);
        }
        var spirited = level.getRecipeManager().byKey(Core.id("workshop_spirited_batch")).orElseThrow();
        var data = net.minecraft.world.item.crafting.Recipe.CODEC.encodeStart(
            level.registryAccess().createSerializationContext(com.mojang.serialization.JsonOps.INSTANCE), spirited.value())
            .getOrThrow().getAsJsonObject();
        require(data.get("type").getAsString().equals("powah:energizing")
            && data.get("energy").getAsLong() == 2_500_000
            && data.getAsJsonObject("result").get("count").getAsInt() == 3
            && data.getAsJsonArray("ingredients").size() == 3, "energizing batch");
        System.out.println("F21 workshop OK: 9 crafts assembled, 8 fixtures preserved, 1 energizing batch loaded");
        return 1;
    }

    private static boolean hasModifier(ItemStack stack, EquipmentSlot slot, net.minecraft.core.Holder<Attribute> attribute) {
        // The live attribute callback also resolves NeoForge's effective modifiers.
        boolean[] found = new boolean[1];
        stack.forEachModifier(slot, (type, modifier) -> found[0] |= attribute.equals(type));
        return found[0];
    }

    private static void verifyCharge(ItemStack stack, int capacity) {
        var cell = stack.getCapability(Capabilities.EnergyStorage.ITEM);
        require(cell != null && cell.getMaxEnergyStored() == capacity && !cell.canExtract(), "FE capability " + stack);
        require(cell.receiveEnergy(500, true) == 500 && cell.getEnergyStored() == 0, "simulate receive " + stack);
        require(cell.receiveEnergy(500, false) == 500, "commit receive " + stack);
        require(stack.copy().getCapability(Capabilities.EnergyStorage.ITEM).getEnergyStored() == 500, "copied data " + stack);
    }

    private static ItemStack modular(String id,String module) {
        var item=stack(id);
        var spec=Modules.module(stack("module_"+module));
        require(Modules.check(item,spec,-1).isEmpty(),"compatibility "+id+" "+module);
        Modules.apply(item,Modules.state(item).edit(-1,spec,true));
        item.getCapability(Capabilities.EnergyStorage.ITEM).receiveEnergy(8000,false);
        return item;
    }

    private static void testModuleMatrix() {
        var covered=new java.util.HashSet<Modules.Spec>();
        int profiles=0, accepted=0;
        for (var key:BuiltInRegistries.ITEM.keySet()) {
            if (!key.getNamespace().equals(Core.ID)) continue;
            var original=stack(key.getPath());
            if (Modules.limit(original)==0) continue;
            profiles++;
            for (var module:Modules.DISPLAY) {
                if (!Modules.check(original,module,-1).isEmpty()) continue;
                var item=original.copy();
                Modules.apply(item,Modules.state(item).edit(-1,module,true));
                require(Modules.state(item).points()==module.points() && Modules.active(item,module.group())==module
                    && !Modules.check(item,module,-1).isEmpty(),"single socket "+key+" "+module.id());
                Modules.apply(item,Modules.state(item).edit(0,null,false));
                require(ItemStack.matches(item,original),"socket round trip "+key+" "+module.id());
                covered.add(module);
                accepted++;
            }
        }
        boolean lunar=ModList.get().isLoaded("ad_astra");
        require(profiles==80 && covered.size()==(lunar ? 31 : 30) && accepted==(lunar ? 861 : 860),
            "socket matrix F21_GEAR.csv "+profiles+"/"+covered.size()+"/"+accepted);
        System.out.println("F21 socket matrix OK "+profiles+" profiles, "+accepted+" accepted combinations");
    }

    private static void testRepairSafety(ServerLevel level) {
        var player=new TestPlayer(level);
        var manager=level.getRecipeManager();
        for (String name : List.of("ascendium_pickaxe", "ascendium_helmet", "void_pickaxe",
                "interplanetary_drill", "ascendium_axe", "ascendium_shovel", "ascendium_hoe",
                "ascendium_sword", "lunar_chestplate")) {
            var loaded=modular(name,"battery");
            var second=modular(name,"efficiency");
            var plain=stack(name);
            loaded.setDamageValue(240);
            second.setDamageValue(150);
            plain.setDamageValue(120);
            var charged=plain.copy();
            charged.getCapability(Capabilities.EnergyStorage.ITEM).receiveEnergy(1,false);
            var disabled=loaded.copy();
            var sockets=Modules.state(disabled);
            Modules.apply(disabled,sockets.edit(0,sockets.get(0),false));
            disabled.remove(BuiltInRegistries.DATA_COMPONENT_TYPE.get(Core.id("gear_energy")));
            require(Modules.charge(disabled)==0 && Modules.state(disabled).points()==1,"uncharged module");
            for (var pair : List.of(List.of(loaded,second), List.of(plain,charged), List.of(disabled,plain))) {
                var input=CraftingInput.of(2,1,pair);
                require(manager.getRecipeFor(RecipeType.CRAFTING,input,level).isEmpty(),"unsafe grid "+name);
                var grind=new GrindstoneMenu(1,player.getInventory());
                grind.getSlot(0).set(pair.getFirst().copy());
                grind.getSlot(1).set(pair.getLast().copy());
                require(grind.getSlot(2).getItem().isEmpty(),"unsafe grindstone "+name);
            }
            var anvil=new AnvilMenu(2,player.getInventory());
            anvil.getSlot(0).set(loaded.copy());
            anvil.getSlot(1).set(second.copy());
            require(anvil.getSlot(2).getItem().isEmpty(),"unsafe anvil "+name);
            require(manager.getRecipeFor(RecipeType.CRAFTING,CraftingInput.of(2,1,List.of(plain,plain.copy())),level)
                .isPresent(),"plain repair "+name);
        }
        var pick=modular("ascendium_pickaxe","battery");
        pick.setDamageValue(240);
        var anvil=new AnvilMenu(3,player.getInventory());
        anvil.getSlot(0).set(pick.copy());
        anvil.getSlot(1).set(stack("ascendium_alloy"));
        var result=anvil.getSlot(2).getItem();
        require(result.is(pick.getItem()) && result.getDamageValue()<240 && Modules.charge(result)==8000
            && Modules.state(result).equals(Modules.state(pick)),"alloy repair preserves gear");
        anvil.getSlot(1).set(modular("ascendium_pickaxe","efficiency"));
        require(anvil.getSlot(2).getItem().isEmpty(),"stale anvil output");
        System.out.println("F21 repair safety OK: grid, grindstone, anvil, 9 profiles and alloy repair");
    }

    private static void testSocketSafety(ServerLevel level) {
        var player=new TestPlayer(level);
        var item=stack("void_pickaxe");
        item.setDamageValue(37);
        var eternal=Modules.module(stack("module_eternal"));
        var enchantments=level.registryAccess().registryOrThrow(Registries.ENCHANTMENT);
        var silk=enchantments.getHolderOrThrow(net.minecraft.world.item.enchantment.Enchantments.SILK_TOUCH);
        item.enchant(silk,1);
        require(Modules.check(item,eternal,-1).isEmpty(),"void accepts eternal");
        Modules.apply(item,Modules.state(item).edit(-1,eternal,true));
        item.hurtAndBreak(5,player,EquipmentSlot.MAINHAND);
        require(item.getDamageValue()==37 && !item.isDamageableItem() && Modules.charge(item)==0,
            "no energy needed for physical protection");
        item=ItemStack.parseOptional(level.registryAccess(),(net.minecraft.nbt.CompoundTag)item.save(level.registryAccess()));
        Modules.apply(item,Modules.state(item).edit(0,null,false));
        require(item.getDamageValue()==37 && item.isDamageableItem() && item.getEnchantmentLevel(silk)==1,
            "wear and enchantment after removal");
        for (var module:List.of("fortune","fortune_plus","smelt"))
            require(Modules.check(item,Modules.module(stack("module_"+module)),-1).equals("conflict"),
                "silk enchantment conflicts with "+module);
        require(Modules.check(stack("astral_sword"),eternal,-1).equals("duplicate"),"inherent protection");
        var wide=Modules.module(stack("module_area_wide"));
        require(Modules.check(stack("ascension_sword"),wide,-1).equals("invalid")
            && Modules.check(stack("interplanetary_drill"),wide,-1).equals("invalid")
            && Modules.check(stack("astral_multitool"),wide,-1).isEmpty(),"wide area profile");
        var unknown=new Modules.State(1,List.of("module_battery","module_future"),"",false);
        Modules.apply(item,unknown);
        var copy=ItemStack.parseOptional(level.registryAccess(),(net.minecraft.nbt.CompoundTag)item.save(level.registryAccess()));
        require(Modules.state(copy).equals(unknown) && Modules.active(copy,"battery")==null
            && Modules.check(copy,eternal,-1).equals("locked"),"unknown socket preserved and inactive");
        var cell=copy.getCapability(Capabilities.EnergyStorage.ITEM);
        require(cell.receiveEnergy(-512,false)==0 && cell.extractEnergy(-512,false)==0
            && cell.getEnergyStored()==0,"negative requests refused");
        var drill=stack("interplanetary_drill");
        drill.setDamageValue(5);
        player.setItemSlot(EquipmentSlot.MAINHAND,drill);
        var battery=drill.getCapability(Capabilities.EnergyStorage.ITEM);
        battery.receiveEnergy(239,false);
        player.tickCount=20;
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(drill.getDamageValue()==5 && Modules.charge(drill)==239,"underfunded repair");
        battery.receiveEnergy(1,false);
        player.tickCount=40;
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(drill.getDamageValue()==4 && Modules.charge(drill)==0,"exact repair cost");
        System.out.println("F21 socket, wear, enchantments and repair OK");
    }

    private static final class RadialTest {
        static void run() {
            var item=modular("ascension_pickaxe","area_wide");
            var registry=dev.shadowsoffire.apotheosis.affix.AffixRegistry.INSTANCE;
            var radial=registry.holder(registry.getValues().stream()
                .filter(dev.shadowsoffire.apotheosis.affix.effect.RadialAffix.class::isInstance).findFirst().orElseThrow());
            var rarity=dev.shadowsoffire.apotheosis.loot.RarityRegistry.INSTANCE.holder(ResourceLocation.parse("apotheosis:uncommon"));
            dev.shadowsoffire.apotheosis.affix.AffixHelper.setRarity(item,rarity.get());
            dev.shadowsoffire.apotheosis.affix.AffixHelper.applyAffix(item,
                new dev.shadowsoffire.apotheosis.affix.AffixInstance(radial,0.5f,rarity,item));
            require(Modules.active(item,"area")==null && Modules.state(item).points()==3
                && Modules.check(item,Modules.module(stack("module_area_wide")),0).equals("conflict"),
                "Apotheosis radial suspends area while preserving the socket");
            System.out.println("F21 Apotheosis radial conflict OK");
        }
    }

    private static void testModules(ServerLevel level) {
        var player=new TestPlayer(level);
        var chest=modular("astral_chestplate","shield");
        player.setItemSlot(EquipmentSlot.CHEST,chest);
        var hit=level.damageSources().mobAttack(EntityType.ZOMBIE.create(level));
        require(postDamage(player,hit,20)==14 && postDamage(player,hit,20)==20 && Modules.charge(chest)==5600,"shield");
        var spare=modular("void_chestplate","shield");
        player.setItemSlot(EquipmentSlot.CHEST,spare);
        require(postDamage(player,hit,20)==20 && Modules.charge(spare)==8000,"shield swap preserves recovery");
        var second=new TestPlayer(level);
        player.setItemSlot(EquipmentSlot.CHEST,ItemStack.EMPTY);
        second.setItemSlot(EquipmentSlot.CHEST,chest);
        require(postDamage(second,hit,20)==20 && Modules.charge(chest)==5600,"shield loan preserves recovery");
        second.setItemSlot(EquipmentSlot.CHEST,spare);
        require(postDamage(second,hit,20)==14,"independent player and fresh shield");
        var boots=modular("ascendium_boots","fall");
        player.setItemSlot(EquipmentSlot.FEET,boots);
        require(postDamage(player,level.damageSources().fall(),10)==5 && Modules.charge(boots)==7820,"fall");
        player.setItemSlot(EquipmentSlot.CHEST,modular("ascendium_chestplate","heat"));
        require(postDamage(player,level.damageSources().inFire(),10)==6,"fire");
        player.setItemSlot(EquipmentSlot.CHEST,modular("ascendium_chestplate","regeneration"));
        player.setItemSlot(EquipmentSlot.LEGS,modular("ascendium_leggings","cold"));
        player.setItemSlot(EquipmentSlot.HEAD,modular("ascendium_helmet","vision"));
        var tool=modular("ascendium_pickaxe","repair");
        tool.setDamageValue(8);
        player.setItemSlot(EquipmentSlot.MAINHAND,tool);
        player.setTicksFrozen(80);
        player.setHealth(9);
        player.tickCount=80;
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(player.getTicksFrozen()==20 && player.getHealth()==10 && player.hasEffect(MobEffects.NIGHT_VISION),"passives");
        require(Modules.charge(tool)==7760 && tool.getDamageValue()==7,"repair");
        player.setItemSlot(EquipmentSlot.HEAD,ItemStack.EMPTY);
        player.setItemSlot(EquipmentSlot.CHEST,modular("ascendium_chestplate","food"));
        player.getFoodData().setFoodLevel(10);
        player.getInventory().setItem(5,new ItemStack(Items.BREAD,2));
        player.tickCount=160;
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(!player.hasEffect(MobEffects.NIGHT_VISION) && player.getFoodData().getFoodLevel()>10
            && player.getInventory().getItem(5).getCount()==1,"vision cleanup and food");
        var helmet=modular("solar_helmet","aquatic");
        player.setItemSlot(EquipmentSlot.HEAD,helmet);
        player.setAirSupply(40);
        player.underwater=true;
        player.tickCount=180;
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(player.getAirSupply()==70 && Modules.charge(helmet)==7936,"aquatic");
        player.underwater=false;
        var hub=modular("ascension_chestplate","synthesis");
        var veil=stack("void_helmet");
        player.setItemSlot(EquipmentSlot.CHEST,hub);
        player.setItemSlot(EquipmentSlot.HEAD,veil);
        player.setItemSlot(EquipmentSlot.LEGS,ItemStack.EMPTY);
        player.setItemSlot(EquipmentSlot.FEET,ItemStack.EMPTY);
        player.tickCount=200;
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(Modules.charge(veil)==512 && Modules.charge(hub)==7488,"synthesis balance");
        var sword=modular("void_sword","efficiency");
        player.setItemSlot(EquipmentSlot.MAINHAND,sword);
        sword.setDamageValue(3);
        player.tickCount=220;
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(sword.getDamageValue()==2 && Modules.charge(sword)==7820,"natural repair and efficiency");
        System.out.println("F20 modular passives OK");
    }

    private static void testSpecializations(ServerLevel level) {
        TestPlayer player = new TestPlayer(level);
        checkMining(player, "ascendium_pickaxe", Blocks.DEEPSLATE, 12.5F);
        checkMining(player, "ascendium_pickaxe", Blocks.GLASS, 10);
        checkMining(player, "solar_pickaxe", Blocks.BASALT, 12.5F);
        checkMining(player, "cryogenic_pickaxe", Blocks.PACKED_ICE, 14);
        checkMining(player, "cryogenic_shovel", Blocks.SNOW_BLOCK, 14);
        require(hasModifier(stack("abyssal_salvage_pick"), EquipmentSlot.MAINHAND, Attributes.SUBMERGED_MINING_SPEED)
            && hasModifier(stack("abyssal_helmet"), EquipmentSlot.HEAD, Attributes.OXYGEN_BONUS), "diving attributes");
        testAbyssalHoe(player);
        require(hasModifier(stack("lunar_boots"), EquipmentSlot.FEET, Attributes.SAFE_FALL_DISTANCE), "lunar impact");
        require(hasModifier(stack("void_sword"), EquipmentSlot.MAINHAND, Attributes.ENTITY_INTERACTION_RANGE)
            && hasModifier(stack("void_shovel"), EquipmentSlot.MAINHAND, Attributes.BLOCK_INTERACTION_RANGE),
            "void reach");
        player.setItemSlot(EquipmentSlot.FEET, stack("cryogenic_boots"));
        require(!player.canFreeze() && PowderSnowBlock.canEntityWalkOnPowderSnow(player), "cryogenic insulation");

        var zombie = EntityType.ZOMBIE.create(level);
        var enderman = EntityType.ENDERMAN.create(level);
        require(zombie != null && enderman != null, "unspawned targets");
        DamageSource hit = level.damageSources().playerAttack(player);
        Item astralBlade = Core.item("astral_sword");
        require(astralBlade.getAttackDamageBonus(enderman, 6, hit)
            - astralBlade.getAttackDamageBonus(zombie, 6, hit) == 3, "astral resonance");
        Item solarBlade = Core.item("solar_sword");
        float normalHit = solarBlade.getAttackDamageBonus(zombie, 6, hit);
        zombie.setRemainingFireTicks(40);
        require(solarBlade.getAttackDamageBonus(zombie, 6, hit) - normalHit == 2, "heated target");
        ItemStack coldBlade = stack("cryogenic_sword");
        coldBlade.getItem().hurtEnemy(coldBlade, zombie, player);
        require(zombie.hasEffect(MobEffects.MOVEMENT_SLOWDOWN) && player.getCooldowns().isOnCooldown(coldBlade.getItem()),
            "cold strike and cooldown");
        zombie.removeEffect(MobEffects.MOVEMENT_SLOWDOWN);
        coldBlade.getItem().hurtEnemy(coldBlade, zombie, player);
        require(!zombie.hasEffect(MobEffects.MOVEMENT_SLOWDOWN), "cold strike repeats during cooldown");

        player.setItemSlot(EquipmentSlot.CHEST, stack("solar_chestplate"));
        require(postDamage(player, level.damageSources().lava(), 10) == 8, "solar lava mitigation");
        ItemStack expedition = stack("interplanetary_chestplate");
        player.setItemSlot(EquipmentSlot.CHEST, expedition);
        require(postDamage(player, level.damageSources().freeze(), 10) == 8.5F
            && postDamage(player, level.damageSources().lava(), 10) == 10, "interplanetary cold buffer");
        require(hasModifier(expedition, EquipmentSlot.CHEST, Attributes.BURNING_TIME)
            && hasModifier(stack("interplanetary_boots"), EquipmentSlot.FEET, Attributes.SAFE_FALL_DISTANCE),
            "interplanetary expedition attributes");
        player.setItemSlot(EquipmentSlot.CHEST, ItemStack.EMPTY);
        player.setItemSlot(EquipmentSlot.MAINHAND, expedition);
        require(postDamage(player, level.damageSources().freeze(), 10) == 10, "holding armor grants no insulation");
        ItemStack chest = stack("astral_chestplate");
        verifyCharge(chest, 80_000);
        player.setItemSlot(EquipmentSlot.CHEST, chest);
        var cell = chest.getCapability(Capabilities.EnergyStorage.ITEM);
        DamageSource blast = level.damageSources().badRespawnPointExplosion(player.position());
        require(blast.is(net.minecraft.tags.DamageTypeTags.IS_EXPLOSION), "explosion fixture");
        require(postDamage(player, blast, 10) == 10 && cell.getEnergyStored() == 500, "underfunded field");
        cell.receiveEnergy(800, false);
        require(postDamage(player, blast, 10) == 8 && cell.getEnergyStored() == 500
            && postDamage(player, blast, 10) == 10 && cell.getEnergyStored() == 500, "astral field energy and cooldown");
        ItemStack finalChest = stack("ascension_chestplate");
        verifyCharge(finalChest, 120_000);
        player.setItemSlot(EquipmentSlot.CHEST, finalChest);
        var finalCell = finalChest.getCapability(Capabilities.EnergyStorage.ITEM);
        finalCell.receiveEnergy(1600, false);
        require(postDamage(player, level.damageSources().inFire(), 10) == 8 && finalCell.getEnergyStored() == 500,
            "ascension thermal field");
        player.setItemSlot(EquipmentSlot.OFFHAND, stack("thermal_stabilizer"));
        require(postDamage(player, level.damageSources().freeze(), 8) == 6, "thermal accessory damage reduction");
        player.setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
        require(postDamage(player, level.damageSources().freeze(), 8) == 8, "removal immediately ends thermal protection");

        ItemStack tool = stack("astral_pickaxe");
        verifyCharge(tool, 64_000);
        tool.setDamageValue(2);
        player.setItemSlot(EquipmentSlot.MAINHAND, tool);
        player.setShiftKeyDown(true);
        player.tickCount = 20;
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(!tool.isDamageableItem() && tool.getDamageValue() == 2
            && tool.getCapability(Capabilities.EnergyStorage.ITEM).getEnergyStored() == 500,
            "unbreakable item must preserve old wear without drawing FE");
        // A legacy stack with the default component explicitly removed can still be serviced.
        tool.remove(net.minecraft.core.component.DataComponents.UNBREAKABLE);
        player.tickCount = 40;
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(tool.getDamageValue() == 1 && tool.getCapability(Capabilities.EnergyStorage.ITEM).getEnergyStored() == 244,
            "field repair energy");
        player.tickCount = 60;
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(tool.getDamageValue() == 1, "field repair stops when empty");
    }

    private static void testAbyssalHoe(TestPlayer player) {
        var cropSoil = Blocks.HAY_BLOCK.defaultBlockState();
        ItemStack hoe = stack("abyssal_hoe");
        var attribute = player.getAttribute(Attributes.SUBMERGED_MINING_SPEED);
        player.setOnGround(true);
        player.setItemSlot(EquipmentSlot.MAINHAND, hoe);
        player.underwater = true;
        float submergedBaseline = player.getDigSpeed(cropSoil, BlockPos.ZERO);
        // Apply the actual equipped modifiers without joining or ticking the synthetic player.
        hoe.forEachModifier(EquipmentSlot.MAINHAND, (type, modifier) -> {
            if (type.equals(Attributes.SUBMERGED_MINING_SPEED)) {
                attribute.addTransientModifier(modifier);
            }
        });
        require(player.getDigSpeed(cropSoil, BlockPos.ZERO) > submergedBaseline, "held abyssal hoe speeds underwater digging");
        player.underwater = false;
        float dryDigging = player.getDigSpeed(cropSoil, BlockPos.ZERO);
        hoe.forEachModifier(EquipmentSlot.MAINHAND, (type, modifier) -> {
            if (type.equals(Attributes.SUBMERGED_MINING_SPEED)) {
                attribute.removeModifier(modifier.id());
            }
        });
        require(player.getDigSpeed(cropSoil, BlockPos.ZERO) == dryDigging, "abyssal hoe bonus is aquatic");
        require(!hasModifier(hoe, EquipmentSlot.OFFHAND, Attributes.SUBMERGED_MINING_SPEED), "no off-hand aquatic bonus");
        player.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.NETHERITE_HOE));
        player.underwater = true;
        float stowedBaseline = player.getDigSpeed(cropSoil, BlockPos.ZERO);
        player.getInventory().add(hoe);
        require(player.getDigSpeed(cropSoil, BlockPos.ZERO) == stowedBaseline, "no inventory aquatic bonus");
        player.underwater = false;
    }

    private static void testAccessories(ServerLevel level) {
        for (String id : List.of("energy_ring", "orbital_amulet", "magnetizer", "vital_core", "thermal_stabilizer", "dimensional_ring")) {
            var holder = level.getRecipeManager().byKey(Core.id(id))
                .orElseThrow(() -> new AssertionError("missing accessory recipe " + id));
            if (!(holder.value() instanceof ShapedRecipe recipe)) {
                throw new IllegalStateException("shaped accessory " + id);
            }
            var input = CraftingInput.of(recipe.getWidth(), recipe.getHeight(), recipe.getIngredients().stream()
                .map(GearCheck::selectIngredient).toList());
            require(recipe.matches(input, level) && recipe.assemble(input, level.registryAccess()).is(Core.item(id)),
                "accessory output " + id);
        }
        TestPlayer player = new TestPlayer(level);
        ItemStack tool = stack("astral_pickaxe");
        ItemStack ring = stack("energy_ring");
        var toolCell = tool.getCapability(Capabilities.EnergyStorage.ITEM);
        var ringCell = ring.getCapability(Capabilities.EnergyStorage.ITEM);
        require(ringCell != null && ringCell.canExtract() && ringCell.getMaxEnergyStored() == 256_000, "ring capability");
        ringCell.receiveEnergy(1000, false);
        player.setItemSlot(EquipmentSlot.MAINHAND, tool);
        player.getInventory().add(ring.copy());
        player.tickCount = 10;
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(toolCell.getEnergyStored() == 0, "inventory ring does not transfer");
        player.setItemSlot(EquipmentSlot.OFFHAND, ring);
        player.tickCount = 20;
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(toolCell.getEnergyStored() == 512 && ringCell.getEnergyStored() == 488, "ring transfer conserves charge");
        float healthBaseline = player.getMaxHealth();
        player.setItemSlot(EquipmentSlot.OFFHAND, stack("vital_core"));
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(player.getMaxHealth() == healthBaseline + 4, "vital core does not stack");
        player.setHealth(player.getMaxHealth());
        player.setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(player.getMaxHealth() == healthBaseline && player.getHealth() == healthBaseline,
            "vital core expires and clamps health");
        verifyCharge(stack("dimensional_ring"), 128_000);
        if (ModList.get().isLoaded("curios")) {
            testCuriosSlots(player, healthBaseline);
        }
    }

    private static void testCuriosSlots(TestPlayer player, float healthBaseline) {
        var curios = CuriosApi.getCuriosInventory(player).orElseThrow(() -> new AssertionError("Curios capability"));
        curios.reset();
        var charm = curios.getStacksHandler("charm").orElseThrow(() -> new AssertionError("charm slot from datapack"));
        ItemStack core = stack("vital_core");
        curios.setEquippedCurio("charm", 0, core);
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(charm.getStacks().getStackInSlot(0).is(core.getItem()) && player.getMaxHealth() == healthBaseline + 4,
            "active charm slot applies core");
        player.setItemSlot(EquipmentSlot.OFFHAND, core.copy());
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(player.getMaxHealth() == healthBaseline + 4, "Curios and off-hand copies do not stack");
        player.setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY);
        curios.setSlotActive("charm", 0, false);
        NeoForge.EVENT_BUS.post(new PlayerTickEvent.Post(player));
        require(player.getMaxHealth() == healthBaseline, "disabled Curios slot provides no effects");
    }

    private static void checkMining(ServerPlayer player, String tool, Block block, float speed) {
        player.setItemSlot(EquipmentSlot.MAINHAND, stack(tool));
        var event = new PlayerEvent.BreakSpeed(player, block.defaultBlockState(), 10, BlockPos.ZERO);
        NeoForge.EVENT_BUS.post(event);
        require(event.getNewSpeed() == speed, "specialized digging " + tool + " on " + block);
    }

    private static float postDamage(ServerPlayer player, DamageSource source, float amount) {
        var event = new LivingDamageEvent.Pre(player, new DamageContainer(source, amount));
        NeoForge.EVENT_BUS.post(event);
        return event.getNewDamage();
    }

    private static void testAstraIntegration(ServerLevel level) {
        var suit = stack("lunar_chestplate");
        var fluid = suit.getCapability(Capabilities.FluidHandler.ITEM);
        var oxygen = BuiltInRegistries.FLUID.get(ResourceLocation.parse("ad_astra:oxygen"));
        require(fluid != null && fluid.getTankCapacity(0) == 2400, "lunar oxygen tank capability");
        require(fluid.fill(new FluidStack(oxygen, 200), net.neoforged.neoforge.fluids.capability.IFluidHandler.FluidAction.EXECUTE) == 200,
            "lunar oxygen tank fill");
        // The NeoForge storage adapter returns a new stack after fill.
        suit = fluid.getContainer();
        var material = ((ArmorItem) suit.getItem()).getMaterial().value().layers().getFirst();
        require(suit.getItem().getArmorTexture(suit, null, EquipmentSlot.CHEST, material, false)
            .equals(ResourceLocation.parse("ascensioncore:textures/models/armor/lunar_layer_1.png")),
            "lunar chestplate keeps own texture with Ad Astra");

        ServerLevel moon = level.getServer().getLevel(ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse("ad_astra:moon")));
        if (moon == null && level.getServer() instanceof net.minecraft.gametest.framework.GameTestServer) {
            System.out.println("F21 SKIP lunar vacuum absent in flat GameTest");
            return;
        }
        require(moon != null, "Ad Astra Moon dimension");
        TestPlayer astronaut = new TestPlayer(moon);
        astronaut.setPos(320.5, 250, 320.5);
        astronaut.tickCount = 24;
        require(!OxygenApi.API.hasOxygen(astronaut), "lunar vacuum fixture");
        astronaut.setItemSlot(EquipmentSlot.CHEST, suit);
        suit.getItem().inventoryTick(suit, moon, astronaut, 0, false);
        require(SpaceSuitItem.getOxygenAmount(astronaut) == 200 && !SpaceSuitItem.hasFullSet(astronaut),
            "incomplete pressure suit does not discharge");
        for (var piece : PIECES.entrySet()) {
            if (piece.getValue() != EquipmentSlot.CHEST) {
                astronaut.setItemSlot(piece.getValue(), stack("lunar_" + piece.getKey()));
            }
        }
        astronaut.setTicksFrozen(40);
        require(SpaceSuitItem.hasFullSet(astronaut) && SpaceSuitItem.hasOxygen(astronaut), "Ad Astra recognizes sealed lunar suit");
        suit.getItem().inventoryTick(suit, moon, astronaut, 0, false);
        require(SpaceSuitItem.getOxygenAmount(astronaut) == 199 && astronaut.getTicksFrozen() == 40, "lunar vacuum consumption");

        var regulator=Modules.module(stack("module_oxygen"));
        require(Modules.check(suit,regulator,-1).isEmpty(),"lunar regulator fits");
        Modules.apply(suit,Modules.state(suit).edit(-1,regulator,true));
        suit.getCapability(Capabilities.EnergyStorage.ITEM).receiveEnergy(200,false);
        astronaut.tickCount=36;
        suit.getItem().inventoryTick(suit,moon,astronaut,0,false);
        require(SpaceSuitItem.getOxygenAmount(astronaut)==199 && Modules.charge(suit)==104,"oxygen conservation");
        TestPlayer indoors = new TestPlayer(level);
        indoors.setPos(320.5, 250, 320.5);
        indoors.tickCount = 24;
        require(OxygenApi.API.hasOxygen(indoors), "breathable fixture");
        for (var piece : PIECES.entrySet()) {
            indoors.setItemSlot(piece.getValue(), piece.getValue() == EquipmentSlot.CHEST ? suit : stack("lunar_" + piece.getKey()));
        }
        suit.getItem().inventoryTick(suit, level, indoors, 0, false);
        require(SpaceSuitItem.getOxygenAmount(indoors) == 199, "breathable room does not consume lunar oxygen");

        for (var piece : PIECES.entrySet()) {
            astronaut.setItemSlot(piece.getValue(), stack("solar_" + piece.getKey()));
            indoors.setItemSlot(piece.getValue(), stack("cryogenic_" + piece.getKey()));
        }
        require(SpaceSuitItem.hasFullSet(astronaut, ModItemTags.HEAT_RESISTANT_ARMOR)
            && !SpaceSuitItem.hasFullSet(astronaut), "Ad Astra recognizes the Solar heat set separately from pressure suits");
        require(SpaceSuitItem.hasFullSet(indoors, ModItemTags.FREEZE_RESISTANT_ARMOR)
            && !SpaceSuitItem.hasFullSet(indoors), "Ad Astra recognizes the Cryogenic cold set separately from pressure suits");
        System.out.println("F20 Ad Astra OK lunar tank seals and spends only in vacuum; native Solar and Cryogenic set tags");
    }

    static final class TestPlayer extends ServerPlayer {
        boolean underwater;

        TestPlayer(ServerLevel level) {
            this(level, new GameProfile(UUID.randomUUID(), "F20-Gear-QA"));
        }

        private TestPlayer(ServerLevel level, GameProfile profile) {
            super(level.getServer(), level, profile, ClientInformation.createDefault());
            connection = new ServerGamePacketListenerImpl(level.getServer(), new Connection(PacketFlow.SERVERBOUND),
                this, CommonListenerCookie.createInitial(profile, false)) {
                @Override
                public void send(Packet<?> packet) {
                    // An undelivered packet is enough for ItemCooldowns. The player never joins the world.
                }
            };
        }

        @Override
        public boolean isUnderWater() { return underwater || super.isUnderWater(); }

        @Override
        public boolean isEyeInFluid(TagKey<Fluid> fluid) {
            return (underwater && FluidTags.WATER.equals(fluid)) || super.isEyeInFluid(fluid);
        }
    }

    private static ItemStack stack(String id) {
        return Core.item(id).getDefaultInstance();
    }

    private static void require(boolean condition, String message) {
        if (!condition) {
            throw new IllegalStateException(message);
        }
    }
}
