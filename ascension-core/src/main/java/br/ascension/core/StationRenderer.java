package br.ascension.core;

import br.ascension.core.gear.Modules;
import br.ascension.core.client.SuitItems;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.RandomSource;
import net.minecraft.world.inventory.InventoryMenu;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.ModelEvent;

@EventBusSubscriber(modid=Core.ID,value=Dist.CLIENT)
public final class StationRenderer implements BlockEntityRenderer<Station.Bench> {
    private static final ModelResourceLocation[] SCREENS=Modules.DISPLAY.stream()
        .map(spec->part(spec.id())).toArray(ModelResourceLocation[]::new);
    private static final ModelResourceLocation[] CONTACTS={
        part("contact_0"),part("contact_1"),part("contact_2"),part("contact_3")};
    private static final ModelResourceLocation RAIL=part("rail"), START=part("rail_start"), END=part("rail_end");
    private static final int[] SIGNAL={0x79e6bf,0x67b9ff,0xffa967,0xce96ff,0xffe08a};

    private static ModelResourceLocation part(String id) {
        return ModelResourceLocation.standalone(Core.id("block/station/"+id));
    }

    @SubscribeEvent public static void models(ModelEvent.RegisterAdditional event) {
        event.register(RAIL);
        event.register(START);
        event.register(END);
        for (var model:SCREENS) event.register(model);
        for (var model:CONTACTS) event.register(model);
    }

    @SubscribeEvent public static void register(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(Station.TYPE.get(),context -> new StationRenderer());
    }

    private final ItemStack[] pieces=new ItemStack[Station.PIECES.length];
    private final ItemStack[] chips=new ItemStack[Modules.DISPLAY.size()];

    @Override public AABB getRenderBoundingBox(Station.Bench bench) {
        return new AABB(bench.getBlockPos()).expandTowards(0,.5,0);
    }

    private static float ease(float age,float start,float end) {
        float t=Math.clamp((age-start)/(end-start),0,1);
        return t*t*(3-2*t);
    }

    private static void item(Station.Bench bench,ItemStack stack,float x,float y,float z,float scale,
                             boolean flat,int signal,float pulse,PoseStack pose,MultiBufferSource buffers,int light,int overlay) {
        var renderer=Minecraft.getInstance().getItemRenderer();
        var model=renderer.getModel(stack,bench.getLevel(),null,0);
        if (model instanceof SuitItems suit) {
            // A helmet on its back hides the LCD. Rest it on its rim instead.
            if (suit.upright()) {
                scale=.34f;
                z=12.25f;
                flat=false;
            }
            y+=scale*suit.depth();
        }
        pose.pushPose();
        pose.translate(x/16,y/16,z/16);
        if (flat) pose.mulPose(Axis.XN.rotationDegrees(90));
        pose.scale(scale,scale,scale);
        if (pulse<=0) {
            renderer.render(stack,ItemDisplayContext.NONE,false,pose,buffers,light,overlay,model);
        } else {
            // One cutout pass keeps the flash on visible texels, even on the
            // transparent sections of the belt and boots.
            pose.translate(-.5f,-.5f,-.5f);
            var glow=buffers.getBuffer(RenderType.entityCutout(InventoryMenu.BLOCK_ATLAS));
            int flash=OverlayTexture.pack(Math.round(pulse*12),OverlayTexture.WHITE_OVERLAY_V);
            for (var quad:model.getQuads(null,null,RandomSource.create(0)))
                glow.putBulkData(pose.last(),quad,1-pulse+channel(signal,16)*pulse,
                    1-pulse+channel(signal,8)*pulse,1-pulse+channel(signal,0)*pulse,
                    1,LightTexture.FULL_BRIGHT,flash);
        }
        pose.popPose();
    }

    private static float channel(int rgb,int shift) { return ((rgb>>shift)&255)/255f; }

    private static void sweep(float age,int rgb,PoseStack pose,MultiBufferSource buffers,int overlay) {
        float front=(age-28)/2-1;
        for (int i=0;i<8;i++) {
            float d=front-i;
            if (d<=-1) continue;
            // The wave leaves the entire lens charged until the item flashes.
            float gain=(d<0 ? 1+d : 1-.32f*Math.min(1,d/3))*(1-ease(age,49,57));
            float core=.39f*Math.max(0,1-Math.abs(d))+.22f*ease(age,44,48)*(1-ease(age,48,53));
            pose.pushPose();
            pose.translate(0,0,i*.75f/16);
            WorkshopRenderer.draw(i==0 ? START : i==7 ? END : RAIL,pose,buffers,LightTexture.FULL_BRIGHT,overlay,
                core+.12f*(1-gain)+gain*channel(rgb,16),core+.16f*(1-gain)+gain*channel(rgb,8),
                core+.2f*(1-gain)+gain*channel(rgb,0));
            pose.popPose();
        }
    }

    // The four physical pins and the LCD bars advance in lockstep.
    static int color(Modules.Spec spec,int pin,float age) {
        age-=28;
        if (age<4*pin || age>=46) return 0;
        int rgb=SIGNAL[spec.tier()-1];
        float flash=Math.max(0,1-Math.abs(age-20)/5);
        float intensity=Math.min(1,Math.min((age-4*pin)/2,(46-age)/10));
        int result=0xff000000;
        for (int shift=0;shift<=16;shift+=8) {
            int channel=(rgb>>shift)&255;
            result|=Math.round((channel+(255-channel)*flash)*intensity)<<shift;
        }
        return result;
    }

    @Override public void render(Station.Bench bench,float partial,PoseStack pose,MultiBufferSource buffers,
                                 int light,int overlay) {
        if (bench.getLevel()==null) return;
        float age=bench.getLevel().getGameTime()-bench.confirmedAt+partial;
        boolean active=bench.confirmed!=0 && age>=0 && age<Station.DURATION;
        int index=(active ? bench.confirmed : bench.preview)-1;
        int gear=(active ? bench.confirmedGear : bench.previewGear)-1;
        int signal=active ? SIGNAL[Modules.DISPLAY.get(index).tier()-1] : 0;
        float pulse=active ? ease(age,41,48)*(1-ease(age,48,56)) : 0;
        if (active && age>=28 && age<57) sweep(age,signal,pose,buffers,overlay);
        if (gear>=0) {
            var piece=Station.PIECES[gear];
            if (pieces[gear]==null) {
                pieces[gear]=Core.item(piece.id()).getDefaultInstance();
                if (piece.area()) Modules.toggleArea(pieces[gear]);
            }
            item(bench,pieces[gear],8,11.64f+.47f*piece.depth(),11.5f,.47f,true,signal,pulse,pose,buffers,light,overlay);
        }
        if (index<0) return;
        WorkshopRenderer.draw(SCREENS[index],pose,buffers,LightTexture.FULL_BRIGHT,overlay,1,1,1);
        if (active && age<66 && bench.getLevel().getBlockState(bench.getBlockPos().above()).isAir()) {
            if (chips[index]==null) chips[index]=Core.item(Modules.DISPLAY.get(index).id()).getDefaultInstance();
            // Half scale maps the two-pixel pin pitch onto the socket's one-pixel pitch.
            // After contact and the flash, feed the cartridge into the recessed slot.
            float y=15.73f+4f*(1-ease(age,5,28))-9.35f*ease(age,49,66);
            item(bench,chips[index],8.25f,y,6.2f,.5f,false,0,0,pose,buffers,light,overlay);
        }
        if (active) for (int i=0;i<CONTACTS.length;i++) {
            int color=color(Modules.DISPLAY.get(index),i,age);
            if (color!=0) WorkshopRenderer.draw(CONTACTS[i],pose,buffers,LightTexture.FULL_BRIGHT,overlay,
                ((color>>16)&255)/255f,((color>>8)&255)/255f,(color&255)/255f);
        }
    }
}
