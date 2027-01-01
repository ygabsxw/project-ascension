package br.ascension.qa;

import br.ascension.core.*;
import br.ascension.core.gear.Modules;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ContainerListener;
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
import net.minecraft.core.component.DataComponents;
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
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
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
        if (Boolean.getBoolean("neoforge.gameTestServer") && Files.isRegularFile(Path.of("F21_GAMETEST"))) {
            NeoForge.EVENT_BUS.addListener(net.neoforged.bus.api.EventPriority.LOWEST,
                (net.neoforged.neoforge.event.server.ServerStartedEvent e) -> offline(e.getServer()));
            net.minecraft.gametest.framework.GameTestRegistry.register(Offline.class);
        }
        NeoForge.EVENT_BUS.addListener((ServerTickEvent.Post event) -> tick());
        NeoForge.EVENT_BUS.addListener((RegisterCommandsEvent event) ->
            event.getDispatcher().register(Commands.literal("f20test").requires(s -> s.hasPermission(4))
                .executes(c -> verify(c.getSource().getServer()))
                .then(Commands.literal("recipes").executes(c -> {
                    try {
                        return GearCheck.workshop(c.getSource().getServer().overworld());
                    } catch (RuntimeException e) {
                        System.out.println("F21 workshop FAIL " + e);
                        throw e;
                    }
                }))
                .then(Commands.literal("industry").executes(c -> industry(c.getSource().getServer().overworld(),false)))
                .then(Commands.literal("automation").executes(c -> automation(c.getSource().getServer().overworld())))
                .then(Commands.literal("drill").executes(c -> drillClaims(c.getSource().getServer())))
                .then(Commands.literal("resume").executes(c -> industry(c.getSource().getServer().overworld(),true)))
                .then(Commands.literal("heartbeat").executes(c -> heartbeat(c.getSource().getServer())))
                .then(Commands.literal("teams").executes(c -> teams(c.getSource().getServer(),false)))
                .then(Commands.literal("rejoin").executes(c -> teams(c.getSource().getServer(),true)))));
    }

    // Server-only QA. No listener, player account, production world or network required.
    public static class Offline {
        @net.minecraft.gametest.framework.GameTestGenerator
        public static Collection<net.minecraft.gametest.framework.TestFunction> tests() {
            return List.of(new net.minecraft.gametest.framework.TestFunction("f21", "f21.workshop",
                "minecraft:bastion/mobs/empty", 100, 1, true, h -> h.fail("pre-tick fixture did not execute")));
        }
    }

    // The flat GameTest world lacks Rocketnautics deep space. Run synchronous
    // probes after data loading, before the first universe tick. Never use a real save.
    private void offline(MinecraftServer server) {
        if (!(server instanceof net.minecraft.gametest.framework.GameTestServer)) return;
        var level = server.overworld();
        int errors=0;
        try {
            var old = level.getBlockEntity(new BlockPos(12,209,8));
            if (old instanceof ChestBlockEntity chest) {
                var tool=chest.getItem(0);
                System.out.println("F21 prior item="+tool+" wear="+tool.getDamageValue()+" FE="+Modules.charge(tool));
                if (Modules.active(tool,"silk")==null || Modules.capacity(tool)!=48000
                    || tool.getDamageValue()!=33 || Modules.charge(tool)!=8192) errors++;
            } else System.out.println("F21 no prior chest");
            if (verify(server)==0) errors++;
            if (GearCheck.workshop(level)==0) errors++;
            if (industry(level,false)==0) errors++;
            var entity=level.getBlockEntity(PANEL);
            var tag=entity.saveWithFullMetadata(level.registryAccess());
            level.removeBlockEntity(PANEL);
            var restored=BlockEntity.loadStatic(PANEL,level.getBlockState(PANEL),tag,level.registryAccess());
            level.setBlockEntity(Objects.requireNonNull(restored));
            if (industry(level,true)==0) errors++;
            System.out.println("F21 offline + NBT errors="+errors);
        } catch (Throwable t) {
            System.out.println("F21 offline FAIL "+t);
            t.printStackTrace();
        } finally {
            server.halt(false);
        }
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
        int protectedCount=0;
        for (var holder : BuiltInRegistries.ITEM.getTagOrEmpty(TagKey.create(Registries.ITEM,Core.id("protected")))) {
            var item=holder.value();
            check(!IEMCProxy.INSTANCE.hasValue(item),"EMC on protected "+item);
            for (String tag : List.of("skip_calculation","cant_be_scanned","cant_be_disintegrated"))
                check(item.getDefaultInstance().is(TagKey.create(Registries.ITEM,ResourceLocation.parse("replication:"+tag))),tag+" "+item);
            protectedCount++;
        }
        check(count==206 && protectedCount==246, "coverage "+protectedCount);
        System.out.println("F20 items "+count+" protected="+protectedCount+" economy errors "+failures);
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
                "draconicevolution:tools/chaotic_bow","ascensioncore:infinity_batch",
                "justdirethings:time_wand","mekanism:module_gravitational_modulating_unit",
                "draconicevolution:tools/chaotic_staff", "draconicevolution:tools/draconic_chestpiece",
                "draconicevolution:tools/chaotic_chestpiece", "draconicevolution:tools/chaotic_pickaxe",
                "buildinggadgets2:gadget_destruction")) {
            var holder=server.getRecipeManager().byKey(ResourceLocation.parse(recipe));
            check(holder.isPresent(),recipe);
            holder.ifPresent(h -> {
                var json=net.minecraft.world.item.crafting.Recipe.CODEC.encodeStart(
                    server.registryAccess().createSerializationContext(com.mojang.serialization.JsonOps.INSTANCE),h.value());
                check(json.result().map(j -> j.toString().contains("ascensioncore:")).orElse(false),"recipe inputs "+recipe);
            });
        }
        int tasks=0, interactions=0, alternatives=0;
        for (var chapter : ServerQuestFile.INSTANCE.getAllChapters()) {
            if (!chapter.getPath().map(p -> p.getFileName().toString().startsWith("ascensioncore_")).orElse(false)) continue;
            for (var quest: chapter.getQuests()) for (var task:quest.getTasks()) {
                if (task instanceof dev.ftb.mods.ftbquests.quest.task.InteractionTask) {
                    interactions++;
                    continue;
                }
                if (task.getId()==0x681E8BE4AEF949B9L) {
                    check(task instanceof ItemTask item && !item.getItemStack().isEmpty()
                        && item.test(new ItemStack(Core.item("ancestral_shard")))
                        && item.test(new ItemStack(Items.BREWING_STAND))
                        && !item.test(new ItemStack(Items.DIRT)) && !item.test(item.getItemStack()),
                        "FTB arcane alternatives");
                    alternatives++;
                } else check(task instanceof ItemTask item && !item.getItemStack().isEmpty() &&
                    item.test(item.getItemStack()) && !item.test(new ItemStack(Items.DIRT)), "FTB "+task);
                tasks++;
            }
        }
        check(tasks==82 && interactions==2 && alternatives==1,"FTB loaded "+tasks+" + "+interactions);
        System.out.println("F21 FTB items="+tasks+" interactions="+interactions+" alternatives="+alternatives);
        for (Batch batch : Batch.ALL) testBatch(level,batch);
        System.out.println("F20 batches "+Batch.ALL.size()+" total errors "+failures);
        return failures==0 ? 1:0;
    }

    private static final BlockPos PANEL = new BlockPos(9,220,9);
    private static Block block(String name) {
        return BuiltInRegistries.BLOCK.getOptional(Core.id(name)).orElseThrow();
    }

    private static void build(ServerLevel level, String machine, Direction front) {
        build(level, PANEL, machine, front);
    }

    private static void build(ServerLevel level, BlockPos panel, String machine, Direction front) {
        // Separate fixture for each run, with no previous controller or optional module.
        for (var p : BlockPos.betweenClosed(panel.offset(-3,-1,-3),panel.offset(3,2,3)))
            if (!level.isEmptyBlock(p)) level.removeBlock(p,false);
        for (Assembly.Part part : Assembly.forMachine(machine).parts())
            level.setBlockAndUpdate(part.position(panel, front), block(part.id()).defaultBlockState());
        level.setBlockAndUpdate(panel, block(machine).defaultBlockState()
            .setValue(BlockStateProperties.HORIZONTAL_FACING, front));
    }

    private static void module(ServerLevel level, String machine, Direction front, boolean installed) {
        Assembly.Part part = Assembly.forMachine(machine).upgrade();
        BlockPos pos = part.position(PANEL, front);
        if (installed) level.setBlockAndUpdate(pos, block(part.id()).defaultBlockState());
        else level.removeBlock(pos, false);
    }

    @SuppressWarnings({"rawtypes","unchecked"})
    private static void run(ServerLevel level, int ticks) {
        var state=level.getBlockState(PANEL);
        var be=level.getBlockEntity(PANEL);
        BlockEntityTicker ticker=state.getTicker(level,be.getType());
        for (int i=0;i<ticks;i++) ticker.tick(level,PANEL,be.getBlockState(),be);
    }

    private static void charge(ServerLevel level,int amount) {
        var energy=level.getCapability(Capabilities.EnergyStorage.BLOCK,PANEL,Direction.UP);
        while (amount>0) {
            int received=energy.receiveEnergy(amount,false);
            if (received==0) throw new IllegalStateException("FE overflow");
            amount-=received;
        }
    }

    void testBatch(ServerLevel level, Batch b) {
        check(b.available(),"absent item "+b.id());
        if (!b.available()) return;
        var front=Direction.from2DDataValue(Batch.ALL.indexOf(b)%4);
        build(level,b.machine(),front);
        var state=level.getBlockState(PANEL);
        for (String name : List.of("sable:silent_assembly_removal","create:non_movable","mekanism:cardboard_blacklist"))
            check(state.is(TagKey.create(Registries.BLOCK,ResourceLocation.parse(name))),"move "+name);
        var in=level.getCapability(Capabilities.ItemHandler.BLOCK,PANEL,front.getClockWise());
        var out=level.getCapability(Capabilities.ItemHandler.BLOCK,PANEL,front.getCounterClockWise());
        var energy=level.getCapability(Capabilities.EnergyStorage.BLOCK,PANEL,Direction.UP);
        check(level.getCapability(Capabilities.ItemHandler.BLOCK,PANEL,front)==null,"manual front");
        int slot=0;
        for (String item : b.inputs()) {
            var stack=new ItemStack(Batch.item(item));
            check(in.insertItem(slot,stack,true).isEmpty() && in.getStackInSlot(slot).isEmpty(),"simulate "+b.id());
            check(!out.insertItem(slot,stack,false).isEmpty(),"reversed port "+b.id());
            check(in.insertItem(slot++,stack,false).isEmpty(),"insert "+b.id());
        }
        check(in.extractItem(0,1,false).isEmpty(),"extraction "+b.id());
        charge(level,b.power());
        if (b.sample()!=null) {
            run(level,1);
            check(energy.getEnergyStored()==b.power(),"early "+b.id());
            check(in.insertItem(slot,new ItemStack(Batch.item(b.sample())),false).isEmpty(),"sample "+b.id());
        }
        if (b.machine().equals("ascension_fabricator")) {
            run(level,1);
            check(energy.getEnergyStored()==b.power(),"reserve "+b.id());
        }
        int cost=b.ticks()*b.power();
        charge(level,cost-b.power());
        var removed=PANEL.below().relative(front.getOpposite());
        var part=level.getBlockState(removed);
        level.removeBlock(removed,false);
        run(level,1);
        check(energy.getEnergyStored()==cost,"missing part "+b.id());
        level.setBlockAndUpdate(removed,part);
        level.setBlockAndUpdate(PANEL.relative(front),Blocks.REDSTONE_BLOCK.defaultBlockState());
        run(level,1);
        check(energy.getEnergyStored()==cost,"redstone "+b.id());
        level.removeBlock(PANEL.relative(front),false);
        run(level,b.ticks());
        check(energy.getEnergyStored()==0,"energy "+b.id());
        check(ItemStack.matches(out.extractItem(10,64,true),b.output()),"simulate extract "+b.id());
        check(ItemStack.matches(out.extractItem(10,64,false),b.output()),"output "+b.id());
        check(out.extractItem(10,64,false).isEmpty(),"duplicate "+b.id());
        check(ItemStack.matches(out.extractItem(11,64,false),b.byproduct()),"residue "+b.id());
        for (int i=0;i<slot;i++) check(in.getStackInSlot(i).isEmpty(),"consumption "+b.id());
        if (b.sample()!=null) check(in.getStackInSlot(slot).is(Batch.item(b.sample())),"lost sample "+b.id());
        level.removeBlock(PANEL,false);
        check(in.insertItem(0,new ItemStack(Batch.item(b.inputs().getFirst())),false).getCount()==1
            && energy.receiveEnergy(1,false)==0,"detached capability "+b.id());
    }

    // Stage the next recipe through AE2 halfway through an Abyssium cycle.
    // Create must see only the completed output and may simulate without taking it.
    void transfer(ServerLevel level) {
        build(level,"exotic_refinery",Direction.NORTH);
        var bus = appeng.api.inventories.InternalInventory.wrapExternal(level,PANEL,Direction.EAST);
        var output = level.getCapability(Capabilities.ItemHandler.BLOCK,PANEL,Direction.WEST);
        for (String name : List.of("abyssium","ascendium")) {
            for (String id : List.of("raw_"+name,name+"_sample")) {
                var stack = new ItemStack(Core.item(id));
                check(bus.simulateAdd(stack.copy()).isEmpty() && bus.addItems(stack).isEmpty(),"AE2 input "+id);
            }
            if (name.equals("abyssium")) {
                charge(level,120*96+100*64);
                run(level,60);
            }
        }
        run(level,60);
        for (String name : List.of("abyssium","ascendium")) {
            if (name.equals("ascendium")) run(level,100);
            for (boolean simulate : List.of(true,false)) {
                var stack=com.simibubi.create.foundation.item.ItemHelper.extract(output,
                    it -> it.is(Core.item(name+"_ingot")),2,simulate);
                check(stack.getCount()==2,"Create output "+name+" simulate="+simulate);
            }
            check(output.extractItem(10,64,false).isEmpty(),"Create duplicate");
            check(output.extractItem(11,64,false).getCount()==1,"single residue");
        }
        check(level.getCapability(Capabilities.EnergyStorage.BLOCK,PANEL,Direction.UP)
            .getEnergyStored()==0,"FE across queued jobs");
        System.out.println("F21 AE2 -> refinery -> Create cumulative errors="+failures);
    }

    private void outputCapacity(ServerLevel level, Batch ore) {
        build(level,ore.machine(),Direction.NORTH);
        var player = new GearCheck.TestPlayer(level);
        player.setPos(Vec3.atCenterOf(PANEL.north()));
        var menu = ((net.minecraft.world.MenuProvider)level.getBlockEntity(PANEL))
            .createMenu(1,player.getInventory(),player);
        var in = level.getCapability(Capabilities.ItemHandler.BLOCK,PANEL,Direction.EAST);
        var out = level.getCapability(Capabilities.ItemHandler.BLOCK,PANEL,Direction.WEST);
        var energy = level.getCapability(Capabilities.EnergyStorage.BLOCK,PANEL,Direction.UP);
        in.insertItem(0,new ItemStack(Batch.item(ore.inputs().getFirst())),false);
        in.insertItem(1,new ItemStack(Batch.item(ore.sample())),false);
        int cost = ore.ticks()*ore.power();
        charge(level,cost);

        var original = ore.output();
        var renamed = original.copy();
        renamed.set(DataComponents.CUSTOM_NAME,Component.literal("QA"));
        menu.getSlot(10).set(renamed);
        run(level,1);
        check(energy.getEnergyStored()==cost,"output component mismatch blocks");
        menu.getSlot(10).set(original.copyWithCount(original.getMaxStackSize()-ore.count()+1));
        run(level,1);
        check(energy.getEnergyStored()==cost,"partial output capacity blocks");

        int existing = original.getMaxStackSize()-ore.count();
        menu.getSlot(10).set(original.copyWithCount(existing));
        menu.getSlot(11).set(new ItemStack(Items.DIRT));
        run(level,1);
        check(energy.getEnergyStored()==cost,"incompatible residue blocks");
        out.extractItem(11,64,false);
        run(level,ore.ticks());
        check(energy.getEnergyStored()==0 && in.getStackInSlot(0).isEmpty()
            && ItemStack.matches(out.extractItem(10,64,false),original.copyWithCount(existing+ore.count()))
            && ItemStack.matches(out.extractItem(11,64,false),ore.byproduct()),"resume at exact output capacity");
    }

    int industry(ServerLevel level, boolean reopen) {
        failures=0;
        var ore=Batch.ALL.stream().filter(b->b.id().equals("ascendium_ingot")).findFirst().orElseThrow();
        int half=ore.ticks()/2;
        if (!reopen) {
            for (String id:List.of("precision_casing","precision_assembler","exotic_refinery","ascension_fabricator"))
                check(level.getRecipeManager().byKey(Core.id(id)).isPresent(),"missing pack recipe "+id);
            for (Batch b:Batch.ALL) testBatch(level,b);
            System.out.println("F20 industry batches "+Batch.ALL.size()+" errors "+failures);
            transfer(level);
            outputCapacity(level,ore);
            var pair=Batch.ALL.stream().filter(b->b.id().equals("precision_rotor")).findFirst().orElseThrow();
            build(level,pair.machine(),Direction.WEST);
            var in=level.getCapability(Capabilities.ItemHandler.BLOCK,PANEL,Direction.NORTH);
            var out=level.getCapability(Capabilities.ItemHandler.BLOCK,PANEL,Direction.SOUTH);
            for (int i=0;i<pair.inputs().size();i++)
                in.insertItem(i,new ItemStack(Batch.item(pair.inputs().get(i)),2),false);
            charge(level, pair.ticks()*pair.power());
            var controller = level.getBlockState(PANEL);
            level.setBlockAndUpdate(PANEL, controller.setValue(BlockStateProperties.HORIZONTAL_FACING,Direction.NORTH));
            run(level,1);
            check(level.getCapability(Capabilities.EnergyStorage.BLOCK,PANEL,Direction.UP).getEnergyStored()
                == pair.ticks()*pair.power(), "misaligned controller pauses");
            level.setBlockAndUpdate(PANEL, controller);
            run(level, pair.ticks());
            check(ItemStack.matches(out.extractItem(10,64,false), pair.output()), "single lot without head");
            for (int i = 0; i < pair.inputs().size(); i++)
                in.insertItem(i, new ItemStack(Batch.item(pair.inputs().get(i))), false);
            module(level, pair.machine(), Direction.WEST, true);
            charge(level, pair.ticks()*pair.power()*2);
            run(level, 1);
            var pairEnergy = level.getCapability(Capabilities.EnergyStorage.BLOCK, PANEL, Direction.UP);
            int remaining = pairEnergy.getEnergyStored();
            module(level, pair.machine(), Direction.WEST, false);
            run(level, 1);
            check(pairEnergy.getEnergyStored() == remaining, "parallel batch pauses without second head");
            module(level, pair.machine(), Direction.WEST, true);
            run(level, pair.ticks()-1);
            check(ItemStack.matches(out.extractItem(10,64,false), pair.output().copyWithCount(2))
                && pairEnergy.getEnergyStored() == 0, "parallel pair");
            build(level,ore.machine(),Direction.NORTH);
            var player=new GearCheck.TestPlayer(level);
            player.setPos(Vec3.atCenterOf(PANEL.north()));
            var menu=((net.minecraft.world.MenuProvider)level.getBlockEntity(PANEL)).createMenu(1,player.getInventory(),player);
            check(menu.stillValid(player) && !menu.getSlot(10).mayPlace(ore.output()),"menu access and output");
            check(menu.quickMoveStack(player,-1).isEmpty() && menu.quickMoveStack(player,menu.slots.size()).isEmpty(),
                "invalid menu indices");
            var raw=new ItemStack(Batch.item(ore.inputs().getFirst()),34);
            player.getInventory().setItem(9,raw);
            player.setPos(Vec3.atCenterOf(PANEL.north(20)));
            check(menu.quickMoveStack(player,12).isEmpty() && menu.getSlot(0).getItem().isEmpty(),"remote shift denied");
            player.setPos(Vec3.atCenterOf(PANEL.north()));
            menu.quickMoveStack(player,12);
            check(menu.getSlot(0).getItem().getCount()==34 && player.getInventory().getItem(9).isEmpty(),"menu shift");
            in=level.getCapability(Capabilities.ItemHandler.BLOCK,PANEL,Direction.EAST);
            out=level.getCapability(Capabilities.ItemHandler.BLOCK,PANEL,Direction.WEST);
            in.insertItem(1,new ItemStack(Batch.item(ore.sample())),false);
            module(level, ore.machine(), Direction.NORTH, true);
            int cost=ore.ticks()*ore.power()*3/4;
            charge(level,cost*32+ore.power());
            run(level,ore.ticks()*32+1);
            var energy=level.getCapability(Capabilities.EnergyStorage.BLOCK,PANEL,Direction.UP);
            check(energy.getEnergyStored()==ore.power() && in.getStackInSlot(0).getCount()==2 &&
                out.getStackInSlot(10).getCount()==64,"heat recovery and blocked output");
            menu.quickMoveStack(player,10);
            check(player.getInventory().countItem(ore.output().getItem())==64 && out.getStackInSlot(10).isEmpty(),
                "menu take output");
            module(level, ore.machine(), Direction.NORTH, false);
            charge(level,ore.power()*(half-1));
            run(level,half);
            check(energy.getEnergyStored()==0 && out.getStackInSlot(10).isEmpty(),"half cycle");
            try {
                GearCheck.run(level);
            } catch (RuntimeException | AssertionError failure) {
                check(false,"gear "+failure);
                failure.printStackTrace();
            }
        } else {
            var saved=(ChestBlockEntity)level.getBlockEntity(new BlockPos(12,209,8));
            if (saved!=null) {
                var tool=saved.getItem(0);
                check(Modules.active(tool,"silk")!=null && Modules.capacity(tool)==48000
                    && tool.getDamageValue()==33 && Modules.charge(tool)==8192,"module restart");
                System.out.println("F20 persisted "+tool+" wear="+tool.getDamageValue()+" FE="+Modules.charge(tool));
            }
            var in=level.getCapability(Capabilities.ItemHandler.BLOCK,PANEL,Direction.EAST);
            var out=level.getCapability(Capabilities.ItemHandler.BLOCK,PANEL,Direction.WEST);
            check(in!=null && in.getStackInSlot(0).getCount()==2 && in.getStackInSlot(1).is(Batch.item(ore.sample())),
                "persist inputs");
            if (in!=null && out!=null) {
                charge(level,ore.power()*(ore.ticks()-half));
                run(level,ore.ticks()-half);
                check(ItemStack.matches(out.extractItem(10,64,false),ore.output()) && in.getStackInSlot(0).getCount()==1,
                    "persist progress");
                int before=rawDrops(level,ore);
                level.removeBlock(PANEL,false);
                check(in.getStackInSlot(0).isEmpty() && rawDrops(level,ore)==before+1,"break drops once");
            }
        }
        System.out.println("F20 industry reopen="+reopen+" errors "+failures);
        return failures==0?1:0;
    }

    private record Automation(ServerLevel level, BlockPos pos, Batch ore, long deadline, boolean forced) {}
    private Automation automation;

    private int automation(ServerLevel level) {
        if (automation != null) return 0;
        BlockPos panel = PANEL.above(10);
        var cube = BuiltInRegistries.BLOCK.getOptional(ResourceLocation.parse("mekanism:basic_energy_cube"));
        var cable = BuiltInRegistries.BLOCK.getOptional(ResourceLocation.parse("mekanism:basic_universal_cable"));
        if (cube.isEmpty() || cable.isEmpty()) {
            System.out.println("F20 automation SKIP Mekanism cube/cable unavailable");
            return 0;
        }
        boolean forced = level.setChunkForced(panel.getX() >> 4, panel.getZ() >> 4, true);
        var ore = Batch.ALL.stream().filter(b -> b.id().equals("ascendium_ingot")).findFirst().orElseThrow();
        build(level, panel, ore.machine(), Direction.NORTH);

        var source = cube.get().defaultBlockState();
        if (!(source.getBlock().getStateDefinition().getProperty("facing") instanceof DirectionProperty facing)) {
            if (forced) level.setChunkForced(panel.getX() >> 4, panel.getZ() >> 4, false);
            System.out.println("F20 automation FAIL Mekanism cube orientation");
            return 0;
        }
        level.setBlockAndUpdate(panel.above(2), source.setValue(facing, Direction.DOWN));
        // setBlock alone skips the side configuration normally copied by BlockItem.place.
        level.getBlockEntity(panel.above(2)).applyComponentsFromItemStack(new ItemStack(cube.get()));
        level.setBlockAndUpdate(panel.above(), cable.get().defaultBlockState());
        var energy = level.getCapability(Capabilities.EnergyStorage.BLOCK, panel.above(2), Direction.UP);
        var input = level.getCapability(Capabilities.ItemHandler.BLOCK, panel, Direction.EAST);
        int supplied = 0;
        for (int n = 0; energy != null && supplied < 32_000 && n < 64; n++) {
            int accepted = energy.receiveEnergy(32_000 - supplied, false);
            if (accepted <= 0) break;
            supplied += accepted;
        }
        if (supplied < ore.ticks()*ore.power() || input == null) {
            if (forced) level.setChunkForced(panel.getX() >> 4, panel.getZ() >> 4, false);
            System.out.println("F20 automation FAIL Mekanism cube charge, supplied=" + supplied + ", FE port=" + energy);
            return 0;
        }
        input.insertItem(1, new ItemStack(Batch.item(ore.sample())), false);
        level.setBlockAndUpdate(panel.east(), Blocks.HOPPER.defaultBlockState()
            .setValue(HopperBlock.FACING, Direction.WEST));
        var hopper = (HopperBlockEntity)level.getBlockEntity(panel.east());
        hopper.setItem(0,new ItemStack(Batch.item(ore.inputs().getFirst())));
        automation = new Automation(level, panel, ore, level.getGameTime() + 260, forced);
        System.out.println("F20 automation running 260 world ticks");
        return 1;
    }

    private void tickAutomation() {
        if (automation == null) return;
        var test = automation;
        ServerLevel level = test.level();
        BlockPos pos = test.pos();
        var output = level.getCapability(Capabilities.ItemHandler.BLOCK, pos, Direction.WEST);
        boolean passed = output != null && ItemStack.matches(output.extractItem(10,64,true), test.ore().output());
        if (!passed && level.getGameTime() < test.deadline()) return;
        var energy = level.getCapability(Capabilities.EnergyStorage.BLOCK, pos, Direction.UP);
        var input = level.getCapability(Capabilities.ItemHandler.BLOCK, pos, Direction.EAST);
        System.out.println("F20 automation " + (passed ? "PASS" : "FAIL") + " Mekanism FE cable + hopper -> "
            + (output == null ? "absent" : output.getStackInSlot(10)) + " FE="
            + (energy == null ? "absent" : energy.getEnergyStored()) + " input="
            + (input == null ? "absent" : input.getStackInSlot(0)));
        if (test.forced()) level.setChunkForced(pos.getX() >> 4, pos.getZ() >> 4, false);
        automation = null;
    }

    int rawDrops(ServerLevel level, Batch ore) {
        return level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class,
            new net.minecraft.world.phys.AABB(PANEL).inflate(1)).stream()
            .map(e->e.getItem()).filter(s->s.is(Batch.item(ore.inputs().getFirst()))).mapToInt(ItemStack::getCount).sum();
    }

    record Sim(ServerPlayer player, EmbeddedChannel channel) {
        void cmd(String text) {
            player.server.getCommands().performPrefixedCommand(player.createCommandSourceStack(),text);
        }
        int drain() {
            int replies = 0;
            for (Object msg; (msg=channel.readOutbound())!=null;) {
                if (msg instanceof ClientboundKeepAlivePacket k) {
                    replies++;
                    player.connection.handleKeepAlive(new ServerboundKeepAlivePacket(k.getId()));
                }
                if (msg instanceof ClientboundSystemChatPacket chat) {
                    String text=chat.content().getString();
                    if (text.contains("mostra") || text.contains("ertifica") || text.contains("metista")
                        || text.contains("exception") || text.contains("error"))
                        System.out.println("F20 feedback "+text);
                }
            }
            return replies;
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
        tickAutomation();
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

    // The embedded channel has no network tick loop. Exercise real listener
    // ticks with no client traffic, then drain and answer the challenge.
    int heartbeat(MinecraftServer server) {
        if (!steps.isEmpty()) return 0;
        var peer = login(server,"F22-Heartbeat");
        long start = net.minecraft.Util.getMillis();
        wait = 1;
        steps.add(new Runnable() {
            public void run() {
                try {
                    peer.player.connection.tick();
                    int replies = peer.drain();
                    long ms = net.minecraft.Util.getMillis() - start;
                    if (replies == 0 && ms < 20000) {
                        steps.add(this);
                        return;
                    }
                    System.out.println("F22 heartbeat replies="+replies+" elapsed_ms="+ms);
                } finally {
                    if (steps.isEmpty()) peer.close();
                }
            }
        });
        return 1;
    }

    // Independent of the campaign commands, team stages and loot modifiers.
    int drillClaims(MinecraftServer server) {
        if (!steps.isEmpty()) return 0;
        failures=0;
        var owner=login(server,"F20-Driller");
        var visitor=login(server,"F20-Visitor");
        connected.addAll(List.of(owner,visitor));
        var level=server.overworld();
        var target=new BlockPos(8,208,8);
        wait=40;
        steps.add(() -> {
            for (BlockPos pos:BlockPos.betweenClosed(target.offset(-2,-1,-2),target.offset(2,0,2)))
                level.setBlockAndUpdate(pos,Blocks.STONE.defaultBlockState());
            for (Sim sim:connected) sim.player.teleportTo(level,8.5,209,8.5,0,90);
        });
        steps.add(() -> owner.cmd("ftbchunks claim"));
        steps.add(() -> drill(visitor.player,target,false));
        steps.add(() -> drill(owner.player,target,true));
        steps.add(() -> station(owner.player,target));
        steps.add(() -> wide(owner.player,target));
        steps.add(() -> owner.cmd("ftbchunks unclaim"));
        steps.add(() -> System.out.println("F20 drill errors "+failures));
        return 1;
    }

    private static int nearbyStone(ServerLevel level, BlockPos target) {
        return level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class,
            new net.minecraft.world.phys.AABB(target).inflate(2)).stream()
            .map(e -> e.getItem()).filter(s -> s.is(Items.STONE)).mapToInt(ItemStack::getCount).sum();
    }

    void drill(ServerPlayer player, BlockPos target, boolean permitted) {
        var level=player.serverLevel();
        var hand=InteractionHand.MAIN_HAND;
        var stack=new ItemStack(Core.item("interplanetary_drill"));
        var silk=Modules.module(new ItemStack(Core.item("module_silk")));
        Modules.apply(stack,Modules.state(stack).edit(-1,silk,true));
        int before=nearbyStone(level,target);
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
        int drops=nearbyStone(level,target)-before;
        String result="drill allowed="+permitted+" broken="+broken+" FE="+cell.getEnergyStored()
            +" damage="+stack.getDamageValue()+" silk="+drops;
        System.out.println("F20 "+result);
        check(broken==(permitted?9:0) && 8000-cell.getEnergyStored()==320*broken
            && stack.getDamageValue()==broken && drops==broken, result);
    }

    private void station(ServerPlayer player, BlockPos target) {
        var level=player.serverLevel();
        var pos=target.east(2).above();
        level.setBlockAndUpdate(pos,Block.byItem(Core.item("modification_station")).defaultBlockState());
        var buffer=level.getCapability(Capabilities.EnergyStorage.BLOCK,pos,Direction.UP);
        for (int i=0;i<16;i++) buffer.receiveEnergy(8192,false);
        player.openMenu((net.minecraft.world.MenuProvider)level.getBlockEntity(pos));
        var menu=player.containerMenu;
        int[] revision={0};
        menu.addSlotListener(new ContainerListener() {
            public void slotChanged(AbstractContainerMenu m,int index,ItemStack item) {}
            public void dataChanged(AbstractContainerMenu m,int index,int value) {
                if (index==3) revision[0]=value;
            }
        });
        java.util.function.IntPredicate click=action -> {
            menu.broadcastChanges();
            return menu.clickMenuButton(player,revision[0]*16+action);
        };
        var tool=new ItemStack(Core.item("ascendium_pickaxe"));
        tool.setDamageValue(33);
        tool.set(net.minecraft.core.component.DataComponents.CUSTOM_NAME,Component.literal("V2"));
        player.getInventory().setItem(9,tool);
        menu.quickMoveStack(player,3);
        tool=menu.getSlot(0).getItem();
        menu.getSlot(1).set(new ItemStack(Core.item("module_eternal")));
        menu.broadcastChanges();
        int replay=revision[0]*16;
        check(click.test(0) && !tool.isDamageableItem() && menu.getSlot(1).getItem().isEmpty(),"install");
        check(!menu.clickMenuButton(player,replay),"replay");
        check(click.test(2) && tool.isDamageableItem() && tool.getDamageValue()==33,"toggle off");
        check(click.test(2) && !tool.isDamageableItem(),"toggle on");
        check(click.test(4) && Modules.charge(tool)==8192,"charge");
        menu.getSlot(1).set(new ItemStack(Core.item("module_area")));
        check(!click.test(0) && !menu.getSlot(1).getItem().isEmpty(),"capacity");
        check(click.test(1) && tool.getDamageValue()==33 && tool.isDamageableItem(),"remove");
        menu.getSlot(1).set(new ItemStack(Core.item("module_battery")));
        check(click.test(0) && Modules.capacity(tool)==36000,"battery");
        check(!click.test(1),"occupied return slot");
        menu.getSlot(1).set(new ItemStack(Core.item("thermal_cell")));
        check(click.test(3) && Modules.capacity(tool)==48000 && menu.getSlot(1).getItem().isEmpty(),"upgrade");
        menu.getSlot(1).set(new ItemStack(Core.item("module_silk")));
        check(click.test(0) && tool.getEnchantmentLevel(level.registryAccess().registryOrThrow(Registries.ENCHANTMENT)
            .getHolderOrThrow(net.minecraft.world.item.enchantment.Enchantments.SILK_TOUCH))==1,"silk");
        menu.getSlot(1).set(new ItemStack(Core.item("module_fortune")));
        check(!click.test(0) && Modules.check(tool,Modules.module(menu.getSlot(1).getItem()),-1).equals("conflict"),"fortune conflict");
        var copy=ItemStack.parseOptional(level.registryAccess(),(net.minecraft.nbt.CompoundTag)tool.save(level.registryAccess()));
        check(ItemStack.matches(tool,copy) && copy.getHoverName().getString().equals("V2"),"save and reload");
        var saved=target.offset(4,1,0);
        level.setBlockAndUpdate(saved,Blocks.CHEST.defaultBlockState());
        ((ChestBlockEntity)level.getBlockEntity(saved)).setItem(0,copy);
        player.closeContainer();
        check(player.getInventory().countItem(Core.item("ascendium_pickaxe"))==1
            && player.getInventory().countItem(Core.item("module_eternal"))==1,"close returns items once");
        level.removeBlock(pos,false);
        System.out.println("F20 station errors "+failures);
    }

    private void wide(ServerPlayer player,BlockPos target) {
        var level=player.serverLevel();
        for (var pos:BlockPos.betweenClosed(target.offset(-2,0,-2),target.offset(2,0,2)))
            level.setBlockAndUpdate(pos,Blocks.IRON_ORE.defaultBlockState());
        player.teleportTo(level,8.5,209,8.5,0,90);
        var tool=new ItemStack(Core.item("ascension_pickaxe"));
        for (String name:List.of("area_wide","smelt","collect","filter")) {
            var mod=Modules.module(new ItemStack(Core.item("module_"+name)));
            check(Modules.check(tool,mod,-1).isEmpty(),"wide "+name);
            Modules.apply(tool,Modules.state(tool).edit(-1,mod,true));
        }
        Modules.apply(tool,new Modules.State(1,Modules.state(tool).sockets(),"minecraft:iron_ore",false));
        player.setItemInHand(InteractionHand.MAIN_HAND,tool);
        var hit=new BlockHitResult(Vec3.atCenterOf(target).add(0,.5,0),Direction.UP,target,false);
        player.gameMode.useItemOn(player,level,tool,InteractionHand.MAIN_HAND,hit);
        check(level.getBlockState(target).is(Blocks.IRON_ORE),"no charge");
        var cell=tool.getCapability(Capabilities.EnergyStorage.ITEM);
        for (int i=0;i<3;i++) cell.receiveEnergy(8000,false);
        player.gameMode.useItemOn(player,level,tool,InteractionHand.MAIN_HAND,hit);
        int broken=0;
        for (var pos:BlockPos.betweenClosed(target.offset(-2,0,-2),target.offset(2,0,2)))
            if (level.isEmptyBlock(pos)) broken++;
        int ingots=player.getInventory().countItem(Items.IRON_INGOT);
        System.out.println("F20 wide="+broken+" ingots="+ingots+" FE="+cell.getEnergyStored());
        check(broken==25 && ingots==25 && cell.getEnergyStored()==6000 && tool.getDamageValue()==0,"5x5 smelt collect");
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
        }
        // Check both supported installations, including after reopening a world.
        boolean bonus=server.getPackRepository().getSelectedIds().contains("file/phase20-boss-rewards");
        steps.add(() -> bossLoot(a.player,"minecraft:wither",bonus ? 1 : 0));
        steps.add(() -> bossLoot(a.player,"cataclysm:ignis",bonus ? 3 : 0));
        steps.add(() -> {
            System.out.println("F20 teams reopen="+reopen+" errors "+failures+" boss bonus="+bonus);
        });
        return 1;
    }

    static dev.ftb.mods.ftbteams.api.Team team(Sim s) {
        return FTBTeamsAPI.api().getManager().getTeamForPlayer(s.player).orElseThrow();
    }
}
