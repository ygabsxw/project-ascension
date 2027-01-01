package br.ascension.core.client;

import br.ascension.core.Core;
import java.util.function.Consumer;
import java.util.function.BiConsumer;
import net.minecraft.client.model.HumanoidArmorModel;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.*;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.extensions.common.IClientItemExtensions;
import net.neoforged.neoforge.client.extensions.common.RegisterClientExtensionsEvent;

/** The four slot meshes are baked once. NeoForge copies pose and visibility from
 * the wearer's actual armor layer, including armor stands and crouched players. */
@EventBusSubscriber(modid=Core.ID, value=Dist.CLIENT)
public final class Suits {
    @SubscribeEvent public static void register(RegisterClientExtensionsEvent event) {
        pieces((id,mesh)->registerPiece(event,id,mesh));
    }

    static void pieces(BiConsumer<String,MeshDefinition> output) {
        suit(output, "ascendium", Suits::ascendium);
        suit(output, "abyssal", Suits::abyssal);
        suit(output, "lunar", Suits::lunar);
        suit(output, "solar", Suits::solar);
        suit(output, "cryogenic", Suits::cryogenic);
        suit(output, "void", Suits::rift);
        suit(output, "astral", Suits::astral);
        suit(output, "interplanetary", Suits::interplanetary);
        suit(output, "ascension", Suits::ascension);
    }

    private static void suit(BiConsumer<String,MeshDefinition> output, String id, Consumer<Suit> build) {
        Suit suit = new Suit();
        build.accept(suit);
        output.accept(id+"_helmet", suit.helmet);
        output.accept(id+"_chestplate", suit.jacket);
        output.accept(id+"_leggings", suit.pants);
        output.accept(id+"_boots", suit.boots);
    }

    private static void registerPiece(RegisterClientExtensionsEvent event, String id, MeshDefinition mesh) {
        var armor = new HumanoidArmorModel<>(LayerDefinition.create(mesh,64,32).bakeRoot());
        event.registerItem(new IClientItemExtensions() {
            @Override public HumanoidModel<?> getHumanoidArmorModel(LivingEntity entity, ItemStack stack,
                    EquipmentSlot slot, HumanoidModel<?> original) {
                return armor;
            }
        }, Core.item(id));
    }

    private static MeshDefinition base(float thickness) {
        var mesh = HumanoidArmorModel.createBodyLayer(new CubeDeformation(thickness));
        // That UV rectangle now holds the materials of the sculpted pieces.
        mesh.getRoot().addOrReplaceChild("hat", CubeListBuilder.create(), PartPose.ZERO);
        return mesh;
    }

    private static final class Suit {
        final MeshDefinition helmet=base(.72f), jacket=base(.68f), pants=base(.42f), boots=base(.69f);
        final Bone head=new Bone(helmet,"head",1), chest=new Bone(jacket,"body",1), waist=new Bone(pants,"body",1);
        final Bone[] arms=pair(jacket,"arm"), legs=pair(pants,"leg"), feet=pair(boots,"leg");
        private Bone[] pair(MeshDefinition mesh, String part) {
            return new Bone[]{new Bone(mesh,"right_"+part,-1),new Bone(mesh,"left_"+part,1)};
        }
    }

    // Coordinates are local voxel centres, Y down, negative Z forward.
    // Positive X on paired limbs always points out. Pitch, yaw and roll in degrees.
    private static final class Bone {
        final PartDefinition parent;
        final int side;
        int index;
        Bone(MeshDefinition mesh, String name, int side) {
            parent=mesh.getRoot().getChild(name);
            this.side=side;
        }
        void box(int color,double x,double y,double z,double w,double h,double d) {
            tilt(color,x,y,z,w,h,d,0,0,0);
        }
        void tilt(int color,double x,double y,double z,double w,double h,double d,
                  double pitch,double yaw,double roll) {
            // A 2x2 texel patch per face, independent of the physical dimensions.
            var shape=CubeListBuilder.create().texOffs(32+8*(color%4),4*(color/4))
                .addBox(-1,-1,-1,2,2,2,new CubeDeformation((float)(w/2-1),(float)(h/2-1),(float)(d/2-1)));
            parent.addOrReplaceChild("shell"+index++,shape,PartPose.offsetAndRotation(
                (float)(side*x),(float)y,(float)z,(float)Math.toRadians(pitch),
                (float)Math.toRadians(side*yaw),(float)Math.toRadians(side*roll)));
        }
    }

    private static final int[] SIDES={-1,1};

    private static void ascendium(Suit s) {
        Bone h=s.head, b=s.chest;
        h.box(2,0,-6.2,-5,10,1.2,2.1);
        h.box(5,0,-6.85,-5,9,.5,2.2);
        h.box(1,0,-7.15,-4.85,3,2.5,1.7);
        h.box(7,0,-7.1,-5.8,1.7,1.45,.5);
        h.box(2,0,-9,0,2,.9,8);
        b.box(1,0,5.4,3,7.8,6,1.6);
        b.box(4,0,3.4,-3.15,3.6,3.6,1);
        b.box(6,0,3.4,-3.85,1.8,1.8,.45);
        for (int i:SIDES) {
            h.tilt(3,i*4.6,-3,-3.2,1.2,4,3,0,0,-i*10);
            b.box(2,i*3.2,5.45,3.6,1.7,10.6,2);
            b.box(5,i*3.2,4,4.72,.75,6,.35);
            b.tilt(3,i*3,3,-3.2,1.3,5.4,1.3,0,0,i*23);
            b.box(7,i*3.2,8.8,4.65,1.2,.8,.4);
        }
        for (Bone a:s.arms) {
            a.tilt(4,2,-1.5,0,5,2.4,6,0,0,18);
            a.tilt(6,2,-2.65,-.7,4.8,.45,3.8,0,0,18);
            a.box(1,3.8,3.1,0,1.3,7.6,2.3);
            a.box(5,4.4,3.6,0,.7,4,1);
            a.box(2,1.6,6.8,-1.5,4.7,2,2.8);
            a.box(7,2.9,6.8,-3.05,1.15,1.1,.4);
        }
        s.waist.box(2,0,10.9,-2.65,4,1.8,1);
        for (Bone l:s.legs) {
            l.box(2,2.35,3.85,0,1.3,7.1,1.9);
            l.box(5,2.98,3.5,0,.42,4,1);
            l.box(3,.4,5.85,-2.7,3.3,2.5,1.3);
            l.box(7,.4,5.75,-3.45,1.6,.6,.4);
        }
        for (Bone f:s.feet) {
            f.box(1,.34,11.8,-.75,4.55,1.22,6.3);
            f.box(4,.34,10.6,-2.9,4.25,1.4,2.3);
            f.box(2,2.55,9.85,.8,1.1,3.4,2);
        }
    }

    private static void abyssal(Suit s) {
        Bone h=s.head, b=s.chest;
        // Porthole with a stepped gasket, proud of the glass. Air hose under the chin.
        h.box(8,0,-4,-4.9,7.4,5.4,1.1);
        h.box(8,0,-4,-4.92,5.1,6.4,1);
        for (int i:SIDES) {
            h.box(5,0,-4+i*3.2,-5.5,5,.9,.8);
            h.box(4,i*4,-4,-5.45,.95,3.5,.95);
            for (int j:SIDES) h.tilt(6,i*3.22,-4+j*2.42,-5.5,1,2.55,1,0,0,i*j*45);
            h.box(2,i*4.8,-3.7,.35,1.1,3.3,3.3);
            h.box(7,i*5.42,-3.7,.35,.38,1.35,1.4);
            b.box(1,i*2.35,5.2,3.6,3.25,9.8,3.2);
            b.box(4,i*2.35,5.2,4.95,2.3,8.4,1.8);
            b.box(6,i*2.35,.44,4.2,1.45,1.25,1.5);
            for (int y:new int[]{3,8}) b.box(2,i*2.35,y,4.25,3.45,1,3.6);
            b.tilt(1,i*3,2.5,-3.1,1.25,5.9,1.15,0,0,-i*14);
            b.tilt(2,i*2.1,5.9,-3.25,1.25,3.2,1.25,0,0,i*46);
        }
        h.box(7,-1.45,-5.6,-5.56,2,.52,.26);
        h.box(3,0,-2.12,-5.53,3.57,.42,.24);
        h.box(6,-2.4,-4.8,-5.57,.65,.72,.26);
        h.box(2,0,-.88,-5.68,2.6,1.65,1.2);
        b.box(2,0,6.85,-3.82,2.85,2,.8);
        b.box(7,0,6.85,-4.28,1.64,.86,.37);
        for (Bone a:s.arms) {
            a.box(4,3.48,.1,0,1.65,3.55,4.2);
            a.box(5,4.15,0,0,1,2.35,2.9);
            a.box(7,4.65,.2,0,.35,.65,2.25);
            a.box(2,1.25,5.8,0,5,1,5.7);
        }
        for (Bone l:s.legs) {
            l.box(2,2.3,2.2,.4,1.1,3.2,2.6);
            l.tilt(4,2.9,4.5,1.4,.72,4.4,2.2,22,0,0);
            l.box(7,2.98,2.2,.3,.4,.75,1.6);
        }
        for (Bone f:s.feet) {
            f.tilt(3,.35,11.75,-3.25,4.25,.9,4.8,8,0,0);
            f.tilt(5,1.85,11.46,-3.9,.65,.62,4.2,8,0,0);
            f.box(7,.35,11.86,-5.42,4.1,.55,.65);
        }
    }

    private static void lunar(Suit s) {
        Bone h=s.head, b=s.chest;
        h.box(6,0,-7.85,-4.2,7.7,1.4,2.2);
        h.box(3,0,-1,-4.48,6.2,1,1.55);
        h.box(7,0,-.9,-5.3,1.9,.65,.36);
        for (int i:SIDES) {
            h.box(5,i*4.76,-4.25,0,1.56,4,3.6);
            h.box(2,i*5.58,-4.25,0,.52,2.4,2.4);
            h.box(7,i*5.87,-4.25,0,.3,1,1);
            h.tilt(5,i*3.62,-2.13,-4.8,.9,3.25,1,0,0,i*42);
            b.box(6,i*3.1,5,4,1,8.9,3.25);
            b.box(2,i*2.35,4.8,-3.22,1,1,1.12);
        }
        b.box(3,0,5.2,3.75,7.6,10,3.1);
        b.box(5,0,4.8,5.35,5.85,8.15,1.8);
        b.box(2,0,3.95,6.28,4,2.25,.4);
        b.box(7,-1.1,3.95,6.54,1.1,1,.28);
        b.box(6,0,7.44,6.23,4.9,.85,.45);
        b.box(4,0,4.24,-3,5,3.35,1.35);
        b.box(1,0,4.2,-3.8,3.7,1.65,.5);
        b.box(7,1,4.2,-4.1,1,.7,.28);
        for (Bone a:s.arms) {
            a.box(5,1.25,-1,0,5.2,1.8,5.5);
            a.box(3,1.25,3.4,0,5.1,.8,5.75);
            a.box(5,1.25,4.4,0,5,.75,5.62);
        }
        s.arms[1].box(7,3.86,6.9,-1,.85,1.2,2.7);
        for (Bone l:s.legs) {
            l.box(5,2.28,2.6,0,1.3,3.3,3.55);
            l.box(7,2.93,1.9,0,.42,.65,2.8);
            l.box(3,.36,6.8,-2.44,3.8,.7,.68);
        }
        for (Bone f:s.feet) {
            f.box(5,.42,9.5,0,4.62,1.25,5.8);
            f.box(2,.35,11.9,-.33,4.4,1,5.94);
            f.tilt(6,.3,10.65,-2.68,4.18,1.57,1.9,18,0,0);
        }
    }

    private static void solar(Suit s) {
        Bone h=s.head, b=s.chest;
        h.box(3,0,-6.5,-4.92,10,2.65,1.42);
        h.box(6,0,-5.4,-5.71,8.7,.56,.33);
        h.box(1,0,-4.28,-4.91,9.3,1.82,.8);
        h.box(7,0,-4.3,-5.42,7.55,.55,.42);
        h.tilt(4,0,-2,-4.94,6.54,2.34,1.37,14,0,0);
        for (int i:SIDES) {
            for (int y=0;y<3;y++) h.box(3,i*4.86,-6.9+y*2.3,.44,1.55,1.44,6.5);
            b.box(1,i*2.9,5.4,3.7,1.7,10,2.55);
            b.box(7,i*2.9,5.4,5,.65,8,.48);
        }
        for (int j=0;j<4;j++) {
            b.tilt(j%2==0?5:4,0,1.9+j*2.38,-3.38,9.5-j*.78,2.46,1.37,-14,0,0);
            b.tilt(3,0,2.64+j*2.38,-4.12,8.73-j*.78,.54,.31,-14,0,0);
            b.box(7,0,1.65+j*2.38,-4.14,2.02-j*.32,.55,.37);
            b.box(3,0,1.8+j*2.4,4,8.2,1.35,3.36);
            b.box(6,0,1.4+j*2.4,5.66,7.4,.44,.49);
        }
        for (Bone a:s.arms) {
            for (int j=0;j<3;j++) a.tilt(5-j,2.07+j*.36,-1.96+j*1.83,0,
                5.7-j*.52,1.9,6.52-j*.4,0,0,11);
            a.box(7,4.62,1.8,0,.6,.62,3.5);
            a.box(3,1.3,5.9,0,5.52,2,5.6);
        }
        for (Bone l:s.legs) {
            for (int j=0;j<3;j++) l.tilt(5-j,.45,1.5+j*2.17,-2.56,4.33-j*.3,2.22,1.44,-17,0,0);
            l.box(7,2.36,4.24,0,.7,3.65,1.23);
        }
        for (Bone f:s.feet) {
            f.tilt(4,.5,8.92,-2.75,4.2,2.7,1.55,-19,0,0);
            f.box(2,.4,11.55,-.36,4.52,1.75,6.66);
            f.box(7,.4,11.35,-3.76,3.2,.59,.5);
        }
    }

    private static void cryogenic(Suit s) {
        Bone h=s.head, b=s.chest;
        h.tilt(6,0,-6.35,-4.82,3.64,3.64,1.35,0,0,45);
        h.tilt(7,0,-6.35,-5.58,1.7,1.7,.56,0,0,45);
        for (int i:SIDES) {
            h.tilt(5,i*4.31,-7.65,.25,1.85,6.65,2.88,-22,0,i*17);
            h.tilt(9,i*5.25,-10.58,1.45,1,2.69,1.34,-22,0,i*17);
            h.tilt(4,i*3.5,-2.5,-4.83,1.42,4,1.35,0,0,i*28);
            b.tilt(5,i*2.05,3.8,-3.25,2.25,7.46,1.44,0,0,i*36);
            b.tilt(6,i*2.29,3.36,-4.01,.7,7.32,.55,0,0,i*36);
            b.tilt(4,i*2.78,5,3.45,2.42,9.12,1.82,0,0,i*17);
            b.tilt(6,i*1.46,7.5,4.48,1.39,6.22,1.12,0,0,i*24);
        }
        b.tilt(7,0,5.84,-4.12,2.18,2.18,.87,0,0,45);
        b.box(1,0,3.65,3.16,2.68,5.6,1.56);
        for (int j=0;j<3;j++) b.box(5,0,2+j*1.55,3.98,2.44,.56,.43);
        for (Bone a:s.arms) {
            a.tilt(3,2.82,-.36,.31,3.57,4.75,4.71,0,0,32);
            a.tilt(5,3.45,-2.22,.46,2.5,6.2,2.91,-16,0,33);
            a.tilt(9,5.17,-4.85,1.37,1.27,2.48,1.55,-16,0,33);
            a.tilt(6,3.63,-.76,-1.59,1.68,4.6,1.85,8,0,52);
            a.tilt(4,3.74,4,.15,1.15,4.5,2.9,0,0,-13);
        }
        for (Bone l:s.legs) {
            l.tilt(4,.51,5.22,-2.59,3.05,3.05,1.52,0,0,45);
            l.tilt(6,.51,5.22,-3.36,1.94,1.94,.85,0,0,45);
            l.tilt(5,2.48,2.55,.5,1.45,4.57,2.2,0,0,19);
        }
        for (Bone f:s.feet) {
            f.tilt(5,2.49,8.7,1.65,1.57,4.97,2.23,-23,0,14);
            f.box(3,.41,11.72,-.9,4.19,1.28,5.66);
            for (double x:new double[]{-.8,1.65}) f.tilt(6,x,11.24,-3.38,.92,1.85,1.38,23,0,0);
        }
    }

    private static void rift(Suit s) {
        Bone h=s.head, b=s.chest;
        h.tilt(4,-2.25,-7.39,-.05,5.7,3.24,9.94,0,0,18);
        h.tilt(1,.14,-4.04,-5.14,9.44,1.61,1.48,0,0,-10);
        h.tilt(7,-1.49,-3.76,-5.96,4.86,.41,.37,0,0,-10);
        h.box(2,4.42,-4.85,-3.42,1.22,1.62,3.65);
        h.tilt(3,3.25,-2.91,-4.93,2.05,5.59,1.37,0,0,-12);
        h.box(6,4.95,-6.2,1.14,.72,3,1.62);
        h.box(5,5.08,-2.88,1.14,.61,1.72,1.66);
        b.tilt(1,.36,4.13,-3.15,4.79,4.79,1.5,0,0,45);
        b.tilt(4,1.9,2.6,-3.93,4.4,.85,.57,0,0,45);
        b.tilt(6,-1.2,5.7,-3.95,4.4,.72,.59,0,0,45);
        b.tilt(7,.36,4.13,-4.13,1.65,1.65,.68,0,0,45);
        b.tilt(2,-2,8.1,-3.16,5.61,2.12,1.5,0,0,18);
        // A broken, offset orbit. An open segment on the right reveals the undersuit.
        for (int j=1;j<8;j++) {
            double t=Math.PI*j/4;
            b.tilt(j==1||j==7?6:3,3.55*Math.cos(t),4.65+3.55*Math.sin(t),4,
                1.05,2.82,1.27,0,0,j*45);
        }
        b.tilt(7,0,4.65,3.32,2,2,1.7,0,0,45);
        s.arms[0].tilt(3,2.59,-1.1,0,5.73,4.22,6.18,0,0,-24);
        s.arms[0].tilt(5,2.68,-3.17,0,5.68,.62,6.2,0,0,-24);
        s.arms[0].tilt(6,5.49,-.41,0,.8,1.5,3.5,0,0,-24);
        s.arms[1].tilt(4,1.36,5.7,0,5.76,2.33,5.66,0,0,-14);
        s.arms[1].box(7,3.96,4.1,0,.62,.69,3.69);
        s.waist.tilt(3,-2.65,11.7,-2.66,3.56,2.62,.83,0,0,16);
        s.legs[0].tilt(3,2.45,4.66,0,1.25,8.8,4.69,-16,0,-7);
        s.legs[0].tilt(6,3.12,4.36,0,.48,4.8,.82,-16,0,-7);
        s.legs[1].tilt(4,.59,5.69,-2.54,3.85,1.43,1.22,0,0,-22);
        for (Bone f:s.feet) {
            f.tilt(4,.45,8.89,-.22,4.63,1.48,5.5,0,0,-14);
            f.tilt(2,.39,10.65,2.9,3.48,2.78,1.5,-21,0,0);
            f.box(7,.41,11.61,3.29,2.62,.45,1.38);
        }
    }

    private static void astral(Suit s) {
        Bone h=s.head, b=s.chest;
        h.tilt(5,0,-8.85,.76,1.76,2,9.72,-12,0,0);
        h.tilt(6,0,-6.07,-4.95,1.09,4.45,1.46,-12,0,0);
        h.tilt(7,0,-6.58,-5.76,1.46,1.46,.56,0,0,45);
        h.box(7,0,-3.65,-4.89,2.43,.57,.52);
        for (int i:SIDES) {
            h.tilt(3,i*4.72,-5,1.77,1.92,2.79,8.3,25,i*9,0);
            h.tilt(6,i*4.66,-4.13,-3.16,1.12,1.33,4.48,25,i*9,0);
            b.tilt(4,i*2.72,3,-3.03,5.43,2.2,1.48,0,0,-i*31);
            b.tilt(6,i*2.32,4.45,-3.82,4.68,.58,.52,0,0,-i*31);
            b.tilt(4,i*2.71,5.18,3.48,2.69,9.94,2.39,8,0,i*27);
            b.tilt(6,i*3.11,4.47,4.84,.73,7.84,.6,8,0,i*27);
        }
        b.tilt(7,0,4.5,-4.12,2.2,2.2,.97,0,0,45);
        b.box(2,0,5.12,3.22,1.72,10.62,1.67);
        for (int j=0;j<3;j++) b.tilt(7,0,2.5+j*2.52,4.17,1.1,1.1,.59,0,0,45);
        for (Bone a:s.arms) {
            a.tilt(3,2.25,-.5,1,4.68,3.17,7.24,19,13,-11);
            a.tilt(5,3.69,-1.85,2.24,2.23,2.36,8.37,24,16,-11);
            a.tilt(6,4.26,-2.95,3.53,.89,.85,7.96,24,16,-11);
            a.tilt(7,2.5,.16,-2.95,1.35,1.35,.76,0,0,45);
        }
        for (Bone l:s.legs) {
            l.tilt(3,2.15,4.2,.76,1.57,6.5,3.23,12,0,11);
            l.tilt(6,.6,4.55,-2.52,.93,5.27,.87,0,0,26);
            l.tilt(7,.18,5.04,-3.04,1.4,1.4,.61,0,0,45);
        }
        for (Bone f:s.feet) {
            f.tilt(4,2.36,9.64,1.29,1.45,2.14,6.57,33,9,0);
            f.tilt(6,2.7,9.12,2.06,.63,.92,7.43,33,9,0);
            f.tilt(5,.42,10.38,-2.58,3.33,1.46,2.27,24,0,0);
        }
    }

    private static void interplanetary(Suit s) {
        Bone h=s.head, b=s.chest;
        h.box(2,0,-5,-4.94,10.42,4.53,1.14);
        h.box(8,0,-5,-5.55,9.26,3.36,.76);
        h.box(7,0,-5.97,-5.99,8.96,.65,.38);
        h.box(9,-2.67,-5.13,-6,1.88,.81,.36);
        h.tilt(5,0,-7.6,-4.2,11.25,1.26,5.18,9,0,0);
        h.box(2,0,-1.82,-4.69,4.66,2.21,1.95);
        h.box(4,0,-1.78,-5.75,2.54,1.05,.58);
        for (int i:SIDES) {
            h.box(3,i*4.75,-4.56,-.45,1.38,5.62,4.41);
            h.box(5,i*5.37,-4.3,-.34,.9,3.55,2.2);
            b.box(2,i*2.47,4.88,-3,3.42,6.7,1.93);
            b.box(5,i*2.47,4.12,-4.01,2.79,4.21,.68);
            b.box(i<0?7:9,i*2.47,6.96,-4.08,2.24,.82,.48);
            b.box(4,i*3.66,5.54,4.41,1.68,8.52,3.93);
            b.box(6,i*3.66,2.22,4.41,1.84,1.15,4.12);
        }
        b.box(1,0,5.88,4.2,7,9.77,3.43);
        b.box(2,0,5.99,5.98,5.35,7.47,1.13);
        b.box(7,0,4.25,6.62,3.22,.79,.34);
        for (double x:new double[]{-1.32,0,1.32}) b.box(1,x,6.34,6.58,.64,1.8,.31);
        b.box(3,0,8.65,6.59,4.63,1.95,.55);
        for (Bone a:s.arms) {
            a.box(4,2,-.55,0,4.22,4.14,5.88);
            a.box(2,2,-1.91,0,4.81,1.32,6.4);
            a.box(7,4.28,.19,0,.69,1.36,3.22);
            a.box(3,1.23,6.44,0,5.35,2.95,5.55);
        }
        s.waist.box(2,0,11,-2.59,7.8,1.84,1.06);
        for (Bone l:s.legs) {
            l.box(3,2.63,2.61,.21,1.95,4.28,3.69);
            l.box(5,3.47,1.65,.21,.72,1.75,3.9);
            l.box(2,.43,6.07,-2.63,3.93,2.71,1.57);
        }
        for (Bone f:s.feet) {
            f.box(2,.39,11.71,-.58,4.56,1.45,6.32);
            f.box(3,.48,10.59,-2.91,4.18,1.45,2.44);
            f.box(6,2.65,9.18,-.45,1.02,1.3,4.31);
        }
    }

    private static void ascension(Suit s) {
        Bone h=s.head, b=s.chest;
        h.box(1,0,-4.12,-4.89,9.8,2.34,1.02);
        h.box(7,0,-4.28,-5.51,7.6,.67,.48);
        h.tilt(5,0,-6.68,-4.99,2.46,2.46,1.43,0,0,45);
        h.tilt(9,0,-6.68,-5.82,1.2,1.2,.56,0,0,45);
        for (int i:SIDES) {
            h.tilt(8,i*3.91,-6.98,0,2.25,3.23,9.59,0,0,-i*18);
            h.tilt(5,i*4.74,-6.67,1.39,.67,3.53,8.15,0,0,-i*18);
            h.tilt(9,i*3.28,-2,-4.82,2.62,2.58,1.41,0,0,-i*26);
            b.tilt(8,i*3.35,3.03,-3.37,2.42,6.8,1.83,0,0,i*22);
            b.tilt(9,i*2.45,7.65,-3.12,2.01,4.75,1.43,0,0,i*42);
            b.box(8,i*2.74,4.82,3.74,2.79,8.76,2.45);
            b.box(5,i*2.74,4.52,5.06,.8,7.32,.57);
            b.tilt(9,i*1.65,8.74,3.79,1.65,4.6,2.02,0,0,i*38);
        }
        b.tilt(1,0,4.47,-4.06,4.84,4.84,1.38,0,0,45);
        b.tilt(5,0,4.47,-4.79,3.76,3.76,.98,0,0,45);
        b.tilt(7,0,4.47,-5.33,2.46,2.46,.67,0,0,45);
        b.tilt(9,0,4.47,-5.7,1.26,1.26,.42,0,0,45);
        b.tilt(7,0,4.5,4.09,2.76,2.76,1.24,0,0,45);
        for (Bone a:s.arms) {
            a.tilt(8,2.43,-1.25,0,4.92,3.27,6.22,0,0,14);
            a.tilt(9,3.19,-2.41,0,4.2,1.21,6.47,0,0,14);
            a.tilt(5,4.66,.41,0,1.13,2.65,5.33,0,0,14);
            a.box(1,1.41,5.88,0,5.46,4.5,5.66);
            a.tilt(8,2.91,5.87,-1.75,2.96,4.33,2.84,0,0,11);
            a.box(5,1.37,7.67,0,5.82,.82,5.96);
        }
        s.waist.tilt(5,0,11.11,-3.05,1.94,1.94,1.21,0,0,45);
        for (Bone l:s.legs) {
            l.tilt(8,2.06,3.03,0,2.11,5.5,4.62,0,0,12);
            l.tilt(5,.43,5.7,-2.6,3.21,3.21,1.4,0,0,45);
            l.tilt(9,.43,5.7,-3.42,2.21,2.21,.76,0,0,45);
        }
        for (Bone f:s.feet) {
            f.tilt(8,.47,9.26,-2.55,4.03,3.89,1.74,-12,0,0);
            f.box(5,.44,11.55,-.58,4.57,1.08,6.77);
            f.box(9,.4,10.65,-3.18,4.2,1.08,1.51);
            f.box(7,2.49,9.36,1.16,.89,2.53,1.29);
        }
    }
}
