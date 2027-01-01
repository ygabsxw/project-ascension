package br.ascension.core;

import java.util.*;
import mezz.jei.api.*;
import mezz.jei.api.gui.builder.IRecipeLayoutBuilder;
import mezz.jei.api.gui.drawable.IDrawable;
import mezz.jei.api.gui.widgets.IRecipeExtrasBuilder;
import mezz.jei.api.recipe.*;
import mezz.jei.api.recipe.category.IRecipeCategory;
import mezz.jei.api.registration.*;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;

@JeiPlugin
public final class IndustrialJei implements IModPlugin {
    private final List<RecipeType<Batch>> types = List.of(
        new RecipeType<>(Core.id(Controller.REFINERY), Batch.class),
        new RecipeType<>(Core.id(Controller.ASSEMBLER), Batch.class),
        new RecipeType<>(Core.id(Controller.FABRICATOR), Batch.class));

    @Override public ResourceLocation getPluginUid() { return Core.id("processes"); }
    @Override public void registerCategories(IRecipeCategoryRegistration reg) {
        for (var type : types) {
            var icon = reg.getJeiHelpers().getGuiHelper().createDrawableItemStack(machine(type));
            reg.addRecipeCategories(new Category(type, icon));
        }
    }
    @Override public void registerRecipes(IRecipeRegistration reg) {
        for (var type : types) reg.addRecipes(type, Batch.ALL.stream()
            .filter(b -> b.machine().equals(type.getUid().getPath()) && b.available()).toList());
    }
    @Override public void registerRecipeCatalysts(IRecipeCatalystRegistration reg) {
        for (var type : types) reg.addRecipeCatalyst(machine(type),type);
    }
    private static ItemStack machine(RecipeType<Batch> type) {
        return new ItemStack(Core.item(type.getUid().getPath()));
    }

    private record Category(RecipeType<Batch> type, IDrawable icon) implements IRecipeCategory<Batch> {
        public RecipeType<Batch> getRecipeType() { return type; }
        public Component getTitle() { return machine(type).getHoverName(); }
        public IDrawable getIcon() { return icon; }
        public int getWidth() { return 154; }
        public int getHeight() { return 102; }
        public ResourceLocation getRegistryName(Batch b) { return Core.id("process/"+b.id()); }
        public void setRecipe(IRecipeLayoutBuilder layout, Batch b, IFocusGroup focus) {
            int i=0;
            for (String id : b.inputs()) {
                layout.addInputSlot(2+i%3*18, 2+i/3*18).setStandardSlotBackground()
                    .addItemStack(new ItemStack(Batch.item(id)));
                i++;
            }
            if (b.sample()!=null)
                layout.addSlot(RecipeIngredientRole.CATALYST,64,2).setStandardSlotBackground()
                    .addItemStack(new ItemStack(Batch.item(b.sample())));
            if (b.residue()!=null) layout.addOutputSlot(129,41).setStandardSlotBackground().addItemStack(b.byproduct());
            layout.addOutputSlot(129,20).setOutputSlotBackground().addItemStack(b.output());
        }
        @Override public void createRecipeExtras(IRecipeExtrasBuilder builder, Batch b, IFocusGroup focus) {
            builder.addAnimatedRecipeArrowWidget(b.ticks()).setPosition(92,20);
            builder.addText(Component.literal(b.power()+" FE/t  •  "+(b.ticks()/20)+" s"),150,12)
                .setPosition(2,60);
            builder.addText(Assembly.help("jei.base", b.ticks()*b.power()),150,12)
                .setPosition(2,73);
            builder.addText(Assembly.help("jei."+b.machine(), b.ticks()*b.power()),150,12)
                .setPosition(2,86);
        }
    }
}
