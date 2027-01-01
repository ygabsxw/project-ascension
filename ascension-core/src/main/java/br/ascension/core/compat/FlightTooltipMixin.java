package br.ascension.core.compat;

import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.gui.screens.Screen;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Pseudo
@Mixin(targets = "ace.flight.neoforge.client.FlightCompatTooltipHandler", remap = false)
abstract class FlightTooltipMixin {
    @Redirect(
            method = "onItemTooltip(Lnet/neoforged/neoforge/event/entity/player/ItemTooltipEvent;)V",
            at = @At(value = "INVOKE", target = "Lnet/minecraft/client/gui/screens/Screen;hasShiftDown()Z",
                    remap = false),
            require = 0,
            remap = false
    )
    private static boolean ascension$shiftForFlightTooltip() {
        // A indexação de tooltips da aba criativa ocorre em workers. GLFW exige a thread de renderização.
        return RenderSystem.isOnRenderThread() && Screen.hasShiftDown();
    }
}
