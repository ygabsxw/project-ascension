package br.ascension.core.gear;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.DiggerItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Tier;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.ItemAbilities;
import net.neoforged.neoforge.common.ItemAbility;
import net.neoforged.neoforge.common.util.FakePlayer;

final class PoweredTool extends DiggerItem implements Charge.Cell {
    private static final TagKey<Block> MULTITOOL_BLOCKS = TagKey.create(Registries.BLOCK, Gear.id("mineable/multitool"));
    private static final TagKey<Block> AREA_EXCLUSIONS = TagKey.create(Registries.BLOCK, Gear.id("area_exclusions"));

    private final boolean multitool;
    private final boolean excavator;
    private final int capacity;
    private final int energyPerBlock;

    PoweredTool(Tier tier, TagKey<Block> targets, boolean multitool, Properties properties, int capacity, int energyPerBlock) {
        super(tier, multitool ? MULTITOOL_BLOCKS : targets, properties);
        this.multitool = multitool;
        this.excavator = targets.equals(BlockTags.MINEABLE_WITH_SHOVEL);
        this.capacity = capacity;
        this.energyPerBlock = energyPerBlock;
    }

    @Override public int capacity() { return capacity; }

    @Override
    public boolean canPerformAction(ItemStack stack, ItemAbility action) {
        return action == (excavator ? ItemAbilities.SHOVEL_DIG : ItemAbilities.PICKAXE_DIG)
            || (multitool && (action == ItemAbilities.AXE_DIG || action == ItemAbilities.SHOVEL_DIG));
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (hand != InteractionHand.MAIN_HAND || !player.isShiftKeyDown()) {
            return InteractionResultHolder.pass(stack);
        }
        if (!level.isClientSide()) {
            player.displayClientMessage(Gear.hint(Charge.toggle(stack) ? "tool.area" : "tool.single"), true);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide());
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Player user = context.getPlayer();
        if (user == null || user.isShiftKeyDown() || context.getHand() != InteractionHand.MAIN_HAND
            || !Charge.enabled(context.getItemInHand())) {
            return InteractionResult.PASS;
        }
        if (!(user instanceof ServerPlayer player)) {
            return context.getLevel().isClientSide() ? InteractionResult.SUCCESS : InteractionResult.PASS;
        }
        if (player instanceof FakePlayer || player.gameMode.getGameModeForPlayer() != GameType.SURVIVAL || player.getCooldowns().isOnCooldown(this)) {
            return InteractionResult.FAIL;
        }

        ServerLevel level = player.serverLevel();
        ItemStack stack = context.getItemInHand();
        BlockPos origin = context.getClickedPos();
        Direction face = context.getClickedFace();
        if (!isLoaded(level, origin)) {
            return InteractionResult.FAIL;
        }
        float hardness = level.getBlockState(origin).getDestroySpeed(level, origin);
        if (hardness < 0 || hardness > 20 || !eligible(player, origin, face, stack, 20, false)) {
            return InteractionResult.FAIL;
        }
        if (Charge.level(stack) < energyPerBlock) {
            player.displayClientMessage(Gear.hint("tool.no_charge"), true);
            return InteractionResult.FAIL;
        }

        // NeoForge posts BreakEvent from this path and calculates drops with the held stack.
        if (!destroy(player, origin, stack)) {
            return InteractionResult.FAIL;
        }
        int destroyed = 1;
        float hardnessLimit = Math.min(20, Math.max(3, hardness * 1.5F));
        BlockPos horizontal = switch (face.getAxis()) {
            case X -> new BlockPos(0, 0, 1);
            case Y, Z -> new BlockPos(1, 0, 0);
        };
        BlockPos vertical = face.getAxis() == Direction.Axis.Y ? new BlockPos(0, 0, 1) : new BlockPos(0, 1, 0);
        for (int row = -1; row <= 1; row++) {
            for (int column = -1; column <= 1; column++) {
                if (row == 0 && column == 0) {
                    continue;
                }
                if (stack.isEmpty() || player.getMainHandItem() != stack || Charge.level(stack) < energyPerBlock) {
                    break;
                }
                BlockPos target = origin.offset(horizontal.multiply(column)).offset(vertical.multiply(row));
                if (eligible(player, target, face, stack, hardnessLimit, true) && destroy(player, target, stack)) {
                    destroyed++;
                }
            }
        }
        player.getCooldowns().addCooldown(this, 10 + destroyed * 2 + (int) hardness);
        level.playSound(null, origin, SoundEvents.PISTON_CONTRACT, SoundSource.PLAYERS, 0.55F, 1.3F);
        return InteractionResult.CONSUME;
    }

    private boolean destroy(ServerPlayer player, BlockPos target, ItemStack stack) {
        if (!player.gameMode.destroyBlock(target)) {
            return false;
        }
        if (!stack.isEmpty()) {
            Charge.spend(stack, energyPerBlock);
        }
        return true;
    }

    private boolean eligible(ServerPlayer player, BlockPos target, Direction face, ItemStack stack, float hardnessLimit,
                             boolean checkSight) {
        ServerLevel level = player.serverLevel();
        if (!isLoaded(level, target) || !level.getWorldBorder().isWithinBounds(target)
            || !player.canInteractWithBlock(target, 0) || !player.mayInteract(level, target)
            || !player.mayUseItemAt(target, face, stack) || !ClaimAccess.canEdit(player, target)) {
            return false;
        }
        BlockState state = level.getBlockState(target);
        float hardness = state.getDestroySpeed(level, target);
        if (state.isAir() || state.hasBlockEntity() || state.is(AREA_EXCLUSIONS) || hardness < 0 || hardness > hardnessLimit
            || !stack.isCorrectToolForDrops(state)) {
            return false;
        }
        if (!checkSight) {
            return true;
        }
        Vec3 faceCenter = Vec3.atCenterOf(target).relative(face, 0.49);
        return level.clip(new ClipContext(player.getEyePosition(), faceCenter, ClipContext.Block.COLLIDER,
            ClipContext.Fluid.NONE, player)).getBlockPos().equals(target);
    }

    static boolean isLoaded(ServerLevel level, BlockPos pos) {
        return level.getChunkSource().hasChunk(SectionPos.blockToSectionCoord(pos.getX()), SectionPos.blockToSectionCoord(pos.getZ()));
    }

    @Override
    public void appendHoverText(ItemStack stack, TooltipContext context, List<Component> notes, TooltipFlag flag) {
        notes.add(Gear.hint(Charge.enabled(stack) ? "tool.area" : "tool.single"));
        notes.add(Gear.hint("tool.controls"));
        notes.add(Component.translatable("gear.ascensioncore.charge", Charge.level(stack), capacity).withStyle(ChatFormatting.AQUA));
    }
}
