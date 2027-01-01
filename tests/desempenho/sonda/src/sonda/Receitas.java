package sonda;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.TreeMap;
import mezz.jei.api.IModPlugin;
import mezz.jei.api.JeiPlugin;
import mezz.jei.api.recipe.category.IRecipeCategory;
import mezz.jei.api.runtime.IJeiRuntime;
import net.minecraft.resources.ResourceLocation;

/** Lista o que o JEI mostra: ingredientes por tipo e receitas por categoria. */
@JeiPlugin
public final class Receitas implements IModPlugin {
    private static IJeiRuntime jei;

    @Override
    public ResourceLocation getPluginUid() {
        return ResourceLocation.fromNamespaceAndPath("ascension_sonda", "receitas");
    }

    @Override
    public void onRuntimeAvailable(IJeiRuntime runtime) {
        jei = runtime;
        Sonda.jeiPronto = true;
        Sonda.marca("jei_disponivel", 0);
    }

    @SuppressWarnings("unchecked")
    private static <T> long soma(IRecipeCategory<T> c, long[] total) {
        long[] h = {0};
        jei.getRecipeManager().createRecipeLookup(c.getRecipeType()).includeHidden().get().forEach(r -> {
            total[0]++;
            ResourceLocation id = null;
            try {
                id = c.getRegistryName(r);
            } catch (RuntimeException semNome) {
                total[1]++;
            }
            if (id == null) total[1]++;
            else h[0] += id.toString().hashCode() * 0x9E3779B97F4A7C15L;
        });
        return h[0];
    }

    static void grava(Path arquivo) {
        var linhas = new TreeMap<String, String>();
        var im = jei.getIngredientManager();
        for (var tipo : im.getRegisteredIngredientTypes()) {
            linhas.put("ingrediente " + tipo.getUid(), String.valueOf(im.getAllIngredients(tipo).size()));
        }
        long[] geral = {0, 0};
        jei.getRecipeManager().createRecipeCategoryLookup().includeHidden().get().forEach(c -> {
            long[] n = {0, 0};
            long h = soma(c, n);
            geral[0] += n[0];
            linhas.put("receita " + c.getRecipeType().getUid(),
                n[0] + " sem_id=" + n[1] + " soma=" + Long.toHexString(h));
        });
        Sonda.marca("receitas_no_jei", geral[0]);
        Sonda.marca("categorias_no_jei", linhas.keySet().stream().filter(k -> k.startsWith("receita")).count());
        var texto = new StringBuilder();
        linhas.forEach((k, v) -> texto.append(k).append(' ').append(v).append('\n'));
        try {
            Files.writeString(arquivo, texto);
        } catch (java.io.IOException e) {
            throw new java.io.UncheckedIOException(e);
        }
    }
}
