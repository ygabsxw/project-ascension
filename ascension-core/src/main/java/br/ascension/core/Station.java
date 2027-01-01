package br.ascension.core;

import br.ascension.core.gear.Modules;
import java.util.function.Supplier;
import net.minecraft.core.*;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.*;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.entity.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.BlockHitResult;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.capabilities.*;
import net.neoforged.neoforge.common.extensions.IMenuTypeExtension;
import net.neoforged.neoforge.energy.EnergyStorage;
import net.neoforged.neoforge.registries.DeferredRegister;

final class Station extends Block implements EntityBlock {
    static final String ID="modification_station";
    static final Supplier<Station> BLOCK=Core.BLOCKS.register(ID,Station::new);
    private static final DeferredRegister<BlockEntityType<?>> TYPES=DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE,Core.ID);
    private static final DeferredRegister<MenuType<?>> MENUS=DeferredRegister.create(Registries.MENU,Core.ID);
    static final Supplier<BlockEntityType<Bench>> TYPE=TYPES.register(ID,
        () -> BlockEntityType.Builder.of(Bench::new,BLOCK.get()).build(null));
    static final Supplier<MenuType<StationMenu>> MENU=MENUS.register(ID,
        () -> IMenuTypeExtension.create((id,inv,data) -> new StationMenu(id,inv,null)));

    static void register(IEventBus bus) {
        Core.ITEMS.registerSimpleBlockItem(ID,BLOCK);
        TYPES.register(bus);
        MENUS.register(bus);
        bus.addListener((RegisterCapabilitiesEvent event) ->
            event.registerBlockEntity(Capabilities.EnergyStorage.BLOCK,TYPE.get(),(bench,side) -> bench.buffer));
    }

    private Station() {
        super(Properties.of().strength(5,12).sound(SoundType.METAL).requiresCorrectToolForDrops()
            .noOcclusion().pushReaction(PushReaction.BLOCK));
    }
    @Override public BlockEntity newBlockEntity(BlockPos pos,BlockState state) { return new Bench(pos,state); }

    @Override protected InteractionResult useWithoutItem(BlockState state,Level level,BlockPos pos,Player player,BlockHitResult hit) {
        if (player instanceof ServerPlayer server && !player.isSpectator() && player.mayBuild()
            && Modules.canEdit(server,pos) && level.getBlockEntity(pos) instanceof Bench bench)
            player.openMenu(bench);
        return InteractionResult.sidedSuccess(level.isClientSide);
    }

    // A single block event pairs the two catalogue indices even if the menu
    // closes in the same tick. Never broadcast stacks, names or components.
    record Piece(String id,boolean area,float depth) {}
    static final Piece[] PIECES=Core.read("bench_items",Piece[].class);
    static final int COMMIT=64, DURATION=80;

    static int piece(net.minecraft.world.item.ItemStack stack) {
        if (stack.isEmpty()) return 0;
        String id=Modules.id(stack);
        boolean area=Modules.powered(stack) && Modules.area(stack);
        for (int i=0;i<PIECES.length;i++)
            if (PIECES[i].area()==area && id.equals(Core.ID+":"+PIECES[i].id())) return i+1;
        return 0;
    }

    @Override protected boolean triggerEvent(BlockState state,Level level,BlockPos pos,int event,int value) {
        int gear=event-1, module=value&(COMMIT-1);
        if (gear<0 || gear>PIECES.length || value<0 || value>=2*COMMIT || module>Modules.DISPLAY.size()
                || !(level.getBlockEntity(pos) instanceof Bench bench)) return false;
        if (level.isClientSide) {
            if ((value&COMMIT)!=0) {
                bench.confirmed=module;
                bench.confirmedGear=gear;
                bench.confirmedAt=level.getGameTime();
            } else {
                bench.preview=module;
                bench.previewGear=gear;
            }
        }
        return true;
    }

    // Only energy belongs to the block. Each open container holds its owner's stacks.
    static final class Bench extends BlockEntity implements MenuProvider {
        final class Buffer extends EnergyStorage {
            Buffer() { super(256_000,8192,0); }
            @Override public int receiveEnergy(int amount,boolean simulate) {
                if (isRemoved()) return 0;
                int accepted=super.receiveEnergy(Math.max(0,amount),simulate);
                if (!simulate && accepted>0) setChanged();
                return accepted;
            }
            void restore(int value) { energy=Math.clamp(value,0,capacity); }
            void use(int amount) { energy-=amount; setChanged(); }
        }
        final Buffer buffer=new Buffer();
        private java.util.UUID previewOwner;
        int preview, confirmed, previewGear, confirmedGear;
        long confirmedAt;

        void preview(Player owner,int gear,Modules.Spec spec) {
            boolean clear=gear==0 && spec==null;
            if (level==null || isRemoved() || (clear && !owner.getUUID().equals(previewOwner))) return;
            previewOwner=clear ? null : owner.getUUID();
            level.blockEvent(worldPosition,BLOCK.get(),gear+1,spec==null ? 0 : Modules.DISPLAY.indexOf(spec)+1);
        }

        void confirm(int gear,int code) {
            if (level!=null && !isRemoved()) level.blockEvent(worldPosition,BLOCK.get(),gear+1,COMMIT|code);
        }

        Bench(BlockPos pos,BlockState state) { super(TYPE.get(),pos,state); }
        @Override protected void saveAdditional(CompoundTag tag,HolderLookup.Provider registries) {
            super.saveAdditional(tag,registries);
            tag.putInt("Energy",buffer.getEnergyStored());
        }
        @Override protected void loadAdditional(CompoundTag tag,HolderLookup.Provider registries) {
            super.loadAdditional(tag,registries);
            buffer.restore(tag.getInt("Energy"));
        }
        @Override public Component getDisplayName() { return BLOCK.get().getName(); }
        @Override public StationMenu createMenu(int id,Inventory inventory,Player player) {
            return new StationMenu(id,inventory,this);
        }
    }
}
