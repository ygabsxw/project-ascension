package br.ascension.core.compat;

import java.util.List;
import java.util.Set;
import net.neoforged.fml.loading.LoadingModList;
import org.objectweb.asm.tree.*;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.extensibility.IMixinConfigPlugin;
import org.spongepowered.asm.mixin.extensibility.IMixinInfo;

import static org.objectweb.asm.Opcodes.*;

// Marker mixins keep both rewrites scoped to the two target classes. We need the
// final bytecode here: the keepalive constant itself belongs to another mixin.
@Pseudo
@Mixin(targets="com.buuz135.replication.calculation.ReplicationCalculation$CalculationReference", remap=false)
abstract class ReplicationPathMixin {}

@Mixin(value=net.minecraft.server.network.ServerCommonPacketListenerImpl.class, priority=800, remap=false)
abstract class HeartbeatMixin {}

public final class PackCompatibility implements IMixinConfigPlugin {
    private static final System.Logger LOG = System.getLogger("AscensionCompat");

    private boolean installed(String name, String version) {
        return LoadingModList.get().getMods().stream()
            .anyMatch(m -> name.equals(m.getModId()) && version.equals(m.getVersion().toString()));
    }

    @Override public boolean shouldApplyMixin(String target, String mixin) {
        if (Boolean.getBoolean("ascensioncore.disableCompat")
                || !installed("neoforge","21.1.269") || !installed("minecraft","1.21.1")) return false;
        return switch (mixin.substring(mixin.lastIndexOf('.')+1)) {
            case "CopycatsVisibilityMixin" -> installed("copycats","3.0.11+mc.1.21.1-neoforge");
            case "FlightTooltipMixin" -> installed("create_flight_control","0.9.1");
            case "ReplicationPathMixin" -> Boolean.getBoolean("ascensioncore.experimentalReplicationPaths")
                && installed("replication","1.21.1-1.2.8");
            case "HeartbeatMixin" -> installed("packetfixer","3.3.1");
            default -> false;
        };
    }

    @Override public void postApply(String target, ClassNode node, String mixin, IMixinInfo info) {
        boolean applied;
        if (mixin.endsWith(".ReplicationPathMixin")) applied = paths(node);
        else if (mixin.endsWith(".HeartbeatMixin")) applied = heartbeat(node);
        else return;
        LOG.log(applied ? System.Logger.Level.INFO : System.Logger.Level.WARNING,
            "AscensionCompat {0} {1}", target, applied ? "applied" : "skipped (unexpected bytecode)");
    }

    // These two Sets contain the short, independent recipe and item paths of
    // one recursive branch. Only add/contains/size are observed. Never change
    // the iteration order of the separate set of alternative recipes.
    static boolean paths(ClassNode node) {
        for (MethodNode m : node.methods) {
            if (!m.name.equals("resolve") || !m.desc.equals(
                    "(ILjava/util/Set;Ljava/util/Set;Z)Lcom/buuz135/replication/calculation/MatterCompound;")) continue;
            var code = java.util.Arrays.stream(m.instructions.toArray())
                .filter(n -> n.getOpcode() >= 0).toArray(AbstractInsnNode[]::new);
            for (int i=0; i+17<code.length; i++) {
                if (!copy(code,i,2,11) || !copy(code,i+5,3,12)
                        || !load(code[i+10],10) || code[i+11].getOpcode()!=ILOAD
                        || code[i+12].getOpcode()!=ICONST_1 || code[i+13].getOpcode()!=IADD
                        || !load(code[i+14],11) || !load(code[i+15],12) || code[i+16].getOpcode()!=ILOAD
                        || !(code[i+17] instanceof MethodInsnNode call) || call.getOpcode()!=INVOKESTATIC
                        || !call.owner.equals("com/buuz135/replication/calculation/ReplicationCalculation")
                        || !call.name.equals("getMatterCompound")
                        || !call.desc.equals("(Lnet/minecraft/world/item/crafting/Ingredient;ILjava/util/Set;Ljava/util/Set;Z)Lcom/buuz135/replication/calculation/MatterCompound;")) continue;
                for (int pos : new int[]{i,i+5}) {
                    var alloc = (TypeInsnNode) code[pos];
                    var init = (MethodInsnNode) code[pos+3];
                    alloc.desc = init.owner = "it/unimi/dsi/fastutil/objects/ObjectArraySet";
                    init.desc = "(Ljava/util/Set;)V";
                }
                return true;
            }
        }
        return false;
    }

    private static boolean load(AbstractInsnNode insn, int slot) {
        return insn instanceof VarInsnNode v && v.getOpcode()==ALOAD && v.var==slot;
    }

    private static boolean copy(AbstractInsnNode[] code, int i, int source, int dest) {
        return code[i] instanceof TypeInsnNode alloc && alloc.getOpcode()==NEW
            && alloc.desc.equals("java/util/HashSet") && code[i+1].getOpcode()==DUP
            && load(code[i+2],source) && code[i+3] instanceof MethodInsnNode init
            && init.getOpcode()==INVOKESPECIAL && init.owner.equals(alloc.desc)
            && init.name.equals("<init>") && init.desc.equals("(Ljava/util/Collection;)V")
            && code[i+4] instanceof VarInsnNode store && store.getOpcode()==ASTORE && store.var==dest;
    }

    static boolean heartbeat(ClassNode node) {
        if (node.fields.stream().noneMatch(f -> f.name.equals("keepAlivePending") && f.desc.equals("Z"))) return false;
        for (MethodNode m : node.methods) {
            if (!m.name.equals("keepConnectionAlive") || !m.desc.equals("()V")) continue;
            for (var insn : m.instructions) {
                if (!(insn instanceof MethodInsnNode hook) || !hook.owner.equals(node.name)
                        || !hook.name.endsWith("packetfixer$tick$1") || !hook.desc.equals("(J)J")
                        || hook.getNext()==null || hook.getNext().getOpcode()!=LCMP) continue;
                var extra = new InsnList();
                extra.add(new VarInsnNode(ALOAD,0));
                extra.add(new FieldInsnNode(GETFIELD,node.name,"keepAlivePending","Z"));
                extra.add(new MethodInsnNode(INVOKESTATIC,"br/ascension/core/Heartbeat","interval","(JZ)J",false));
                m.instructions.insert(hook,extra);
                m.maxStack++;
                return true;
            }
        }
        return false;
    }

    @Override public void onLoad(String pkg) {}
    @Override public String getRefMapperConfig() { return null; }
    @Override public void acceptTargets(Set<String> mine, Set<String> others) {}
    @Override public List<String> getMixins() { return List.of(); }
    @Override public void preApply(String target, ClassNode node, String mixin, IMixinInfo info) {}
}
