package br.ascension.core;

import java.util.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.*;

/** Fixed, versioned alongside the mod on both sides. No client-supplied recipes. */
public record Batch(String id, String machine, String result, int count, int ticks, int power,
                    List<String> inputs, String sample, String residue) {
    public static final List<Batch> ALL = List.of(Core.read("processes", Batch[].class));

    public static Item item(String key) {
        return BuiltInRegistries.ITEM.get(ResourceLocation.parse(key));
    }

    public boolean available() {
        return item(result) != Items.AIR && inputs.stream().noneMatch(s -> item(s) == Items.AIR)
            && (sample == null || item(sample) != Items.AIR);
    }

    public ItemStack byproduct() { return residue==null ? ItemStack.EMPTY : new ItemStack(item(residue)); }
    public ItemStack output() { return new ItemStack(item(result), count); }
}
