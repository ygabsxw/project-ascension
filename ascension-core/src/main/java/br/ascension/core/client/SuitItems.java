package br.ascension.core.client;

import br.ascension.core.Core;
import com.mojang.blaze3d.vertex.PoseStack;
import java.util.*;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.*;
import net.minecraft.core.Direction;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ModelEvent;
import net.neoforged.neoforge.client.model.pipeline.QuadBakingVertexConsumer;
import org.joml.Vector3f;

/** Bake the neutral pose once per reload. Never pose the player's live model. */
@EventBusSubscriber(modid=Core.ID,value=Dist.CLIENT)
public final class SuitItems extends SimpleBakedModel {
    private final boolean upright;
    public boolean upright() { return upright; }
    private final float depth;
    public float depth() { return depth; }

    private SuitItems(BakedModel base,List<BakedQuad> faces,float depth,boolean upright) {
        super(faces,emptySides(),false,true,true,base.getParticleIcon(),base.getTransforms(),base.getOverrides());
        this.depth=depth;
        this.upright=upright;
    }

    private static Map<Direction,List<BakedQuad>> emptySides() {
        var sides=new EnumMap<Direction,List<BakedQuad>>(Direction.class);
        for (var side:Direction.values()) sides.put(side,List.of());
        return sides;
    }

    @SubscribeEvent public static void bake(ModelEvent.ModifyBakingResult event) {
        Suits.pieces((id,mesh)->{
            var key=ModelResourceLocation.inventory(Core.id(id));
            var base=event.getModels().get(key);
            if (base==null || !base.getParticleIcon().contents().name().getPath().startsWith("item/suit/")) return;
            var root=LayerDefinition.create(mesh,64,32).bakeRoot();
            var builder=new Builder(base.getParticleIcon());
            boolean helmet=id.endsWith("_helmet");
            if (helmet) builder.part(root,"head",0,1);
            else {
                boolean chest=id.endsWith("_chestplate");
                // Extend the detached breastplate from the collar down, keeping
                // the pauldrons, sleeves and the worn mesh at their native size.
                if (chest || id.endsWith("_leggings")) builder.part(root,"body",0,chest ? 1.22f : 1);
                String limb=chest ? "arm" : "leg";
                float gap=chest ? .55f : 1.1f;
                builder.part(root,"right_"+limb,-gap,1);
                builder.part(root,"left_"+limb,gap,1);
            }
            event.getModels().put(key,builder.finish(base,helmet));
        });
    }

    private record Corner(Vector3f pos,float u,float v,Vector3f normal) {}

    private static final class Builder extends QuadBakingVertexConsumer {
        private final TextureAtlasSprite sprite;
        private final List<Corner> corners=new ArrayList<>();
        private final Vector3f low=new Vector3f(Float.POSITIVE_INFINITY);
        private final Vector3f high=new Vector3f(Float.NEGATIVE_INFINITY);

        Builder(TextureAtlasSprite sprite) { this.sprite=sprite; }

        void part(ModelPart root,String part,float shift,float length) {
            var pose=new PoseStack();
            pose.translate(shift,0,0);
            pose.scale(16,-16*length,-16);
            root.getChild(part).render(pose,this,0,0);
        }

        @Override public void addVertex(float x,float y,float z,int color,float u,float v,int overlay,int light,
                                        float nx,float ny,float nz) {
            corners.add(new Corner(new Vector3f(x,y,z),u,v,new Vector3f(nx,ny,nz)));
            if (corners.size()%4==0) measureFace();
        }

        // The belt and boots use only a few rows of the torso and leg textures.
        // Bound visible texels, not the full mannequin hidden behind them.
        private void measureFace() {
            int start=corners.size()-4;
            var p=corners.get(start);
            var q=corners.get(start+1);
            var r=corners.get(start+3);
            var image=sprite.contents();
            int du=Math.round((q.u-p.u)*image.width()), dv=Math.round((r.v-p.v)*image.height());
            int x=Math.round(p.u*image.width()), y=Math.round(p.v*image.height());
            var right=q.pos.sub(p.pos,new Vector3f()).div(Math.abs(du));
            var down=r.pos.sub(p.pos,new Vector3f()).div(Math.abs(dv));
            boolean blank=true;
            for (int i=0;i<Math.abs(du);i++) for (int j=0;j<Math.abs(dv);j++) {
                if (image.isTransparent(0,du>0?x+i:x-i-1,dv>0?y+j:y-j-1)) continue;
                blank=false;
                var center=new Vector3f(p.pos).fma(i+.5f,right).fma(j+.5f,down);
                var radius=new Vector3f(right).absolute().add(new Vector3f(down).absolute()).mul(.5f);
                low.min(center.sub(radius,new Vector3f()));
                high.max(center.add(radius));
            }
            if (blank) corners.subList(start,start+4).clear();
        }

        SuitItems finish(BakedModel base,boolean upright) {
            var span=high.sub(low,new Vector3f());
            float scale=14.6f/Math.max(span.x,Math.max(span.y,span.z));
            var center=low.add(high,new Vector3f()).mul(.5f);
            var faces=new ArrayList<BakedQuad>();
            var out=new QuadBakingVertexConsumer();
            out.setSprite(sprite);
            for (int i=0;i<corners.size();i++) {
                var c=corners.get(i);
                var point=c.pos.sub(center,new Vector3f()).mul(scale/16).add(.5f,.5f,.5f);
                var n=c.normal;
                var opposite=corners.get(i^2);
                float u=c.u+(opposite.u-c.u)*.002f, v=c.v+(opposite.v-c.v)*.002f;
                out.setDirection(Direction.getNearest(n.x,n.y,n.z));
                out.addVertex(point.x,point.y,point.z,-1,sprite.getU(u),sprite.getV(v),0,0,n.x,n.y,n.z);
                if (i%4==3) faces.add(out.bakeQuad());
            }
            return new SuitItems(base,faces,(upright?span.y:span.z)*scale*.5f,upright);
        }
    }
}
