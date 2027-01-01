package br.ascension.core.compat;

import br.ascension.core.Heartbeat;
import java.util.*;
import java.util.jar.JarFile;
import it.unimi.dsi.fastutil.objects.ObjectArraySet;
import org.objectweb.asm.ClassReader;
import org.objectweb.asm.tree.*;
import static org.objectweb.asm.Opcodes.*;

/** Run with -ea against the locked Replication jar and NeoForge libraries. */
public final class CompatibilityCheck {
    public static void main(String[] args) throws Exception {
        var calculation = new ClassNode();
        try (var jar = new JarFile(args[0])) {
            var entry = jar.getJarEntry("com/buuz135/replication/calculation/ReplicationCalculation$CalculationReference.class");
            new ClassReader(jar.getInputStream(entry)).accept(calculation, 0);
        }
        assert PackCompatibility.paths(calculation);
        assert !PackCompatibility.paths(calculation);
        assert !PackCompatibility.paths(new ClassNode());
        for (int depth=0; depth<=50; depth++) {
            Set<String> original = new HashSet<>();
            for (int i=0; i<depth; i++) original.add("recipe-"+i);
            Set<String> first = new ObjectArraySet<>(original);
            Set<String> sibling = new ObjectArraySet<>(original);
            assert first.equals(original) && first.add("new");
            assert !first.add("new") && first.contains("new") && first.size()==depth+1;
            assert sibling.equals(original) && !original.contains("new");
        }
        assert Heartbeat.interval(120000,false)==15000;
        assert Heartbeat.interval(120000,true)==120000;
        assert Heartbeat.interval(10000,false)==10000;
        var listener = new ClassNode();
        listener.name = "Listener";
        listener.fields.add(new FieldNode(ACC_PRIVATE,"keepAlivePending","Z",null,null));
        var method = new MethodNode(ACC_PROTECTED,"keepConnectionAlive","()V",null,null);
        listener.methods.add(method);
        var call = new MethodInsnNode(INVOKEVIRTUAL,listener.name,"constant$test$packetfixer$tick$1","(J)J",false);
        method.instructions.add(call);
        assert !PackCompatibility.heartbeat(listener);
        method.instructions.add(new InsnNode(LCMP));
        assert PackCompatibility.heartbeat(listener);
        assert !PackCompatibility.heartbeat(listener);
        assert call.getNext().getNext() instanceof FieldInsnNode field && field.name.equals("keepAlivePending");
        System.out.println("F22 compatibility paths and heartbeat OK");
    }
}
