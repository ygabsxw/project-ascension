package br.ascension.qa;

import br.ascension.core.*;
import com.gabinx.chapters.api.ChaptersAPI;
import com.mojang.authlib.GameProfile;
import dev.ftb.mods.ftbteams.api.FTBTeamsAPI;
import io.netty.channel.embedded.EmbeddedChannel;
import dev.ftb.mods.ftbquests.quest.ServerQuestFile;
import dev.ftb.mods.ftbquests.quest.task.ItemTask;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import java.nio.file.*;
import java.util.*;
import moze_intel.projecte.api.proxy.IEMCProxy;
import net.minecraft.commands.Commands;
import net.minecraft.core.*;
import net.minecraft.core.registries.*;
import net.minecraft.network.Connection;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.server.network.CommonListenerCookie;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.parameters.*;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.entity.*;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.RegisterCommandsEvent;
import net.neoforged.neoforge.network.registration.NetworkRegistry;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import net.minecraft.network.protocol.game.ClientboundSystemChatPacket;
import net.minecraft.network.protocol.common.ClientboundKeepAlivePacket;
import net.minecraft.network.protocol.common.ServerboundKeepAlivePacket;

/** Local disposable worlds only. Exercise real recipes, inventory and team integrations. */
@Mod("ascensioncoretest")
public class Probe {
    public Probe() {
        if (!Files.isRegularFile(Path.of("F20_DISPOSABLE"))) return;
        NeoForge.EVENT_BUS.addListener((ServerTickEvent.Post event) -> tick());
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent event) ->
            event.getDispatcher().register(Commands.literal("f20test").requires(s -> s.hasPermission(4))
                .executes(c -> verify(c.getSource().getServer()))
                .then(Commands.literal("teams").executes(c -> teams(c.getSource().getServer(),false)))
                .then(Commands.literal("rejoin").executes(c -> teams(c.getSource().getServer(),true)))));
    }

    private int failures;
    void check(boolean ok, String name) {
        if (!ok) { failures++; System.out.println("F20 FAIL "+name); }
    }

    int verify(MinecraftServer server) {
        failures=0;
        ServerLevel level=server.overworld();
        int count=0;
        for (var id : BuiltInRegistries.ITEM.keySet()) {
            if (!id.getNamespace().equals(Core.ID)) continue;
            Item item=BuiltInRegistries.ITEM.get(id);
            check(!IEMCProxy.INSTANCE.hasValue(item),"EMC "+id);
            for (String tag : List.of("skip_calculation","cant_be_scanned","cant_be_disintegrated"))
                check(item.getDefaultInstance().is(TagKey.create(Registries.ITEM,ResourceLocation.parse("replication:"+tag))),tag+" "+id);
            count++;
        }
        System.out.println("F20 items "+count+" economy errors "+failures);
        for (String tool : List.of("interplanetary_drill","astral_multitool","ascension_multitool","energy_ring")) {
            ItemStack stack=new ItemStack(Core.item(tool));
            var cell=stack.getCapability(Capabilities.EnergyStorage.ITEM);
            check(cell!=null && cell.receiveEnergy(8000,true)==8000 && cell.getEnergyStored()==0 &&
                cell.receiveEnergy(8000,false)==8000 &&
                stack.copy().getCapability(Capabilities.EnergyStorage.ITEM).getEnergyStored()==8000,tool);
        }
        for (String recipe : List.of("mekanism:atomic_disassembler","mekanism:digital_miner",
                "mekanism:mekasuit_helmet","mekanism:mekasuit_bodyarmor","mekanism:mekasuit_pants",
                "mekanism:mekasuit_boots","mekanism:meka_tool","powah:energizing/nitro_crystal",
                "megacells:cells/cell_component_256m","draconicevolution:tools/draconic_staff",
                "draconicevolution:tools/chaotic_bow","ascensioncore:infinity_batch")) {
            var holder=server.getRecipeManager().byKey(ResourceLocation.parse(recipe));
            check(holder.isPresent(),recipe);
            holder.ifPresent(h -> {
                var json=net.minecraft.world.item.crafting.Recipe.CODEC.encodeStart(
                    server.registryAccess().createSerializationContext(com.mojang.serialization.JsonOps.INSTANCE),h.value());
                check(json.result().map(j -> j.toString().contains("ascensioncore:")).orElse(false),"recipe inputs "+recipe);
            });
        }
        int tasks=0;
        for (var chapter : ServerQuestFile.INSTANCE.getAllChapters()) {
            if (!chapter.getPath().map(p -> p.getFileName().toString().startsWith("ascensioncore_")).orElse(false)) continue;
            for (var quest: chapter.getQuests()) for (var task:quest.getTasks()) {
                check(task instanceof ItemTask item && !item.getItemStack().isEmpty() &&
                    item.test(item.getItemStack()) && !item.test(new ItemStack(Items.DIRT)), "FTB "+task);
                tasks++;
            }
        }
        check(tasks==66,"FTB loaded "+tasks);
        for (Batch batch : Batch.ALL) testBatch(level,batch);
        System.out.println("F20 batches "+Batch.ALL.size()+" total errors "+failures);
        return failures==0 ? 1:0;
    }

    @SuppressWarnings({"rawtypes","unchecked"})
    void testBatch(ServerLevel level, Batch b) {
        check(b.available(),"absent item "+b.id());
        if (!b.available()) return;
        BlockPos pos=new BlockPos(9,220,9);
        boolean advanced=b.machine().equals("ascension_fabricator");
        for (int x=-1;x<=1;x++) for (int z=-1;z<=1;z++) {
            if (advanced ? x==0 && z==0 : Math.abs(x)+Math.abs(z)!=1) continue;
            level.setBlockAndUpdate(pos.offset(x,-1,z),BuiltInRegistries.BLOCK
                .get(Core.id(advanced?"resonant_casing":"precision_casing")).defaultBlockState());
        }
        var state=BuiltInRegistries.BLOCK.get(Core.id(b.machine())).defaultBlockState();
        for (String name : List.of("sable:silent_assembly_removal","create:non_movable","mekanism:cardboard_blacklist"))
            check(state.is(TagKey.create(Registries.BLOCK,ResourceLocation.parse(name))),"move "+name);
        level.setBlockAndUpdate(pos,state);
        BlockEntity be=level.getBlockEntity(pos);
        BlockEntityTicker ticker=state.getTicker(level,be.getType());
        var port=level.getCapability(Capabilities.ItemHandler.BLOCK,pos,Direction.NORTH);
        var energy=level.getCapability(Capabilities.EnergyStorage.BLOCK,pos,Direction.WEST);
        int slot=0;
        for (String item : b.inputs()) {
            var stack=new ItemStack(Batch.item(item));
            check(port.insertItem(slot,stack,true).isEmpty() && port.getStackInSlot(slot).isEmpty(),"simulate "+b.id());
            check(port.insertItem(slot++,stack,false).isEmpty(),"insert "+b.id());
        }
        check(port.extractItem(0,1,false).isEmpty(),"extraction "+b.id());
        energy.receiveEnergy(b.power(),false);
        if (b.sample()!=null) {
            ticker.tick(level,pos,state,be);
            check(energy.getEnergyStored()==b.power(),"early "+b.id());
            check(port.insertItem(slot,new ItemStack(Batch.item(b.sample())),false).isEmpty(),"sample "+b.id());
        }
        for (int i=0;i<b.ticks();i++) {
            if (i!=0) energy.receiveEnergy(b.power(),false);
            ticker.tick(level,pos,state,be);
        }
        check(energy.getEnergyStored()==0,"energy "+b.id());
        check(ItemStack.matches(port.extractItem(10,64,false),b.output()),"output "+b.id());
        check(port.extractItem(10,64,false).isEmpty(),"duplicate "+b.id());
        for (int i=0;i<slot;i++) check(port.getStackInSlot(i).isEmpty(),"consumption "+b.id());
        if (b.sample()!=null) check(port.getStackInSlot(slot).is(Batch.item(b.sample())),"lost sample "+b.id());
        level.removeBlock(pos,false);
    }

    record Sim(ServerPlayer player, EmbeddedChannel channel) {
        void cmd(String text) {
            player.server.getCommands().performPrefixedCommand(player.createCommandSourceStack(),text);
        }
        void drain() {
            for (Object msg; (msg=channel.readOutbound())!=null;) {
                if (msg instanceof ClientboundKeepAlivePacket k)
                    player.connection.handleKeepAlive(new ServerboundKeepAlivePacket(k.getId()));
                if (msg instanceof ClientboundSystemChatPacket chat) {
                    String text=chat.content().getString();
                    if (text.contains("mostra") || text.contains("ertifica") || text.contains("metista")
                        || text.contains("exception") || text.contains("error"))
                        System.out.println("F20 feedback "+text);
                }
            }
        }
        void close() {
            player.connection.onDisconnect(new net.minecraft.network.DisconnectionDetails(Component.literal("End QA")));
            channel.close();
        }
    }

    Sim login(MinecraftServer server,String name) {
        GameProfile profile=new GameProfile(UUIDUtil.createOfflinePlayerUUID(name),name);
        var cookie=CommonListenerCookie.createInitial(profile,false);
        var player=new ServerPlayer(server,server.overworld(),profile,cookie.clientInformation());
        Connection connection=new Connection(PacketFlow.SERVERBOUND);
        EmbeddedChannel channel=new EmbeddedChannel(connection);
        NetworkRegistry.configureMockConnection(connection);
        server.getPlayerList().placeNewPlayer(connection,player,cookie);
        player.getInventory().clearContent();
        player.getInventory().setItem(1,new ItemStack(Items.AMETHYST_SHARD,5));
        return new Sim(player,channel);
    }

    final Queue<Runnable> steps=new ArrayDeque<>();
    final List<Sim> connected=new ArrayList<>();
    int wait;

    void tick() {
        if (steps.isEmpty()) return;
        for (Sim sim:connected) sim.drain();
        if (--wait>0) return;
        try {
            steps.remove().run();
        } catch (Throwable ex) {
            failures++;
            ex.printStackTrace();
        }
        wait=10;
        if (steps.isEmpty()) {
            for (Sim sim:connected) sim.close();
            connected.clear();
        }
    }

    void drill(ServerPlayer player, BlockPos target, boolean permitted) {
        var level=player.serverLevel();
        var hand=InteractionHand.MAIN_HAND;
        var stack=new ItemStack(Core.item("interplanetary_drill"));
        player.setItemInHand(hand,stack);
        var cell=stack.getCapability(Capabilities.EnergyStorage.ITEM);
        cell.receiveEnergy(8000,false);
        player.setShiftKeyDown(true);
        stack.getItem().use(level,player,hand);
        player.setShiftKeyDown(false);
        var hit=new BlockHitResult(Vec3.atCenterOf(target).add(0,.5,0),Direction.UP,target,false);
        player.gameMode.useItemOn(player,level,stack,hand,hit);
        int broken=0;
        for (BlockPos p:BlockPos.betweenClosed(target.offset(-1,0,-1),target.offset(1,0,1)))
            if (level.isEmptyBlock(p)) broken++;
        check(broken==(permitted?9:0) && 8000-cell.getEnergyStored()==320*broken,
            "drill allowed="+permitted+" broken="+broken+" FE="+cell.getEnergyStored());
    }

    void bossLoot(ServerPlayer p, String entity, int expected) {
        var level=p.serverLevel();
        var type=BuiltInRegistries.ENTITY_TYPE.getOptional(ResourceLocation.parse(entity)).orElseThrow();
        // Create only the loot context. Do not spawn or kill anything in the test world.
        var boss=(LivingEntity)type.create(level);
        var table=p.server.reloadableRegistries().getLootTable(boss.getLootTable());
        for (boolean credited:List.of(false,true)) {
            var params=new LootParams.Builder(level)
                .withParameter(LootContextParams.THIS_ENTITY,boss)
                .withParameter(LootContextParams.ORIGIN,p.position())
                .withParameter(LootContextParams.DAMAGE_SOURCE,credited
                    ? level.damageSources().playerAttack(p) : level.damageSources().generic());
            if (credited) params.withParameter(LootContextParams.LAST_DAMAGE_PLAYER,p)
                .withParameter(LootContextParams.ATTACKING_ENTITY,p)
                .withParameter(LootContextParams.DIRECT_ATTACKING_ENTITY,p);
            int count=table.getRandomItems(params.create(LootContextParamSets.ENTITY)).stream()
                .filter(i -> i.is(Core.item("ancestral_shard"))).mapToInt(ItemStack::getCount).sum();
            check(count==(credited?expected:0),"loot "+entity+" credited="+credited+" shards="+count);
        }
    }

    int teams(MinecraftServer server,boolean reopen) {
        if (!steps.isEmpty()) return 0;
        failures=0;
        var a=login(server,"F20-Lead");
        var b=login(server,"F20-Member");
        var c=login(server,"F20-Other");
        connected.addAll(List.of(a,b,c));
        String command="ascension_amostra ascendium";
        var sample=Core.item("ascendium_sample");
        var raw=Core.item("raw_ascendium");
        var era=ResourceLocation.parse("ascension:era_5");
        wait=40;
        // The FTB commands enqueue work for the next tick, including party migration.
        if (!reopen) {
            steps.add(() -> a.cmd("ftbteams party create OficinaF20"));
            steps.add(() -> a.cmd("ftbteams party invite F20-Member"));
            steps.add(() -> b.cmd("ftbteams party join "+team(a).getShortName()));
            steps.add(() -> {
                check(team(a).isPartyTeam() && team(a).getId().equals(team(b).getId()),"shared team");
                a.player.setItemInHand(InteractionHand.MAIN_HAND,new ItemStack(raw));
                a.cmd(command);
            });
            steps.add(() -> {
                check(a.player.getInventory().countItem(sample)==0,"era gate");
                ChaptersAPI.addStage(a.player,era);
                a.player.setItemInHand(InteractionHand.MAIN_HAND,ItemStack.EMPTY);
            });
            steps.add(() -> {
                check(ChaptersAPI.hasStage(a.player,era),"Chapters stage");
                a.cmd(command);
            });
            steps.add(() -> {
                check(a.player.getInventory().countItem(sample)==0,"proof gate");
                a.player.setItemInHand(InteractionHand.MAIN_HAND,new ItemStack(raw));
                a.cmd(command);
            });
            steps.add(() -> check(a.player.getInventory().countItem(raw)==1 &&
                a.player.getInventory().countItem(sample)==1 &&
                a.player.getInventory().countItem(Items.AMETHYST_SHARD)==4,"first survey"));
        }
        steps.add(() -> {
            ChaptersAPI.addStage(b.player,era);
            ChaptersAPI.addStage(c.player,era);
        });
        steps.add(() -> {
            check(team(a).getId().equals(team(b).getId()) && !team(b).getId().equals(team(c).getId()),"team boundary");
            b.cmd(command);
            c.cmd(command);
        });
        steps.add(() -> {
            check(b.player.getInventory().countItem(sample)==1,"teammate");
            check(c.player.getInventory().countItem(sample)==0,"unrelated team");
        });
        if (!reopen) {
            var target=new BlockPos(8,208,8);
            ServerLevel level=server.overworld();
            steps.add(() -> {
                for (BlockPos pos:BlockPos.betweenClosed(target.offset(-2,-1,-2),target.offset(2,0,2)))
                    level.setBlockAndUpdate(pos,Blocks.STONE.defaultBlockState());
                for (Sim sim:connected) sim.player.teleportTo(level,8.5,209,8.5,0,90);
                a.cmd("ftbchunks claim");
            });
            steps.add(() -> drill(c.player,target,false));
            steps.add(() -> drill(b.player,target,true));
            steps.add(() -> a.cmd("ftbchunks unclaim"));
            steps.add(() -> bossLoot(a.player,"minecraft:wither",1));
            steps.add(() -> bossLoot(a.player,"cataclysm:ignis",3));
        }
        steps.add(() -> {
            System.out.println("F20 teams reopen="+reopen+" errors "+failures);
        });
        return 1;
    }

    static dev.ftb.mods.ftbteams.api.Team team(Sim s) {
        return FTBTeamsAPI.api().getManager().getTeamForPlayer(s.player).orElseThrow();
    }
}
