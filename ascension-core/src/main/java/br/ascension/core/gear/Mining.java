package br.ascension.core.gear;

import dev.ftb.mods.ftbultimine.api.FTBUltimineAPI;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.*;
import net.minecraft.world.item.*;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.item.crafting.*;
import net.minecraft.world.item.enchantment.Enchantments;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.fml.ModList;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.enchanting.GetEnchantmentLevelEvent;
import net.neoforged.neoforge.event.entity.player.*;
import net.neoforged.neoforge.event.level.BlockDropsEvent;

final class Mining {
    static void register() {
        NeoForge.EVENT_BUS.addListener(Mining::enchant);
        NeoForge.EVENT_BUS.addListener(Mining::speed);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST,Mining::area);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST,Mining::drops);
    }

    static boolean ultimine(ServerPlayer player) {
        return ModList.get().isLoaded("ftbultimine") && Selection.active(player);
    }
    private static final class Selection {
        static boolean active(ServerPlayer player) {
            return FTBUltimineAPI.api().currentBlockSelection(player).filter(blocks -> !blocks.isEmpty()).isPresent();
        }
    }

    static boolean radial(ItemStack tool) {
        return ModList.get().isLoaded("apotheosis") && Radial.active(tool);
    }

    // Both handlers mine additional blocks on BreakEvent. Keep the optional classes
    // isolated so a profile without Apotheosis can still load the Core.
    private static final class Radial {
        static boolean active(ItemStack tool) {
            // Do not rely on the computed radius alone. A stored affix can be
            // dormant while its category/rarity is being recalculated.
            var affixes=tool.get(dev.shadowsoffire.apotheosis.Apoth.Components.AFFIXES);
            return (affixes!=null && affixes.liveAffixes().anyMatch(
                        dev.shadowsoffire.apotheosis.affix.effect.RadialAffix.class::isInstance))
                || dev.shadowsoffire.apotheosis.socket.gem.bonus.special.RadialBonus.getRadialData(tool)!=null;
        }
    }

    static boolean allowed(ItemStack stack, BlockState state) {
        if (Modules.active(stack,"filter")==null) return true;
        var settings=Modules.state(stack);
        if (settings.filter().isEmpty()) return false;
        String id=BuiltInRegistries.BLOCK.getKey(state.getBlock()).toString();
        return settings.deny()!=settings.filter().equals(id);
    }

    private static void area(PlayerInteractEvent.RightClickBlock event) {
        var player=event.getEntity();
        var tool=event.getItemStack();
        if (event.getHand()!=InteractionHand.MAIN_HAND || player.isShiftKeyDown() || Modules.powered(tool)
            || event.getUseItem()==net.neoforged.neoforge.common.util.TriState.FALSE) return;
        var spec=Modules.active(tool,"area");
        if (spec==null || !tool.isCorrectToolForDrops(player.level().getBlockState(event.getPos()))) return;
        var result=player instanceof ServerPlayer server
            ? PoweredTool.mine(server,new UseOnContext(player,event.getHand(),event.getHitVec()),spec.cost())
            : InteractionResult.SUCCESS;
        event.setCancellationResult(result);
        event.setCanceled(true);
    }

    private static void speed(PlayerEvent.BreakSpeed event) {
        var tool=event.getEntity().getMainHandItem();
        var spec=Modules.active(tool,"speed");
        if (spec!=null && tool.isCorrectToolForDrops(event.getState()))
            event.setNewSpeed(event.getNewSpeed()*(spec.points()==1 ? 1.25f : 1.5f));
    }

    private static void enchant(GetEnchantmentLevelEvent event) {
        var tool=event.getStack();
        if (Modules.limit(tool)==0) return;
        var fortune=Modules.active(tool,"fortune");
        var silk=Modules.active(tool,"silk");
        if (fortune==null && silk==null) return;
        var key=silk!=null ? Enchantments.SILK_TOUCH : Enchantments.FORTUNE;
        if (event.isTargetting(key))
            event.getHolder(key).ifPresent(h -> event.getEnchantments().upgrade(h,silk!=null ? 1 : fortune.points()));
    }

    private static void drops(BlockDropsEvent event) {
        if (!(event.getBreaker() instanceof ServerPlayer player) || player instanceof FakePlayer || player.isCreative()
            || event.getBlockEntity()!=null || event.getDrops().isEmpty()) return;
        var tool=player.getMainHandItem();
        if (!event.getTool().is(tool.getItem()) || Modules.limit(tool)==0 || !tool.isCorrectToolForDrops(event.getState())) return;
        var collect=Modules.active(tool,"collect");
        var smelt=Modules.active(tool,"smelt");
        if (collect==null && smelt==null || !ClaimAccess.canEdit(player,event.getPos())) return;
        var level=event.getLevel();
        boolean silk=tool.getEnchantmentLevel(level.registryAccess()
            .registryOrThrow(net.minecraft.core.registries.Registries.ENCHANTMENT).getHolderOrThrow(Enchantments.SILK_TOUCH))>0;
        var iterator=event.getDrops().iterator();
        while (iterator.hasNext()) {
            var entity=iterator.next();
            var drop=entity.getItem();
            if (drop.isEmpty() || !ClaimAccess.canCollect(player,entity)
                || entity.getTarget()!=null && !entity.getTarget().equals(player.getUUID())) continue;
            if (!silk && smelt!=null && drop.isComponentsPatchEmpty()) {
                var input=new SingleRecipeInput(drop.copyWithCount(1));
                var recipe=level.getRecipeManager().getRecipeFor(RecipeType.SMELTING,input,level);
                if (recipe.isPresent()) {
                    var result=recipe.get().value().assemble(input,level.registryAccess());
                    int count=result.getCount()*drop.getCount();
                    if (!result.isEmpty() && count<=result.getMaxStackSize() && Charge.spend(tool,smelt.cost()*drop.getCount())) {
                        drop=result.copyWithCount(count);
                        entity.setItem(drop);
                    }
                }
            }
            if (collect!=null && (player.getInventory().getFreeSlot()!=-1 || player.getInventory().getSlotWithRemainingSpace(drop)!=-1)
                && Charge.spend(tool,collect.cost())) {
                player.getInventory().add(drop);
                if (drop.isEmpty()) iterator.remove();
            }
        }
    }
}
