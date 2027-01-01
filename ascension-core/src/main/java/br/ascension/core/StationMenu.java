package br.ascension.core;

import br.ascension.core.gear.Modules;
import br.ascension.core.gear.Modules.Spec;
import br.ascension.core.gear.Modules.State;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.*;
import net.minecraft.world.inventory.*;
import net.minecraft.world.item.*;
import net.neoforged.neoforge.capabilities.Capabilities;

final class StationMenu extends AbstractContainerMenu {
    static final int INSTALL=0,REMOVE=1,TOGGLE=2,UPGRADE=3,CHARGE=4,FILTER=5,MODE=6,SELECT=8;
    static final int SERVICE=1000;
    private final Station.Bench bench;
    private final SimpleContainer storage=new SimpleContainer(3);
    private final SimpleContainerData data=new SimpleContainerData(5);
    private final Player owner;
    private ItemStack previousGear=ItemStack.EMPTY, previousInput=ItemStack.EMPTY;

    StationMenu(int id, Inventory inv, Station.Bench bench) {
        super(Station.MENU.get(),id);
        owner=inv.player;
        this.bench=bench;
        for (int i=0;i<3;i++) {
            int index=i;
            addSlot(new Slot(storage,i,12+30*i,26) {
                @Override public boolean mayPlace(ItemStack stack) {
                    return index==0 ? Modules.limit(stack)>0 : index==1;
                }
            });
        }
        for (int row=0;row<3;row++) for (int col=0;col<9;col++)
            addSlot(new Slot(inv,9+row*9+col,48+18*col,144+18*row));
        for (int i=0;i<9;i++) addSlot(new Slot(inv,i,48+18*i,202));
        addDataSlots(data);
    }
    ItemStack gear() { return storage.getItem(0); }
    ItemStack input() { return storage.getItem(1); }
    int energy() { return (data.get(0)&65535) | data.get(1)<<16; }
    int selected() { return data.get(2); }
    int packet(int action) { return data.get(3)*16+action; }
    private void advance() { data.set(3,(data.get(3)+1)%8); }

    @Override public void broadcastChanges() {
        if (bench!=null) {
            int fe=bench.buffer.getEnergyStored();
            data.set(0,fe&65535);
            data.set(1,fe>>16);
            if (!ItemStack.matches(previousGear,gear()) || !ItemStack.matches(previousInput,input())) {
                if (!ItemStack.matches(previousGear,gear()) && !gear().is(previousGear.getItem())) data.set(2,0);
                int piece=Station.piece(gear());
                if (piece!=Station.piece(previousGear) || Modules.module(previousInput)!=Modules.module(input()))
                    bench.preview(owner,piece,Modules.module(input()));
                previousGear=gear().copy();
                previousInput=input().copy();
                advance();
            }
        }
        super.broadcastChanges();
    }
    @Override public boolean stillValid(Player player) {
        return owner==player && player.isAlive() && (bench==null || player instanceof ServerPlayer server && player.mayBuild()
            && player.level()==bench.getLevel() && !player.isSpectator() && !bench.isRemoved() && Container.stillValidBlockEntity(bench,player)
            && Modules.canEdit(server,bench.getBlockPos()));
    }
    @Override public void removed(Player player) {
        super.removed(player);
        if (bench!=null) bench.preview(owner,0,null);
        if (!player.level().isClientSide) clearContainer(player,storage);
    }
    @Override public ItemStack quickMoveStack(Player player,int index) {
        if (index<0 || index>=slots.size() || !stillValid(player)) return ItemStack.EMPTY;
        var slot=getSlot(index);
        var stack=slot.getItem();
        if (stack.isEmpty() || !slot.mayPickup(player)) return ItemStack.EMPTY;
        var before=stack.copy();
        int target=Modules.limit(stack)>0 ? 0 : 1;
        if (!(index<3 ? moveItemStackTo(stack,3,slots.size(),true) : moveItemStackTo(stack,target,target+1,false)))
            return ItemStack.EMPTY;
        if (stack.isEmpty()) slot.setByPlayer(ItemStack.EMPTY);
        else slot.setChanged();
        slot.onTake(player,stack);
        return before;
    }

    String problem(int action) {
        var gear=gear();
        var state=Modules.state(gear);
        Spec current=state.get(selected());
        if (Modules.limit(gear)==0 || gear.getCount()!=1) return "empty";
        if (state.locked()) return "locked";
        if (action>=SELECT) return state.get(action-SELECT)==null ? "none" : "";
        if (action==CHARGE) {
            if (Modules.charge(gear)>=Modules.capacity(gear)) return "full_cell";
            return energy()==0 ? "energy" : "";
        }
        if (action==MODE) return Modules.powered(gear) ? "" : "invalid";
        if (action==INSTALL) {
            if (!input().isComponentsPatchEmpty()) return "invalid";
            String issue=Modules.check(gear,Modules.module(input()),-1);
            return issue.isEmpty() && energy()<SERVICE ? "energy" : issue;
        }
        if (current==null) return "none";
        return switch(action) {
            case REMOVE -> storage.getItem(2).isEmpty() ? "" : "full";
            case TOGGLE -> state.enabled(selected()) ? "" : Modules.check(gear,current,selected());
            case UPGRADE -> {
                Spec next=current.next();
                if (next==null || !input().is(Core.item(next.materials().getFirst())) || !input().isComponentsPatchEmpty())
                    yield "invalid";
                String issue=Modules.check(gear,next,selected());
                yield issue.isEmpty() && energy()<next.price() ? "energy" : issue;
            }
            case FILTER -> current.group().equals("filter") && input().getItem() instanceof BlockItem ? "" : "sample";
            default -> "invalid";
        };
    }

    private void confirm(Spec spec) {
        int code=Modules.DISPLAY.indexOf(spec)+1;
        // A second installation of the same module must still send a change.
        data.set(4,data.get(4)>0 ? -code : code);
        bench.confirm(Station.piece(gear()),code);
    }

    int confirmation() { return data.get(4); }

    @Override public boolean clickMenuButton(Player player,int button) {
        if (bench==null || player.containerMenu!=this || !stillValid(player)) return false;
        broadcastChanges();
        int action=button&15;
        if (packet(action)!=button || !problem(action).isEmpty()) return false;
        var gear=gear();
        State state=Modules.state(gear);
        int i=selected();
        Spec current=state.get(i);
        if (action>=SELECT) data.set(2,action-SELECT);
        else switch(action) {
            case CHARGE -> {
                var cell=gear.getCapability(Capabilities.EnergyStorage.ITEM);
                if (cell==null) return false;
                int accepted=cell.receiveEnergy(bench.buffer.getEnergyStored(),false);
                if (accepted==0) return false;
                bench.buffer.use(accepted);
            }
            case INSTALL -> {
                var installed=Modules.module(input());
                Modules.apply(gear,state.edit(-1,installed,true));
                data.set(2,state.sockets().size());
                storage.removeItem(1,1);
                bench.buffer.use(SERVICE);
                confirm(installed);
            }
            case REMOVE -> {
                Modules.apply(gear,state.edit(i,null,false));
                storage.setItem(2,new ItemStack(Core.item(current.id())));
                data.set(2,0);
            }
            case TOGGLE -> Modules.apply(gear,state.edit(i,current,!state.enabled(i)));
            case UPGRADE -> {
                Spec next=current.next();
                Modules.apply(gear,state.edit(i,next,state.enabled(i)));
                storage.removeItem(1,1);
                bench.buffer.use(next.price());
                confirm(next);
            }
            case MODE -> Modules.toggleArea(gear);
            case FILTER -> {
                var block=((BlockItem)input().getItem()).getBlock();
                String key=BuiltInRegistries.BLOCK.getKey(block).toString();
                Modules.apply(gear,new State(1,state.sockets(),key,key.equals(state.filter()) && !state.deny()));
            }
            default -> { return false; }
        }
        advance();
        broadcastChanges();
        return true;
    }
}
