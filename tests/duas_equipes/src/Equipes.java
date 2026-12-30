package ascension.equipes;

import com.gabinx.chapters.api.ChaptersAPI;
import com.mojang.authlib.GameProfile;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import dev.ftb.mods.ftbchunks.api.ClaimedChunk;
import dev.ftb.mods.ftbchunks.data.ChunkTeamDataImpl;
import dev.ftb.mods.ftbchunks.data.ClaimedChunkManagerImpl;
import dev.ftb.mods.ftblibrary.math.ChunkDimPos;
import dev.ftb.mods.ftbquests.quest.Quest;
import dev.ftb.mods.ftbquests.quest.ServerQuestFile;
import dev.ftb.mods.ftbquests.quest.TeamData;
import dev.ftb.mods.ftbquests.quest.reward.Reward;
import dev.ftb.mods.ftbteams.api.FTBTeamsAPI;
import dev.ftb.mods.ftbteams.api.Team;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.*;
import java.util.function.BooleanSupplier;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.UUIDUtil;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.Connection;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.network.protocol.common.ClientboundKeepAlivePacket;
import net.minecraft.network.protocol.common.ServerboundKeepAlivePacket;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.neoforged.neoforge.network.registration.NetworkRegistry;

/** Quatro jogadores simulados dentro do servidor, pelo mesmo caminho do GameTest. Não há cliente, conta nem login. */
@Mod("ascension_equipes")
public class Equipes {
   static final long ERA1 = 0x4227D9E3711D1A0BL, ERA2 = 0x4390E860B37CD493L, TOCHAS = 0x29E28A50A0B1B95EL, ESTAGIO2 = 0x340C92D3B4388F59L;
   static final ResourceLocation E2 = ResourceLocation.parse("ascension:era_2"), E3 = ResourceLocation.parse("ascension:era_3");
   /** Lido na hora: na carga do mod o registro ainda está vazio. */
   static Item conjunto() { return BuiltInRegistries.ITEM.get(ResourceLocation.parse("ascension:mechanical_assembly")); }

   record Sim(ServerPlayer p, Connection c, EmbeddedChannel canal) {}
   record Passo(int espera, String nome, int limite, BooleanSupplier pronto, Runnable acao) {}

   final Map<String, Sim> sims = new LinkedHashMap<>();
   final ArrayDeque<Passo> fila = new ArrayDeque<>();
   int espera, falhas, total, bx, bz;
   long desde;
   MinecraftServer server;
   ServerLevel mundo;
   BlockPos alfa, beta, livre, bau;

   public Equipes() {
      NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> e.getDispatcher().register(Commands.literal("ascension_equipes")
         .requires(s -> s.hasPermission(4))
         .then(Commands.literal("primeira").then(Commands.argument("x", IntegerArgumentType.integer()).then(Commands.argument("z", IntegerArgumentType.integer()).executes(c -> {
            bx = IntegerArgumentType.getInteger(c, "x"); bz = IntegerArgumentType.getInteger(c, "z"); return comeca(c.getSource().getServer(), true); }))))
         .then(Commands.literal("reaberto").then(Commands.argument("x", IntegerArgumentType.integer()).then(Commands.argument("z", IntegerArgumentType.integer()).executes(c -> {
            bx = IntegerArgumentType.getInteger(c, "x"); bz = IntegerArgumentType.getInteger(c, "z"); return comeca(c.getSource().getServer(), false); }))))));
      NeoForge.EVENT_BUS.addListener((ServerTickEvent.Post e) -> tick());
   }

   // ------------------------------------------------------------ jogador simulado
   ServerPlayer entra(String nome) {
      GameProfile perfil = new GameProfile(UUIDUtil.createOfflinePlayerUUID(nome), nome);
      CommonListenerCookie cookie = CommonListenerCookie.createInitial(perfil, false);
      ServerPlayer p = new ServerPlayer(server, mundo, perfil, cookie.clientInformation());
      Connection c = new Connection(PacketFlow.SERVERBOUND);
      EmbeddedChannel canal = new EmbeddedChannel(c);
      NetworkRegistry.configureMockConnection(c);
      server.getPlayerList().placeNewPlayer(c, p, cookie);
      p.setInvulnerable(true);
      sims.put(nome, new Sim(p, c, canal));
      return p;
   }

   void sai(String nome) {
      Sim s = sims.remove(nome);
      s.p.connection.onDisconnect(new net.minecraft.network.DisconnectionDetails(Component.literal("fim do teste")));
      s.canal.close();
   }

   ServerPlayer j(String nome) { return sims.get(nome).p; }

   void tick() {
      for (Sim s : List.copyOf(sims.values())) {
         for (Object o; (o = s.canal.readOutbound()) != null; )
            if (o instanceof ClientboundKeepAlivePacket k) s.p.connection.handleKeepAlive(new ServerboundKeepAlivePacket(k.getId()));
         s.c.tick();
      }
      // a detecção de itens do FTB Quests usa o relógio; espera os ticks e o tempo real
      if (fila.isEmpty() || --espera > 0 || System.currentTimeMillis() < desde) return;
      Passo p = fila.peek();
      // passo com condição: espera até ela valer ou até o limite, e a checagem do passo decide
      if (p.pronto != null && System.currentTimeMillis() < desde + p.limite * 1000L) {
         try { if (!p.pronto.getAsBoolean()) return; } catch (RuntimeException e) { return; }
      }
      fila.poll();
      try { p.acao.run(); } catch (Throwable t) { vale(false, p.nome, "erro: " + t); t.printStackTrace(); }
      espera = fila.isEmpty() ? 0 : fila.peek().espera; desde = System.currentTimeMillis() + espera * 50L;
      if (fila.isEmpty()) System.out.println("EQUIPES TERMINOU " + total + " checagens, " + falhas + " falhas");
   }

   void passo(int espera, String nome, Runnable r) { fila.add(new Passo(espera, nome, 0, null, r)); }
   void ate(int espera, int limite, String nome, BooleanSupplier pronto, Runnable r) { fila.add(new Passo(espera, nome, limite, pronto, r)); }
   /** O inventário só é lido quando o chunk do jogador está ativo. */
   boolean ativos() { return sims.values().stream().allMatch(s -> mundo.isPositionEntityTicking(s.p.blockPosition())); }
   void vale(boolean ok, String nome, Object detalhe) {
      total++; if (!ok) falhas++;
      System.out.println("EQUIPES " + (ok ? "OK" : "FALHA") + " | " + nome + " | " + String.valueOf(detalhe).replace('\n', ' '));
   }
   void nota(String nome, Object d) { System.out.println("EQUIPES INFO | " + nome + " | " + d); }

   // ------------------------------------------------------------ atalhos
   void cmd(String nome, String texto) { server.getCommands().performPrefixedCommand(j(nome).createCommandSourceStack(), texto); }
   Team equipe(String nome) { return FTBTeamsAPI.api().getManager().getTeamForPlayerID(j(nome).getUUID()).orElseThrow(); }
   TeamData dados(String nome) { return ServerQuestFile.INSTANCE.getTeamData(j(nome)).orElseThrow(); }
   Quest quest(long id) { return (Quest) ServerQuestFile.INSTANCE.getBase(id); }
   Reward premio(long id) { return ServerQuestFile.INSTANCE.getReward(id); }
   boolean fez(String nome, long q) { return dados(nome).isCompleted(quest(q)); }
   boolean era(String nome, ResourceLocation e) { return ChaptersAPI.hasStage(j(nome), e); }
   int conta(String nome, Item i) { return j(nome).getInventory().countItem(i); }
   /** Igual ao pacote que o botão de resgatar manda. */
   void resgata(String nome, long r) { if (dados(nome).isCompleted(premio(r).getQuest())) dados(nome).claimReward(j(nome), premio(r), true); }
   String dono(BlockPos p) {
      ClaimedChunk c = ClaimedChunkManagerImpl.getInstance().getChunk(new ChunkDimPos(mundo.dimension(), p.getX() >> 4, p.getZ() >> 4));
      return c == null ? "ninguém" : c.getTeamData().getTeam().getName().getString();
   }
   void vai(String nome, BlockPos p) { j(nome).teleportTo(mundo, p.getX() + .5, p.getY() + 1, p.getZ() + .5, 0, 90); }
   BlockHitResult topo(BlockPos p) { return new BlockHitResult(Vec3.atCenterOf(p).add(0, .5, 0), Direction.UP, p, false); }
   void usa(String nome, BlockPos p, ItemStack item) {
      ServerPlayer s = j(nome); s.closeContainer(); s.setItemInHand(InteractionHand.MAIN_HAND, item);
      s.gameMode.useItemOn(s, mundo, s.getMainHandItem(), InteractionHand.MAIN_HAND, topo(p));
      s.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
   }
   boolean abre(String nome, BlockPos p) { usa(nome, p, ItemStack.EMPTY); return j(nome).containerMenu != j(nome).inventoryMenu; }
   boolean quebra(String nome, BlockPos p) {
      mundo.setBlockAndUpdate(p, Blocks.STONE.defaultBlockState()); j(nome).gameMode.destroyBlock(p); return mundo.getBlockState(p).isAir();
   }
   boolean coloca(String nome, BlockPos chao) {
      BlockPos a = chao.above(); mundo.setBlockAndUpdate(a, Blocks.AIR.defaultBlockState()); usa(nome, chao, new ItemStack(Items.DIRT));
      boolean ok = mundo.getBlockState(a).is(Blocks.DIRT); mundo.setBlockAndUpdate(a, Blocks.AIR.defaultBlockState()); return ok;
   }
   boolean lava(String nome, BlockPos chao) {
      vai(nome, chao); ServerPlayer s = j(nome); s.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.LAVA_BUCKET));
      s.gameMode.useItem(s, mundo, s.getMainHandItem(), InteractionHand.MAIN_HAND);
      s.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY); boolean achou = false;
      for (BlockPos q : BlockPos.betweenClosed(chao.offset(-1, 0, -1), chao.offset(1, 2, 1)))
         if (mundo.getBlockState(q).is(Blocks.LAVA)) { achou = true; mundo.setBlockAndUpdate(q, Blocks.AIR.defaultBlockState()); }
      return achou;
   }
   List<Slot> doBau(String nome) { return j(nome).containerMenu.slots.stream().filter(s -> s.container != j(nome).getInventory()).toList(); }
   String conteudo(String nome) {
      return String.join(", ", doBau(nome).stream().filter(Slot::hasItem).map(s -> s.getItem().getCount() + "x " + BuiltInRegistries.ITEM.getKey(s.getItem().getItem())).toList());
   }
   void esvazia(String nome) {
      ServerPlayer s = j(nome);
      for (Slot q : doBau(nome)) if (q.hasItem()) { s.containerMenu.clicked(q.index, 0, ClickType.QUICK_MOVE, s); if (q.hasItem()) { q.set(ItemStack.EMPTY); } }
      s.containerMenu.broadcastChanges();
   }
   /** Baú do Lootr com loot do pack, de estrutura gerada de forma natural, o mais perto do ponto do /locate. */
   void achaBau() {
      int comuns = procura();
      vale(bau != null && comuns == 0, "baús naturais do pack viram baús do Lootr", bau == null ? "nenhum achado; sem converter: " + comuns
         : BuiltInRegistries.BLOCK.getKey(mundo.getBlockState(bau).getBlock()) + " em " + bau.toShortString() + "; sem converter: " + comuns);
   }
   /** Só até 3 chunks: o Lootr converte quando os vizinhos até 2 chunks estão carregados, e a área carregada tem 5. Devolve os não convertidos. */
   int procura() {
      BlockPos alvo = new BlockPos(bx, 80, bz); int comuns = 0; bau = null;
      for (int a = -3; a <= 3; a++) for (int b = -3; b <= 3; b++)
         for (BlockEntity e : mundo.getChunk((bx >> 4) + a, (bz >> 4) + b).getBlockEntities().values()) {
            if (!e.saveWithoutMetadata(mundo.registryAccess()).toString().contains("ascension:chests/")) continue;
            String id = BuiltInRegistries.BLOCK.getKey(mundo.getBlockState(e.getBlockPos()).getBlock()).toString();
            if (!id.startsWith("lootr:")) comuns++;
            else if ((id.contains("chest") || id.contains("barrel")) && !mundo.getBlockState(e.getBlockPos().above()).isRedstoneConductor(mundo, e.getBlockPos().above())
               && (bau == null || e.getBlockPos().distSqr(alvo) < bau.distSqr(alvo))) bau = e.getBlockPos();
         }
      return comuns;
   }
   void plataforma(BlockPos c) {
      for (BlockPos p : BlockPos.betweenClosed(c.offset(-6, 0, -6), c.offset(6, 0, 6))) mundo.setBlockAndUpdate(p, Blocks.STONE.defaultBlockState());
      for (BlockPos p : BlockPos.betweenClosed(c.offset(-6, 1, -6), c.offset(6, 4, 6))) mundo.setBlockAndUpdate(p, Blocks.AIR.defaultBlockState());
   }

   // ------------------------------------------------------------ roteiro
   int comeca(MinecraftServer s, boolean primeira) {
      server = s; mundo = s.overworld(); falhas = total = 0; fila.clear();
      BlockPos o = mundo.getSharedSpawnPos();
      BlockPos base = new BlockPos((o.getX() >> 4 << 4) + 8, 220, (o.getZ() >> 4 << 4) + 8);
      alfa = base; beta = base.offset(160, 0, 0); livre = base.offset(80, 0, 0); bau = null;
      // jogador simulado não puxa chunk como um cliente de verdade: sem isto o inventário da Beta só é lido quando a área acorda
      for (BlockPos q : List.of(alfa, beta, livre)) mundo.setChunkForced(q.getX() >> 4, q.getZ() >> 4, true);
      if (primeira) primeira(); else reaberto();
      espera = 1;
      return 1;
   }

   void primeira() {
      passo(1, "entrada", () -> { for (String n : List.of("Sim-A1", "Sim-A2", "Sim-B1", "Sim-B2")) entra(n);
         vale(server.getPlayerList().getPlayerCount() == 4, "4 jogadores simulados no servidor", server.getPlayerList().getPlayerCount()); });
      passo(40, "plataformas", () -> { plataforma(alfa); plataforma(beta); plataforma(livre);
         vai("Sim-A1", alfa); vai("Sim-A2", alfa.offset(1, 0, 0)); vai("Sim-B1", beta); vai("Sim-B2", beta.offset(1, 0, 0)); });

      // equipes
      ate(60, 180, "criar equipes", this::ativos, () -> { vale(ativos(), "área dos quatro jogadores ativa", ""); cmd("Sim-A1", "ftbteams party create Alfa"); cmd("Sim-B1", "ftbteams party create Beta"); });
      passo(5, "entrar sem convite", () -> { cmd("Sim-B2", "ftbteams party join " + equipe("Sim-A1").getShortName());
         vale(!equipe("Sim-B2").getId().equals(equipe("Sim-A1").getId()), "sem convite não entra na equipe", equipe("Sim-B2").getShortName()); });
      passo(5, "convites", () -> { cmd("Sim-A1", "ftbteams party invite Sim-A2"); cmd("Sim-B1", "ftbteams party invite Sim-B2"); });
      passo(5, "aceitar", () -> { cmd("Sim-A2", "ftbteams party join " + equipe("Sim-A1").getShortName()); cmd("Sim-B2", "ftbteams party join " + equipe("Sim-B1").getShortName()); });
      passo(5, "duas equipes", () -> {
         Team a = equipe("Sim-A1"), b = equipe("Sim-B1");
         vale(a.isPartyTeam() && b.isPartyTeam() && !a.getId().equals(b.getId()), "duas equipes diferentes", a.getShortName() + " e " + b.getShortName());
         vale(a.getMembers().equals(Set.of(j("Sim-A1").getUUID(), j("Sim-A2").getUUID())) && b.getMembers().equals(Set.of(j("Sim-B1").getUUID(), j("Sim-B2").getUUID())),
            "cada equipe com os seus dois membros", a.getMembers().size() + " e " + b.getMembers().size()); });

      // quests
      passo(5, "ponto de partida", () -> vale(!fez("Sim-A1", ERA1) && !fez("Sim-B1", ERA1) && !era("Sim-A1", E2) && !era("Sim-B1", E2), "começo sem progresso e sem Era II", ""));
      passo(5, "picareta", () -> j("Sim-A1").getInventory().add(new ItemStack(Items.IRON_PICKAXE)));
      ate(80, 20, "progresso separado", () -> fez("Sim-A2", ERA1) && era("Sim-A1", E2) && era("Sim-A2", E2), () -> {
         vale(fez("Sim-A1", ERA1) && fez("Sim-A2", ERA1), "Era I concluída para a Alfa inteira quando o A1 consegue a picareta", "");
         vale(!fez("Sim-B1", ERA1) && dados("Sim-B1").getRelativeProgress(quest(ERA1)) == 0, "a Beta continua com 0% na mesma quest", dados("Sim-B1").getRelativeProgress(quest(ERA1)) + "%");
         vale(era("Sim-A1", E2) && era("Sim-A2", E2), "Era II liberada para os dois da Alfa", "");
         vale(!era("Sim-B1", E2) && !era("Sim-B2", E2), "Era II continua fechada para a Beta", "");
         vale(!ChaptersAPI.isItemLocked(j("Sim-A2"), conjunto()) && ChaptersAPI.isItemLocked(j("Sim-B1"), conjunto()), "Conjunto Mecânico: liberado na Alfa, bloqueado na Beta", conjunto()); });
      passo(5, "recompensas", () -> {
         vale(dados("Sim-A1").isRewardClaimed(j("Sim-A1").getUUID(), premio(ESTAGIO2)) && dados("Sim-A2").isRewardClaimed(j("Sim-A2").getUUID(), premio(ESTAGIO2)),
            "recompensa de equipe (era) entregue uma vez e marcada para os dois", "");
         vale(!dados("Sim-B1").isRewardClaimed(j("Sim-B1").getUUID(), premio(ESTAGIO2)), "a recompensa da Alfa não conta para a Beta", "");
         resgata("Sim-A1", TOCHAS); resgata("Sim-A1", TOCHAS);
         vale(conta("Sim-A1", Items.TORCH) == 16, "recompensa individual: o A1 pede duas vezes e recebe uma", conta("Sim-A1", Items.TORCH) + " tochas");
         vale(conta("Sim-A2", Items.TORCH) == 0, "o resgate do A1 não consome o do A2", "");
         resgata("Sim-A2", TOCHAS); vale(conta("Sim-A2", Items.TORCH) == 16, "o A2 resgata a parte dele", conta("Sim-A2", Items.TORCH) + " tochas");
         resgata("Sim-B1", TOCHAS); vale(conta("Sim-B1", Items.TORCH) == 0, "a Beta não resgata quest que não fez", conta("Sim-B1", Items.TORCH) + " tochas"); });
      passo(5, "A2 sai", () -> sai("Sim-A2"));
      passo(20, "conjunto", () -> j("Sim-A1").getInventory().add(new ItemStack(conjunto())));
      ate(80, 20, "A2 volta", () -> fez("Sim-A1", ERA2) && era("Sim-A1", E3), () -> { vale(fez("Sim-A1", ERA2) && era("Sim-A1", E3), "Era II concluída com o A2 desconectado", ""); entra("Sim-A2"); });
      ate(40, 20, "A2 voltou", () -> fez("Sim-A2", ERA2) && era("Sim-A2", E3), () -> {
         vale(fez("Sim-A2", ERA2) && era("Sim-A2", E3), "o A2 volta e já está na Era III", "");
         vale(!fez("Sim-B1", ERA2) && !era("Sim-B1", E2) && !era("Sim-B1", E3), "a Beta segue na Era I", "");
         vai("Sim-A2", alfa.offset(1, 0, 0)); });
      passo(5, "Beta faz a sua", () -> j("Sim-B2").getInventory().add(new ItemStack(Items.IRON_PICKAXE)));
      ate(80, 20, "Beta fez", () -> fez("Sim-B1", ERA1) && era("Sim-B1", E2), () -> vale(fez("Sim-B1", ERA1) && era("Sim-B1", E2) && !era("Sim-B1", E3), "a Beta conclui a Era I sozinha e vai só para a Era II", "Era I " + fez("Sim-B1", ERA1) + ", Era II " + era("Sim-B1", E2) + ", Era III " + era("Sim-B1", E3)));

      // claims
      passo(5, "claims", () -> { cmd("Sim-A1", "ftbchunks claim"); cmd("Sim-B1", "ftbchunks claim"); });
      passo(10, "donos", () -> {
         vale(dono(alfa).equals("Alfa") && dono(beta).equals("Beta") && dono(livre).equals("ninguém"), "cada equipe com o seu chunk", dono(alfa) + ", " + dono(beta) + ", " + dono(livre));
         mundo.setBlockAndUpdate(alfa.offset(-2, 1, 0), Blocks.CHEST.defaultBlockState()); mundo.setBlockAndUpdate(livre.offset(-2, 1, 0), Blocks.CHEST.defaultBlockState());
         vai("Sim-B1", alfa.offset(3, 0, 0)); });
      passo(20, "Beta na área da Alfa", () -> {
         BlockPos x = alfa.offset(2, 1, 2), c = alfa.offset(-2, 1, 0), y = alfa.offset(-3, 0, 3);
         vale(!quebra("Sim-B1", x), "B1 não quebra bloco no claim da Alfa", "");
         vale(!coloca("Sim-B1", y), "B1 não coloca bloco no claim da Alfa", "");
         vale(!abre("Sim-B1", c), "B1 não abre baú no claim da Alfa", "");
         vale(!lava("Sim-B1", alfa.offset(3, 0, -3)), "B1 não despeja lava no claim da Alfa", "");
         vale(quebra("Sim-A2", x), "A2 quebra bloco no claim da própria equipe", ""); vale(coloca("Sim-A2", y), "A2 coloca bloco no claim da própria equipe", "");
         vale(abre("Sim-A2", c), "A2 abre baú no claim da própria equipe", ""); j("Sim-A2").closeContainer();
         cmd("Sim-B1", "ftbchunks claim"); vale(dono(alfa).equals("Alfa"), "B1 não toma o chunk da Alfa", dono(alfa));
         cmd("Sim-B1", "ftbchunks unclaim"); vale(dono(alfa).equals("Alfa"), "B1 não desfaz o claim da Alfa", dono(alfa)); });
      passo(5, "aliança", () -> cmd("Sim-A1", "ftbteams party allies add Sim-B1"));
      passo(10, "aliado", () -> {
         vale(abre("Sim-B1", alfa.offset(-2, 1, 0)), "depois de virar aliado, B1 abre o baú", ""); j("Sim-B1").closeContainer();
         vale(!abre("Sim-B2", alfa.offset(-2, 1, 0)), "B2, que não é aliado, continua barrado", "");
         cmd("Sim-A1", "ftbteams party allies remove Sim-B1"); });
      passo(10, "fim da aliança", () -> { vale(!abre("Sim-B1", alfa.offset(-2, 1, 0)), "sem a aliança, B1 volta a ser barrado", "");
         vai("Sim-B1", livre); vai("Sim-A1", beta.offset(2, 0, 0)); });
      passo(30, "controle", () -> {
         vale(quebra("Sim-B1", livre.offset(3, 1, 3)) && coloca("Sim-B1", livre.offset(-3, 0, 3)) && abre("Sim-B1", livre.offset(-2, 1, 0)), "fora de claim, B1 quebra, coloca e abre (controle)", "");
         j("Sim-B1").closeContainer();
         vale(lava("Sim-B1", livre.offset(3, 0, -3)), "fora de claim, B1 despeja lava (controle)", "");
         vale(!quebra("Sim-A1", beta.offset(2, 1, 2)), "o contrário também vale: A1 não quebra no claim da Beta", "");
         vai("Sim-A1", alfa); });
      passo(20, "limites", () -> { cmd("Sim-A1", "ftbchunks claim 40"); cmd("Sim-A1", "ftbchunks load 40"); });
      passo(40, "limites lidos", () -> {
         ChunkTeamDataImpl a = ClaimedChunkManagerImpl.getInstance().getOrCreateData(equipe("Sim-A1")), b = ClaimedChunkManagerImpl.getInstance().getOrCreateData(equipe("Sim-B1"));
         vale(a.getMaxClaimChunks() == 150 && b.getMaxClaimChunks() == 150, "limite de 150 chunks por equipe", a.getMaxClaimChunks() + " e " + b.getMaxClaimChunks());
         vale(a.getClaimedChunks().size() > 12 && a.getForceLoadedChunks().size() == 12, "a Alfa pede mais e para em 12 chunks ativos", a.getClaimedChunks().size() + " protegidos, " + a.getForceLoadedChunks().size() + " ativos");
         vale(b.getClaimedChunks().size() == 1 && b.getForceLoadedChunks().isEmpty(), "os claims da Alfa não gastam o limite da Beta", b.getClaimedChunks().size());
         cmd("Sim-A1", "ftbchunks unload_all"); });

      // Lootr
      ate(10, 60, "baú de loot", () -> procura() == 0 && bau != null, () -> { achaBau(); for (String n : sims.keySet()) vai(n, bau); });
      passo(40, "loot", () -> {
         boolean a = abre("Sim-A1", bau); String ca = conteudo("Sim-A1"); esvazia("Sim-A1"); String depois = conteudo("Sim-A1"); j("Sim-A1").closeContainer();
         vale(a && !ca.isEmpty() && depois.isEmpty(), "A1 abre e leva tudo", ca);
         boolean b = abre("Sim-B1", bau); String cb = conteudo("Sim-B1"); j("Sim-B1").closeContainer();
         vale(b && !cb.isEmpty(), "B1 abre o mesmo baú e acha itens próprios", cb);
         boolean a2 = abre("Sim-A2", bau); String c2 = conteudo("Sim-A2"); j("Sim-A2").closeContainer();
         vale(a2 && !c2.isEmpty(), "A2, da mesma equipe do A1, também tem os seus: o loot é por jogador", c2);
         abre("Sim-A1", bau); vale(conteudo("Sim-A1").isEmpty(), "A1 reabre e continua vazio para ele", conteudo("Sim-A1")); j("Sim-A1").closeContainer();
         j("Sim-B1").gameMode.destroyBlock(bau); vale(!mundo.getBlockState(bau).isAir(), "B1 não destrói o baú com um golpe comum", "");
         nota("sorteios", "A1 e B1 " + (ca.equals(cb) ? "iguais" : "diferentes") + ", A1 e A2 " + (ca.equals(c2) ? "iguais" : "diferentes")); });
      passo(10, "saída", () -> { for (String n : List.copyOf(sims.keySet())) sai(n); vale(server.getPlayerList().getPlayerCount() == 0, "todos saem", ""); });
   }

   void reaberto() {
      passo(1, "entrada", () -> { for (String n : List.of("Sim-A1", "Sim-A2", "Sim-B1", "Sim-B2")) entra(n); });
      ate(60, 60, "depois de reabrir", () -> procura() == 0 && bau != null && era("Sim-A2", E3) && era("Sim-B2", E2), () -> {
         Team a = equipe("Sim-A1"), b = equipe("Sim-B1");
         vale(a.getMembers().size() == 2 && b.getMembers().size() == 2 && !a.getId().equals(b.getId()) && a.getId().equals(equipe("Sim-A2").getId()), "reabertura: equipes iguais", a.getShortName() + " e " + b.getShortName());
         vale(fez("Sim-A1", ERA2) && era("Sim-A2", E3) && fez("Sim-B1", ERA1) && !fez("Sim-B1", ERA2) && era("Sim-B2", E2) && !era("Sim-B2", E3), "reabertura: progresso e eras separados",
            "Alfa: Era II feita " + fez("Sim-A1", ERA2) + ", na Era III " + era("Sim-A2", E3) + "; Beta: Era I feita " + fez("Sim-B1", ERA1) + ", na Era II " + era("Sim-B2", E2) + ", na Era III " + era("Sim-B2", E3));
         int antes = conta("Sim-A1", Items.TORCH); resgata("Sim-A1", TOCHAS); vale(conta("Sim-A1", Items.TORCH) == antes, "reabertura: recompensa já resgatada não volta", antes + " tochas");
         achaBau();
         vale(dono(alfa).equals("Alfa") && dono(beta).equals("Beta"), "reabertura: claims mantidos", dono(alfa) + ", " + dono(beta));
         vai("Sim-B1", alfa.offset(3, 0, 0)); vai("Sim-A1", bau); vai("Sim-A2", alfa); vai("Sim-B2", bau); });
      passo(60, "proteção e loot", () -> {
         vale(!quebra("Sim-B1", alfa.offset(2, 1, 2)) && !abre("Sim-B1", alfa.offset(-2, 1, 0)), "reabertura: B1 continua barrado no claim da Alfa", "");
         boolean a = abre("Sim-A1", bau); vale(a && conteudo("Sim-A1").isEmpty(), "reabertura: baú do Lootr vazio para o A1", conteudo("Sim-A1")); j("Sim-A1").closeContainer();
         boolean b = abre("Sim-B2", bau); vale(b && !conteudo("Sim-B2").isEmpty(), "reabertura: cheio para o B2, que nunca abriu", conteudo("Sim-B2")); j("Sim-B2").closeContainer(); });
      passo(10, "A2 deixa a Alfa", () -> cmd("Sim-A2", "ftbteams party leave"));
      passo(20, "ex-membro", () -> {
         vale(!equipe("Sim-A2").getId().equals(equipe("Sim-A1").getId()), "A2 saiu da Alfa", equipe("Sim-A2").getShortName());
         vale(!quebra("Sim-A2", alfa.offset(2, 1, 2)), "quem saiu perde o acesso ao claim", "");
         int antes = conta("Sim-A2", Items.TORCH); resgata("Sim-A2", TOCHAS); vale(conta("Sim-A2", Items.TORCH) == antes, "quem saiu não resgata a mesma recompensa de novo", antes + " tochas");
         nota("quem sai da equipe", "Era II mantida: " + era("Sim-A2", E2) + "; Era III mantida: " + era("Sim-A2", E3) + "; quest da Era I concluída: " + fez("Sim-A2", ERA1) + "; quest da Era II concluída: " + fez("Sim-A2", ERA2)); });
      passo(10, "saída", () -> { for (String n : List.copyOf(sims.keySet())) sai(n); });
   }
}
