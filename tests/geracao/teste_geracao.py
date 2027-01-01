#!/usr/bin/env python3
"""Teste de geração das construções em um servidor descartável (para sessão na nuvem).

    python3 tests/geracao/teste_geracao.py --eula

Baixa os mods de servidor pelo lock, instala o NeoForge fora do repositório, sorteia as construções
em relevos variados, gera os chunks de verdade, mede borda e corte e grava RELATORIO.md.
Precisa de Python 3.11+, JDK 21 (java e javac) e uns 10 GB livres.
Saída: 0 aprovado, 1 reprovado, 2 não deu para concluir.
"""
import argparse
import gzip
import json
import os
import platform
import queue
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

AQUI = Path(__file__).resolve().parent
ROOT = AQUI.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from f19.spacing import PROTECAO  # noqa: E402
from nbt_lib import _Reader  # noqa: E402
from structures_p12.usina_terreno import CHAO_PECA  # noqa: E402

PRIORIDADE = ["ascension:abandoned_nuclear_plant", "ascension:residential_suburb",
              "ascension:abandoned_hospital", "ascension:field_lab"]
USINA = PRIORIDADE[0]
SEEDS = (19001918, 20261230)
ORIGENS = ["0,0", "4000,4000", "-4000,4000"]
PECAS = {"a": 23, "b": 16}
# Usina: blocos visíveis perdidos (peças rígidas, acima do piso, expostos ao ar, sem terreno natural nem água).
# O total perdido não serve: minério e terra entram depois e passam de 7 mil em toda usina (rodada 4).
LIMITE_VISIVEIS = 100
LIMITE_SOTERRADAS = 20   # colunas novas, descontando os blocos naturais dos próprios NBT
LIMITE_FORA = 0.05       # fração alterada fora das peças, já descontado o ruído do gerador
LIMITE_RETANGULO = 0.05  # fração do contorno da caixa com degrau criado acima de 2 blocos

MOD_TOML = """modLoader="javafml"
loaderVersion="[1,)"
license="CC0-1.0"
[[mods]]
modId="medicao"
version="1"
"""


class Parada(Exception):
    """Algo impede o teste (não é um resultado sobre as construções)."""


def etapa(nome):
    print(f"\n== {time.strftime('%H:%M:%S')} {nome}", flush=True)


def matar(p):
    if p.poll() is None:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        else:
            os.killpg(p.pid, signal.SIGKILL)
        p.wait(60)


def rodar(cmd, cwd, limite, env):
    """Roda um passo com limite de tempo, em um grupo de processos próprio."""
    p = subprocess.Popen(cmd, cwd=cwd, env=env, start_new_session=os.name != "nt")
    try:
        if p.wait(limite):
            raise Parada(f"{Path(cmd[0]).name} {Path(str(cmd[1])).name} terminou com código {p.returncode}")
    except subprocess.TimeoutExpired:
        raise Parada(f"passo passou de {limite // 60} min: {' '.join(map(str, cmd))[:120]}")
    finally:
        matar(p)


def ambiente(java_home):
    env = dict(os.environ, PYTHONUTF8="1")
    if java_home:
        env["PATH"] = str(Path(java_home) / "bin") + os.pathsep + env["PATH"]
    java, javac = shutil.which("java", path=env["PATH"]), shutil.which("javac", path=env["PATH"])
    if not java or not javac:
        raise Parada("faltam java e javac: instale o JDK 21 (ex.: apt-get install openjdk-21-jdk-headless) ou use --java-home")
    versao = subprocess.run([java, "-version"], capture_output=True, text=True, timeout=60)
    if not re.search(r'version "21[."]', versao.stderr + versao.stdout):
        raise Parada("o java encontrado não é o 21")
    # o instalador do NeoForge não lê HTTPS_PROXY sozinho
    proxy = urlsplit(os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or "")
    if proxy.hostname:
        opcoes = f"-Dhttps.proxyHost={proxy.hostname} -Dhttps.proxyPort={proxy.port or 443}"
        env["JAVA_TOOL_OPTIONS"] = (env.get("JAVA_TOOL_OPTIONS", "") + " " + opcoes).strip()
    return env, java, javac


def checar_rede():
    """Um pedido pequeno por origem usada no download, para falhar em segundos e não no meio."""
    lock = json.loads((ROOT / "pack/lock.json").read_text(encoding="utf-8"))
    alvos = {}
    for mod in lock["mods"]:
        if "server" in mod["sides"]:
            alvos.setdefault(urlsplit(mod["url"]).hostname, mod["url"])
    alvos["maven.neoforged.net"] = lock["platform"]["installer"]["url"]
    alvos["piston-meta.mojang.com"] = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
    alvos["libraries.minecraft.net"] = "https://libraries.minecraft.net/com/google/code/gson/gson/2.10.1/gson-2.10.1.pom"
    falhas = []
    for host, url in alvos.items():
        try:
            pedido = Request(url, headers={"User-Agent": "Project-Ascension/0.9.1 (local pack)", "Range": "bytes=0-0"})
            with urlopen(pedido, timeout=30) as resposta:
                resposta.read(1)
            print("  ok   ", host)
        except (HTTPError, OSError) as erro:
            print("  FALHA", host, erro)
            falhas.append(host)
    if falhas:
        raise Parada("sem acesso a: " + ", ".join(falhas) + " (libere esses domínios na sessão)")


def preparar_servidor(base, env):
    rodar([sys.executable, ROOT / "tools/pack.py", "build"], ROOT, 600, env)
    pacotes = sorted((ROOT / "dist").glob("project-ascension-*-server.zip"), key=lambda p: p.stat().st_mtime)
    if not pacotes:
        raise Parada("pack.py build não gerou o ZIP do servidor")
    servidor = base / "servidor"
    servidor.mkdir(parents=True, exist_ok=True)
    for pasta in ("kubejs", "config", "tools", "medicao", "mundo_teste"):
        shutil.rmtree(servidor / pasta, ignore_errors=True)
    with zipfile.ZipFile(pacotes[-1]) as z:
        z.extractall(servidor)
    (servidor / "mods/medicao.jar").unlink(missing_ok=True)
    etapa("baixar mods pelo lock e instalar o NeoForge (limite 40 min)")
    rodar([sys.executable, servidor / "tools/install_server.py"], servidor, 2400, env)
    return servidor


def compilar(servidor, javac, env):
    libs = [p.as_posix() for p in (servidor / "libraries").rglob("*.jar")
            if not re.search(r"-(extra|slim|unpacked)\.jar$|server-1\.21\.1\.jar$", p.name)]
    with tempfile.TemporaryDirectory() as d:
        classes = Path(d, "c")
        args = Path(d, "args.txt")
        args.write_text('-proc:none -nowarn -encoding UTF-8 -d "%s" -cp "%s" "%s"' % (
            classes.as_posix(), os.pathsep.join(libs), (AQUI / "Medicao.java").as_posix()), encoding="utf-8")
        rodar([javac, "@" + str(args)], d, 300, env)
        with zipfile.ZipFile(servidor / "mods/medicao.jar", "w") as z:
            z.writestr("META-INF/neoforge.mods.toml", MOD_TOML)
            for c in classes.rglob("*.class"):
                z.write(c, c.relative_to(classes).as_posix())


def configurar(servidor, a):
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        porta = s.getsockname()[1]
    props = {}
    arquivo = servidor / "server.properties"
    for linha in arquivo.read_text(encoding="utf-8").splitlines():
        if "=" in linha and not linha.startswith("#"):
            chave, valor = linha.split("=", 1)
            props[chave] = valor
    props.update({"level-seed": str(a.seed), "level-name": "mundo_teste", "server-ip": "127.0.0.1",
                  "server-port": str(porta), "online-mode": "false", "max-tick-time": "-1"})
    arquivo.write_text("".join(f"{k}={v}\n" for k, v in props.items()), encoding="utf-8")
    (servidor / "eula.txt").write_text("eula=true\n", encoding="utf-8")
    (servidor / "user_jvm_args.txt").write_text(f"-Xms2G\n-Xmx{a.memoria}\n", encoding="utf-8")
    (servidor / "medicao").mkdir(exist_ok=True)
    (servidor / "medicao/config.json").write_text(json.dumps({
        "quadrado": a.quadrado, "minutos": a.minutos, "porRelevo": a.por_relevo,
        "porRelevoPrioridade": a.por_relevo_prioridade, "prioridade": PRIORIDADE,
        "referenciasUsina": a.usinas, "terceiros": a.terceiros, "so": [s for s in a.so.split(",") if s], "chaoPiloto": CHAO_PECA}), encoding="utf-8")


def servir(servidor, saida, java, env, a):
    loader = json.loads((servidor / "server-lock.json").read_text(encoding="utf-8"))["platform"]["neoforge"]
    nome = "win_args.txt" if os.name == "nt" else "unix_args.txt"
    cmd = [java, "@user_jvm_args.txt", f"@libraries/net/neoforged/neoforge/{loader}/{nome}", "nogui"]
    p = subprocess.Popen(cmd, cwd=servidor, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, start_new_session=os.name != "nt")
    linhas = queue.Queue()

    def ler():
        for bruta in p.stdout:
            linhas.put(bruta.decode("utf-8", "replace").rstrip())
        linhas.put(None)

    threading.Thread(target=ler, daemon=True).start()
    inicio = ultima = time.time()
    carregou = False
    try:
        with (saida / "console.log").open("w", encoding="utf-8") as log:
            while True:
                agora = time.time()
                if agora - inicio > a.limite_servidor * 60:
                    raise Parada(f"servidor passou de {a.limite_servidor} min")
                if not carregou and agora - inicio > 30 * 60:
                    raise Parada("servidor não terminou de carregar em 30 min")
                if agora - ultima > 20 * 60:
                    raise Parada("servidor 20 min sem escrever nada")
                try:
                    linha = linhas.get(timeout=5)
                except queue.Empty:
                    continue
                if linha is None:
                    raise Parada("o servidor fechou antes do fim; ver console.log")
                ultima = agora
                log.write(linha + "\n")
                log.flush()
                if "MEDICAO " in linha:
                    carregou = True
                    print("  " + linha.split("MEDICAO ", 1)[1], flush=True)
                    if "MEDICAO ERRO" in linha:
                        raise Parada("a medição quebrou; ver console.log")
                    if "MEDICAO FIM" in linha:
                        return
    finally:
        matar(p)  # o mundo é descartável: não espera salvar
        if (servidor / "medicao/despejos").is_dir():
            shutil.copytree(servidor / "medicao/despejos", saida / "despejos", dirs_exist_ok=True)
        for nome_arquivo in ("catalogo.json", "resultados.jsonl"):
            origem = servidor / "medicao" / nome_arquivo
            if origem.exists():
                shutil.copyfile(origem, saida / nome_arquivo)


# ---------------------------------------------------------------- avaliação
def esperado(peca):
    """Baús com loot e portas no NBT publicado de cada peça."""
    achado = re.search(r"ascension:[a-z0-9_/.\-]+", peca)
    if not achado:
        return None
    caminho = ROOT / "pack/kubejs/data/ascension/structure" / f"{achado[0].split(':')[1]}.nbt"
    if not caminho.is_file():
        return None
    r = _Reader(gzip.decompress(caminho.read_bytes()))
    tipo = r.read(1)[0]
    r.read_str()
    n = r.read_payload(tipo)
    nomes = [p["Name"] for p in n["palette"]]
    baus = sum("LootTable" in (b.get("nbt") or {}) for b in n["blocks"])
    portas = sum(nomes[b["state"]].endswith("_door") for b in n["blocks"])
    return baus, portas


def fracao(parte, todo):
    return parte / todo if todo else 0.0


def total_usinas(catalogo):
    return sum(g["sorteios"] for g in catalogo["grupos"] if g["chave"].startswith(USINA + "|"))


def validar_buscas(catalogo):
    buscas = catalogo.get("locate", [])
    if [b["origem"] for b in buscas] != ORIGENS:
        return ["faltam origens do locate da usina"]
    return [f"locate {b['origem']}: {b['segundos']:.3f} s, {b.get('destino', 'sem resultado')}"
            for b in buscas if not b.get("destino") or not 0 <= b["segundos"] < 5]


def avaliar_par(pastas):
    dados = [json.loads((p / "catalogo.json").read_text(encoding="utf-8")) for p in pastas]
    if sorted(c["seed"] for c in dados) != sorted(SEEDS) or any(
            c["chunks"] != 800**2 for c in dados) or len({bool(c.get("verificarUsina")) for c in dados}) != 1:
        raise Parada("o par exige as duas seeds de referência, com --quadrado 400 e a mesma seleção")
    if not any(c.get("verificarUsina") for c in dados):
        return par_sem_usina(pastas, dados)
    total = sum(map(total_usinas, dados))
    codigos = [avaliar(p, frequencia=total) for p in pastas]
    codigo = 1 if total < 10 or 1 in codigos else max(codigos)
    texto = (f"{['APROVADO', 'REPROVADO', 'INCONCLUSIVO'][codigo]} — {total} usinas A+B nas duas seeds "
             f"(mínimo 10). Por seed: " + ", ".join(f"{c['seed']} = {total_usinas(c)}" for c in dados))
    print(texto)
    for p in pastas:
        (p / "FREQUENCIA.md").write_text(texto + "\n", encoding="utf-8")
    return codigo


def par_sem_usina(pastas, dados):
    """Junta rodadas com --so sem a usina: sem critério de frequência; os demais valem por seed."""
    codigos = [avaliar(p) for p in pastas]
    codigo = 1 if 1 in codigos else max(codigos)
    por_seed, total = [], {}
    for c in dados:
        contagem = {}
        for g in c["grupos"]:
            nome = g["chave"].split("|")[0]
            contagem[nome] = contagem.get(nome, 0) + g["sorteios"]
            total[nome] = total.get(nome, 0) + g["sorteios"]
        por_seed.append(f"{c['seed']}: {contagem}")
    texto = (f"{['APROVADO', 'REPROVADO', 'INCONCLUSIVO'][codigo]} (critérios automáticos, sem usina) — "
             f"sorteios somados {total}; " + "; ".join(por_seed))
    print(texto)
    for p in pastas:
        (p / "PAR.md").write_text(texto + "\n", encoding="utf-8")
    return codigo


def avaliar(saida, interrompido=False, frequencia=None):
    catalogo = json.loads((saida / "catalogo.json").read_text(encoding="utf-8"))
    arquivo = saida / "resultados.jsonl"
    casos = [json.loads(x) for x in arquivo.read_text(encoding="utf-8").splitlines()] if arquivo.exists() else []
    cache, falhas, tabela, piloto = {}, [], [], []
    if catalogo.get("verificarUsina"):
        falhas.extend(validar_buscas(catalogo))
        if frequencia is not None and frequencia < 10:
            falhas.append(f"frequência: {frequencia} usinas nas duas seeds, mínimo 10")
    protegidas = {n for nomes in PROTECAO.values() for n in nomes}
    cruzamentos = []
    for c in casos:
        rotulo = f"{c['estrutura'].split(':')[1]} ({c['relevo']}, x={c['x']} z={c['z']})"
        if "erro" in c:
            falhas.append(f"execução: {rotulo}: {c['erro']}")
            continue
        if "aviario" in c:
            for posicao, bloco in c["aviario"].items():
                if posicao == "3206,120,36":
                    ok = bloco in ("minecraft:chest", "lootr:lootr_chest")
                else:
                    ok = bloco == ("jurassicreborn:security_door" if posicao.startswith("3215,") else "mcwdoors:jungle_tropical_door")
                if not ok:
                    falhas.append(f"aviário: {posicao} ocupado por {bloco}")
        for outra in c.get("cruzamentos", []):
            cruzamentos.append(f"{rotulo} × {outra}")
            if outra.partition("@")[0] in protegidas:
                falhas.append("exclusão: " + cruzamentos[-1])
        for p in c["pecas"]:
            if p not in cache:
                cache[p] = esperado(p)
        itens = [cache[p] for p in c["pecas"]]
        sem_nbt = [p for p, i in zip(c["pecas"], itens) if i is None]
        baus = sum(i[0] for i in itens if i)
        portas = sum(i[1] for i in itens if i)
        if c["estrutura"] != USINA and not sem_nbt and (c["baus"] < baus or c["portas"] < portas):
            falhas.append(f"integridade: {rotulo}: baús {c['baus']}/{baus}, portas {c['portas']}/{portas}")
        fora = max(0.0, fracao(c["perto"]["alteradas"], c["perto"]["colunas"])
                   - fracao(c["longe"]["alteradas"], c["longe"]["colunas"]))
        retangulo = fracao(c["borda_retangulo"]["acima_de_2"], c["borda_retangulo"]["colunas"])
        linha = dict(c=c, rotulo=rotulo, fora=fora, retangulo=retangulo, baus=baus, portas=portas, sem_nbt=len(sem_nbt))
        tabela.append(linha)
        if c["estrutura"] == USINA:
            variante = "a" if USINA + "_a" in c["modelo"] else "b"
            if sem_nbt or len(c["pecas"]) != PECAS[variante]:
                falhas.append(f"{rotulo}: {len(c['pecas'])} peças, esperadas {PECAS[variante]}, sem NBT {sem_nbt}")
            if "falhas_usina" not in c:
                falhas.append(f"{rotulo}: faltou a conferência por posição")
                continue
            falhas.extend(f"{rotulo}: {erro}" for erro in c["falhas_usina"])
            if c["baus_proprios"] != baus or c["portas_proprias"] * 2 != portas:
                falhas.append(f"{rotulo}: contagem própria divergente dos NBT")
            if "blocos_visiveis_perdidos" not in c:
                falhas.append(f"{rotulo}: faltou a conferência dos blocos do molde")
            elif c["blocos_visiveis_perdidos"] > LIMITE_VISIVEIS:
                falhas.append(f"{rotulo}: {c['blocos_visiveis_perdidos']} blocos visíveis do molde perdidos")
            if c["relevo"] in ("plano", "inclinado", "acidentado"):
                if f"{c['x']}, {c['z']}" not in catalogo.get("referenciasUsina", {}):
                    piloto.append(linha)
                if fora > LIMITE_FORA:
                    falhas.append(f"{rotulo}: {fora:.1%} do terreno fora das peças foi alterado")
                if c["baus_alcancaveis"] != baus or c["portas_alcancaveis"] * 2 != portas:
                    falhas.append(f"{rotulo}: acesso incompleto aos baús ou portas da usina")
                if c["colunas_soterradas"] > LIMITE_SOTERRADAS:
                    falhas.append(f"{rotulo}: {c['colunas_soterradas']} colunas do pátio soterradas")
                if retangulo > LIMITE_RETANGULO:
                    falhas.append(f"{rotulo}: degrau em {retangulo:.1%} do contorno da caixa")
    falhas += [f"execução: sorteio: {e}" for e in catalogo["erros"]]
    diferencas = catalogo.get("sorteio_diferencas")
    if diferencas:
        falhas.append(f"execução: sorteio não se repete em ordem inversa: {len(diferencas)} diferenças, ex.: {diferencas[0]}")

    if falhas:
        veredito, codigo = "REPROVADO", 1
    elif catalogo.get("verificarUsina") and diferencas is None:
        veredito, codigo = "INCONCLUSIVO (sorteio em paralelo não vale como contagem: use --usinas ou --so)", 2
    elif interrompido or len(casos) != catalogo["casos"]:
        veredito, codigo = "INCONCLUSIVO (a rodada foi interrompida)", 2
    elif catalogo.get("verificarAviario") and not any(len(c.get("aviario", {})) == 7 for c in casos):
        veredito, codigo = "INCONCLUSIVO (faltou o aviário da regressão em 3224, 8)", 2
    elif not catalogo.get("verificarUsina") and any(g["chave"].startswith(USINA + "|") for g in catalogo["grupos"]):
        veredito, codigo = "INCONCLUSIVO (catálogo sem os tempos de locate)", 2
    elif catalogo.get("verificarUsina") and not piloto:
        veredito, codigo = "INCONCLUSIVO (nenhuma usina em terra medida)", 2
    elif catalogo.get("verificarUsina") and frequencia is None:
        veredito, codigo = "INCONCLUSIVO (falta avaliar a frequência com --par ou --usinas)", 2
    else:
        veredito, codigo = "APROVADO", 0

    md = ["# Teste de geração", "", f"**{veredito}**", "",
          f"Seed {catalogo['seed']}, {catalogo['chunks']} chunks sorteados, {len(casos)} de {catalogo['casos']} casos medidos.",
          "Sorteio repetido em ordem inversa: " + ("não feito (paralelo)." if diferencas is None
                                                    else f"{len(diferencas)} diferenças."),
          "", "## Critério", "",
          "- Execução: todo caso escolhido nasce e é medido sem erro.",
          "- Sorteio da usina em uma thread e igual nas duas ordens.",
          "- Integridade (todas as construções): nenhum baú com loot nem porta a menos que nos NBT das peças.",
          f"- Usina A/B em plano, inclinado e acidentado: até {LIMITE_FORA:.0%} fora (descontado o controle), "
          f"até {LIMITE_RETANGULO:.0%} de degraus no contorno, todos os baús e portas próprios acessíveis.",
          f"- Até {LIMITE_SOTERRADAS} colunas novas sobre piso escrito. Brutas / base NBT / novas por posição. "
          "A base exclui só blocos iguais da própria peça, mesmo após girar. Água continua com integridade por posição.",
          f"- Usina: até {LIMITE_VISIVEIS} blocos visíveis perdidos (acima do piso, fora ruas, terreno natural e água).",
          "- Locate abaixo de 5 s em cada origem e pelo menos 10 usinas nas duas áreas de 800 × 800 chunks juntas.",
          "- As outras construções ainda não mudaram: borda e corte delas são referência, não reprovam.", ""]
    md += ["## Exclusão e frequência", "",
           "Casos com cruzamento de peças em 3D / casos com leitura de vizinhos: "
           + f"{sum(bool(c.get('cruzamentos')) for c in casos)}/{sum('cruzamentos' in c for c in casos)}.",
           "Reprova se uma das 38 estruturas com nova proteção cruzar uma peça.",
           "Usinas sorteadas antes de limitar os casos por relevo: "
           + str(total_usinas(catalogo)),
           *[f"- Locate de {b['origem']} em {b['segundos']:.3f} s até {b.get('destino', 'sem resultado')}"
             for b in catalogo.get("locate", [])],
           ""] + [f"- {x}" for x in cruzamentos] + [""]
    if falhas:
        md += ["## Falhas", ""] + [f"- {f}" for f in falhas] + [""]
    if catalogo.get("referenciasUsina"):
        md += ["## Referências de aabec42 fora da área de frequência", "",
               *[f"- ({pos}) {modelo}" for pos, modelo in catalogo["referenciasUsina"].items()], ""]
    pares = [x for x in tabela if "metrica_antiga" in x["c"]]
    if pares:
        md += ["## Mesma usina com as duas métricas", "",
               "Cada linha usa os mesmos chunks gerados. A antiga percorre a caixa e usa blocksMotion. "
               "A nova identifica o conteúdo pelo NBT girado e reconhece a passarela. "
               "Só a nova decide o resultado. A antiga não media soterramento na B.",
               "", "| Modelo | x, z | Baús a pé antiga → nova | Portas a pé antiga → nova | Soterradas antiga → nova |",
               "|---|---|---|---|---|"]
        for x in pares:
            c = x["c"]
            a = c["metrica_antiga"]
            variante = "A" if USINA + "_a" in c["modelo"] else "B"
            md.append(f"| {variante} | {c['x']}, {c['z']} | {a['baus_alcancaveis']}/{a['baus']} → "
                      f"{c['baus_alcancaveis']}/{x['baus']} | {a['portas_alcancaveis']} → {c['portas_alcancaveis']}/{x['portas']//2} "
                      f"| {a.get('colunas_soterradas', '—')} → {c['colunas_soterradas']} |")
        md.append("")
    perdas = sorted((x for x in tabela if x["c"].get("blocos_perdidos")), key=lambda x: -x["c"]["blocos_perdidos"])
    if perdas:
        md += ["## Blocos do molde perdidos", "",
               f"Total por posição, só referência. A usina reprova acima de {LIMITE_VISIVEIS} visíveis.",
               "", "| Construção | x, z | Perdidos / molde | Visíveis | Maiores trocas (molde -> mundo) |",
               "|---|---|---|---|---|"]
        for x in perdas:
            c = x["c"]
            trocas = "; ".join(f"{k}: {v}" for k, v in c.get("blocos_perdidos_tipos", {}).items()).replace("|", " ou ")
            md.append(f"| {c['estrutura'].split(':')[1]} | {c['x']}, {c['z']} | {c['blocos_perdidos']}/{c['blocos_molde']} "
                      f"| {c.get('blocos_visiveis_perdidos', '—')} | {trocas} |")
        md.append("")
    md += ["## Casos", "",
           "| Construção | Relevo | Desnível | Peças | Baús | Portas | Baús/portas a pé | Soterradas | Fora alterado | Contorno >2 | Degrau máx. contorno / peças | Blocos removidos | s |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for x in sorted(tabela, key=lambda x: (-x["fora"], -x["retangulo"])):
        c = x["c"]
        nota = " *" if x["sem_nbt"] else ""
        soterradas = f"{c.get('colunas_brutas', '-')}/{c.get('colunas_base', '-')}/{c['colunas_soterradas']}"
        md.append(f"| {c['estrutura'].split(':')[1]} | {c['relevo']} | {c['desnivel']} | {len(c['pecas'])} "
                  f"| {c.get('baus_proprios', c['baus'])}/{x['baus']}{nota} | {2*c['portas_proprias'] if 'portas_proprias' in c else c['portas']}/{x['portas']}{nota} | {c['baus_alcancaveis']}/{c['portas_alcancaveis']} | {soterradas} | {x['fora']:.1%} | {x['retangulo']:.1%} "
                  f"| {c['borda_retangulo']['max']} / {c['borda_pecas']['max']} | {c['blocos_removidos']} | {c['segundos']:.0f} |")
    if any(x["sem_nbt"] for x in tabela):
        md += ["", "\\* há peça sem NBT local; a contagem esperada está incompleta e não reprova."]
    if catalogo["semSorteio"]:
        md += ["", "Sem nenhum sorteio no quadrado (não medidas): " + ", ".join(catalogo["semSorteio"])]
    medidas = {x["c"]["estrutura"] for x in tabela}
    faltaram = sorted({g["chave"].split("|")[0] for g in catalogo["grupos"]} - medidas)
    if faltaram:
        md += ["", "Sorteadas mas não medidas (tempo ou erro): " + ", ".join(faltaram)]
    md += ["", "Só o Overworld é medido. Baú de mod sem a chave `LootTable` e aparência não são avaliados."]
    (saida / "RELATORIO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\n{veredito}\nRelatório: {saida / 'RELATORIO.md'}")
    return codigo


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--eula", action="store_true", help="aceita a EULA do Minecraft para este servidor de teste")
    ap.add_argument("--dir", type=Path, default=Path.home() / "ascension-teste", help="fora do repositório")
    ap.add_argument("--java-home")
    ap.add_argument("--seed", type=int, default=19001918)
    ap.add_argument("--quadrado", type=int, default=400, help="meio lado do sorteio, em chunks")
    ap.add_argument("--minutos", type=int, default=60, help="tempo da medição; o que não couber fica listado")
    ap.add_argument("--limite-servidor", type=int, default=150, help="teto do servidor, em minutos")
    ap.add_argument("--memoria", default="9G")
    ap.add_argument("--por-relevo", type=int, default=1)
    ap.add_argument("--por-relevo-prioridade", type=int, default=3)
    ap.add_argument("--terceiros", action="store_true", help="conta ae2:meteorite e dungeons_arise no mesmo quadrado")
    ap.add_argument("--so", default="", help="ids separados por vírgula")
    ap.add_argument("--avaliar", type=Path, help="só refaz o relatório de uma pasta de resultados")
    ap.add_argument("--usinas", action="store_true", help="mede em sequência as duas seeds da regressão de usina e aviário")
    ap.add_argument("--par", type=Path, nargs=2, help="avalia os dois diretórios de resultados e a frequência conjunta")
    a = ap.parse_args()
    try:
        if a.par:
            return avaliar_par(a.par)
        if a.avaliar:
            return avaliar(a.avaliar.resolve())
        if not a.eula:
            raise Parada("passe --eula para aceitar https://aka.ms/MinecraftEULA neste servidor de teste")
        if a.usinas:
            a.quadrado = 400
            a.so = USINA + ",ascension:genesis_aviary_dome"
        base = a.dir.resolve()
        if base == ROOT or ROOT in base.parents:
            raise Parada("--dir precisa ficar fora do repositório")
        base.mkdir(parents=True, exist_ok=True)
        saida = base / "resultados" / time.strftime("%Y%m%d-%H%M%S")
        saida.mkdir(parents=True)
        etapa("ambiente")
        env, java, javac = ambiente(a.java_home)
        print(f"  {platform.platform()}, {os.cpu_count()} CPU, {shutil.disk_usage(base).free >> 30} GB livres")
        etapa("rede (limite 30 s por origem)")
        checar_rede()
        etapa("pacote do servidor")
        servidor = preparar_servidor(base, env)
        etapa("compilar o mod de medição (limite 5 min)")
        compilar(servidor, javac, env)
        pastas = []
        try:
            for seed in SEEDS if a.usinas else (a.seed,):
                a.seed = seed
                pasta = saida / str(seed) if a.usinas else saida
                pasta.mkdir(exist_ok=True)
                pastas.append(pasta)
                configurar(servidor, a)
                etapa(f"servidor: seed {seed}, sorteio e medição (limite {a.limite_servidor} min)")
                servir(servidor, pasta, java, env, a)
                if a.usinas and seed != SEEDS[-1]:
                    # Arquivar o mundo e a medição antes de reutilizar o servidor.
                    for nome in ("mundo_teste", "medicao"):
                        (servidor / nome).rename(pasta / nome)
        except Parada:
            if pastas and (pastas[-1] / "catalogo.json").exists():
                avaliar(pastas[-1], interrompido=True)
            raise
        finally:
            (servidor / "mods/medicao.jar").unlink(missing_ok=True)
        etapa("relatório")
        return avaliar_par(pastas) if a.usinas else avaliar(saida)
    except (Parada, OSError, subprocess.SubprocessError) as erro:
        print(f"\nINCONCLUSIVO: {erro}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
