package br.ascension.qa;

import br.ascension.core.*;
import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Husk;
import net.minecraft.world.InteractionHand;
import net.minecraft.core.*;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.*;
import net.minecraft.world.MenuProvider;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.capabilities.Capabilities;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.common.NeoForge;

/** Test JAR only. An opt-in photo stage in a disposable integrated world. */
@Mod(value="ascensiongallery", dist=Dist.CLIENT)
public class Gallery {
    private static final String[] FAMILIES = {"ascendium","abyssal","lunar","solar","cryogenic","void","astral","interplanetary","ascension"};
    private static final String[] PANELS = {"exotic_refinery","precision_assembler","ascension_fabricator"};
    private static final String[] PHOTOS = {"a-front","a-side","a-back","b-front","b-side","b-back",
        "mixed","materials","industry","refinery","assembler","fabricator","formation","hand","inventory","drop","combat","c-front","c-side","c-back","frames","devices","third","crouch",
        "column","line","ring","star","idle","press-idle","core-idle","refinery-idle","area","legacy","farm","implements","station","configuration","wall","floor"};
    private static final EquipmentSlot[] SLOTS = {EquipmentSlot.HEAD,EquipmentSlot.CHEST,EquipmentSlot.LEGS,EquipmentSlot.FEET};
    private static final String[] TYPES = {"helmet","chestplate","leggings","boots"};
    private final List<ArmorStand> models=new ArrayList<>();
    private final Path dir=Path.of("screenshots","core");
    private static final List<String> SPECIALS=List.of("interplanetary_drill","interplanetary_excavator",
        "astral_multitool","ascension_multitool","prospector");
    private static final List<String> ACCESSORIES=List.of("energy_ring","orbital_amulet","magnetizer",
        "vital_core","thermal_stabilizer","dimensional_ring");
    private static final List<String> STAR_ITEMS=List.of("industrial_domain","energy_domain","space_domain","quantum_domain",
        "arcane_domain","biotic_domain","dimensional_domain","computing_domain",
        "precision_rotor","thermal_cell","orbital_sensor","resonator",
        "ancestral_shard","ascension_star","ascension_insignia","ascension_star_block");
    private int motionFrame;
    private volatile int watchOutput=-1;
    private final boolean benchTest=Files.isRegularFile(Path.of("F20_BENCH"));
    private final boolean workshopTest=Files.isRegularFile(Path.of("F20_WORKSHOP"));
    private final boolean moduleTest=Files.isRegularFile(Path.of("F20_CARTRIDGES"));
    private final boolean starTest=Files.isRegularFile(Path.of("F20_STAR"));
    private final boolean mineralTest=Files.isRegularFile(Path.of("F20_MINERALS"));
    private final boolean accessoryTest=Files.isRegularFile(Path.of("F20_ACCESSORIES"));
    private final boolean specialTest=Files.isRegularFile(Path.of("F20_SPECIALS"));
    private final boolean modelsTest=Files.isRegularFile(Path.of("F20_MODELS"));
    private final int[] order=benchTest ? new int[]{0,36,37,9,10,11,12,13,17,18,15,14} :
        workshopTest ? new int[]{0,8,24,25,26,17,18,9,10,11,27,12,28,29,30,31,36,37} :
        moduleTest ? new int[]{0,20,21,32,34,35,13,14,15,36,37} :
        starTest ? new int[]{0,20,21,32,34,35,13,14,15,64} :
        mineralTest ? java.util.stream.IntStream.concat(
        java.util.stream.IntStream.of(0,7,20,21,32,13,14,15),
        java.util.stream.IntStream.concat(java.util.stream.IntStream.range(40,64),java.util.stream.IntStream.of(38,39))).toArray() :
        accessoryTest ? new int[]{0,20,21,32,34,13,14,15,22} :
        specialTest ? new int[]{0,20,21,32,34,35,13,14,15,22} :
        modelsTest ? new int[]{0,3,17,20,13,14,15,34,35,22} :
        Files.isRegularFile(Path.of("F20_CONTROLS")) ? new int[]{0,36,37} :
        Files.isRegularFile(Path.of("F20_TOOLS")) ? new int[]{0,13,14,15,20,34,35} :
        Files.isRegularFile(Path.of("F20_MATERIALS")) ? surfacesOrder() :
        Files.isRegularFile(Path.of("F20_LEGACY")) ? new int[]{33} : new int[]{0,1,2,3,4,5,6,7,8,24,25,26,9,10,11,27,12,28,29,30,31,13,14,15,16,17,18,19,20,21,32,34,35,36,37,38,39,22,23};
    private static final List<String> STORAGE=List.of(
        "raw_ascendium","raw_abyssium","raw_lunarium","raw_solarite","raw_cryonite","raw_voidium","raw_astralium",
        "ascendium_ingot","abyssium_ingot","lunarium_ingot","solarite_ingot","cryonite_crystal","voidium_ingot","astralium_ingot",
        "ascendium_alloy","abyssal_alloy","lunasteel","solar_alloy","cryogenic_alloy","interplanetary_alloy",
        "void_alloy","astral_alloy","quantum_alloy","ascension_alloy","ascension_star");
    private static int[] surfacesOrder() {
        return java.util.stream.IntStream.concat(java.util.stream.IntStream.of(0,36,37),
            java.util.stream.IntStream.range(40,40+STORAGE.size())).toArray();
    }
    private int stage=-1, shot=-1;
    private volatile long ready;
    private boolean busy;
    private volatile int targetId;
    private boolean struck;

    public Gallery() throws IOException {
        if (!Files.isRegularFile(Path.of("F20_DISPOSABLE")) || !Files.isRegularFile(Path.of("F20_PHOTOS"))) return;
        Files.createDirectories(dir);
        NeoForge.EVENT_BUS.addListener((ScreenEvent.Opening e) ->
            System.out.println("F20 screen "+e.getNewScreen().getClass().getSimpleName()+" "+e.getNewScreen().getTitle().getString()));
        if (workshopTest) NeoForge.EVENT_BUS.addListener((net.neoforged.neoforge.event.tick.ServerTickEvent.Post e)->{
            if (watchOutput<0) return;
            var level=e.getServer().overworld();
            var output=level.getCapability(Capabilities.ItemHandler.BLOCK,panel(0),Direction.EAST);
            int count=output.extractItem(10,64,true).getCount();
            if (count>watchOutput) {
                System.out.println("F20 refined "+watchOutput+" -> "+count+" tick="+level.getGameTime());
                watchOutput=-1;
                ready=System.nanoTime()+250_000_000L;
            }
        });
        NeoForge.EVENT_BUS.addListener(this::frame);
    }

    private void frame(RenderFrameEvent.Post event) {
        var mc=Minecraft.getInstance();
        var server=mc.getSingleplayerServer();
        if (server==null || mc.level==null || mc.player==null || mc.getOverlay()!=null || busy) return;
        if (mc.screen!=null && mc.screen.getClass().getSimpleName().equals("DemoIntroScreen")) mc.setScreen(null);
        if (stage==-1 && mc.screen!=null) return;
        if (ready==0) {
            mc.options.pauseOnLostFocus=false;
            ready=System.nanoTime()+6_000_000_000L;
            return;
        }
        if (System.nanoTime()<ready || mc.isPaused()) return;
        if (stage==24 && watchOutput>=0) throw new IllegalStateException("Refinery did not produce");
        if (stage==16 && !struck) {
            var target=mc.level.getEntity(targetId);
            if (target==null || mc.gameMode==null) throw new IllegalStateException("Missing practice target");
            mc.gameMode.attack(mc.player,target);
            mc.player.swing(InteractionHand.MAIN_HAND);
            struck=true;
            ready=System.nanoTime()+190_000_000L;
            return;
        }
        if (benchTest && stage==36) exportSuits(mc);
        if (stage==14 && !(mc.screen instanceof InventoryScreen))
            throw new IllegalStateException("Expected inventory for the equipment photo");
        if (stage>=0) {
            try (var image=Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
                String name=stage>=40 ? "surface-"+STORAGE.get(stage-40) : PHOTOS[stage];
                if (benchTest) name="bench-"+switch(stage) {
                    case 9 -> "confirmed";
                    case 10 -> "installed";
                    case 11 -> "idle";
                    case 12 -> "sequence-"+motionFrame;
                    case 13 -> "done";
                    case 17 -> "evolution";
                    case 15 -> "helmet";
                    case 18 -> "reset";
                    default -> name;
                };
                else if (workshopTest) {
                    if (stage==17 || stage==18) name=stage==17 ? "pause" : "resume";
                    if (stage==17 || stage==18 || stage>=24 && stage<=26 || stage>=29 && stage<=31) {
                        boolean expected=stage==18 || stage>=24 && stage<=26;
                        for (int i=0;i<3;i++) {
                            if (mc.level.getBlockState(panel(i)).getValue(BlockStateProperties.LIT)!=expected)
                                throw new IllegalStateException("Unexpected running state "+PANELS[i]+" stage "+stage);
                        }
                    }
                    if (stage>=24 && stage<=26 && motionFrame<5) name+="-"+motionFrame;
                    name="workshop-"+name;
                }
                else if (moduleTest) name="module-"+name;
                else if (starTest && stage<40) name="star-"+name;
                else if (mineralTest && stage<38 && stage!=7) name="mineral-"+name;
                else if (accessoryTest) name="accessory-"+name;
                else if (specialTest) name="special-"+name;
                System.out.printf(Locale.ROOT,"F20 PHOTO %s %s fps=%d mspt=%.2f heapMiB=%d%n", name,mc.screen,
                    mc.getFps(),server.getAverageTickTimeNanos()/1e6,
                    (Runtime.getRuntime().totalMemory()-Runtime.getRuntime().freeMemory()) >> 20);
                image.writeToFile(dir.resolve(name+".png"));
            } catch (IOException e) { throw new IllegalStateException(e); }
        }
        if (motionFrame<(benchTest?12:5) && ((benchTest && stage==12) || (workshopTest && stage>=24 && stage<=26))) {
            motionFrame++;
            ready=System.nanoTime()+(benchTest?205_000_000L:210_000_000L);
            return;
        }
        motionFrame=0;
        if (++shot==order.length) {
            busy=true;
            mc.stop();
            return;
        }
        stage=order[shot];
        if (stage==15) mc.setScreen(null);
        mc.options.hideGui=benchTest && stage!=37 && stage!=9 && stage!=14 || stage>=40 || stage==36 || stage==38 || stage==39 || stage<9 || stage==15 || (stage>=17 && stage!=21 && stage!=27 && stage!=32 && stage<34);
        if (stage==22) mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_FRONT);
        if (stage==23) mc.options.keyShift.setDown(true);
        var uuid=mc.player.getUUID();
        int index=stage;
        busy=true;
        server.execute(() -> {
            try {
                var player=server.getPlayerList().getPlayer(uuid);
                if (player==null || player.serverLevel()!=server.overworld()) throw new IllegalStateException("No local player");
                scene(player,index);
                ready=System.nanoTime()+(index==27 ? 17L : index==0 || index==8 ? 5L : 2L)*1_000_000_000L;
                if (workshopTest && index==24) {
                    var output=player.serverLevel().getCapability(Capabilities.ItemHandler.BLOCK,panel(0),Direction.EAST);
                    watchOutput=output.extractItem(10,64,true).getCount();
                    ready=System.nanoTime()+12_000_000_000L;
                }
                if (benchTest && index!=0) {
                    long ms=switch(index) {
                        case 9 -> 2070;
                        case 10 -> 260;
                        case 12 -> 190;
                        case 17 -> 1850;
                        case 15 -> 1740;
                        case 11,13,18 -> 3400;
                        default -> 1600;
                    };
                    ready=System.nanoTime()+ms*1_000_000L;
                }
                mc.execute(() -> {
                    if (index==14) mc.setScreen(benchTest ? new InventoryScreen(mc.player) {
                        @Override public void render(net.minecraft.client.gui.GuiGraphics g,int x,int y,float ticks) {
                            super.render(g,0,0,ticks);
                        }
                    } : new InventoryScreen(mc.player));
                    busy=false;
                });
            } catch (Throwable t) {
                t.printStackTrace();
                mc.execute(mc::stop);
            }
        });
    }

    // Export the actual inventory faces, including every compound rotation.
    private void exportSuits(Minecraft mc) {
        var pieces=new LinkedHashMap<String,Object>();
        for (var family:FAMILIES) for (var slot:TYPES) {
            String id=family+"_"+slot;
            var model=mc.getItemRenderer().getModel(Core.item(id).getDefaultInstance(),mc.level,null,0);
            if (!(model instanceof br.ascension.core.client.SuitItems suit) || !(suit.depth()>0 && suit.depth()<8))
                throw new IllegalStateException("Invalid armour model "+id+" "+model);
            var faces=new ArrayList<float[][]>();
            for (var face:model.getQuads(null,null,net.minecraft.util.RandomSource.create(0))) {
                int[] data=face.getVertices();
                var sprite=face.getSprite();
                var points=new float[4][5];
                for (int i=0;i<4;i++) {
                    int offset=i*data.length/4;
                    for (int a=0;a<3;a++) points[i][a]=Float.intBitsToFloat(data[offset+a])*16-8;
                    points[i][3]=Math.round(sprite.getUOffset(Float.intBitsToFloat(data[offset+4]))*64);
                    points[i][4]=Math.round(sprite.getVOffset(Float.intBitsToFloat(data[offset+5]))*32);
                }
                faces.add(points);
            }
            if (faces.size()<12) throw new IllegalStateException("Incomplete "+id);
            pieces.put(id,Map.of("faces",faces,"depth",suit.depth(),"upright",suit.upright()));
        }
        try {
            Files.writeString(dir.resolve("suits.json"),new com.google.gson.Gson().toJson(pieces));
        } catch (IOException e) { throw new IllegalStateException(e); }
        System.out.println("F20 BAKED "+pieces.size()+" suits");
    }

    private static void place(ServerLevel level, BlockPos pos, String key) {
        level.setBlockAndUpdate(pos,BuiltInRegistries.BLOCK.getOptional(Core.id(key)).orElseThrow().defaultBlockState());
    }

    private static BlockPos panel(int i) { return new BlockPos((i-1)*6,221,0); }

    private static void machine(ServerLevel level, int i) {
        var at=panel(i);
        Assembly plan=Assembly.forMachine(PANELS[i]);
        for (Assembly.Part part:plan.parts()) place(level,part.position(at,Direction.SOUTH),part.id());
        if (plan.upgrade()!=null) place(level,plan.upgrade().position(at,Direction.SOUTH),plan.upgrade().id());
        level.setBlockAndUpdate(at,BuiltInRegistries.BLOCK.get(Core.id(PANELS[i])).defaultBlockState()
            .setValue(BlockStateProperties.HORIZONTAL_FACING,Direction.SOUTH));
        var fe=level.getCapability(Capabilities.EnergyStorage.BLOCK,at,Direction.UP);
        for (int n=0;n<200;n++) fe.receiveEnergy(8192,false);
        var inv=level.getCapability(Capabilities.ItemHandler.BLOCK,at,Direction.WEST);
        var b=Batch.ALL.stream().filter(r->r.id().equals(List.of("ascendium_ingot","precision_rotor","ascension_star").get(i))).findFirst().orElseThrow();
        int slot=0;
        for (var id:b.inputs()) inv.insertItem(slot++,new ItemStack(Batch.item(id),16),false);
        if (b.sample()!=null) inv.insertItem(slot,new ItemStack(Batch.item(b.sample())),false);
    }

    // Use the actual layout and connected block states for the offline viewer.
    private static void recordWorkshop(ServerLevel level,int i) {
        var plan=Assembly.forMachine(PANELS[i]);
        var blocks=new ArrayList<>(plan.parts());
        if (plan.upgrade()!=null) blocks.add(plan.upgrade());
        for (var part:blocks) {
            var pos=part.position(panel(i),Direction.SOUTH);
            var state=level.getBlockState(pos);
            var flags=new java.util.StringJoiner(",");
            state.getValues().forEach((key,value)->flags.add(key.getName()+"="+value));
            System.out.printf("F20 LAYOUT %s %s %d %d %d %s%n",PANELS[i],part.id(),
                part.right(),part.y(),-part.back(),flags);
        }
    }

    private static void testFlight(ServerPlayer player) {
        var chest=new ItemStack(Core.item("solar_chestplate"));
        var jet=br.ascension.core.gear.Modules.module(new ItemStack(Core.item("module_flight")));
        br.ascension.core.gear.Modules.apply(chest,br.ascension.core.gear.Modules.state(chest).edit(-1,jet,true));
        chest.getCapability(Capabilities.EnergyStorage.ITEM).receiveEnergy(8000,false);
        player.setItemSlot(EquipmentSlot.CHEST,chest);
        player.setOnGround(false);
        player.setXRot(-40);
        player.setSprinting(true);
        for (int i=0;i<22;i++)
            NeoForge.EVENT_BUS.post(new net.neoforged.neoforge.event.tick.PlayerTickEvent.Post(player));
        System.out.println("F20 jet allowed="+player.server.isFlightAllowed()+" remaining="+
            br.ascension.core.gear.Modules.charge(chest)+" motion="+player.getDeltaMovement());
        player.setSprinting(false);
        player.setItemSlot(EquipmentSlot.CHEST,ItemStack.EMPTY);
    }

    private static ItemStack special(ServerPlayer player,int id,boolean area) {
        var stack=Core.item(SPECIALS.get(id)).getDefaultInstance();
        if (area) {
            player.setShiftKeyDown(true);
            stack.getCapability(Capabilities.EnergyStorage.ITEM).receiveEnergy(8192,false);
            player.setItemSlot(EquipmentSlot.MAINHAND,stack);
            stack.use(player.serverLevel(),player,InteractionHand.MAIN_HAND);
            player.setShiftKeyDown(false);
        }
        return stack;
    }

    private static void specials(ServerPlayer player,int index) {
        var level=player.serverLevel();
        if (index==20) {
            for (int row=0;row<2;row++) for (int i=0;i<SPECIALS.size()-row;i++) {
                var pos=new BlockPos(10+i,222-row,0);
                level.setBlockAndUpdate(pos.north(),Blocks.GRAY_CONCRETE.defaultBlockState());
                var frame=new net.minecraft.world.entity.decoration.ItemFrame(level,pos,Direction.SOUTH);
                frame.setItem(special(player,i,row==1));
                level.addFreshEntity(frame);
            }
            player.getInventory().clearContent();
            player.teleportTo(level,12.5,220,2.6,180,-8);
        } else if (index==15) {
            player.teleportTo(level,-13,220,3,180,32);
            for (int i=0;i<SPECIALS.size();i++) {
                var entity=new ItemEntity(level,-15+i,220.2,1,special(player,i,false),0,0,0);
                entity.setNeverPickUp();
                level.addFreshEntity(entity);
            }
        } else if (index==22) {
            for (int i=0;i<4;i++)
                player.setItemSlot(SLOTS[i],Core.item("interplanetary_"+TYPES[i]).getDefaultInstance());
            player.teleportTo(level,-6,220,7,0,-7);
            player.setItemSlot(EquipmentSlot.OFFHAND,special(player,1,true));
            player.setItemSlot(EquipmentSlot.MAINHAND,special(player,0,true));
        } else if (index==13) {
            player.setItemSlot(EquipmentSlot.OFFHAND,ItemStack.EMPTY);
            for (int i=0;i<4;i++) {
                player.getInventory().setItem(i+1,special(player,i,false));
                player.getInventory().setItem(i+5,special(player,i,true));
            }
            player.setItemSlot(EquipmentSlot.MAINHAND,special(player,4,false));
        } else if (index!=14) {
            player.teleportTo(level,-6,220,5.3,180,4);
            boolean area=index==32 || index==35;
            player.setItemSlot(EquipmentSlot.OFFHAND,special(player,index>=34?2:3,area));
            player.setItemSlot(EquipmentSlot.MAINHAND,special(player,index>=34?1:0,area));
        }
    }

    private static ItemStack accessory(int index) {
        return Core.item(ACCESSORIES.get(index)).getDefaultInstance();
    }

    private static void accessories(ServerPlayer player,int index) {
        var level=player.serverLevel();
        if (index==20) {
            for (int i=0;i<ACCESSORIES.size();i++) {
                var pos=new BlockPos(11+i%3,222-i/3,0);
                level.setBlockAndUpdate(pos.north(),Blocks.GRAY_CONCRETE.defaultBlockState());
                var frame=new net.minecraft.world.entity.decoration.ItemFrame(level,pos,Direction.SOUTH);
                frame.setItem(accessory(i));
                level.addFreshEntity(frame);
            }
            player.teleportTo(level,12.5,220,1.94,180,-10);
        } else if (index==15) {
            player.getInventory().clearContent();
            player.teleportTo(level,-12.5,220,3.6,180,29);
            for (int i=0;i<ACCESSORIES.size();i++) {
                var entity=new ItemEntity(level,-15+i,220.2,1,accessory(i),0,0,0);
                entity.setNeverPickUp();
                level.addFreshEntity(entity);
            }
        } else if (index==22 || index==21) {
            if (index==22) player.teleportTo(level,0,220,7,0,-7);
            else player.teleportTo(level,-6,220,5.3,180,4);
            player.setItemSlot(EquipmentSlot.OFFHAND,accessory(0));
            player.setItemSlot(EquipmentSlot.MAINHAND,accessory(5));
        } else if (index==32) {
            player.setItemSlot(EquipmentSlot.OFFHAND,accessory(1));
            player.setItemSlot(EquipmentSlot.MAINHAND,accessory(3));
        } else if (index==34) {
            player.setItemSlot(EquipmentSlot.OFFHAND,accessory(4));
            player.setItemSlot(EquipmentSlot.MAINHAND,accessory(2));
        } else if (index==13) {
            player.setShiftKeyDown(true);
            player.getMainHandItem().use(level,player,InteractionHand.MAIN_HAND);
            player.setShiftKeyDown(false);
            for (int i=0;i<ACCESSORIES.size();i++) player.getInventory().setItem(i+1,accessory(i));
        }
    }

    private static void minerals(ServerPlayer player,int index) {
        var level=player.serverLevel();
        if (index==20) {
            for (int col=0;col<7;col++) {
                String raw=STORAGE.get(col);
                String sample=raw.substring(4)+"_sample";
                for (int row=0;row<4;row++) {
                    var pos=new BlockPos(8+col,223-row,0);
                    level.setBlockAndUpdate(pos.north(),Blocks.GRAY_CONCRETE.defaultBlockState());
                    var frame=new net.minecraft.world.entity.decoration.ItemFrame(level,pos,Direction.SOUTH);
                    String id=switch(row) {
                        case 0 -> raw;
                        case 1 -> sample;
                        case 2 -> STORAGE.get(7+col);
                        default -> STORAGE.get((col<5?14:15)+col);
                    };
                    frame.setItem(Core.item(id).getDefaultInstance());
                    level.addFreshEntity(frame);
                }
            }
            player.teleportTo(level,11.5,220,3.6,180,-6);
        } else if (index==15) {
            player.teleportTo(level,12,220,6,180,27);
            for (int i=0;i<7;i++) {
                var entity=new ItemEntity(level,9+i,220.2,3,Core.item(STORAGE.get(i)).getDefaultInstance(),0,0,0);
                entity.setNeverPickUp();
                level.addFreshEntity(entity);
            }
        } else if (index!=14) {
            player.teleportTo(level,-6,220,5.3,180,4);
            if (index==13) {
                for (int i=0;i<24;i++)
                    player.getInventory().setItem(9+i,Core.item(STORAGE.get(i)).getDefaultInstance());
                for (int i=0;i<7;i++)
                    player.getInventory().setItem(1+i,Core.item(STORAGE.get(i).substring(4)+"_sample").getDefaultInstance());
            }
            String left=index==21?"raw_solarite":index==32?"raw_cryonite":"voidium_sample";
            String right=index==21?"solarite_ingot":index==32?"cryonite_crystal":"astral_alloy";
            player.setItemSlot(EquipmentSlot.OFFHAND,Core.item(left).getDefaultInstance());
            player.setItemSlot(EquipmentSlot.MAINHAND,Core.item(right).getDefaultInstance());
        }
    }

    private static ItemStack starItem(int i) {
        String id=STAR_ITEMS.get(i);
        if (id.endsWith("_block")) return BuiltInRegistries.BLOCK.getOptional(Core.id(id)).orElseThrow().asItem().getDefaultInstance();
        return Core.item(id).getDefaultInstance();
    }

    private static void starGallery(ServerPlayer player,int index) {
        var level=player.serverLevel();
        if (index==20) {
            for (int i=0;i<STAR_ITEMS.size();i++) {
                var pos=new BlockPos(8+i%8,222-i/8,0);
                level.setBlockAndUpdate(pos.north(),Blocks.GRAY_CONCRETE.defaultBlockState());
                var frame=new net.minecraft.world.entity.decoration.ItemFrame(level,pos,Direction.SOUTH);
                frame.setItem(starItem(i));
                level.addFreshEntity(frame);
            }
            player.teleportTo(level,12,220,3.92,180,-6);
        } else if (index==15) {
            player.teleportTo(level,0,220,4.7,180,24);
            for (int i=0;i<8;i++) {
                var entity=new ItemEntity(level,-3.5+i,220.2,1,starItem(i),0,0,0);
                entity.setNeverPickUp();
                level.addFreshEntity(entity);
            }
        } else if (index!=14) {
            player.teleportTo(level,-6,220,5.3,180,4);
            int left=switch(index) {case 21->8;case 32->10;case 34->4;case 35->3;default->14;};
            int right=switch(index) {case 21->9;case 32->11;case 34->5;case 35->6;default->13;};
            player.setItemSlot(EquipmentSlot.OFFHAND,starItem(left));
            player.setItemSlot(EquipmentSlot.MAINHAND,starItem(right));
            if (index==13) {
                for (int i=0;i<STAR_ITEMS.size();i++) player.getInventory().setItem(9+i+i/8,starItem(i));
            }
        }
    }

    private static void moduleGallery(ServerPlayer player,int index) {
        var level=player.serverLevel();
        var specs=Core.read("modules",br.ascension.core.gear.Modules.Spec[].class);
        if (index==20) {
            for (int i=0;i<specs.length;i++) {
                var pos=new BlockPos(8+i%8,223-i/8,0);
                level.setBlockAndUpdate(pos.north(),Blocks.GRAY_CONCRETE.defaultBlockState());
                var frame=new net.minecraft.world.entity.decoration.ItemFrame(level,pos,Direction.SOUTH);
                frame.setItem(Core.item(specs[i].id()).getDefaultInstance());
                level.addFreshEntity(frame);
            }
            player.teleportTo(level,12,220,3.98,180,-6);
        } else if (index==15) {
            player.teleportTo(level,-7,220,4.1,180,27);
            for (int i=0;i<5;i++) {
                var entity=new ItemEntity(level,-9+i,220.2,1,Core.item("module_"+
                    List.of("battery","vision","heat","shield","synthesis").get(i)).getDefaultInstance(),0,0,0);
                entity.setNeverPickUp();
                level.addFreshEntity(entity);
            }
        } else if (index!=14) {
            player.teleportTo(level,-6,220,5.3,180,4);
            String left=switch(index) {case 21->"battery";case 32->"heat";case 34->"shield";case 35->"area";default->"vision";};
            String right=switch(index) {case 21->"speed";case 32->"cold";case 34->"shield_plus";case 35->"area_wide";default->"synthesis";};
            player.setItemSlot(EquipmentSlot.OFFHAND,Core.item("module_"+left).getDefaultInstance());
            player.setItemSlot(EquipmentSlot.MAINHAND,Core.item("module_"+right).getDefaultInstance());
            if (index==13) for (int i=0;i<specs.length;i++)
                player.getInventory().setItem(i<27?i+9:i-26,Core.item(specs[i].id()).getDefaultInstance());
        }
    }

    private int benchRevision;
    private void watchBench(ServerPlayer player) {
        var menu=player.containerMenu;
        benchRevision=0;
        menu.addSlotListener(new net.minecraft.world.inventory.ContainerListener() {
            public void slotChanged(net.minecraft.world.inventory.AbstractContainerMenu m,int i,ItemStack stack) {}
            public void dataChanged(net.minecraft.world.inventory.AbstractContainerMenu m,int i,int value) {
                if (i==3) benchRevision=value;
            }
        });
    }

    private void confirmBench(ServerPlayer player,int action) {
        var menu=player.containerMenu;
        menu.broadcastChanges();
        int button=benchRevision*16+action;
        if (!menu.clickMenuButton(player,button) || menu.clickMenuButton(player,button))
            throw new IllegalStateException("Bench confirmation or replay failed");
        System.out.println("F20 bench updated "+br.ascension.core.gear.Modules.state(menu.getSlot(0).getItem()).sockets());
    }

    private void scene(ServerPlayer player,int index) {
        var level=player.serverLevel();
        if (benchTest && index==9) {
            confirmBench(player,0);
            return;
        }
        // Closing the player's default menu also sends a close packet, which can
        // otherwise dismiss the inventory just opened by the client.
        if (player.containerMenu!=player.inventoryMenu) player.closeContainer();
        level.setDayTime(4000);
        if (benchTest && index!=0 && index<36) {
            if (index==14) {
                player.getInventory().clearContent();
                for (int row=0;row<4;row++) for (int col=0;col<9;col++)
                    player.getInventory().setItem(((row+1)%4)*9+col,Core.item(FAMILIES[col]+"_"+TYPES[row]).getDefaultInstance());
            }
            if (index==12 || index==17 || index==15) {
                var pos=new BlockPos(-21,220,0);
                player.openMenu((MenuProvider)level.getBlockEntity(pos));
                var menu=player.containerMenu;
                if (benchTest) watchBench(player);
                var tool=Core.item(index==15 ? "ascension_helmet" : "ascension_chestplate").getDefaultInstance();
                if (index==17) {
                    var shield=br.ascension.core.gear.Modules.module(Core.item("module_shield").getDefaultInstance());
                    br.ascension.core.gear.Modules.apply(tool,br.ascension.core.gear.Modules.state(tool).edit(-1,shield,true));
                }
                menu.getSlot(0).set(tool);
                menu.getSlot(1).set(Core.item(index==17 ? "ascension_alloy" : index==15 ? "module_vision" : "module_heat").getDefaultInstance());
                confirmBench(player,index==17 ? 3 : 0);
                player.closeContainer();
            }
            return;
        }
        if (workshopTest && (index==17 || index==18)) {
            for (int i=0;i<3;i++) {
                var switchPos=panel(i).above();
                if (index==17) level.setBlockAndUpdate(switchPos,Blocks.REDSTONE_BLOCK.defaultBlockState());
                else level.removeBlock(switchPos,false);
            }
            return;
        }
        if (moduleTest && index>0 && index<36) {
            moduleGallery(player,index);
            return;
        }
        if (starTest && index!=0 && index<40) {
            starGallery(player,index);
            return;
        }
        if (mineralTest && index>7 && index<38) {
            minerals(player,index);
            return;
        }
        if (accessoryTest && index!=0) {
            accessories(player,index);
            return;
        }
        if (specialTest && index!=0) {
            specials(player,index);
            return;
        }
        if (index>=40) {
            String block=STORAGE.get(index-40)+"_block";
            for (int x=-24;x<=-20;x++) for (int n=0;n<5;n++) {
                place(level,new BlockPos(x,220+n,0),block);
                place(level,new BlockPos(x,219,n+1),block);
            }
            place(level,new BlockPos(-18,220,1),block);
            place(level,new BlockPos(-26,220,1),"precision_casing");
            level.setBlockAndUpdate(new BlockPos(-22,223,8),Blocks.BARRIER.defaultBlockState());
            player.teleportTo(level,-21.5,224,8.5,180,25);
            return;
        }
        if (index==36 || index==37) {
            BlockPos pos=new BlockPos(-21,220,0);
            if (benchTest) player.teleportTo(level,-19.88,220,2.04,158,29);
            else player.teleportTo(level,-19.5,220,2.4,154,28);
            player.getInventory().clearContent();
            if (index==36) {
                if (benchTest) for (var item:BuiltInRegistries.ITEM) {
                    var key=BuiltInRegistries.ITEM.getKey(item);
                    if (!key.getNamespace().equals(Core.ID)) continue;
                    var stack=item.getDefaultInstance();
                    if (br.ascension.core.gear.Modules.limit(stack)<=0) continue;
                    var fits=new StringJoiner(",");
                    for (var spec:br.ascension.core.gear.Modules.DISPLAY)
                        if (br.ascension.core.gear.Modules.check(stack,spec,-1).isEmpty()) fits.add(spec.id());
                    System.out.println("F20 FIT "+key.getPath()+" "+fits);
                }
                if (Files.isRegularFile(Path.of("F20_CONTROLS"))) testFlight(player);
                place(level,pos,"modification_station");
                var energy=level.getCapability(Capabilities.EnergyStorage.BLOCK,pos,Direction.UP);
                for (int n=0;n<12;n++) energy.receiveEnergy(8192,false);
            } else {
                player.openMenu((MenuProvider)level.getBlockEntity(pos));
                var menu=player.containerMenu;
                if (benchTest) watchBench(player);
                var tool=new ItemStack(Core.item("ascension_multitool"));
                var cell=tool.getCapability(Capabilities.EnergyStorage.ITEM);
                for (int n=0;n<25;n++) cell.receiveEnergy(8192,false);
                for (String name:List.of("area_wide","collect","speed","smelt")) {
                    var module=br.ascension.core.gear.Modules.module(new ItemStack(Core.item("module_"+name)));
                    var state=br.ascension.core.gear.Modules.state(tool);
                    br.ascension.core.gear.Modules.apply(tool,state.edit(-1,module,true));
                }
                menu.getSlot(0).set(tool);
                menu.getSlot(1).set(new ItemStack(Core.item("module_efficiency")));
                int slot=9;
                for (String name:List.of("battery","shield","dash","vision","silk","regeneration","eternal","filter","flight"))
                    player.getInventory().setItem(slot++,new ItemStack(Core.item("module_"+name)));
            }
            return;
        }
        if (index==38 || index==39) {
            var surfaces=List.of("ascendium_ingot_block","lunarium_ingot_block","solarite_ingot_block");
            for (int x=0;x<15;x++) for (int n=0;n<5;n++) {
                place(level,new BlockPos(-29+x,220+n,0),surfaces.get(x/5));
                place(level,new BlockPos(-29+x,219,1+n),surfaces.get(x/5));
            }
            level.setBlockAndUpdate(new BlockPos(-22,222,9),Blocks.BARRIER.defaultBlockState());
            player.teleportTo(level,-21.5,223,9.5,180,index==38 ? 12 : 35);
            return;
        }
        if (index==33) {
            for (int i=0;i<3;i++) {
                var at=new BlockPos((i-1)*5,221,0);
                var inv=level.getCapability(Capabilities.ItemHandler.BLOCK,at,Direction.WEST);
                var out=level.getCapability(Capabilities.ItemHandler.BLOCK,at,Direction.EAST);
                var fe=level.getCapability(Capabilities.EnergyStorage.BLOCK,at,Direction.UP);
                if (inv==null || out==null || fe==null || !level.getBlockState(at).is(BuiltInRegistries.BLOCK.get(Core.id(PANELS[i])))
                        || fe.getEnergyStored()==0 || (out.getStackInSlot(10).isEmpty() && inv.getStackInSlot(0).isEmpty()))
                    throw new IllegalStateException("Missing legacy data " + at);
                if (level.getBlockState(at).getValue(BlockStateProperties.LIT))
                    throw new IllegalStateException("Legacy layout should pause");
                System.out.println("F20 legacy "+PANELS[i]+" FE="+fe.getEnergyStored()+" in="+inv.getStackInSlot(0)+" out="+out.getStackInSlot(10));
            }
            player.teleportTo(level,2.5,224,8.1,166,29);
        }
        if (index==0) {
            player.teleportTo(level,22,220,3.15f,180,10);
            level.setWeatherParameters(6000,0,false,false);
            for (var pos:BlockPos.betweenClosed(-29,219,-5,31,219,13))
                level.setBlockAndUpdate(pos,Blocks.SMOOTH_STONE.defaultBlockState());
            for (var pos:BlockPos.betweenClosed(-32,220,-4,33,230,-4))
                level.setBlockAndUpdate(pos,Blocks.GRAY_CONCRETE.defaultBlockState());
        }
        for (var stand:models) stand.discard();
        models.clear();
        if (index<=6 || (index>=17 && index<=19)) {
            player.teleportTo(level,22,220,3.15f,180,10);
            for (int j=0;j<3;j++) {
                String family=FAMILIES[index>=17 ? j+6 : index>=3 ? j+3 : j];
                var stand=new ArmorStand(level,22+(j-1)*1.65,220,0);
                float angle=(index>=17 ? index-17 : index%3)*90;
                stand.setYRot(angle);
                stand.setYHeadRot(angle);
                stand.setYBodyRot(angle);
                stand.setNoBasePlate(true);
                stand.setShowArms(true);
                stand.setRightArmPose(new Rotations(-12,0,7));
                stand.setLeftArmPose(new Rotations(4,0,-7));
                if (index==6) {
                    stand.setRightArmPose(new Rotations(-85+12*j,0,13));
                    stand.setLeftLegPose(new Rotations(32,0,-5));
                    stand.setRightLegPose(new Rotations(-32,0,5));
                    stand.setHeadPose(new Rotations(12,32*j-30,0));
                }
                for (int s=0;s<4;s++) {
                    var part=Core.item((index==6 ? FAMILIES[(j*3+s)%9] : family)+"_"+TYPES[s]).getDefaultInstance();
                    if (index==6 && s==1) part.enchant(level.registryAccess().registryOrThrow(Registries.ENCHANTMENT)
                        .getHolderOrThrow(Enchantments.UNBREAKING),1);
                    stand.setItemSlot(SLOTS[s],part);
                }
                stand.setItemSlot(EquipmentSlot.MAINHAND,Core.item(family.equals("interplanetary") ? "interplanetary_drill" : family+"_"+List.of("axe","sword","shovel").get(j)).getDefaultInstance());
                level.addFreshEntity(stand);
                models.add(stand);
            }
        } else if (index==7) {
            player.teleportTo(level,mineralTest?.5:0,220,mineralTest?4.4:5.6,180,2);
            for (int x=0;x<7;x++) {
                String material=List.of("ascendium","abyssium","lunarium","solarite","cryonite","voidium","astralium").get(x);
                place(level,new BlockPos(x-3,220,0),material+"_ore");
                place(level,new BlockPos(x-3,221,0),"raw_"+material+"_block");
                place(level,new BlockPos(x-3,222,0),material+(x==4?"_crystal_block":"_ingot_block"));
            }
        } else if (index==8) {
            for (var pos:BlockPos.betweenClosed(-3,220,0,3,222,0)) level.removeBlock(pos,false);
            player.teleportTo(level,2.5,224,9.1,168,24);
            level.setBlockAndUpdate(new BlockPos(2,223,9),Blocks.BARRIER.defaultBlockState());
            for (int i=0;i<3;i++) machine(level,i);
            if (workshopTest) for (int i=0;i<3;i++) recordWorkshop(level,i);
        } else if (index==28) {
            var coil=Assembly.forMachine(PANELS[2]).parts().stream().filter(part->part.id().equals("induction_coil")).findFirst().orElseThrow();
            place(level,coil.position(panel(2), Direction.SOUTH),coil.id());
            for (int i=0;i<3;i++) {
                var at=panel(i);
                var out=level.getCapability(Capabilities.ItemHandler.BLOCK,at,Direction.EAST);
                var result=out.extractItem(10,64,true);
                System.out.println("F20 product "+PANELS[i]+" "+result);
                if (!result.is(Core.item(List.of("ascendium_ingot","precision_rotor","ascension_star").get(i))))
                    throw new IllegalStateException("Missing production "+PANELS[i]);
                // Idle after the recorded batch. Remove the remaining feed through the real menu.
                var panel=(MenuProvider)level.getBlockEntity(at);
                var menu=panel.createMenu(1,player.getInventory(),player);
                menu.getSlot(0).remove(64);
                menu.removed(player);
            }
            player.teleportTo(level,2.5,224,9.1,168,24);
        } else if (index>=24 && index<=26 || index>=29 && index<=31) {
            int i=index<=26 ? index-24 : index==31 ? 0 : index-28;
            var at=panel(i);
            if (workshopTest) {
                double dx=i==1 ? 3.55 : 2.4;
                double z=i==1 ? 1.65 : i==2 ? 5.1 : 4;
                double x=at.getX()+.5+dx;
                level.setBlockAndUpdate(BlockPos.containing(x,i==1 ? 220 : 222,z),Blocks.BARRIER.defaultBlockState());
                player.teleportTo(level,x,i==1 ? 221 : 223,z,i==1 ? 128 : i==2 ? 153 : 148,i==1 ? 17 : i==2 ? 25 : 37);
                return;
            }
            double x=at.getX()+.5+(i==1 ? 3.5 : 2.5);
            int z=i==2 ? 5 : 4;
            var ledge=BlockPos.containing(x,222,z);
            level.setBlockAndUpdate(ledge,Blocks.BARRIER.defaultBlockState());
            player.teleportTo(level,x,223,z+.25, i==1 ? 146 : 155, i==2 ? 23 : 33);
        } else if (index<13 || index==27) {
            int i=index==12 || index==27 ? 2 : index-9;
            BlockPos at=panel(i);
            player.teleportTo(level,at.getX()+.5,220,3.5,180,8);
            if (index==12) {
                var coil=Assembly.forMachine(PANELS[2]).parts().stream().filter(part->part.id().equals("induction_coil")).findFirst().orElseThrow();
                level.removeBlock(coil.position(at,Direction.SOUTH),false);
            }
            player.openMenu((MenuProvider)level.getBlockEntity(at),at);
        } else if (index==13) {
            player.teleportTo(level,0,220,3.5,180,12);
            player.setItemSlot(EquipmentSlot.MAINHAND,Core.item("ascendium_pickaxe").getDefaultInstance());
            player.setItemSlot(EquipmentSlot.OFFHAND,Core.item(modelsTest ? "ascension_sword" : "solar_sword").getDefaultInstance());
            int slot=9;
            for (String family:List.of("abyssal","cryogenic","astral")) {
                for (String type:List.of("pickaxe","axe","sword","shovel","hoe","helmet","chestplate","leggings","boots")) {
                    String id=family.equals("abyssal") && type.equals("pickaxe") ? "abyssal_salvage_pick" : family+"_"+type;
                    player.getInventory().setItem(slot++,Core.item(id).getDefaultInstance());
                }
            }
            for (int i=0;i<4;i++)
                player.setItemSlot(SLOTS[i],Core.item("lunar_"+TYPES[i]).getDefaultInstance());
            slot=1;
            for (String id:List.of("energy_ring","orbital_amulet","magnetizer","vital_core","thermal_stabilizer","dimensional_ring"))
                player.getInventory().setItem(slot++,Core.item(id).getDefaultInstance());
        } else if (index==15) {
            player.teleportTo(level,-13,220,3,180,32);
            int x=-15;
            for (String item:List.of("ascendium_pickaxe","lunar_axe","solar_sword","cryogenic_shovel","void_hoe")) {
                var entity=new ItemEntity(level,x++,220.2,1,Core.item(item).getDefaultInstance(),0,0,0);
                entity.setNeverPickUp();
                level.addFreshEntity(entity);
            }
        } else if (index==16) {
            // An ordinary vanilla target in the disposable world, outside the drop display.
            player.teleportTo(level,18.5,220,4,180,11);
            player.getInventory().clearContent();
            player.setItemSlot(EquipmentSlot.MAINHAND,Core.item("solar_sword").getDefaultInstance());
            var husk=new Husk(EntityType.HUSK,level);
            husk.moveTo(18.5,220,1.75,0,0);
            husk.setNoAi(true);
            level.addFreshEntity(husk);
            targetId=husk.getId();
        } else if (index==20) {
            if (modelsTest) {
                player.teleportTo(level,13,220,4.5,180,-10);
                for (int i=0;i<8;i++) {
                    String family=FAMILIES[i==7 ? 8 : i];
                    int row=0;
                    for (String type:List.of("pickaxe","axe","sword","shovel","hoe")) {
                        String id=family.equals("abyssal") && type.equals("pickaxe") ? "abyssal_salvage_pick" : family+"_"+type;
                        var pos=new BlockPos(9+i,224-row++,0);
                        level.setBlockAndUpdate(pos.north(),Blocks.GRAY_CONCRETE.defaultBlockState());
                        var frame=new net.minecraft.world.entity.decoration.ItemFrame(level,pos,Direction.SOUTH);
                        frame.setItem(Core.item(id).getDefaultInstance());
                        level.addFreshEntity(frame);
                    }
                }
                return;
            }
            player.teleportTo(level,12.5,220,4,180,1);
            int x=9;
            for (String id : List.of("abyssal_salvage_pick","solar_axe","void_hoe","cryogenic_shovel",
                    "astral_sword","interplanetary_drill","ascension_multitool")) {
                var pos=new BlockPos(x++,221,0);
                level.setBlockAndUpdate(pos.north(),Blocks.GRAY_CONCRETE.defaultBlockState());
                var frame=new net.minecraft.world.entity.decoration.ItemFrame(level,pos,Direction.SOUTH);
                frame.setItem(Core.item(id).getDefaultInstance());
                level.addFreshEntity(frame);
            }
        } else if (index==21) {
            player.teleportTo(level,12.5,220,4,180,8);
            player.setItemSlot(EquipmentSlot.MAINHAND, Core.item("interplanetary_drill").getDefaultInstance());
            player.setItemSlot(EquipmentSlot.OFFHAND, Core.item("ascension_multitool").getDefaultInstance());
        } else if (index==32) {
            player.setShiftKeyDown(true);
            for (String id:List.of("ascension_multitool","interplanetary_drill")) {
                var stack=Core.item(id).getDefaultInstance();
                stack.getCapability(Capabilities.EnergyStorage.ITEM).receiveEnergy(8192,false);
                player.setItemSlot(EquipmentSlot.MAINHAND,stack);
                stack.use(level,player,InteractionHand.MAIN_HAND);
                if (id.equals("ascension_multitool")) player.setItemSlot(EquipmentSlot.OFFHAND,stack);
            }
            player.setShiftKeyDown(false);
        } else if (index==34 || index==35) {
            if (modelsTest) player.teleportTo(level,-6,220,5.3,180,4);
            player.setItemSlot(EquipmentSlot.MAINHAND,Core.item(index==34?"void_hoe":"solar_axe").getDefaultInstance());
            player.setItemSlot(EquipmentSlot.OFFHAND,Core.item(modelsTest ? (index==34?"cryogenic_shovel":"abyssal_salvage_pick") : (index==34?"lunar_shovel":"cryogenic_pickaxe")).getDefaultInstance());
        } else if (index==22) {
            if (modelsTest) {
                player.teleportTo(level,12.5,220,7,0,-7);
                for (int i=0;i<4;i++)
                    player.setItemSlot(SLOTS[i],Core.item("ascendium_"+TYPES[i]).getDefaultInstance());
                return;
            }
            player.teleportTo(level,12.5,220,6,180,-9);
            player.setItemSlot(EquipmentSlot.MAINHAND,Core.item("interplanetary_drill").getDefaultInstance());
            player.setItemSlot(EquipmentSlot.OFFHAND,Core.item("ascension_multitool").getDefaultInstance());
            for (int i=0;i<4;i++)
                player.setItemSlot(SLOTS[i],Core.item("interplanetary_"+TYPES[i]).getDefaultInstance());
        }
    }
}
