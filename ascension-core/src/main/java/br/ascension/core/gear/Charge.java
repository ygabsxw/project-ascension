package br.ascension.core.gear;

import com.mojang.serialization.Codec;
import net.minecraft.core.component.DataComponentType;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredHolder;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.neoforged.neoforge.energy.IEnergyStorage;

final class Charge implements IEnergyStorage {
    static final DeferredRegister.DataComponents COMPONENTS =
        DeferredRegister.createDataComponents(Registries.DATA_COMPONENT_TYPE, "ascensioncore");
    private static final DeferredHolder<DataComponentType<?>, DataComponentType<Integer>> ENERGY =
        COMPONENTS.registerComponentType("gear_energy", builder -> builder.persistent(Codec.intRange(0, Integer.MAX_VALUE))
            .networkSynchronized(ByteBufCodecs.VAR_INT));
    private static final DeferredHolder<DataComponentType<?>, DataComponentType<Boolean>> ACTIVE_MODE =
        COMPONENTS.registerComponentType("gear_active_mode", builder -> builder.persistent(Codec.BOOL)
            .networkSynchronized(ByteBufCodecs.BOOL));
    private static final int TRANSFER_RATE = 8192;

    interface Cell {
        int capacity();
    }

    private final ItemStack stack;


    Charge(ItemStack stack) {
        this.stack = stack;
    }

    static void registerComponents(IEventBus bus) {
        COMPONENTS.register(bus);
    }

    static int level(ItemStack stack) {
        return new Charge(stack).getEnergyStored();
    }

    static int price(ItemStack stack, int amount) {
        if (amount<=0) return 0;
        var efficiency = Modules.active(stack,"efficiency");
        if (efficiency==null) return amount;
        return Math.max(1,(int)((long)amount * (efficiency.tier()==5 ? 60 : 75) / 100));
    }

    static void clamp(ItemStack stack) {
        Charge cell = new Charge(stack);
        cell.set(cell.getEnergyStored());
    }

    static boolean spend(ItemStack stack, int amount) {
        if (amount<=0) return false;
        amount = price(stack,amount);
        Charge cell = new Charge(stack);
        int current = cell.getEnergyStored();
        if (current < amount) {
            return false;
        }
        cell.set(current - amount);
        return true;
    }

    // Transfers move stored energy, never a discounted ability cost.
    static void transfer(ItemStack from, ItemStack to, int maximum) {
        if (from==to || maximum<=0) return;
        Charge source=new Charge(from);
        int current=source.getEnergyStored();
        int sent=new Charge(to).receiveEnergy(Math.min(maximum,current),false);
        if (sent>0) source.set(current-sent);
    }

    @Override
    public int receiveEnergy(int maximum, boolean simulate) {
        int current = getEnergyStored();
        int accepted = Math.max(0, Math.min(Math.min(maximum, TRANSFER_RATE), getMaxEnergyStored() - current));
        if (!simulate && accepted > 0) {
            set(current + accepted);
        }
        return accepted;
    }

    @Override
    public int extractEnergy(int maximum, boolean simulate) {
        if (!canExtract()) {
            return 0;
        }
        int current = getEnergyStored();
        int sent = Math.max(0, Math.min(current, Math.min(maximum, TRANSFER_RATE)));
        if (!simulate && sent > 0) {
            set(current - sent);
        }
        return sent;
    }

    @Override
    public int getEnergyStored() {
        return Mth.clamp(stack.getOrDefault(ENERGY, 0), 0, getMaxEnergyStored());
    }

    @Override public int getMaxEnergyStored() {
        int base = Gear.chargeCapacity(stack.getItem());
        var battery = Modules.active(stack,"battery");
        if (battery == null) return base;
        return base + (battery.tier() == 1 ? base/2 : base);
    }
    @Override public boolean canExtract() { return stack.getItem() instanceof Accessories.Accessory item && item.family() == Accessories.Family.ENERGY; }
    @Override public boolean canReceive() { return true; }

    private void set(int value) {
        if (value == 0) {
            stack.remove(ENERGY);
        } else {
            stack.set(ENERGY, value);
        }
    }

    static boolean enabled(ItemStack stack) {
        return stack.getOrDefault(ACTIVE_MODE, false);
    }

    static boolean toggle(ItemStack stack) {
        if (enabled(stack)) {
            stack.remove(ACTIVE_MODE);
            return false;
        }
        stack.set(ACTIVE_MODE, true);
        return true;
    }
}
