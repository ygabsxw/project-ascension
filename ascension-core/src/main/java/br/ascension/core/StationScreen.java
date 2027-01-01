package br.ascension.core;

import br.ascension.core.gear.Modules;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import static br.ascension.core.gear.Modules.text;
import static br.ascension.core.StationMenu.*;

final class StationScreen extends AbstractContainerScreen<StationMenu> {
    private static final int TEAL=0xff67e6c3,WHITE=0xffe3edf7,GRAY=0xff9daec6,ORANGE=0xffffb57b;
    private int lastConfirmation;
    private long confirmedAt;
    private static final String[] NAMES={"install","remove","toggle","upgrade","charge","filter","mode"};

    StationScreen(StationMenu menu, Inventory inv, Component title) {
        super(menu,inv,title);
        imageWidth=268;
        imageHeight=226;
    }

    private boolean visible(int action) {
        var spec=Modules.state(menu.gear()).get(menu.selected());
        return switch(action) {
            case FILTER -> spec!=null && spec.group().equals("filter");
            case MODE -> Modules.powered(menu.gear());
            case UPGRADE -> spec!=null && spec.next()!=null;
            default -> true;
        };
    }

    private int hit(int x,int y) {
        if (x>=132 && x<260 && y>=22 && y<118) {
            int index=(y-22)/12;
            if (Modules.state(menu.gear()).get(index)!=null) return SELECT+index;
        }
        if (x>=8 && x<128 && y>=62 && y<118) {
            int action=(y-62)/14*2+(x-8)/60;
            if (action<NAMES.length && visible(action)) return action;
        }
        return -1;
    }

    @Override public boolean mouseClicked(double mouseX,double mouseY,int button) {
        int action=hit((int)mouseX-leftPos,(int)mouseY-topPos);
        if (button==0 && action>=0 && minecraft.gameMode!=null) {
            if (menu.problem(action).isEmpty())
                minecraft.gameMode.handleInventoryButtonClick(menu.containerId,menu.packet(action));
            return true;
        }
        return super.mouseClicked(mouseX,mouseY,button);
    }

    @Override protected void renderBg(GuiGraphics g,float partial,int mouseX,int mouseY) {
        int x=leftPos,y=topPos;
        g.fill(x,y,x+imageWidth,y+imageHeight,0xff0b131e);
        g.fill(x+1,y+1,x+267,y+225,0xff182535);
        g.fill(x+1,y+1,x+267,y+3,TEAL);
        g.fill(x+131,y+21,x+261,y+119,0xff101c2b);
        g.fill(x+6,y+121,x+262,y+139,0xff101c2b);
        for (var slot:menu.slots) {
            int sx=x+slot.x,sy=y+slot.y;
            g.fill(sx-1,sy-1,sx+17,sy+17,slot.index<3 ? TEAL:0xff43546a);
            g.fill(sx,sy,sx+16,sy+16,0xff101923);
        }
    }

    private void label(GuiGraphics g,Component value,int x,int y,int width,int color) {
        g.drawString(font,font.substrByWidth(value,width).getString(),x,y,color,false);
    }

    @Override protected void renderLabels(GuiGraphics g,int mouseX,int mouseY) {
        var gear=menu.gear();
        var state=Modules.state(gear);
        int hover=hit(mouseX-leftPos,mouseY-topPos);
        label(g,title,8,8,137,TEAL);
        label(g,text("power",menu.energy()),149,8,114,WHITE);
        label(g,Component.literal("+"),32,30,9,GRAY);
        label(g,Component.literal("›"),63,30,8,TEAL);
        if (!gear.isEmpty()) {
            label(g,Component.literal(state.points()+"/"+Modules.limit(gear)+" pt"),94,30,36,TEAL);
            label(g,Component.literal(Modules.charge(gear)+"/"+Modules.capacity(gear)+" FE"),9,49,119,WHITE);
        }
        for (int i=0;i<state.sockets().size();i++) {
            int y=22+i*12;
            var spec=state.get(i);
            if (spec==null) continue;
            if (menu.selected()==i || hover==SELECT+i)
                g.fill(132,y,260,y+12,menu.selected()==i ? 0xff28514f:0xff29394e);
            label(g,Component.literal("T"+spec.tier()),135,y+2,15,ORANGE);
            label(g,spec.name(),151,y+2,90,state.enabled(i) ? WHITE:GRAY);
            label(g,Component.literal(state.enabled(i) ? spec.points()+"p":"–"),246,y+2,14,TEAL);
        }
        if (!gear.isEmpty() && state.sockets().size()<=6) {
            label(g,gear.getHoverName(),135,96,121,WHITE);
            label(g,gear.has(net.minecraft.core.component.DataComponents.UNBREAKABLE) ?
                Component.translatable("item.unbreakable") : text("wear",gear.getDamageValue(),gear.getMaxDamage()),135,108,121,GRAY);
        }
        for (int i=0;i<NAMES.length;i++) if (visible(i)) {
            int x=8+i%2*60,y=62+i/2*14;
            boolean ok=menu.problem(i).isEmpty();
            g.fill(x,y,x+58,y+13,ok ? hover==i ? 0xff397970:0xff254f52 : 0xff233245);
            label(g,text(NAMES[i]),x+4,y+3,52,ok ? TEAL:GRAY);
        }
        var current=state.get(menu.selected());
        Component info=gear.isEmpty() ? text("empty"):gear.getHoverName();
        if (current!=null && current.group().equals("filter"))
            info=text(state.deny() ? "deny":"allow").copy().append(" "+state.filter());
        else if (current!=null && current.next()!=null)
            info=text("next",Core.item(current.next().materials().getFirst()).getDefaultInstance().getHoverName(),current.next().price());
        else if (Modules.powered(gear))
            info=text(!Modules.area(gear) ? "single" : Modules.active(gear,"area")==null ? "three":"five");
        String issue=menu.problem(INSTALL);
        if (Modules.module(menu.input())!=null) info=issue.isEmpty() ? text("ready",SERVICE):text(issue);
        if (state.locked()) info=text("locked");
        long now=minecraft.level.getGameTime();
        if (menu.confirmation()!=lastConfirmation) {
            lastConfirmation=menu.confirmation();
            confirmedAt=now;
        }
        long age=now-confirmedAt;
        var installed=lastConfirmation==0 ? null : Modules.DISPLAY.get(Math.abs(lastConfirmation)-1);
        if (installed!=null && age<Station.DURATION && installed==current &&
                (menu.input().isEmpty() || Modules.module(menu.input())==installed)) {
            g.renderItem(Core.item(installed.id()).getDefaultInstance(),9,122);
            label(g,installed.name(),29,126,170,WHITE);
            for (int i=0;i<4;i++) {
                int color=StationRenderer.color(installed,i,age);
                g.fill(204+14*i,126,214+14*i,134,color==0 ? 0xff294155 : color);
            }
        } else label(g,info,10,126,248,WHITE);
    }

    @Override public void render(GuiGraphics g,int x,int y,float partial) {
        super.render(g,x,y,partial);
        renderTooltip(g,x,y);
        List<Component> tips=new ArrayList<>();
        int action=hit(x-leftPos,y-topPos);
        if (action>=SELECT) {
            var state=Modules.state(menu.gear());
            var spec=state.get(action-SELECT);
            tips.add(text("effect",spec.target(),spec.points(),spec.tier()));
            tips.add(spec.effect());
            tips.add(text(state.enabled(action-SELECT) ? "active":"disabled").copy().append(" · "+spec.cost()+" FE"));
        } else if (action>=0) {
            String issue=menu.problem(action);
            if (!issue.isEmpty()) tips.add(text(issue));
            if (action==INSTALL) {
                tips.add(text("help"));
                var spec=Modules.module(menu.input());
                if (spec!=null) {
                    int used=Modules.state(menu.gear()).points();
                    tips.add(text("preview",used,used+spec.points()));
                    tips.add(spec.effect());
                }
            }
            if (action==UPGRADE) {
                var next=Modules.state(menu.gear()).get(menu.selected()).next();
                tips.add(next.name());
                tips.add(next.effect());
                tips.add(text("next",Core.item(next.materials().getFirst()).getDefaultInstance().getHoverName(),next.price()));
            }
        } else if (hoveredSlot!=null && !hoveredSlot.hasItem() && hoveredSlot.index<3)
            tips.add(text(List.of("empty","input","output").get(hoveredSlot.index)));
        if (!tips.isEmpty()) g.renderComponentTooltip(font,tips,x,y);
    }
}
