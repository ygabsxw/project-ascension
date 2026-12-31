package sonda;

import java.lang.management.ManagementFactory;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.Arrays;
import java.util.Deque;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.ConnectScreen;
import net.minecraft.client.gui.screens.DisconnectedScreen;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.multiplayer.ServerData;
import net.minecraft.client.multiplayer.resolver.ServerAddress;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.client.event.ClientPlayerNetworkEvent;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ScreenEvent;
import net.neoforged.neoforge.common.NeoForge;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/** Mod de medição. Fica fora do pacote. Plano em -Dsonda.plano, passos separados por vírgula. */
@Mod(value = "ascension_sonda", dist = Dist.CLIENT)
public final class Sonda {
    static final Logger LOG = LoggerFactory.getLogger("SONDA");
    static final long INICIO = ManagementFactory.getRuntimeMXBean().getStartTime();
    static volatile boolean jeiPronto;
    private final Deque<String> plano =
        new ArrayDeque<>(Arrays.asList(System.getProperty("sonda.plano", "").split(",")));
    private boolean tituloVisto;
    private boolean menu;
    private int espera = -1;
    private int noMundo = -1;
    private boolean ocupado;
    private long abertura;
    private long dormeAte;

    public Sonda() {
        plano.remove("");
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, this::tick);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, this::tela);
        NeoForge.EVENT_BUS.addListener(EventPriority.LOWEST, this::desenhada);
        NeoForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingIn e) -> {
            marca("entrou_no_servidor", 0);
            // Cliente e servidor apertados na mesma máquina podem ficar mudos por mais de 30 s.
            var tubo = e.getConnection().channel().pipeline();
            if (tubo.get("timeout") != null) tubo.remove("timeout");
            noMundo = 0;
        });
        NeoForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingOut e) -> {
            if (noMundo >= 0) marca("saiu_do_servidor", 0);
            noMundo = -1;
        });
    }

    static void marca(String nome, double valor) {
        LOG.info("[SONDA] {} t={}s valor={}", nome,
            String.format("%.1f", (System.currentTimeMillis() - INICIO) / 1000.0), String.format("%.3f", valor));
    }

    private void tela(ScreenEvent.Opening e) {
        Screen s = e.getNewScreen();
        if (s != null) LOG.info("[SONDA] tela {}", s.getClass().getName());
        if (s instanceof TitleScreen) tituloVisto = true;
        if (s instanceof DisconnectedScreen) {
            LOG.info("[SONDA] motivo {}", s.getNarrationMessage().getString());
            marca("desconectado", 0);
        }
    }

    private void desenhada(ScreenEvent.Render.Post e) {
        if (abertura != 0 && e.getScreen() instanceof InventoryScreen) {
            marca("inventario_ms", (System.nanoTime() - abertura) / 1e6);
            abertura = 0;
            espera = 20;
            ocupado = false;
        }
    }

    private void tick(ClientTickEvent.Post e) {
        Minecraft mc = Minecraft.getInstance();
        // Alguns mods abrem um aviso por cima do menu; o que conta é a tela de carregamento sumir.
        if (!menu && tituloVisto && mc.screen != null && mc.getOverlay() == null) {
            menu = true;
            marca("menu", 0);
            espera = 40;
        }
        if (noMundo >= 0 && mc.player != null && ++noMundo == 1) marca("primeiro_tick_no_mundo", 0);
        if (!menu || ocupado || espera-- > 0 || System.currentTimeMillis() < dormeAte) return;
        String passo = plano.peek();
        if (passo == null) return;
        espera = 20;
        if (passo.startsWith("shader:")) shader(passo.substring(7));
        else if (passo.startsWith("dorme:")) dormeAte = System.currentTimeMillis() + 1000L * Long.parseLong(passo.substring(6));
        else if (passo.startsWith("mipmap:")) mipmap(mc, Integer.parseInt(passo.substring(7)));
        else if (passo.startsWith("marca:")) marca(passo.substring(6), 0);
        else if (passo.startsWith("proc:")) processo(passo.substring(5));
        else if (passo.startsWith("comando:")) comando(mc, passo.substring(8));
        else switch (passo) {
            case "memoria" -> memoria();
            case "fecha_pinturas" -> fechaPinturas(mc);
            case "alocacoes" -> Alocacoes.grava(mc.gameDirectory.toPath().resolve("sonda-lwjgl.txt"));
            case "recarga" -> {
                ocupado = true;
                long t = System.nanoTime();
                mc.reloadResourcePacks().whenComplete((v, x) -> mc.execute(() -> {
                    marca(x == null ? "recarga_s" : "recarga_falhou_s", (System.nanoTime() - t) / 1e9);
                    ocupado = false;
                }));
            }
            case "conectar" -> {
                String host = System.getProperty("sonda.servidor", "127.0.0.1:25565");
                marca("conectando", 0);
                ConnectScreen.startConnecting(mc.screen, mc, ServerAddress.parseString(host),
                    new ServerData("local", host, ServerData.Type.OTHER), false, null);
            }
            case "solo" -> {
                marca("abrindo_mundo", 0);
                mc.createWorldOpenFlows().openWorld(System.getProperty("sonda.mundo", "world"), () -> marca("mundo_recusado", 0));
            }
            // Espera o mundo, o fim do JEI e mais dez segundos de jogo parado.
            case "mundo" -> {
                if (noMundo < 200 || (net.neoforged.fml.ModList.get().isLoaded("jei") && !jeiPronto)) return;
                if (mc.screen != null) LOG.info("[SONDA] fecha {}", mc.screen.getClass().getName());
                mc.setScreen(null);
                marca("mundo_estavel", 0);
            }
            case "inventario" -> {
                ocupado = true;
                abertura = System.nanoTime();
                mc.setScreen(new InventoryScreen(mc.player));
            }
            case "fechar" -> mc.setScreen(null);
            case "receitas" -> Receitas.grava(mc.gameDirectory.toPath().resolve("sonda-receitas.txt"));
            case "teclas" -> teclas(mc);
            case "foto" -> Screenshot.grab(mc.gameDirectory, mc.getMainRenderTarget(), t -> LOG.info("[SONDA] foto {}", t.getString()));
            case "pausa" -> espera = 200;
            case "sair" -> {
                marca("saindo", 0);
                mc.stop();
            }
            default -> LOG.error("[SONDA] passo desconhecido {}", passo);
        }
        plano.poll();
    }

    /** Liga o pacote de shader pelo próprio Iris, ou desliga com "shader:nenhum". */
    private static void shader(String nome) {
        try {
            Class<?> iris = Class.forName("net.irisshaders.iris.Iris");
            Object config = iris.getMethod("getIrisConfig").invoke(null);
            boolean liga = !nome.equals("nenhum");
            if (liga) config.getClass().getMethod("setShaderPackName", String.class).invoke(config, nome);
            config.getClass().getMethod("setShadersEnabled", boolean.class).invoke(config, liga);
            config.getClass().getMethod("save").invoke(config);
            long t = System.nanoTime();
            iris.getMethod("reload").invoke(null);
            marca("shader_carregado_s", (System.nanoTime() - t) / 1e9);
            LOG.info("[SONDA] shader pedido={} ativo={} reserva={}", nome,
                iris.getMethod("getCurrentPackName").invoke(null), iris.getMethod("isFallback").invoke(null));
        } catch (ReflectiveOperationException x) {
            LOG.error("[SONDA] shader falhou: {}", nome, x);
        }
    }

    /** Só em mundo local. Vírgula separa passos, então o comando usa ponto e vírgula no lugar dela. */
    private static void comando(Minecraft mc, String texto) {
        var servidor = mc.getSingleplayerServer();
        servidor.execute(() -> servidor.getCommands().performPrefixedCommand(
            servidor.createCommandSourceStack().withEntity(servidor.getPlayerList().getPlayers().get(0))
                .withPosition(servidor.getPlayerList().getPlayers().get(0).position()), texto.replace(';', ',')));
    }

    private static void teclas(Minecraft mc) {
        for (KeyMapping k : mc.options.keyMappings) {
            if (!k.isUnbound()) LOG.info("[SONDA] tecla {} {} {}", k.saveString(), k.getName(), k.getKeyModifier());
        }
    }

    /** Faz o que o script das pinturas faz, para medir o processo antes e depois na mesma rodada. */
    private static void fechaPinturas(Minecraft mc) {
        var atlas = (net.minecraft.client.renderer.texture.TextureAtlas) mc.getTextureManager()
            .getTexture(net.minecraft.resources.ResourceLocation.withDefaultNamespace("textures/atlas/paintings.png"));
        long pixels = 0;
        for (var sprite : atlas.getTextures().values()) {
            var conteudo = sprite.contents();
            if (conteudo.name().getPath().equals("missingno")) continue;
            pixels += (long) conteudo.width() * conteudo.height();
            conteudo.close();
        }
        marca("pinturas_fechadas_mib", pixels * 4 / 1048576.0);
    }

    /** O mesmo que mudar "Níveis de mipmap" no menu de vídeo. */
    private static void mipmap(Minecraft mc, int niveis) {
        mc.options.mipmapLevels().set(niveis);
        mc.updateMaxMipLevel(niveis);
        mc.delayTextureReload();
    }

    /** Lê o processo sem forçar coleta: a coleta mudaria o tamanho do heap. */
    private static void processo(String fase) {
        var heap = ManagementFactory.getMemoryMXBean().getHeapMemoryUsage();
        marca(fase + "_heap_reservado_mib", heap.getCommitted() / 1048576.0);
        marca(fase + "_heap_usado_mib", heap.getUsed() / 1048576.0);
        status(fase + "_");
    }

    private static void memoria() {
        marca("gc_sonda_inicio", 0);
        for (int i = 0; i < 3; i++) System.gc();
        marca("gc_sonda_fim", 0);
        var m = ManagementFactory.getMemoryMXBean();
        marca("heap_vivo_mib", m.getHeapMemoryUsage().getUsed() / 1048576.0);
        marca("heap_reservado_pos_gc_mib", m.getHeapMemoryUsage().getCommitted() / 1048576.0);
        marca("fora_do_heap_jvm_mib", m.getNonHeapMemoryUsage().getUsed() / 1048576.0);
        status("pos_gc_");
    }

    private static void status(String prefixo) {
        try {
            for (String l : Files.readAllLines(Path.of("/proc/self/status"))) {
                if (l.startsWith("VmRSS") || l.startsWith("VmHWM") || l.startsWith("VmSwap")) {
                    marca(prefixo + l.substring(0, l.indexOf(':')) + "_mib", Long.parseLong(l.replaceAll("\\D", "")) / 1024.0);
                }
            }
        } catch (java.io.IOException semProc) {
            LOG.info("[SONDA] /proc indisponível");
        }
    }
}
