package br.ascension.core.gear;

import br.ascension.core.Core;
import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.*;
import net.minecraft.ChatFormatting;
import net.minecraft.core.component.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.Unbreakable;
import net.minecraft.world.item.enchantment.Enchantments;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;
import net.neoforged.neoforge.registries.DeferredHolder;

public final class Modules {
    public record Spec(String id, String group, String slot, int points, int tier, int cost,
                       List<String> materials, String previous) {
        public Component name() { return text("name_"+id); }
        public Component effect() { return text(id); }
        public Component target() { return text("slot_" + slot); }
        public Spec next() { return UPGRADES.get(id); }
        public int price() { return 40 * tier * 64 * tier; }
    }

    private static final Map<String, Spec> SPECS = new LinkedHashMap<>(), UPGRADES = new HashMap<>();
    static {
        for (Spec spec : Core.read("modules", Spec[].class)) {
            SPECS.put(spec.id, spec);
            if (!spec.previous.isEmpty()) UPGRADES.put(spec.previous, spec);
        }
    }

    // Stable order from the shared module catalogue for short visual events.
    public static final List<Spec> DISPLAY=List.copyOf(SPECS.values());

    // An inactive socket keeps its original ID. Unknown sockets survive a round trip.
    public record State(int version, List<String> sockets, String filter, boolean deny) {
        private static final Codec<State> CODEC = RecordCodecBuilder.create(i -> i.group(
            Codec.INT.fieldOf("version").forGetter(State::version),
            Codec.string(1,96).listOf(0,8).fieldOf("sockets").forGetter(State::sockets),
            Codec.string(0,256).optionalFieldOf("filter","").forGetter(State::filter),
            Codec.BOOL.optionalFieldOf("deny",false).forGetter(State::deny)
        ).apply(i,State::new));
        static final State EMPTY = new State(1,List.of(),"",false);

        public State { sockets = List.copyOf(sockets); }
        public Spec get(int i) {
            if (i < 0 || i >= sockets.size()) return null;
            String raw = sockets.get(i);
            return SPECS.get(raw.startsWith("-") ? raw.substring(1) : raw);
        }
        public boolean enabled(int i) { return !sockets.get(i).startsWith("-"); }
        public boolean locked() {
            if (version != 1) return true;
            for (int i=0; i<sockets.size(); i++) if (get(i)==null) return true;
            return false;
        }
        public int points() {
            int used = 0;
            for (int i=0; i<sockets.size(); i++) if (get(i)!=null) used += get(i).points;
            return used;
        }
        public State edit(int index, Spec spec, boolean enable) {
            var ids = new ArrayList<>(sockets);
            String id = spec == null ? "" : (enable ? "" : "-") + spec.id;
            if (index < 0) ids.add(id);
            else if (spec == null) ids.remove(index);
            else ids.set(index,id);
            boolean clear = index >= 0 && spec == null && get(index).group.equals("filter");
            return new State(1,ids,clear ? "" : filter,!clear && deny);
        }
    }
    private static final DeferredHolder<DataComponentType<?>,DataComponentType<State>> DATA =
        Charge.COMPONENTS.registerComponentType("modules", b -> b.persistent(State.CODEC));

    static void registerComponents(net.neoforged.bus.api.IEventBus bus) {
        Charge.registerComponents(bus);
    }

    static int armorCapacity(Item item) {
        return PROFILES.containsKey(item) && item instanceof ArmorItem ? 24_000 : 0;
    }

    public static State state(ItemStack stack) { return stack.getOrDefault(DATA,State.EMPTY); }
    public static Component text(String key, Object... args) { return Component.translatable("mod.ascensioncore."+key,args); }
    public static String id(ItemStack stack) { return BuiltInRegistries.ITEM.getKey(stack.getItem()).toString(); }
    public static Spec module(ItemStack stack) {
        var key = BuiltInRegistries.ITEM.getKey(stack.getItem());
        return key.getNamespace().equals(Core.ID) ? SPECS.get(key.getPath()) : null;
    }

    // Armor order: head, chest, legs, feet. The fifth column is per conventional tool.
    private static final int[][] POINTS = {
        {1,1,1,1,2}, {1,1,1,1,2}, {1,1,1,1,2}, {1,2,1,1,3}, {1,2,1,1,3},
        {2,2,2,1,4}, {2,3,2,1,4}, {3,3,3,3,6}, {1,2,2,1,0}
    };
    private record Profile(Gear.Family family, String slot, int points) {}
    private static final Map<Item,Profile> PROFILES = new IdentityHashMap<>();

    static void register(Item item, Gear.Family family, int slot, String name) {
        int limit = slot==5 ? switch(family) {
            case ASCENSION -> 8;
            case ASTRAL -> 6;
            default -> 5;
        } : POINTS[family.ordinal()][slot];
        PROFILES.put(item,new Profile(family,name,limit));
    }
    static boolean eternal(Gear.Family family) {
        return family==Gear.Family.ASTRAL || family==Gear.Family.ASCENSION;
    }
    static Item.Properties defaults(Item.Properties properties, Gear.Family family) {
        return eternal(family) ? properties.component(DataComponents.UNBREAKABLE,new Unbreakable(true)) : properties;
    }
    static boolean naturalRepair(ItemStack stack) {
        Profile p = PROFILES.get(stack.getItem());
        return p!=null && (p.family==Gear.Family.VOID || p.family==Gear.Family.INTERPLANETARY);
    }
    public static int limit(ItemStack stack) {
        Profile p = PROFILES.get(stack.getItem());
        return p==null ? 0 : p.points;
    }
    // Vanilla repair_item constructs a fresh stack without either input's components.
    // Check the component itself, including disabled sockets and unknown versions.
    static boolean protectedGear(ItemStack stack) {
        return limit(stack)>0 && (stack.has(DATA) || charge(stack)>0);
    }

    public static int charge(ItemStack stack) { return Charge.level(stack); }
    public static int capacity(ItemStack stack) { return new Charge(stack).getMaxEnergyStored(); }
    public static boolean area(ItemStack stack) { return Charge.enabled(stack); }
    public static void toggleArea(ItemStack stack) { Charge.toggle(stack); }
    public static boolean powered(ItemStack stack) { return stack.getItem() instanceof PoweredTool; }
    public static boolean canEdit(net.minecraft.server.level.ServerPlayer player,net.minecraft.core.BlockPos pos) {
        return ClaimAccess.canEdit(player,pos);
    }

    private static boolean fits(ItemStack gear, Spec spec) {
        Profile p = PROFILES.get(gear.getItem());
        if (p==null) return false;
        return switch(spec.slot) {
            case "all" -> true;
            case "dig" -> gear.getItem() instanceof DiggerItem;
            case "classic" -> gear.getItem() instanceof DiggerItem && !powered(gear);
            case "advanced" -> gear.getItem() instanceof DiggerItem && eternal(p.family);
            case "final" -> p.family==Gear.Family.ASCENSION && p.slot.equals("chestplate");
            case "lunar" -> ModList.get().isLoaded("ad_astra") && p.family==Gear.Family.LUNAR && p.slot.equals("chestplate");
            default -> spec.slot.equals(p.slot);
        };
    }
    static boolean conflict(ItemStack gear, String group) {
        var tags = gear.getTagEnchantments().keySet();
        return switch(group) {
            case "area" -> Mining.radial(gear);
            case "fortune","smelt" -> tags.stream().anyMatch(h -> h.is(Enchantments.SILK_TOUCH));
            case "silk" -> tags.stream().anyMatch(h -> h.is(Enchantments.FORTUNE));
            default -> false;
        };
    }
    public static String check(ItemStack gear, Spec spec, int replacing) {
        if (spec==null || !fits(gear,spec)) return "invalid";
        if (spec.group.equals("filter") && !powered(gear) && limit(gear)<3) return "limit";
        State s = state(gear);
        if (s.locked()) return "locked";
        if (spec.group.equals("eternal") && (gear.has(DataComponents.UNBREAKABLE) || eternal(PROFILES.get(gear.getItem()).family))
            || spec.group.equals("repair") && (naturalRepair(gear) || gear.has(DataComponents.UNBREAKABLE))) return "duplicate";
        if (conflict(gear,spec.group)) return "conflict";
        int points = spec.points;
        for (int i=0; i<s.sockets.size(); i++) {
            if (i==replacing) continue;
            Spec other=s.get(i);
            points += other.points;
            if (other.group.equals(spec.group)) return "duplicate";
            var pair = Set.of(other.group,spec.group);
            if (pair.contains("silk") && (pair.contains("fortune") || pair.contains("smelt"))
                || pair.contains("repair") && pair.contains("eternal")) return "conflict";
        }
        return points>limit(gear) ? "limit" : "";
    }

    public static Spec active(ItemStack gear, String group) {
        State s = state(gear);
        if (s.sockets.isEmpty() || s.locked() || s.points()>limit(gear)) return null;
        for (int i=0; i<s.sockets.size(); i++) {
            Spec spec=s.get(i);
            if (spec!=null && spec.group.equals(group) && s.enabled(i) && fits(gear,spec) && !conflict(gear,group))
                return spec;
        }
        return null;
    }

    public static void apply(ItemStack stack, State next) {
        boolean owned = active(stack,"eternal")!=null;
        if (next.sockets.isEmpty()) stack.remove(DATA);
        else stack.set(DATA,next);
        if (active(stack,"eternal")!=null) stack.set(DataComponents.UNBREAKABLE,new Unbreakable(true));
        else if (owned) stack.remove(DataComponents.UNBREAKABLE);
        Charge.clamp(stack);
    }

    static void tooltip(ItemTooltipEvent event) {
        ItemStack stack=event.getItemStack();
        var lines=event.getToolTip();
        Spec spec=module(stack);
        if (spec!=null) {
            lines.add(text("effect",spec.target(),spec.points,spec.tier).copy().withStyle(ChatFormatting.AQUA));
            lines.add(spec.effect());
            if (spec.cost>0) lines.add(Component.literal(spec.cost+" FE"));
            return;
        }
        Profile p=PROFILES.get(stack.getItem());
        if (p==null) return;
        State state=state(stack);
        lines.add(text("points",state.points(),p.points,charge(stack),capacity(stack)).copy().withStyle(ChatFormatting.AQUA));
        if (eternal(p.family)) lines.add(text("base"));
        if (naturalRepair(stack) && !stack.has(DataComponents.UNBREAKABLE)) lines.add(text("auto"));
        if (stack.has(DataComponents.UNBREAKABLE) && stack.getTagEnchantments().keySet().stream()
            .anyMatch(h -> h.is(Enchantments.MENDING) || h.is(Enchantments.UNBREAKING))) lines.add(text("repair_hint"));
        if (protectedGear(stack) && stack.isDamageableItem())
            lines.add(text("safe_repair").copy().withStyle(ChatFormatting.GRAY));
        if (state.locked()) lines.add(text("locked"));
        if (!state.sockets.isEmpty() && charge(stack)==0) lines.add(text("off"));
        for (int i=0; i<state.sockets.size(); i++) {
            Spec m=state.get(i);
            if (m!=null) {
                boolean enabled=active(stack,m.group)!=null;
                var line=m.name().copy().withStyle(enabled ? ChatFormatting.GREEN : ChatFormatting.GRAY);
                if (!enabled && state.enabled(i) && conflict(stack,m.group))
                    line.append(" · ").append(text("conflict").copy().withStyle(ChatFormatting.RED));
                lines.add(line);
            }
        }
        var shield=active(stack,"shield");
        if (shield!=null && event.getEntity()!=null)
            lines.add(text("shield",Abilities.reserve(stack,shield,event.getEntity().level().getGameTime()),shield.tier()==5 ? 10 : 6));
        if (active(stack,"area")!=null && !powered(stack))
            lines.add(text(active(stack,"area").points==3 ? "five":"three"));
    }
}
