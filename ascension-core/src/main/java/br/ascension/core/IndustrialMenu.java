package br.ascension.core;

import br.ascension.core.gear.Modules;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.core.*;
import net.minecraft.world.Container;
import net.minecraft.world.entity.player.*;
import net.minecraft.world.inventory.*;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.items.*;

/** Vanilla container synchronization only. The client never chooses a recipe or FE cost. */
final class IndustrialMenu extends AbstractContainerMenu {
    private static final int OUTPUT = Processor.OUT, FIRST_PLAYER = Processor.RESIDUE + 1;
    private static final int MACHINE=0, FRONT=1, ENERGY_LO=2, ENERGY_HI=3, STATUS=4,
        RECIPE=5, ELAPSED=6, POWER=7, COPIES=8, MISSING=9, FORMATION=10, EXPECTED=11, UPGRADED=12;
    private final SimpleContainerData data = new SimpleContainerData(13);
    private final Processor processor;
    private final Player owner;
    final BlockPos origin;

    IndustrialMenu(int id, Inventory inv, BlockPos origin, Processor processor) {
        super(Controller.MENU.get(), id);
        this.origin = origin;
        this.owner = inv.player;
        this.processor = processor;
        ItemStackHandler inventory = processor == null ? new ItemStackHandler(FIRST_PLAYER) : processor.inventory;
        for (int i=0; i<FIRST_PLAYER; i++) {
            int index=i;
            int x = i==Processor.RESIDUE ? 170 : i==OUTPUT ? 190 : 14 + i%5*18;
            int y = i==Processor.RESIDUE ? 35 : i==OUTPUT ? 53 : 44 + i/5*18;
            addSlot(new SlotItemHandler(inventory, i, x, y) {
                @Override public boolean isActive() {
                    return index!=Processor.RESIDUE || machine().equals(Controller.REFINERY);
                }
                @Override public boolean mayPlace(ItemStack stack) {
                    return index < OUTPUT && (processor == null || processor.accepts(index, stack));
                }
                @Override public void setChanged() {
                    // Dragging/merging may resize the same ItemStack without a handler callback.
                    if (processor != null) processor.touch(index);
                }
            });
        }
        for (int row=0; row<3; row++) for (int col=0; col<9; col++)
            addSlot(new Slot(inv, 9 + row*9 + col, 30 + col*18, 134 + row*18));
        for (int col=0; col<9; col++) addSlot(new Slot(inv, col, 30 + col*18, 192));
        addDataSlots(data);
        if (processor!=null) processor.sync(this);
    }

    @Override public boolean stillValid(Player player) {
        return player==owner && player.isAlive() && (processor==null ||
            (player instanceof ServerPlayer server && !player.isSpectator() && player.mayBuild()
             && player.level()==processor.getLevel() && !processor.isRemoved()
             && Container.stillValidBlockEntity(processor, player) && Modules.canEdit(server,origin)));
    }

    @Override public ItemStack quickMoveStack(Player player, int index) {
        if (index<0 || index>=slots.size() || !stillValid(player)) return ItemStack.EMPTY;
        Slot slot = getSlot(index);
        if (!slot.hasItem() || !slot.mayPickup(player)) return ItemStack.EMPTY;
        ItemStack stack = slot.getItem(), before = stack.copy();
        if (index < FIRST_PLAYER) {
            if (!moveItemStackTo(stack,FIRST_PLAYER,slots.size(),true)) return ItemStack.EMPTY;
        } else {
            if (!moveItemStackTo(stack,0,OUTPUT,false)) return ItemStack.EMPTY;
        }
        if (stack.isEmpty()) slot.setByPlayer(ItemStack.EMPTY);
        else slot.setChanged();
        slot.onTake(player, stack);
        return before;
    }

    @Override public void broadcastChanges() {
        if (processor != null && !processor.isRemoved()) processor.sync(this);
        super.broadcastChanges();
    }

    void sync(Processor.Status status, Batch recipe, int elapsed, int power, int copies, Assembly.Inspection inspection) {
        int energy = processor.energy.getEnergyStored();
        data.set(MACHINE, Controller.MACHINES.indexOf(processor.machine));
        data.set(FRONT, processor.front().get2DDataValue());
        // The wire format is a signed short per property.
        data.set(ENERGY_LO, energy & 0xffff);
        data.set(ENERGY_HI, energy >>> 16);
        data.set(STATUS, status.ordinal());
        data.set(RECIPE, recipe == null ? 0 : Batch.ALL.indexOf(recipe)+1);
        data.set(ELAPSED, elapsed);
        data.set(POWER, power);
        data.set(COPIES, copies);
        Assembly assembly = processor.assembly;
        data.set(MISSING, inspection.part() == null ? 0 : assembly.parts().indexOf(inspection.part()) + 1);
        data.set(FORMATION, inspection.formation().ordinal());
        data.set(EXPECTED, inspection.expected().get2DDataValue());
        data.set(UPGRADED, inspection.upgraded() ? 1 : 0);
    }

    String machine() { return Controller.MACHINES.get(data.get(MACHINE)); }
    Direction front() { return Direction.from2DDataValue(data.get(FRONT)); }
    int energy() { return (data.get(ENERGY_LO)&0xffff) | (data.get(ENERGY_HI)<<16); }
    Processor.Status status() { return Processor.Status.values()[data.get(STATUS)]; }
    Batch recipe() { return data.get(RECIPE)==0 ? null : Batch.ALL.get(data.get(RECIPE)-1); }
    int elapsed() { return data.get(ELAPSED); }
    int power() { return data.get(POWER); }
    int copies() { return data.get(COPIES); }
    Assembly.Inspection inspection() {
        return new Assembly.Inspection(Assembly.Formation.values()[data.get(FORMATION)], missing(),
            Direction.from2DDataValue(data.get(EXPECTED)), data.get(UPGRADED) != 0);
    }

    Assembly assembly() { return Assembly.forMachine(machine()); }

    private Assembly.Part missing() {
        int index = data.get(MISSING)-1;
        return index < 0 ? null : assembly().parts().get(index);
    }
}
