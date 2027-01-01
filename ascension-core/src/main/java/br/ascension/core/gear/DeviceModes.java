package br.ascension.core.gear;

import br.ascension.core.Core;
import java.util.List;
import net.minecraft.client.renderer.item.ItemProperties;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;

@EventBusSubscriber(modid=Core.ID, value=Dist.CLIENT)
public final class DeviceModes {
    @SubscribeEvent public static void clientSetup(FMLClientSetupEvent event) {
        event.enqueueWork(() -> {
            for (String id : List.of("interplanetary_drill", "interplanetary_excavator",
                                     "astral_multitool", "ascension_multitool"))
                ItemProperties.register(Core.item(id), Core.id("area"),
                    (stack, level, entity, seed) -> Charge.enabled(stack) ? 1 : 0);
            ItemProperties.register(Core.item("magnetizer"), Core.id("active"),
                (stack, level, entity, seed) -> Charge.enabled(stack) ? 1 : 0);
        });
    }
}
