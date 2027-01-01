package br.ascension.core;

import com.google.gson.Gson;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.minecraft.core.registries.*;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.registries.DeferredRegister;

@Mod(Core.ID)
public final class Core {
    public static final String ID = "ascensioncore";
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(ID);
    static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(ID);
    private static final DeferredRegister<CreativeModeTab> TABS =
        DeferredRegister.create(Registries.CREATIVE_MODE_TAB, ID);

    record Catalog(List<String> items, List<String> blocks, Map<String,String> tips) {}
    static final Catalog CATALOG = read("catalog", Catalog.class);

    public static <T> T read(String key, Class<T> type) {
        try (var stream = Core.class.getResourceAsStream("/ascensioncore/" + key + ".json");
             var reader = new InputStreamReader(Objects.requireNonNull(stream, key), StandardCharsets.UTF_8)) {
            return new Gson().fromJson(reader, type);
        } catch (IOException ex) {
            throw new UncheckedIOException(ex);
        }
    }

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(ID, path);
    }

    public static Item item(String path) {
        return BuiltInRegistries.ITEM.getOptional(id(path)).orElseThrow();
    }

    private static final Set<String> INDUSTRIAL_PARTS = Set.of(
        "precision_casing", "sealed_retort", "assembly_head", "resonant_casing", "induction_coil");

    private static String section(String name) {
        if (name.equals("modification_station") || name.startsWith("module_") || Controller.MACHINES.contains(name) || INDUSTRIAL_PARTS.contains(name) || name.endsWith("_domain")
            || Set.of("precision_rotor", "thermal_cell",
                "orbital_sensor", "resonator").contains(name)) return "industry";
        if (CATALOG.items.contains(name) || CATALOG.blocks.contains(name) || name.equals("prospector")) return "materials";
        return "equipment";
    }

    private static void tab(String name, String icon) {
        TABS.register(name, () -> CreativeModeTab.builder()
            .title(Component.translatable("tab.ascensioncore."+name))
            .icon(() -> item(icon).getDefaultInstance())
            .displayItems((params, out) -> ITEMS.getEntries().stream()
                .filter(entry -> section(entry.getId().getPath()).equals(name))
                .forEach(entry -> out.accept(entry.get())))
            .build());
    }

    public Core(IEventBus bus) {
        for (String key : CATALOG.items) {
            ITEMS.register(key, () -> new Item(new Item.Properties()) {
                @Override public void appendHoverText(ItemStack stack, TooltipContext context,
                        List<Component> lines, TooltipFlag flag) {
                    String tip = CATALOG.tips.get(key);
                    if (tip != null) lines.add(Component.translatable("tip.ascensioncore." + tip));
                }
            });
        }
        for (String key : CATALOG.blocks) {
            var block = BLOCKS.register(key, () -> {
                var properties = BlockBehaviour.Properties.of()
                    .strength(key.endsWith("_ore") ? 6 : 4, 9).sound(SoundType.METAL).requiresCorrectToolForDrops();
                return INDUSTRIAL_PARTS.contains(key)
                    ? new IndustrialPart(key, properties.noOcclusion()) : new Block(properties);
            });
            ITEMS.registerSimpleBlockItem(block);
        }
        tab("materials", "ascension_star");
        tab("industry", "precision_assembler");
        tab("equipment", "ascendium_pickaxe");
        ITEMS.register("prospector", br.ascension.core.survey.Prospector::new);
        br.ascension.core.survey.MineralPlacement.register(bus);
        br.ascension.core.gear.Gear.register(bus);
        Controller.register(bus);
        Station.register(bus);
        BLOCKS.register(bus);
        ITEMS.register(bus);
        TABS.register(bus);
    }
}
