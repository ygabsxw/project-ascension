package ascension.portas;

import com.mojang.authlib.GameProfile;
import dev.ftb.mods.ftbchunks.api.ClaimedChunk;
import dev.ftb.mods.ftbchunks.data.ClaimedChunkManagerImpl;
import dev.ftb.mods.ftblibrary.math.ChunkDimPos;
import dev.ftb.mods.ftbteams.api.FTBTeamsAPI;
import dev.ftb.mods.ftbteams.api.Team;
import io.netty.channel.embedded.EmbeddedChannel;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import java.util.function.BooleanSupplier;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.UUIDUtil;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.Connection;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.network.protocol.common.ClientboundKeepAlivePacket;
import net.minecraft.network.protocol.common.ServerboundKeepAlivePacket;
import net.minecraft.network.protocol.game.*;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.projectile.ThrownEnderpearl;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoorHingeSide;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.registration.NetworkRegistry;

/** Portas metálicas: quatro jogadores simulados mandam os mesmos pacotes que o cliente manda ao clicar. Só para servidor descartável. */
@Mod("ascension_portas_teste")
public class Portas {
   record Sim(ServerPlayer p, Connection c, EmbeddedChannel canal) {}
   record Passo(int espera, int limite, BooleanSupplier pronto, String nome, Runnable acao) {}

   final Map<String, Sim> sims = new LinkedHashMap<>();
   final Map<String, List<String>> sons = new HashMap<>();
   final ArrayDeque<Passo> fila = new ArrayDeque<>();
   List<String> ids = List.of();
   int espera, total, falhas, seq;
   long desde;
   MinecraftServer server;
   ServerLevel mundo;
   BlockPos lab, longe;

   public Portas() {
      NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(Commands.literal("ascension_portas").requires(s -> s.hasPermission(4))
         .then(Commands.literal("tudo").executes(c -> comeca(c.getSource().getServer(), true)))
         .then(Commands.literal("recarga").executes(c -> comeca(c.getSource().getServer(), false)))));
      NeoForge.EVENT_BUS.addListener((ServerTickEvent.Post e) -> tick());
   }

   // ------------------------------------------------------------ jogador simulado
   void entra(String nome) {
      GameProfile perfil = new GameProfile(UUIDUtil.createOfflinePlayerUUID(nome), nome);
      CommonListenerCookie cookie = CommonListenerCookie.createInitial(perfil, false);
      ServerPlayer p = new ServerPlayer(server, mundo, perfil, cookie.clientInformation());
      Connection c = new Connection(PacketFlow.SERVERBOUND);
      EmbeddedChannel canal = new EmbeddedChannel(c);
      NetworkRegistry.configureMockConnection(c);
      server.getPlayerList().placeNewPlayer(c, p, cookie);
      p.setInvulnerable(true); p.setNoGravity(true); sims.put(nome, new Sim(p, c, canal)); sons.put(nome, new ArrayList<>());
   }
   void sai(String nome) {
      Sim s = sims.remove(nome);
      s.p.connection.onDisconnect(new net.minecraft.network.DisconnectionDetails(Component.literal("fim do teste"))); s.canal.close();
   }
   ServerPlayer j(String n) { return sims.get(n).p; }

   /** Lê o que o servidor mandou: responde ao teleporte e ao keep-alive, e guarda os sons de porta. */
   void escuta(String n) {
      Sim s = sims.get(n);
      for (Object o; (o = s.canal.readOutbound()) != null; ) trata(n, s, o);
   }
   void trata(String n, Sim s, Object o) {
      if (o instanceof ClientboundBundlePacket b) for (Object x : b.subPackets()) trata(n, s, x);
      else if (o instanceof ClientboundKeepAlivePacket k) s.p.connection.handleKeepAlive(new ServerboundKeepAlivePacket(k.getId()));
      else if (o instanceof ClientboundPlayerPositionPacket t) s.p.connection.handleAcceptTeleportPacket(new ServerboundAcceptTeleportationPacket(t.getId()));
      else if (o instanceof ClientboundSoundPacket q && q.getSound().value().getLocation().getPath().contains("door")) sons.get(n).add(q.getSound().value().getLocation().getPath());
   }

   void tick() {
      for (String n : List.copyOf(sims.keySet())) { escuta(n); sims.get(n).c.tick(); }
      if (fila.isEmpty() || --espera > 0 || System.currentTimeMillis() < desde) return;
      Passo p = fila.peek();
      if (p.pronto != null && System.currentTimeMillis() < desde + p.limite * 1000L) {
         try { if (!p.pronto.getAsBoolean()) return; } catch (RuntimeException e) { return; }
      }
      fila.poll();
      try { p.acao.run(); } catch (Throwable t) { vale(false, p.nome, "erro: " + t); t.printStackTrace(); }
      espera = fila.isEmpty() ? 0 : fila.peek().espera; desde = System.currentTimeMillis() + espera * 50L;
      if (fila.isEmpty()) System.out.println("PORTAS TERMINOU " + total + " checagens, " + falhas + " falhas");
   }
   /** Quatro ticks entre passos: é o intervalo do jogo entre dois cliques e passa da janela do script. */
   void passo(String nome, Runnable r) { fila.add(new Passo(4, 0, null, nome, r)); }
   void passo(int espera, String nome, Runnable r) { fila.add(new Passo(espera, 0, null, nome, r)); }
   void vale(boolean ok, String nome, Object d) {
      total++; if (!ok) falhas++;
      System.out.println("PORTAS " + (ok ? "OK" : "FALHA") + " | " + nome + " | " + String.valueOf(d).replace('\n', ' '));
   }
   void nota(String nome, Object d) { System.out.println("PORTAS INFO | " + nome + " | " + d); }

   // ------------------------------------------------------------ cliques iguais aos do cliente
   /** Fica a 1,5 bloco do alvo, na frente da porta, e já confirma o teleporte. */
   void perto(String n, ServerLevel w, BlockPos p, Direction frente) {
      j(n).teleportTo(w, p.getX() + .5 + frente.getStepX() * 1.5, p.getY(), p.getZ() + .5 + frente.getStepZ() * 1.5, 0, 0); escuta(n);
   }
   BlockHitResult mira(BlockPos p, Direction face) { return new BlockHitResult(Vec3.atCenterOf(p).add(face.getStepX() * .4, 0, face.getStepZ() * .4), face, p, false); }
   void bloco(String n, InteractionHand m, BlockPos p, Direction face) { j(n).connection.handleUseItemOn(new ServerboundUseItemOnPacket(m, mira(p, face), ++seq)); }
   void item(String n, InteractionHand m) { j(n).connection.handleUseItem(new ServerboundUseItemPacket(m, ++seq, 0, 60)); }
   void maos(String n, ItemStack a, ItemStack b) { j(n).setItemInHand(InteractionHand.MAIN_HAND, a); j(n).setItemInHand(InteractionHand.OFF_HAND, b); }
   void vazias(String n) { maos(n, ItemStack.EMPTY, ItemStack.EMPTY); j(n).setShiftKeyDown(false); }
   /** O cliente acha que a porta de ferro não reage: manda a mão principal, o uso do item, a outra mão e o uso dela. */
   void cliqueInteiro(String n, BlockPos p, Direction face) {
      bloco(n, InteractionHand.MAIN_HAND, p, face); if (!j(n).getMainHandItem().isEmpty()) item(n, InteractionHand.MAIN_HAND);
      bloco(n, InteractionHand.OFF_HAND, p, face); if (!j(n).getOffhandItem().isEmpty()) item(n, InteractionHand.OFF_HAND);
   }

   // ------------------------------------------------------------ portas
   static Block bl(String id) { return BuiltInRegistries.BLOCK.get(ResourceLocation.parse(id)); }
   static String id(BlockState s) { return BuiltInRegistries.BLOCK.getKey(s.getBlock()).toString(); }
   int perolas() { return mundo.getEntitiesOfClass(ThrownEnderpearl.class, new AABB(lab).inflate(40)).size(); }
   void poe(ServerLevel w, BlockPos p, String id, Direction f, DoorHingeSide h) {
      BlockState s = bl(id).defaultBlockState().setValue(DoorBlock.FACING, f).setValue(DoorBlock.HINGE, h);
      w.setBlock(p, Blocks.AIR.defaultBlockState(), 18); w.setBlock(p.above(), Blocks.AIR.defaultBlockState(), 18);
      w.setBlock(p, s.setValue(DoorBlock.HALF, DoubleBlockHalf.LOWER), 18); w.setBlock(p.above(), s.setValue(DoorBlock.HALF, DoubleBlockHalf.UPPER), 18);
   }
   /** "aberta", "fechada" ou "torta" quando as metades não combinam. */
   String como(ServerLevel w, BlockPos p) {
      BlockState a = w.getBlockState(p), b = w.getBlockState(p.above());
      if (!(a.getBlock() instanceof DoorBlock) || a.getBlock() != b.getBlock() || a.getValue(DoorBlock.HALF) == b.getValue(DoorBlock.HALF) || a.getValue(DoorBlock.OPEN) != b.getValue(DoorBlock.OPEN)) return "torta";
      return a.getValue(DoorBlock.OPEN) ? "aberta" : "fechada";
   }
   String dono(BlockPos p) {
      ClaimedChunk c = ClaimedChunkManagerImpl.getInstance().getChunk(new ChunkDimPos(mundo.dimension(), p.getX() >> 4, p.getZ() >> 4));
      return c == null ? "ninguém" : c.getTeamData().getTeam().getName().getString();
   }
   void cmd(String n, String t) { server.getCommands().performPrefixedCommand(j(n).createCommandSourceStack(), t); }
   Team equipe(String n) { return FTBTeamsAPI.api().getManager().getTeamForPlayerID(j(n).getUUID()).orElseThrow(); }
   void plataforma(BlockPos c) {
      for (BlockPos p : BlockPos.betweenClosed(c.offset(-7, 0, -7), c.offset(7, 0, 7))) mundo.setBlockAndUpdate(p, Blocks.STONE.defaultBlockState());
      for (BlockPos p : BlockPos.betweenClosed(c.offset(-7, 1, -7), c.offset(7, 4, 7))) mundo.setBlockAndUpdate(p, Blocks.AIR.defaultBlockState());
   }
   /** Porta de cada ID, espaçadas, com a frente para o norte. */
   BlockPos vaga(BlockPos c, int i) { return c.offset(-6 + 3 * i, 1, 0); }

   // ------------------------------------------------------------ roteiro
   int comeca(MinecraftServer s, boolean tudo) {
      server = s; mundo = s.overworld(); fila.clear(); total = falhas = 0; espera = 1; desde = 0;
      lab = new BlockPos(5608, 220, 2008); longe = lab.offset(64, 0, 0);
      try {
         ids = new ArrayList<>(); com.google.gson.JsonParser.parseString(Files.readString(Path.of("kubejs/config/ascension_portas.json"))).getAsJsonObject().getAsJsonArray("abrem_na_mao").forEach(x -> ids.add(x.getAsString()));
         if (tudo) { tipos(); construcoes(); }
      } catch (Exception e) { throw new RuntimeException(e); }
      // o roteiro carrega as duas áreas antes, em lotes: gerar chunk novo aqui dentro passa de 60 s e derruba o servidor
      if (tudo) laboratorio(); else recarga();
      return 1;
   }

   /** O que o jogo carregado diz de cada porta: abre na mão ou só com redstone. */
   void tipos() throws Exception {
      StringBuilder b = new StringBuilder("{\n"); int n = 0;
      for (Block x : BuiltInRegistries.BLOCK) if (x instanceof DoorBlock d) b.append(n++ == 0 ? "" : ",\n").append("\"").append(BuiltInRegistries.BLOCK.getKey(x)).append("\": ").append(d.type().canOpenByHand());
      Files.writeString(Path.of("portas-tipos.json"), b + "\n}\n"); nota("tipos de porta no registro", n);
      for (String i : ids) vale(bl(i) instanceof DoorBlock d && !d.type().canOpenByHand(), "na lista porque não abre na mão: " + i, "");
   }

   /** portas-reais.json: portas de construções já salvas; e áreas para procurar numa construção gerada agora. */
   void construcoes() throws Exception {
      for (var e : com.google.gson.JsonParser.parseString(Files.readString(Path.of("portas-reais.json"))).getAsJsonArray()) {
         var o = e.getAsJsonObject(); String id = o.get("id").getAsString(), onde = o.get("onde").getAsString();
         ServerLevel w = server.getLevel(ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(o.get("dim").getAsString())));
         BlockPos p = new BlockPos(o.get("x").getAsInt(), o.get("y").getAsInt(), o.get("z").getAsInt()); int raio = o.has("raio") ? o.get("raio").getAsInt() : -1;
         BlockPos[] q = {p}; String[] antes = {""}; Direction[] f = {Direction.NORTH};
         passo("achar " + id, () -> {
            if (sims.isEmpty()) for (String n : List.of("Port-A1", "Port-A2", "Port-B1", "Port-B2")) entra(n);
            if (raio >= 0) q[0] = procura(w, p, raio, id); else w.getChunk(p.getX() >> 4, p.getZ() >> 4);
            if (q[0] == null) return;
            f[0] = w.getBlockState(q[0]).getValue(DoorBlock.FACING); vazias("Port-B1"); perto("Port-B1", w, q[0], f[0]); });
         passo(20, "clicar " + id, () -> {
            String nome = onde + ": " + id;
            if (q[0] == null || !id(w.getBlockState(q[0])).equals(id)) { vale(false, nome, q[0] == null ? "nenhuma porta na área" : "no lugar há " + id(w.getBlockState(q[0]))); return; }
            antes[0] = como(w, q[0]); perto("Port-B1", w, q[0], f[0]); sons.get("Port-B1").clear(); bloco("Port-B1", InteractionHand.MAIN_HAND, q[0], f[0]); escuta("Port-B1"); });
         passo(id + " fecha", () -> {
            if (q[0] == null) return;
            String meio = como(w, q[0]); List<String> som = List.copyOf(sons.get("Port-B1")); bloco("Port-B1", InteractionHand.MAIN_HAND, q[0].above(), f[0]);
            String fim = como(w, q[0]);
            vale(antes[0].equals("fechada") && meio.equals("aberta") && fim.equals("fechada") && som.size() == 1, onde + ": " + id,
               w.dimension().location() + " " + q[0].toShortString() + ": " + antes[0] + ", clique embaixo " + meio + ", clique em cima " + fim + ", som " + som); });
      }
   }
   BlockPos procura(ServerLevel w, BlockPos c, int raio, String id) {
      Block alvo = bl(id);
      for (int a = -raio; a <= raio; a++) for (int b = -raio; b <= raio; b++) {
         LevelChunk k = w.getChunk((c.getX() >> 4) + a, (c.getZ() >> 4) + b);
         for (int i = 0; i < k.getSectionsCount(); i++) {
            LevelChunkSection s = k.getSection(i); if (s.hasOnlyAir() || !s.maybeHas(x -> x.is(alvo))) continue;
            for (int n = 0; n < 4096; n++) {
               BlockState x = s.getBlockState(n & 15, n >> 8, n >> 4 & 15);
               if (x.is(alvo) && x.getValue(DoorBlock.HALF) == DoubleBlockHalf.LOWER && !x.getValue(DoorBlock.OPEN)) return new BlockPos(k.getPos().getMinBlockX() + (n & 15), w.getMinBuildHeight() + i * 16 + (n >> 8), k.getPos().getMinBlockZ() + (n >> 4 & 15));
            }
         }
      }
      return null;
   }

   void laboratorio() {
      final Direction N = Direction.NORTH; final InteractionHand P = InteractionHand.MAIN_HAND;
      // quem volta ao servidor fica na posição salva e pode ocupar o lugar do bloco
      passo(40, "plataformas", () -> { for (String n : List.of("Port-A1", "Port-A2", "Port-B2")) perto(n, mundo, longe.above(), N); plataforma(lab); plataforma(longe); for (int i = 0; i < ids.size(); i++) poe(mundo, vaga(lab, i), ids.get(i), N, DoorHingeSide.LEFT); });

      // redstone, sozinha e misturada com o clique
      for (int i = 0; i < ids.size(); i++) {
         String id = ids.get(i); BlockPos p = vaga(lab, i), r = p.offset(0, 0, 1);
         passo("redstone " + id, () -> {
            vazias("Port-B1"); perto("Port-B1", mundo, p, N); String a = como(mundo, p);
            mundo.setBlockAndUpdate(r, Blocks.REDSTONE_BLOCK.defaultBlockState()); String b = como(mundo, p);
            mundo.setBlockAndUpdate(r, Blocks.AIR.defaultBlockState()); String c = como(mundo, p);
            bloco("Port-B1", P, p, N); String d = como(mundo, p);
            mundo.setBlockAndUpdate(r, Blocks.REDSTONE_BLOCK.defaultBlockState()); mundo.setBlockAndUpdate(r, Blocks.AIR.defaultBlockState()); String e = como(mundo, p);
            vale(List.of(a, b, c, d, e).equals(List.of("fechada", "aberta", "fechada", "aberta", "fechada")), "redstone: " + id, "início " + a + ", com sinal " + b + ", sem sinal " + c + ", clique " + d + ", sinal e corte " + e); });
      }

      passo("sinal constante", () -> { BlockPos p = vaga(lab, 4), r = p.offset(0, 0, 1); vazias("Port-B1"); perto("Port-B1", mundo, p, N); poe(mundo, p, ids.get(4), N, DoorHingeSide.LEFT);
         mundo.setBlockAndUpdate(r, Blocks.REDSTONE_BLOCK.defaultBlockState()); String a = como(mundo, p); bloco("Port-B1", P, p, N); String b = como(mundo, p);
         mundo.setBlockAndUpdate(r, Blocks.AIR.defaultBlockState()); String c = como(mundo, p); mundo.setBlockAndUpdate(r, Blocks.REDSTONE_BLOCK.defaultBlockState()); String d = como(mundo, p); mundo.setBlockAndUpdate(r, Blocks.AIR.defaultBlockState());
         vale(List.of(a, b, c, d).equals(List.of("aberta", "fechada", "fechada", "aberta")), "sinal constante: o clique fecha, igual à de madeira, e o próximo sinal volta a abrir", "com sinal " + a + ", clique " + b + ", sem sinal " + c + ", sinal de novo " + d); });

      // o que o jogador tem na mão
      BlockPos p = vaga(lab, 4), frente = p.relative(N);
      Runnable limpa = () -> { poe(mundo, p, ids.get(4), N, DoorHingeSide.LEFT); mundo.setBlockAndUpdate(frente, Blocks.AIR.defaultBlockState()); vazias("Port-B1");
         j("Port-B1").teleportTo(mundo, p.getX() + .5, p.getY(), p.getZ() - 2, 0, 0); escuta("Port-B1"); };
      passo("bloco na mão", () -> { limpa.run(); maos("Port-B1", new ItemStack(Items.DIRT, 5), ItemStack.EMPTY); cliqueInteiro("Port-B1", p, N);
         vale(como(mundo, p).equals("fechada") && mundo.getBlockState(frente).is(Blocks.DIRT) && j("Port-B1").getMainHandItem().getCount() == 4, "bloco na mão: coloca o bloco e a porta não mexe", como(mundo, p) + ", na frente " + id(mundo.getBlockState(frente))); });
      passo("agachado com bloco", () -> { limpa.run(); maos("Port-B1", new ItemStack(Items.DIRT, 5), ItemStack.EMPTY); j("Port-B1").setShiftKeyDown(true); cliqueInteiro("Port-B1", p, N);
         vale(como(mundo, p).equals("fechada") && mundo.getBlockState(frente).is(Blocks.DIRT), "agachado com bloco: coloca o bloco", como(mundo, p) + ", na frente " + id(mundo.getBlockState(frente))); });
      passo("agachado com bloco na outra mão", () -> { limpa.run(); maos("Port-B1", ItemStack.EMPTY, new ItemStack(Items.DIRT, 5)); j("Port-B1").setShiftKeyDown(true); cliqueInteiro("Port-B1", p, N);
         vale(como(mundo, p).equals("fechada") && mundo.getBlockState(frente).is(Blocks.DIRT), "agachado com bloco na outra mão: coloca o bloco", como(mundo, p) + ", na frente " + id(mundo.getBlockState(frente))); });
      passo("agachado de mãos vazias", () -> { limpa.run(); j("Port-B1").setShiftKeyDown(true); cliqueInteiro("Port-B1", p, N); vale(como(mundo, p).equals("aberta"), "agachado de mãos vazias: abre, como porta de madeira", como(mundo, p)); });
      passo("tocha na outra mão", () -> { limpa.run(); maos("Port-B1", ItemStack.EMPTY, new ItemStack(Items.DIRT, 5)); cliqueInteiro("Port-B1", p, N);
         vale(como(mundo, p).equals("aberta") && mundo.getBlockState(frente).isAir() && j("Port-B1").getOffhandItem().getCount() == 5, "bloco na outra mão: abre uma vez e não coloca nada", como(mundo, p) + ", na frente " + id(mundo.getBlockState(frente))); });
      passo("espada", () -> { limpa.run(); maos("Port-B1", new ItemStack(Items.IRON_SWORD), new ItemStack(Items.SHIELD)); cliqueInteiro("Port-B1", p, N);
         vale(como(mundo, p).equals("aberta") && !j("Port-B1").isUsingItem(), "espada e escudo: abre uma vez e não levanta o escudo", como(mundo, p)); });
      passo("pérola", () -> { limpa.run(); maos("Port-B1", new ItemStack(Items.ENDER_PEARL, 3), ItemStack.EMPTY); cliqueInteiro("Port-B1", p, N);
         vale(como(mundo, p).equals("aberta") && perolas() == 0 && j("Port-B1").getMainHandItem().getCount() == 3, "pérola na mão: abre e não arremessa", como(mundo, p) + ", " + perolas() + " pérolas no ar"); });
      passo("pérola no mesmo instante", () -> { limpa.run(); maos("Port-B1", new ItemStack(Items.ENDER_PEARL, 3), ItemStack.EMPTY); cliqueInteiro("Port-B1", p, N); item("Port-B1", P); int n = perolas();
         mundo.getEntitiesOfClass(ThrownEnderpearl.class, new AABB(lab).inflate(40)).forEach(e -> e.discard()); vale(como(mundo, p).equals("aberta") && n == 1, "um segundo uso, logo depois do clique na porta, funciona", n + " no ar"); });
      passo(30, "pérola", () -> { limpa.run(); maos("Port-B1", new ItemStack(Items.ENDER_PEARL, 3), ItemStack.EMPTY); cliqueInteiro("Port-B1", p, N); });
      passo("pérola depois", () -> { item("Port-B1", P); int n = perolas(); mundo.getEntitiesOfClass(ThrownEnderpearl.class, new AABB(lab).inflate(40)).forEach(e -> e.discard());
         vale(n == 1, "quatro ticks depois a pérola funciona (controle)", n + " no ar"); });
      passo(30, "balde", () -> { limpa.run(); maos("Port-B1", new ItemStack(Items.WATER_BUCKET), ItemStack.EMPTY); cliqueInteiro("Port-B1", p, N);
         vale(como(mundo, p).equals("aberta") && j("Port-B1").getMainHandItem().is(Items.WATER_BUCKET), "balde de água: abre e não derrama", como(mundo, p)); });
      passo("balde depois", () -> { item("Port-B1", P); boolean caiu = j("Port-B1").getMainHandItem().is(Items.BUCKET); for (BlockPos q : BlockPos.betweenClosed(lab.offset(-7, 1, -7), lab.offset(7, 3, 7))) if (mundo.getBlockState(q).is(Blocks.WATER)) mundo.setBlockAndUpdate(q, Blocks.AIR.defaultBlockState()); vale(caiu, "quatro ticks depois o balde derrama (controle)", j("Port-B1").getMainHandItem()); });
      passo("cinco cliques", () -> { limpa.run(); });
      for (int i = 0; i < 5; i++) passo("clique seguido", () -> cliqueInteiro("Port-B1", p, N));
      passo("cinco cliques lidos", () -> vale(como(mundo, p).equals("aberta"), "cinco cliques seguidos: cada um conta uma vez", como(mundo, p)));
      passo("espectador", () -> { limpa.run(); j("Port-B1").setGameMode(GameType.SPECTATOR); bloco("Port-B1", P, p, N); String e = como(mundo, p); j("Port-B1").setGameMode(GameType.SURVIVAL); vale(e.equals("fechada"), "espectador não abre", e); });

      // porta dupla: igual às de madeira?
      for (String id : List.of("minecraft:birch_door", ids.get(4))) {
         BlockPos a = lab.offset(-3, 1, 5), b = lab.offset(-2, 1, 5);
         passo("dupla " + id, () -> { vazias("Port-B1"); poe(mundo, a, id, N, DoorHingeSide.RIGHT); poe(mundo, b, id, N, DoorHingeSide.LEFT); perto("Port-B1", mundo, a, N); bloco("Port-B1", P, a, N);
            vale(como(mundo, a).equals("aberta") && como(mundo, b).equals("fechada"), "porta dupla, uma folha por clique: " + id, "clicada " + como(mundo, a) + ", vizinha " + como(mundo, b)); });
      }
      // fora da lista
      for (String id : List.of("minecraft:iron_door", "jurassicreborn:security_door", "createdeco:industrial_iron_door", "railways:white_sliding_locometal_door", "minecraft:birch_door")) {
         BlockPos a = lab.offset(3, 1, 5);
         passo("fora da lista " + id, () -> { vazias("Port-B1"); poe(mundo, a, id, N, DoorHingeSide.LEFT); perto("Port-B1", mundo, a, N); bloco("Port-B1", P, a, N); String c = como(mundo, a);
            boolean abre = !List.of("minecraft:iron_door", "jurassicreborn:security_door").contains(id);
            if (id.startsWith("jurassic")) nota("fora da lista: " + id, "clique deixa " + c); else vale(c.equals(abre ? "aberta" : "fechada"), "fora da lista, " + (abre ? "já abre sozinha: " : "continua trancada: ") + id, c); });
      }

      // proteção de terreno
      passo("equipes", () -> { for (String n : sims.keySet()) if (equipe(n).isPartyTeam()) cmd(n, "ftbteams party leave"); });
      passo(10, "criar", () -> { cmd("Port-A1", "ftbteams party create PortaA"); cmd("Port-B1", "ftbteams party create PortaB"); });
      passo(5, "convidar", () -> cmd("Port-A1", "ftbteams party invite Port-A2"));
      passo(5, "aceitar", () -> cmd("Port-A2", "ftbteams party join " + equipe("Port-A1").getShortName()));
      passo(5, "proteger", () -> { perto("Port-A1", mundo, lab.above(), N); cmd("Port-A1", "ftbchunks claim"); });
      passo(10, "dono", () -> { vale(dono(lab).equals("PortaA") && dono(longe).equals("ninguém") && equipe("Port-A2").getId().equals(equipe("Port-A1").getId()), "área protegida pela equipe A", dono(lab) + " e " + dono(longe)); });
      clica("Port-B1", false, "outra equipe: barrada em área protegida"); clica("Port-A1", true, "dono: abre na própria área"); clica("Port-A2", true, "membro: abre na área da equipe");
      passo("madeira", () -> { BlockPos a = lab.offset(3, 1, 5); poe(mundo, a, "minecraft:birch_door", N, DoorHingeSide.LEFT); perto("Port-B1", mundo, a, N); bloco("Port-B1", P, a, N); vale(como(mundo, a).equals("fechada"), "porta de madeira também é barrada (controle)", como(mundo, a)); });
      passo("aliança", () -> cmd("Port-A1", "ftbteams party allies add Port-B1"));
      passo(10, "aliança feita", () -> { });
      clica("Port-B1", true, "aliado: abre na área protegida"); clica("Port-B2", false, "quem não é aliado: barrado");
      passo("fim da aliança", () -> cmd("Port-A1", "ftbteams party allies remove Port-B1"));
      passo(10, "fim da aliança feito", () -> { });
      clica("Port-B1", false, "aliança desfeita: barrado de novo");
      passo("soltar", () -> { perto("Port-A1", mundo, lab.above(), N); cmd("Port-A1", "ftbchunks unclaim"); });
      passo(10, "solto", () -> { });
      clica("Port-B1", true, "área solta: abre de novo (controle)");
      passo("saída", () -> { for (String n : List.copyOf(sims.keySet())) sai(n); });
   }
   /** Um clique em cada ID, dentro do chunk do laboratório. */
   void clica(String n, boolean abre, String nome) {
      List<String> r = new ArrayList<>();
      for (int i = 0; i < ids.size(); i++) {
         int k = i;
         passo(nome, () -> { BlockPos p = vaga(lab, k); vazias(n); poe(mundo, p, ids.get(k), Direction.NORTH, DoorHingeSide.LEFT); perto(n, mundo, p, Direction.NORTH);
            bloco(n, InteractionHand.MAIN_HAND, p, Direction.NORTH); r.add(como(mundo, p)); if (!como(mundo, p).equals(abre ? "aberta" : "fechada")) r.add("<- " + ids.get(k));
            if (k == ids.size() - 1) vale(r.size() == ids.size() && r.stream().allMatch((abre ? "aberta" : "fechada")::equals), nome, r); });
      }
   }
   /** Depois do /reload o script não pode ficar registrado duas vezes: dois cliques em um deixariam a porta fechada. */
   void recarga() {
      passo(40, "entrada", () -> { entra("Port-B1"); plataforma(lab); });
      passo(10, "nada", () -> { });
      clica("Port-B1", true, "depois do /reload: um clique abre uma vez");
      passo("saída", () -> { for (String n : List.copyOf(sims.keySet())) sai(n); });
   }
}
