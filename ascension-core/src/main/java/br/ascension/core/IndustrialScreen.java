package br.ascension.core;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.Slot;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;

/** Client instrument panel backed by the controller's synchronized container data. */
@EventBusSubscriber(modid=Core.ID, value=Dist.CLIENT)
public final class IndustrialScreen extends AbstractContainerScreen<IndustrialMenu> {
    private static final int PLAIN=0xffedf4ff, MUTED=0xffb0c0d6, ALERT=0xffffb583;
    private static final int GOLD=0xffe5bd77;
    private static final Map<String,Character> SYMBOL = Map.of(
        "precision_casing",'C', "resonant_casing",'A', "sealed_retort",'R', "assembly_head",'H', "induction_coil",'B');

    @SubscribeEvent public static void register(RegisterMenuScreensEvent event) {
        event.register(Controller.MENU.get(), IndustrialScreen::new);
        event.register(Station.MENU.get(),StationScreen::new);
    }

    private IndustrialScreen(IndustrialMenu menu, Inventory inventory, Component title) {
        super(menu, inventory, title);
        imageWidth=222;
        imageHeight=219;
    }

    private int accent() {
        return switch (menu.machine()) {
            case Controller.ASSEMBLER -> 0xff95bbff;
            case Controller.FABRICATOR -> 0xffffcf72;
            default -> 0xff5aebc7;
        };
    }

    @Override public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        super.render(g, mouseX, mouseY, partialTick);
        renderTooltip(g, mouseX, mouseY);
        Batch recipe = menu.recipe();
        if (recipe != null && isHovering(188,34,19,18,mouseX,mouseY))
            g.renderTooltip(font, recipe.output().copyWithCount(recipe.count()*menu.copies()), mouseX, mouseY);
        else if (isHovering(9,6,178,18,mouseX,mouseY))
            g.renderTooltip(font, layout(), mouseX, mouseY);
        else if (isHovering(9,25,201,10,mouseX,mouseY))
            tooltip(g, mouseX, mouseY, menu.inspection().diagnostic(menu.origin, menu.front()));
        else if (recipe != null && isHovering(110,43,71,37,mouseX,mouseY))
            tooltip(g, mouseX, mouseY, Assembly.help("rate",menu.power()), Assembly.help("lot", recipe.ticks()*menu.power()),
                Assembly.help("remaining", (recipe.ticks()-menu.elapsed()+19)/20));
        else if (isHovering(9,115,105,11,mouseX,mouseY))
            tooltip(g, mouseX, mouseY, Assembly.help("ports_help"), Assembly.help("catalyst"));
        else if (isHovering(114,115,99,11,mouseX,mouseY) && menu.assembly().upgrade() != null)
            tooltip(g, mouseX, mouseY, Assembly.help("upgrade", menu.assembly().upgrade().name()),
                Assembly.help(menu.machine().equals(Controller.REFINERY) ? "upgrade_refinery" : "upgrade_assembly"));
    }

    private void tooltip(GuiGraphics g, int x, int y, Component... messages) {
        List<FormattedCharSequence> lines = new ArrayList<>();
        for (Component message : messages) lines.addAll(font.split(message, 180));
        g.renderTooltip(font, lines, x, y);
    }

    private List<FormattedCharSequence> layout() {
        Assembly assembly = menu.assembly();
        List<FormattedCharSequence> rows = new ArrayList<>();
        rows.add(Assembly.help("layout", face()).getVisualOrderText());
        var parts = assembly.parts();
        int left = Math.min(0, parts.stream().mapToInt(Assembly.Part::right).min().orElse(0));
        int right = Math.max(0, parts.stream().mapToInt(Assembly.Part::right).max().orElse(0));
        int front = Math.min(0, parts.stream().mapToInt(Assembly.Part::back).min().orElse(0));
        int back = Math.max(0, parts.stream().mapToInt(Assembly.Part::back).max().orElse(0));
        int top = Math.max(0, parts.stream().mapToInt(Assembly.Part::y).max().orElse(0));
        for (int y = top; y >= -1; y--) {
            StringBuilder plan = new StringBuilder();
            for (int z = back; z >= front; z--) {
                if (z != back) plan.append(" / ");
                for (int x = left; x <= right; x++) plan.append(marker(assembly,x,y,z));
            }
            rows.add(Assembly.help("layer", y, plan.toString()).getVisualOrderText());
        }
        rows.add(Assembly.help("legend").getVisualOrderText());
        for (var part : parts.stream().map(Assembly.Part::id).distinct().toList()) {
            var first = parts.stream().filter(p -> p.id().equals(part)).findFirst().orElseThrow();
            long count = parts.stream().filter(p -> p.id().equals(part)).count();
            rows.add(Assembly.help("layout_part", SYMBOL.get(part).toString(), count, first.name()).getVisualOrderText());
        }
        if (assembly.upgrade() != null)
            rows.add(Assembly.help("upgrade", assembly.upgrade().name()).getVisualOrderText());
        return rows;
    }

    private Component face() {
        return Assembly.help("face." + menu.front().getName());
    }

    private static char marker(Assembly assembly, int x, int y, int z) {
        if (x == 0 && y == 0 && z == 0) return 'P';
        for (var part : assembly.parts())
            if (x == part.right() && y == part.y() && z == part.back()) return SYMBOL.get(part.id());
        var optional = assembly.upgrade();
        return optional != null && x == optional.right() && y == optional.y() && z == optional.back() ? '*' : '.';
    }

    @Override protected void renderBg(GuiGraphics g, float partialTick, int mouseX, int mouseY) {
        int x=leftPos, y=topPos;
        g.fill(x,y,x+imageWidth,y+imageHeight,0xff0a111d);
        g.fill(x+2,y+2,x+220,y+217,0xff293547);
        g.fill(x+4,y+4,x+218,y+128,0xff152032);
        g.fill(x+4,y+4,x+8,y+22,accent());
        g.fill(x+12,y+98,x+210,y+102,0xff060e1a);
        g.fill(x+12,y+98,x+12+menu.energy()*198/Processor.CAPACITY,y+102,0xff74c1ff);
        Batch recipe = menu.recipe();
        int fill = recipe == null ? 0 : 100*menu.elapsed()/recipe.ticks();
        drawProcess(g,x+112,y+56,fill);
        for (int i=0;i<menu.slots.size();i++) {
            Slot slot = menu.getSlot(i);
            if (!slot.isActive()) continue;
            int sx=x+slot.x, sy=y+slot.y;
            boolean catalyst = i<Processor.OUT && recipe!=null && recipe.sample()!=null
                && slot.getItem().is(Batch.item(recipe.sample()));
            int border = i == Processor.OUT ? accent() : catalyst ? GOLD : 0xff495a70;
            g.fill(sx-1,sy-1,sx+17,sy+17,border);
            g.fill(sx,sy,sx+16,sy+16,i>Processor.OUT ? 0xff182435 : 0xff0b1523);
        }
    }

    private void drawProcess(GuiGraphics g, int x, int y, int progress) {
        int dark = 0xff071021;
        switch (menu.machine()) {
            case Controller.REFINERY -> {
                // Two retort columns fill at opposite ends of the same processing line.
                g.fill(x,y+3,x+67,y+7,dark);
                g.fill(x+5,y+4,x+62,y+6,0xff36635d);
                for (int dx : new int[]{0,59}) {
                    g.fill(x+dx,y,x+dx+8,y+10,0xff55796e);
                    g.fill(x+dx+2,y+2,x+dx+6,y+8,dark);
                    int height = progress*6/100;
                    g.fill(x+dx+2,y+8-height,x+dx+6,y+8,accent());
                }
                g.fill(x+8,y+4,x+8+51*progress/100,y+6,accent());
            }
            case Controller.ASSEMBLER -> {
                // Each lane shows the same paid progress when a parallel batch is active.
                g.fill(x,y+1,x+67,y+5,dark);
                g.fill(x,y+6,x+67,y+10,dark);
                g.fill(x,y+2,x+67*progress/100,y+4,accent());
                if (menu.copies()==2) g.fill(x,y+7,x+67*progress/100,y+9,accent());
                else for (int i = 0; i < 6; i++) g.fill(x+3+11*i,y+7,x+9+11*i,y+9,0xff2e3d55);
            }
            default -> {
                // Segments show paid work. Before the cycle begins they show the current reserve.
                Batch recipe = menu.recipe();
                boolean charging = menu.status()==Processor.Status.RESERVE && recipe!=null;
                int fill = charging ? Math.min(100, 100*menu.energy()/(recipe.power()*recipe.ticks())) : progress;
                for (int i = 0; i < 8; i++) {
                    g.fill(x+i*8,y+2,x+i*8+7,y+9,0xff4b4039);
                    if (fill*8 >= (i+1)*100)
                        g.fill(x+i*8+1,y+3,x+i*8+6,y+8,charging ? MUTED : accent());
                }
            }
        }
    }

    private void text(GuiGraphics g, Component text, int x, int y, int width, int color) {
        g.drawString(font, font.substrByWidth(text, width).getString(), x, y, color, false);
    }

    private boolean statusFormed() {
        return menu.inspection().formation() == Assembly.Formation.READY
            && menu.status() != Processor.Status.UNLOADED;
    }

    @Override protected void renderLabels(GuiGraphics g, int mouseX, int mouseY) {
        int accent=accent();
        Batch recipe=menu.recipe();
        boolean refinery = menu.machine().equals(Controller.REFINERY);
        var structure = menu.inspection();
        boolean formed = statusFormed();
        text(g, refinery ? Assembly.help("refinery_title") : title,12,10,153,accent);
        text(g, face(),169,10,40,MUTED);
        Component diagnostic = menu.status() == Processor.Status.UNLOADED
            ? Assembly.help("unloaded") : structure.diagnostic(menu.origin,menu.front());
        text(g, diagnostic,12,26,198,formed ? MUTED : ALERT);
        text(g, Assembly.help("inputs"),14,36,96,MUTED);
        text(g, Assembly.help("output"),185,74,31,MUTED);
        if (recipe != null) {
            g.renderItem(recipe.output(),190,35);
            int percent = menu.status()==Processor.Status.RESERVE
                ? Math.min(100, 100*menu.energy()/(recipe.power()*recipe.ticks())) : menu.elapsed()*100/recipe.ticks();
            g.drawCenteredString(font,percent+"%",145,46,PLAIN);
            g.drawCenteredString(font,(recipe.ticks()-menu.elapsed()+19)/20+" s",145,68,MUTED);
        }
        String rate = Assembly.help("rate",menu.status()==Processor.Status.RUNNING ? menu.power() : 0).getString();
        g.drawString(font,rate,210-font.width(rate),86,MUTED,false);
        text(g, Component.literal(menu.energy()+" / "+Processor.CAPACITY+" FE"),12,86,150,PLAIN);
        var status = menu.status();
        String key=status.name().toLowerCase(Locale.ROOT);
        Component state = switch (status) {
            case MISSING -> Assembly.help("incomplete");
            case MISALIGNED -> Assembly.help("orientation");
            case UNLOADED -> Assembly.help("chunks");
            case RESERVE -> Assembly.help(key,recipe==null ? 0 : menu.power()*recipe.ticks());
            case RUNNING -> recipe==null ? Assembly.help(key) : Assembly.help(key).copy().append(" · ")
                .append((recipe.count()*menu.copies())+"× ").append(recipe.output().getHoverName());
            default -> Assembly.help(key);
        };
        text(g,state,12,106,198,status == Processor.Status.RUNNING ? accent : ALERT);
        text(g,Assembly.help("io_status"),12,118,105,MUTED);
        String mode = menu.assembly().upgrade() == null ? "charge" : !structure.upgraded() ? "upgrade_absent"
            : refinery ? (recipe == null ? "discount_idle" : "discount")
            : menu.copies() == 2 ? "parallel" : "parallel_idle";
        text(g,Assembly.help(mode),120,118,92,structure.upgraded()?accent:MUTED);
    }
}
