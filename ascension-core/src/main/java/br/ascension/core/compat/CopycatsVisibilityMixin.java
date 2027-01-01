package br.ascension.core.compat;

import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Pseudo
@Mixin(targets="com.copycatsplus.copycats.config.FeatureToggle", remap=false)
abstract class CopycatsVisibilityMixin {
    @Shadow static void refreshItemVisibility() { throw new AssertionError(); }
    @Unique private static boolean ascension$refreshQueued;

    // 3.0.11 syncs feature flags and categories in the same call. Both readers
    // request the same global rebuild (all tabs + JEI). Run it once with both
    // changes visible. No tab contents or world references survive the task.
    @Inject(method="refreshItemVisibility()V", at=@At("HEAD"), cancellable=true, require=0)
    private static void ascension$coalesceSync(CallbackInfo ci) {
        Minecraft mc = Minecraft.getInstance();
        if (mc == null || !mc.isSameThread()) return;
        boolean syncing = StackWalker.getInstance().walk(stack -> stack.limit(12).anyMatch(frame ->
            frame.getClassName().equals("com.copycatsplus.copycats.config.SyncConfigBase")
                && frame.getMethodName().equals("setSyncConfig")));
        if (!syncing) return;
        if (!ascension$refreshQueued) {
            mc.tell(() -> {
                ascension$refreshQueued = false;
                refreshItemVisibility();
            });
            ascension$refreshQueued = true;
        } else {
            System.getLogger("AscensionCompat").log(System.Logger.Level.INFO,
                "AscensionCompat Copycats sync refresh coalesced");
        }
        ci.cancel();
    }
}
