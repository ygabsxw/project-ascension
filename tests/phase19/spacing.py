"""Mede construções que nascem umas dentro das outras, pelas caixas reais das peças.

    spacing.py medir --servidor DIR --saida DIR [--seeds 19001918 20261230 777]   liga o servidor de teste, um por vez
    spacing.py comparar SAIDA [SAIDA_ANTES]                                       tabela de pares e raridade

Duas medições por seed: "lista" repete os chunks do mundo de 30/12 (spacing_area.json) com as estruturas de todos os
mods, e "quadrado" cobre uma área contínua em volta do ponto 0 só com as nossas.
Cada seed sobe um mundo próprio, chamado espaco_<seed>, com os dados deste repositório. No fim, o servidor volta ao que era.
Dois pares contam como sobrepostos quando uma peça de um cruza uma peça do outro nos três eixos.
"""
import argparse, collections, json, os, re, shutil, socket, subprocess, sys, tempfile, time, zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
JAVA = Path(os.environ.get("ASCENSION_JAVA", Path.home() / "curseforge/minecraft/Install/runtime/java-runtime-delta/windows-x64/java-runtime-delta/bin/java.exe"))
NEO = "libraries/net/neoforged/neoforge/21.1.269/" + ("win_args.txt" if os.name == "nt" else "unix_args.txt")
SEEDS = [19001918, 20261230, 777]
NOSSO = "ascension:"
OCULTO = 0x4000 | 0x08000000 if os.name == "nt" else 0  # prioridade baixa e sem janela
# Metade do lado, em chunks, da área contínua só com as nossas: mede a raridade e as dimensões que o mundo de 30/12 não cobriu.
QUADRADO = {"minecraft:overworld": 500, "ad_astra:earth_orbit": 200, "ad_astra:moon": 200, "ad_astra:mars": 200}


MOD = """modLoader="javafml"
loaderVersion="[1,)"
license="CC0-1.0"
[[mods]]
modId="espaco"
version="1"
"""


def compilar(servidor, destino):
    """Compila Spacing.java contra o próprio servidor e monta o mod de medição."""
    libs = [str(p) for p in (servidor / "libraries").rglob("*.jar") if not re.search(r"-(extra|slim|unpacked)\.jar$|server-1\.21\.1\.jar$", p.name)]
    with tempfile.TemporaryDirectory() as d:
        args = Path(d, "args.txt")
        args.write_text("-proc:none -nowarn -encoding UTF-8 -d \"%s\" -cp \"%s\" \"%s\"" % tuple(
            s.replace("\\", "/") for s in (d + "/c", os.pathsep.join(libs), str(AQUI / "Spacing.java"))), encoding="utf-8")
        subprocess.run([str(JAVA.with_name("javac" + JAVA.suffix)), "@" + str(args)], check=True, creationflags=OCULTO)
        with zipfile.ZipFile(destino, "w") as z:
            z.writestr("META-INF/neoforge.mods.toml", MOD)
            for c in Path(d, "c").rglob("*.class"):
                z.write(c, c.relative_to(Path(d, "c")).as_posix())


def medir(servidor, saida, seeds, quadrado, dados, biomas=None):
    saida.mkdir(parents=True, exist_ok=True)
    props, troca, mod = servidor / "server.properties", servidor / "espaco", servidor / "mods/espaco-medicao.jar"
    original = props.read_bytes()
    porta = int(re.search(rb"(?m)^server-port=(\d+)", original)[1])
    lista = json.loads((AQUI / "spacing_area.json").read_text(encoding="utf-8"))
    instalado, guardado = servidor / "kubejs/data/ascension", servidor / "kubejs/ascension.guardado"
    p = None
    try:
        compilar(servidor, mod)
        if not guardado.exists():  # se uma medição anterior foi cortada, o original já está guardado
            instalado.rename(guardado)
        shutil.rmtree(instalado, ignore_errors=True)
        shutil.copytree(dados, instalado)
        for seed in seeds:
            with socket.socket() as s:
                if s.connect_ex(("127.0.0.1", porta)) == 0:
                    raise SystemExit(f"porta {porta} em uso: já há um servidor ligado")
            shutil.rmtree(troca, ignore_errors=True)
            troca.mkdir()
            (troca / "area.json").write_text(json.dumps(dict(lista=lista, quadrado=quadrado, **({"biomas": json.loads(biomas.read_text())} if biomas else {}))), encoding="utf-8")
            novo = re.sub(rb"(?m)^level-seed=.*?(\r?)$", b"level-seed=%d\\1" % seed, original)
            # A medição segura a thread do servidor; sem isto o vigia o derrubaria.
            props.write_bytes(re.sub(rb"(?m)^max-tick-time=.*?(\r?)$", b"max-tick-time=-1\\1", novo))
            mundo = servidor / f"espaco_{seed}"
            shutil.rmtree(mundo, ignore_errors=True)
            t, fim = time.time(), False
            with (saida / f"console-{seed}.log").open("w", encoding="utf-8", newline="\n") as log:
                p = subprocess.Popen([str(JAVA), "@user_jvm_args.txt", "@" + NEO, "nogui", "--world", mundo.name], cwd=servidor,
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=OCULTO)
                for bruta in p.stdout:
                    linha = bruta.decode("utf-8", "replace").rstrip()
                    log.write(linha + "\n"); log.flush()
                    if "ESPACO " in linha:
                        print(seed, round(time.time() - t), "s:", linha.split("ESPACO ")[1], flush=True)
                        fim = fim or "ESPACO FIM" in linha
                        if fim:  # nada a salvar neste mundo: não espera o desligamento
                            p.kill()
                p.wait(300)
            if not fim:
                raise SystemExit(f"seed {seed}: não terminou; ver console-{seed}.log")
            juntos = {}
            for f in troca.glob("*__*.json"):
                modo, ns, dim = f.stem.split("__", 2)
                juntos[f"{modo} {ns}:{dim}"] = json.loads(f.read_text(encoding="utf-8"))
            (saida / f"{seed}.json").write_text(json.dumps(juntos, separators=(",", ":")), encoding="utf-8")
            for f in ("conjuntos.json", *(["biomas.json"] if biomas else [])):
                shutil.copyfile(troca / f, saida / f)
            shutil.rmtree(mundo, ignore_errors=True)
    finally:
        if p and p.poll() is None:
            p.kill(); p.wait(60)
        props.write_bytes(original)
        if guardado.exists():
            shutil.rmtree(instalado, ignore_errors=True)
            guardado.rename(instalado)
        mod.unlink(missing_ok=True)
        shutil.rmtree(troca, ignore_errors=True)


def cruza(a, b):
    return any(p[0] <= q[3] and p[3] >= q[0] and p[2] <= q[5] and p[5] >= q[2] and p[1] <= q[4] and p[4] >= q[1] for p in a for q in b)


def pares(starts):
    """Pares que se cruzam, sem comparar todos com todos: só os que dividem uma célula de 128 blocos."""
    cel = collections.defaultdict(list)
    for i, s in enumerate(starts):
        x0, z0 = min(b[0] for b in s[3]), min(b[2] for b in s[3])
        x1, z1 = max(b[3] for b in s[3]), max(b[5] for b in s[3])
        for a in range(x0 >> 7, (x1 >> 7) + 1):
            for b in range(z0 >> 7, (z1 >> 7) + 1):
                cel[a, b].append(i)
    cand = {(v[y], v[x]) for v in cel.values() for x in range(len(v)) for y in range(x)}
    return [(starts[i], starts[j]) for i, j in sorted(cand) if cruza(starts[i][3], starts[j][3])]


def na_lista(area, dim):
    return {(int(k.split(",")[0]) * 32 + n % 32, int(k.split(",")[1]) * 32 + n // 32) for k, v in area.get(dim, {}).items() for n in v}


def resumo(pasta):
    out = {}
    for f in sorted(pasta.glob("[0-9]*.json")):
        for chave, d in json.loads(f.read_text(encoding="utf-8")).items():
            modo, dim = chave.split(" ", 1)
            ps = pares(d["starts"])
            nos = [p for p in ps if any(s[0].startswith(NOSSO) for s in p)]
            so = [p for p in nos if all(s[0].startswith(NOSSO) for s in p)]
            out[f.stem, modo, dim] = dict(
                chunks=d["chunks"], erros=d["erros"], entre_nossas=so, com_terceiros=[p for p in nos if p not in so], terceiros=len(ps) - len(nos),
                outras=sum(not s[0].startswith(NOSSO) for s in d["starts"]),
                conta=collections.Counter(s[0] for s in d["starts"] if s[0].startswith(NOSSO)))
    return out


def comparar(depois, antes=None, detalhes=False):
    D, A = resumo(depois), resumo(antes) if antes else {}
    print("| Seed | Área | Dimensão | Chunks | Nossas | De outros mods | Pares entre nossas | Pares com outros mods | Só entre outros mods |")
    print("|---|---|---|---|---|---|---|---|---|")
    v = lambda a, b: f"{a} → {b}" if a is not None else str(b)
    for k, d in D.items():
        a = A.get(k)
        n = lambda c: v(len(a[c]) if a else None, len(d[c]))
        print(f"| {' | '.join(k)} | {d['chunks']} | {v(a and sum(a['conta'].values()), sum(d['conta'].values()))} | {v(a and a['outras'], d['outras'])} | {n('entre_nossas')} | {n('com_terceiros')} | {v(a and a['terceiros'], d['terceiros'])} |")
        if d["erros"]:
            print("ERROS", k, len(d["erros"]), d["erros"][:3])
    ruins = sum(len(d["entre_nossas"]) + len(d["com_terceiros"]) for d in D.values())
    if detalhes:
        for k, d in D.items():
            for a, b in d["entre_nossas"] + d["com_terceiros"]:
                print("  ", *k, a[0], a[1:3], b[0], b[1:3])
    if A:
        print("\n| Construção | Antes | Depois |\n|---|---|---|")
        ca, cd = (sum((x["conta"] for k, x in r.items() if k in A and k in D and A[k]["chunks"] == D[k]["chunks"]), collections.Counter()) for r in (A, D))
        for n in sorted(set(ca) | set(cd)):
            print(f"| {n[10:]} | {ca[n]} | {cd[n]} |")
        print(f"| **Total** | {sum(ca.values())} | {sum(cd.values())} |")
    print("\npares com construção nossa:", ruins)
    return ruins


if __name__ == "__main__":
    p = argparse.ArgumentParser(); s = p.add_subparsers(dest="acao", required=True)
    m = s.add_parser("medir"); m.add_argument("--servidor", type=Path, required=True); m.add_argument("--saida", type=Path, required=True)
    m.add_argument("--seeds", type=int, nargs="+", default=SEEDS)
    m.add_argument("--dados", type=Path, default=AQUI.parents[1] / "pack/kubejs/data/ascension", help="dados a medir; use os de outro checkout para o antes")
    m.add_argument("--biomas", type=Path, help="JSON com pontos [x, y, z] do overworld: grava o bioma de cada um em biomas.json")
    c = s.add_parser("comparar"); c.add_argument("depois", type=Path); c.add_argument("antes", type=Path, nargs="?"); c.add_argument("--detalhes", action="store_true")
    a = p.parse_args()
    if a.acao == "medir":
        medir(a.servidor.resolve(), a.saida.resolve(), a.seeds, QUADRADO, a.dados.resolve(), a.biomas)
    else:
        sys.exit(1 if comparar(a.depois, a.antes, a.detalhes) else 0)
