package br.ascension.workshopqa;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import mezz.jei.api.IModPlugin;
import mezz.jei.api.JeiPlugin;
import mezz.jei.api.constants.RecipeTypes;
import mezz.jei.api.gui.ingredient.IRecipeSlotsView;
import mezz.jei.api.recipe.RecipeIngredientRole;
import mezz.jei.api.recipe.RecipeType;
import mezz.jei.api.runtime.IJeiRuntime;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.AccessibilityOnboardingScreen;
import net.minecraft.client.gui.screens.BackupConfirmScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.common.NeoForge;
import owmii.powah.compat.jei.JeiEnergizingCategory;

@JeiPlugin
public final class WorkshopJei implements IModPlugin {
    private record Expected(String id, String output, int count, boolean powah, boolean screenshot) {}
    private static final List<Expected> CASES = List.of(
        new Expected("ascensioncore:workshop_spirited_batch", "powah:crystal_spirited", 3, true, true),
        new Expected("powah:energizing/nitro_crystal", "powah:crystal_nitro", 16, true, true),
        new Expected("powah:energizing/spirited_crystal", "powah:crystal_spirited", 1, true, false),
        new Expected("ascensioncore:workshop_drill_batch", "create:mechanical_drill", 4, false, true),
        new Expected("ascensioncore:workshop_scuba_upgrade", "pneumaticcraft:scuba_upgrade", 1, false, false),
        new Expected("ascensioncore:workshop_wireless_boosters", "ae2:wireless_booster", 4, false, false),
        new Expected("ascensioncore:workshop_eclipse_template", "justdirethings:template_eclipsealloy", 1, false, false),
        new Expected("ascensioncore:workshop_mekasuit_helmet", "mekanism:mekasuit_helmet", 1, false, true),
        new Expected("ascensioncore:workshop_mekasuit_bodyarmor", "mekanism:mekasuit_bodyarmor", 1, false, false),
        new Expected("ascensioncore:workshop_mekasuit_pants", "mekanism:mekasuit_pants", 1, false, false),
        new Expected("ascensioncore:workshop_mekasuit_boots", "mekanism:mekasuit_boots", 1, false, false),
        new Expected("ascensioncore:workshop_quantum_rings", "ae2:quantum_ring", 2, false, false)
    );

    private static IJeiRuntime runtime;
    private int frame;
    private int next;
    private boolean showing;
    private boolean opened;
    private boolean done;

    static void install() {
        var probe = new WorkshopJei();
        NeoForge.EVENT_BUS.addListener(probe::openWorld);
        NeoForge.EVENT_BUS.addListener(probe::render);
    }

    @Override public ResourceLocation getPluginUid() {
        return ResourceLocation.parse("ascensionworkshopqa:jei");
    }

    @Override public void onRuntimeAvailable(IJeiRuntime runtime) { WorkshopJei.runtime = runtime; }

    private void openWorld(ScreenEvent.Init.Post event) {
        var mc = Minecraft.getInstance();
        Screen screen = event.getScreen();
        if (mc.player != null) return;
        if (!opened && screen instanceof TitleScreen) {
            opened = true;
            mc.options.pauseOnLostFocus = false;
            System.out.println("WORKSHOP opening disposable world");
            mc.execute(() -> mc.createWorldOpenFlows().openWorld(System.getProperty("ascension.workshop.world"),
                () -> complete(mc, "FAIL opening the disposable world")));
        } else if (!opened && screen instanceof AccessibilityOnboardingScreen) {
            mc.execute(screen::onClose);
        } else if (opened && screen instanceof BackupConfirmScreen) {
            for (var child : screen.children()) {
                if (child instanceof Button button && button.getMessage().getContents() instanceof TranslatableContents text
                    && text.getKey().equals("selectWorld.backupJoinSkipButton")) {
                    mc.execute(button::onPress);
                    break;
                }
            }
        }
    }

    private void render(RenderFrameEvent.Post event) {
        var mc = Minecraft.getInstance();
        if (done || runtime == null || mc.player == null || mc.getOverlay() != null) return;
        if (++frame < 12) return;
        frame = 0;
        try {
            if (next < CASES.size()) {
                var expected = CASES.get(next);
                if (showing) {
                    var layout = runtime.getGuiRuntime().getRecipesGui().getVisibleRecipeLayouts().stream()
                        .filter(drawable -> drawable.getRecipe() instanceof RecipeHolder<?> recipe
                            && recipe.id().toString().equals(expected.id())).findFirst().orElseThrow();
                    verifySlots(expected, layout.getRecipeSlotsView());
                    if (expected.screenshot()) {
                        var destination = Path.of("workshop-evidence", expected.id().replace(':', '_').replace('/', '_') + ".png");
                        Files.createDirectories(destination.getParent());
                        try (var image = Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
                            image.writeToFile(destination);
                        }
                    }
                    System.out.println("WORKSHOP JEI OK " + expected.id() + " -> " + expected.count() + " " + expected.output());
                    mc.setScreen(null);
                    next++;
                } else if (expected.powah()) {
                    show(expected, JeiEnergizingCategory.TYPE.get());
                } else {
                    show(expected, RecipeTypes.CRAFTING);
                }
                showing = !showing;
            } else if (WorkshopPractice.result != null) {
                complete(mc, WorkshopPractice.result);
            }
        } catch (Exception failure) {
            failure.printStackTrace();
            complete(mc, "FAIL " + failure);
        }
    }

    private <T extends RecipeHolder<?>> void show(Expected expected, RecipeType<T> type) {
        var manager = runtime.getRecipeManager();
        var holder = manager.createRecipeLookup(type).get()
            .filter(candidate -> candidate.id().toString().equals(expected.id())).findFirst()
            .orElseThrow(() -> new IllegalStateException("JEI recipe missing " + expected.id()));
        runtime.getGuiRuntime().getRecipesGui().showRecipes(manager.getRecipeCategory(type), List.of(holder), List.of());
    }

    private static void verifySlots(Expected expected, IRecipeSlotsView slots) {
        var output = BuiltInRegistries.ITEM.getOptional(ResourceLocation.parse(expected.output())).orElseThrow();
        WorkshopPractice.require(slots.getSlotViews(RecipeIngredientRole.OUTPUT).stream()
            .flatMap(slot -> slot.getItemStacks()).anyMatch(stack -> stack.is(output) && stack.getCount() == expected.count()),
            "JEI output mismatch " + expected.id());
    }

    private void complete(Minecraft mc, String result) {
        done = true;
        System.out.println("WORKSHOP COMPLETE " + result);
        mc.stop();
    }
}
