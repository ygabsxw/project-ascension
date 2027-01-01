package br.ascension.core;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.client.resources.model.ModelResourceLocation;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.AABB;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import net.neoforged.neoforge.client.event.ModelEvent;

/** Only the travelling parts are dynamic. The chunk still owns the housings and ports. */
@EventBusSubscriber(modid=Core.ID, value=Dist.CLIENT)
public final class WorkshopRenderer implements BlockEntityRenderer<Processor> {
    private static final ModelResourceLocation ROTOR=part("rotor"), GRIPPER=part("gripper"), PUNCH=part("punch");
    private static final ModelResourceLocation BAND=part("coil_light"), VENT=part("vent_light");

    private static final ModelResourceLocation BOLT=part("refined"), TIP=part("coil_tip");
    private static final ModelResourceLocation[] RESONANCE=frames("resonance_",10), RETORT=frames("retort_",8);

    private static ModelResourceLocation[] frames(String prefix,int count) {
        var result=new ModelResourceLocation[count];
        for (int i=0;i<count;i++) result[i]=part(prefix+i);
        return result;
    }

    private static ModelResourceLocation part(String name) {
        return ModelResourceLocation.standalone(Core.id("block/"+name));
    }

    @SubscribeEvent public static void models(ModelEvent.RegisterAdditional event) {
        event.register(ROTOR);
        event.register(GRIPPER);
        event.register(PUNCH);
        event.register(BAND);
        event.register(VENT);
        event.register(BOLT);
        event.register(TIP);
        for (var frame:RESONANCE) event.register(frame);
        for (var frame:RETORT) event.register(frame);
    }

    @SubscribeEvent public static void register(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(Controller.TYPE.get(),context -> new WorkshopRenderer());
    }

    @Override public AABB getRenderBoundingBox(Processor machine) {
        var bounds=new AABB(machine.getBlockPos());
        if (machine.assembly==Assembly.RING) return bounds.inflate(2,0,1).expandTowards(0,2.01,0).expandTowards(0,-1,0);
        if (machine.assembly==Assembly.REFINERY) return bounds.inflate(1,1,1);
        bounds=bounds.expandTowards(0,-1,0);
        var back=machine.front().getOpposite();
        return bounds.expandTowards(3*back.getStepX(),0,3*back.getStepZ()).inflate(1,0,1);
    }

    // A quick downstroke, brief pressure at the die, then a slower return.
    private static double stroke(double ticks) {
        double t=ticks%32;
        double u=Math.clamp(Math.min((t-3)/7,(26-t)/12),0,1);
        return u*u*(3-2*u);
    }

    @Override public void render(Processor machine,float partial,PoseStack pose,MultiBufferSource buffers,
                                 int light,int overlay) {
        var level=machine.getLevel();
        if (level==null) return;
        boolean active=machine.getBlockState().getValue(BlockStateProperties.LIT);
        float age=level.getGameTime()-machine.refinedAt+partial;
        boolean flash=machine.refinedAt>=0 && age>=0 && age<22;
        if (!active && !flash) return;
        double ticks=level.getGameTime()%320+(double)partial;
        pose.pushPose();
        pose.translate(.5,0,.5);
        pose.mulPose(Axis.YP.rotationDegrees(180-machine.front().toYRot()));
        pose.translate(-.5,0,-.5);
        if (flash && level.getBlockState(machine.getBlockPos().above()).isAir()) {
            float intensity=Math.min(1,Math.min((age+1)/3,(22-age)/10));
            mask(BOLT,pose,buffers,overlay,1,.65f+.35f*intensity,.12f+.8f*intensity);
        }
        if (!active) {
            pose.popPose();
            return;
        }
        if (machine.assembly!=Assembly.RING) vents(machine,ticks,pose,buffers,overlay);
        if (machine.assembly==Assembly.RING) {
            illuminate(ticks,true,pose,buffers,overlay);
            illuminate(ticks,false,pose,buffers,overlay);
            for (var part:machine.assembly.parts()) {
                if (!part.id().equals("resonant_casing")) continue;
                int phase=((int)ticks+40-(part.y()>0?8:0))%40;
                panel(part,RESONANCE[phase/4],pose,buffers,overlay);
            }
            pose.translate(.5,9.5/16,0);
            pose.mulPose(Axis.ZN.rotationDegrees((float)(ticks*4.5)));
            pose.scale(.95f,.95f,1);
            pose.translate(-.5,-9.5/16,0);
            draw(ROTOR,pose,buffers,LightTexture.FULL_BRIGHT,overlay);
        } else if (machine.assembly==Assembly.LINE) {
            pose.pushPose();
            pose.translate(0,(1-2*stroke(ticks))/16,0);
            draw(GRIPPER,pose,buffers,light,overlay);
            pose.popPose();
            for (var part:machine.assembly.parts())
                if (part.id().equals("assembly_head")) press(machine,part,ticks,pose,buffers,light,overlay);
            press(machine,machine.assembly.upgrade(),ticks,pose,buffers,light,overlay);
        } else {
            for (var part:machine.assembly.parts())
                if (part.id().equals("sealed_retort")) charge(part,ticks,pose,buffers,overlay);
            var extra=machine.assembly.upgrade();
            if (extra.installed(level,machine.getBlockPos(),machine.front())) charge(extra,ticks,pose,buffers,overlay);
        }
        pose.popPose();
    }

    private static void charge(Assembly.Part part,double ticks,PoseStack pose,MultiBufferSource buffers,int overlay) {
        // The charge in the top chamber crests before the corresponding exhaust pulse.
        int phase=((int)ticks+(part.right()>0?16:0)+12-4*part.y())%32;
        panel(part,RETORT[phase/4],pose,buffers,overlay);
    }

    private static void panel(Assembly.Part part,ModelResourceLocation frame,PoseStack pose,
                              MultiBufferSource buffers,int overlay) {
        pose.pushPose();
        pose.translate(-part.right(),part.y(),part.back());
        mask(frame,pose,buffers,overlay,1,1,1);
        pose.popPose();
    }

    // Four slots across the eight inner texels of each blue floor grille.
    private static void vents(Processor machine,double ticks,PoseStack pose,MultiBufferSource buffers,int overlay) {
        double wave=ticks%32/6.4-1;
        for (int i=0;i<4;i++) {
            double d=wave-i;
            if (d<=-1 || d>=2) continue;
            float intensity=(float)(d<0 ? 1+d : 1-d/2);
            for (var base:machine.assembly.parts()) {
                if (!base.id().equals("precision_casing")) continue;
                pose.pushPose();
                pose.translate(-base.right(),base.y()+(5.6875+.875*i)/16,base.back());
                pose.scale(1,.27f*intensity,1);
                pose.translate(0,-.5,0);
                draw(VENT,pose,buffers,LightTexture.FULL_BRIGHT,overlay,
                    .3f+.5f*intensity,.48f+.52f*intensity,.28f+.58f*intensity);
                pose.popPose();
            }
        }
    }

    // A two-second sweep through the eight copper turns. Draw only the lit
    // band and its trailing edge, in controller-local coordinates.
    private static void illuminate(double ticks,boolean tower,PoseStack pose,MultiBufferSource buffers,int overlay) {
        double wave=tower ? ticks%40/4-1 : ticks%20/5-1;
        // Last five ticks of the ascent charge the cap, then it fades out.
        if (!tower && wave>1) {
            float glow=(float)Math.min(wave-1,3-wave);
            for (int x=-1;x<=1;x+=2) {
                pose.pushPose();
                pose.translate(x,0,-1);
                mask(TIP,pose,buffers,overlay,.58f+.42f*glow,.39f+.61f*glow,.22f+.78f*glow*glow);
                pose.popPose();
            }
        }
        for (int i=0;i<(tower?8:2);i++) {
            double d=wave-i;
            if (d<=-1 || d>=2) continue;
            float intensity=(float)(d<0 ? 1+d : 1-d/2);
            float height=.92f*intensity;
            double y=3.5+3*(i%4)+16*(i/4)+(.95-height)*Math.clamp(d,-1,1);
            for (int x=-1;x<=1;x+=2) {
                pose.pushPose();
                pose.translate(x,y/16,tower?1:-1);
                pose.scale(1,height,1);
                pose.translate(0,-.5,0);
                draw(BAND,pose,buffers,LightTexture.FULL_BRIGHT,overlay,
                    .86f+.14f*intensity,.28f+.72f*intensity,.07f+.87f*intensity*intensity);
                pose.popPose();
            }
        }
    }

    private static void press(Processor machine,Assembly.Part head,double ticks,PoseStack pose,
                              MultiBufferSource buffers,int light,int overlay) {
        if (!head.installed(machine.getLevel(),machine.getBlockPos(),machine.front())) return;
        pose.pushPose();
        pose.translate(-head.right(),head.y()-3*stroke(ticks+32-7*head.back())/16,head.back());
        draw(PUNCH,pose,buffers,light,overlay);
        pose.popPose();
    }

    private static void mask(ModelResourceLocation id,PoseStack pose,MultiBufferSource buffers,int overlay,
                             float red,float green,float blue) {
        var client=Minecraft.getInstance();
        var baked=client.getModelManager().getModel(id);
        client.getBlockRenderer().getModelRenderer().renderModel(pose.last(),buffers.getBuffer(RenderType.cutout()),
            null,baked,red,green,blue,LightTexture.FULL_BRIGHT,overlay,
            net.neoforged.neoforge.client.model.data.ModelData.EMPTY,RenderType.solid());
    }

    private static void draw(ModelResourceLocation id,PoseStack pose,MultiBufferSource buffers,int light,int overlay) {
        draw(id,pose,buffers,light,overlay,1,1,1);
    }

    static void draw(ModelResourceLocation id,PoseStack pose,MultiBufferSource buffers,int light,int overlay,
                             float red,float green,float blue) {
        var client=Minecraft.getInstance();
        var baked=client.getModelManager().getModel(id);
        client.getBlockRenderer().getModelRenderer().renderModel(pose.last(),buffers.getBuffer(RenderType.solid()),
            null,baked,red,green,blue,light,overlay,net.neoforged.neoforge.client.model.data.ModelData.EMPTY,RenderType.solid());
    }
}
