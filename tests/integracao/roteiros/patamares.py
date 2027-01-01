#!/usr/bin/env python3
"""Teste dos patamares no servidor descartável.

    python3 tests/integracao/roteiros/patamares.py SERVIDOR SAIDA linhas|centro|jogador [nomes...]
    python3 tests/integracao/roteiros/patamares.py SERVIDOR SAIDA parada

SERVIDOR é a instalação descartável (tools/install_server.py) com o kubejs/ da revisão medida.
Só a CÓPIA do script 09 dentro dele é instrumentada; o original volta no fim.
"""
import json
import pathlib
import re
import shutil
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from servidor import Servidor, configurar, compilar

SCRIPT = "kubejs/server_scripts/09_ascension_patamares.js"
# posições medidas em c1e8ef2 (docs/teste-acesso-2-resultado.md)
PARTE1 = """genesis_island_complex 2920 -840
p19_helios_wind_ridge -1432 -3224
mars_biosphere -840 -776
p19_terra_deep_dish 10648 10280
glacio_cryo_outpost 8 344
p19_genesis_valley_reserve 2088 184
p19_small_radio_hut 12424 -1704
p19_city_steel_mill -2120 -7160
p19_terra_roadside_stop 3704 1128
p19_helios_thermal_plant 760 616
industrial_village 456 1032
p19_industry_recycling_yard 6520 -5288
terrestrial_launch_center -2568 440
abandoned_data_center -1416 232
p19_link_industrial 88 -2440
p19_survey_camp 2728 696"""
PARTE2 = """aeronautics_hangar -2584 648
automotive_factory 248 1416
genesis_monorail_quarantine 2536 -584
genesis_research_paddock 2792 -408
genesis_visitor_center -1480 -2680
lunar_mining_colony 72 328
mars_colony_outpost 136 184
medieval_hamlet 360 968
mercury_solar_observatory 280 152
oil_refinery_complex 2376 -2984
outer_planets_sanctuary -280 -392
p19_genesis_safari_lodge 4568 -536
p19_link_science -2296 -4856
p19_nexus_automation_foundry -2152 1112
p19_small_genesis_hide -1192 -2280
p19_small_prospect_mine -1144 -1640
p19_small_ranger_post 40 -3032
p19_small_trail_shelter -8616 11480
p19_small_water_works 3064 -904
p19_space_mercury_crawler 440 104
p19_space_titan_extractor 424 408
p19_terra_alpine_village -3832 -1592
p19_terra_rural_airfield -424 -792
p19_terra_university -4728 2680
p19_terra_weather_station -3800 -1112
rail_depot -1496 280"""


def casos(texto):
    return [{"estrutura": "ascension:" + n, "x": int(x), "z": int(z)} for n, x, z in (l.split() for l in texto.splitlines())]


def instrumentar(texto):
    def troca(a, b):
        nonlocal texto
        assert texto.count(a) == 1, a
        texto = texto.replace(a, b)

    # KubeJS barra java.lang.System; Instant dá microssegundos. O carregamento é reentrante
    # (gravar um bloco pode carregar o vizinho), então cada chamada tem o seu registro numa pilha.
    troca("let patErro = false", "let patErro = false\nlet patPilha = []\nconst patInstante = Java.loadClass('java.time.Instant')\n"
          "const patUs = () => { const t = patInstante.now(); return t.getEpochSecond() * 1000000 + t.getNano() / 1000 }")
    troca("  let nivel = event.getLevel()\n", "  let patL = {r:'nada',dim:'-',x:0,z:0,refs:0,montar:0,peso:0,prot_t:0,col:0,trilha:0,"
          "consid:0,mudou:0,nulas:0,prot:0,escr:0,nesc:0,det:'-',prof:patPilha.length,t:patUs()}\n"
          "  patPilha[patPilha.length-1].m = patL\n  let nivel = event.getLevel()\n")
    troca("  let rocha = patRochas[String(dim)]\n  if (!rocha || rocha.isAir()) return\n",
          "  let rocha = patRochas[String(dim)]\n  patL.dim = String(dim)\n  patL.x = event.getChunk().getPos().x\n"
          "  patL.z = event.getChunk().getPos().z\n  if (!rocha || rocha.isAir()) { patL.r = 'sem_rocha'; return }\n")
    troca("  if (!alvos.length) return\n", "  patL.refs = patUs() - patL.t\n"
          "  if (!alvos.length) { patL.r = 'sem_ref'; return }\n  let patA = patUs()\n")
    for a, r in (("    if (!origem) return\n", "sem_origem"), ("    if (!inicio || !inicio.isValid()) return\n", "invalido")):
        troca(a, a.replace(" return\n", " {\n      patL.r = '%s'\n"
              "      patL.det = (alvo?'alvo':'outro')+'|'+String(reg.getKey(ref[0]))+'|'+patChunk.getX(ref[1])+','+patChunk.getZ(ref[1])\n"
              "      return\n    }\n" % r))
    troca("  let cols = []\n", "  patL.montar = patUs() - patA\n  let cols = []\n")
    troca("      let menor = 1, indice = -1\n", "      let patB = patUs()\n      let menor = 1, indice = -1\n")
    troca("      if (indice < 0 || menor < 0) continue\n",
          "      patL.peso += patUs() - patB\n      if (indice < 0 || menor < 0) continue\n      patL.consid++\n      let patC = patUs()\n")
    troca("      if (seguro) cols[indice][16*(x-x0)+z-z0] = patColuna(chunk,x,z,piso,menor,rocha)\n",
          "      let patD = patUs()\n      patL.prot_t += patD - patC\n      if (seguro) {\n"
          "        let patR = patColuna(chunk,x,z,piso,menor,rocha)\n        patL.col += patUs() - patD\n"
          "        cols[indice][16*(x-x0)+z-z0] = patR\n        if (!patR) patL.nulas++\n        else if (patR.mudou) patL.mudou++\n"
          "      } else patL.prot++\n")
    troca("  for (let h = topo; h > alvo; h--) chunk.setBlockState", "  let patW = patUs()\n  for (let h = topo; h > alvo; h--) chunk.setBlockState")
    troca("  chunk.setBlockState(new patPos(x,alvo,z),pele,false)\n",
          "  chunk.setBlockState(new patPos(x,alvo,z),pele,false)\n  let patQ = patPilha[patPilha.length-1].m\n"
          "  patQ.escr += patUs() - patW\n  patQ.nesc += Math.max(0,topo-alvo) + Math.max(0,alvo-y-1) + 1\n")
    troca("  for (let j = 0; j < lotes.length; j++) {\n    patTrilhas", "  let patE = patUs()\n"
          "  for (let j = 0; j < lotes.length; j++) {\n    patTrilhas")
    troca("lotes[j].cx,lotes[j].cz)\n  }\n}", "lotes[j].cx,lotes[j].cz)\n  }\n  patL.trilha = patUs() - patE\n  patL.r = 'ok'\n}")
    troca("""  try {
    patCarregar(event)
  } catch (erro) {
""", """  let patT = patUs()
  let patF = {m:null, filhos:0}
  patPilha.push(patF)
  try {
    patCarregar(event)
  } catch (erro) {
    if (patF.m) console.info('PAT_ERRO ' + patF.m.dim + ' ' + patF.m.x + ' ' + patF.m.z + ' ' + erro)
""")
    troca("""    patErro = true
  }
""", """    patErro = true
  }
  let patTot = patUs() - patT
  patPilha.pop()
  if (patPilha.length) patPilha[patPilha.length-1].filhos += patTot
  let m = patF.m
  if (m) console.info(['PAT',m.dim,m.x,m.z,m.r,Math.round(patTot),Math.round(m.refs),Math.round(m.montar),Math.round(m.peso),
    Math.round(m.prot_t),Math.round(m.col),Math.round(m.trilha),m.consid,m.mudou,m.nulas,m.prot,Math.round(patF.filhos),m.prof,
    Math.round(m.escr),m.nesc,m.det].join(' '))
""")
    return texto


def medir(pasta, saida, ordem, nomes):
    itest = pasta / "itest"
    shutil.copy(compilar(pasta), pasta / "mods/integracao.jar")
    shutil.rmtree(pasta / f"w_{ordem}", ignore_errors=True)
    shutil.rmtree(itest, ignore_errors=True)
    itest.mkdir()
    configurar(pasta, f"w_{ordem}", extras=("-Ditest.diff=true", "-Ditest.grade=true"))
    lista = casos(PARTE1) + (casos(PARTE2) if ordem == "linhas" else [])
    if nomes:
        lista = [c for c in lista if c["estrutura"].split(":")[1] in nomes]
    original = (pasta / SCRIPT).read_text(encoding="utf-8")
    (pasta / SCRIPT).write_text(instrumentar(original), encoding="utf-8")
    s = None
    try:
        s = Servidor(pasta, saida / f"{ordem}.log")
        print("done", s.pronto(), flush=True)
        for c in lista:
            nome = c["estrutura"].split(":")[1]
            (itest / "um.json").write_text(json.dumps([c]))
            t = time.time()
            if ordem != "linhas":
                s.cmd("itest carregar %s um.json" % ordem)
                s.esperar("ITEST FIM carregar|ITEST ERRO", 3600, mostrar=r"ITEST (caso|ERRO)")
            s.cmd("itest casos um.json")
            s.esperar("ITEST FIM casos|ITEST ERRO", 3600, mostrar=r"ITEST ERRO")
            linhas = (itest / "casos.jsonl").read_text(encoding="utf-8").splitlines()
            d = json.loads(linhas[-1])
            if any(x.startswith("acesso") for x in d.get("falhas", [])):
                (itest / "diag.json").write_text(json.dumps([{k: d[k] for k in ("estrutura", "x", "z", "dimensao")}]))
                s.cmd("itest diag diag.json")
                s.esperar("ITEST FIM diag|ITEST ERRO", 3600, mostrar=r"ITEST ERRO")
            if c in casos(PARTE1):
                s.cmd("itest dano dano_um.jsonl")
                s.esperar("ITEST FIM dano|ITEST ERRO", 3600, mostrar=r"ITEST ERRO")
                if (itest / "dano_um.jsonl").exists():
                    for l in (itest / "dano_um.jsonl").read_text(encoding="utf-8").splitlines():
                        with (saida / f"{ordem}-dano.jsonl").open("a") as f:
                            f.write(json.dumps(dict(json.loads(l), caso=nome)) + "\n")
                    (itest / "dano_um.jsonl").unlink()
                if (itest / "difs.txt").exists():
                    shutil.move(itest / "difs.txt", saida / f"{ordem}-difs-{nome}.txt")
                if (itest / f"grade_{nome}.txt").exists():
                    shutil.move(itest / f"grade_{nome}.txt", saida / f"{ordem}-grade-{nome}.txt")
            else:
                (itest / "difs.txt").unlink(missing_ok=True)
            shutil.copy(itest / "casos.jsonl", saida / f"{ordem}.jsonl")
            if (itest / "pilha.txt").exists():
                shutil.copy(itest / "pilha.txt", saida / f"{ordem}-pilha.txt")
            if (itest / "diag.jsonl").exists():
                shutil.copy(itest / "diag.jsonl", saida / f"{ordem}-diag.jsonl")
            print("caso", ordem, nome, round(time.time() - t), "s", flush=True)
        print("parada", s.parar(saida), flush=True)
    finally:
        if s:
            s.matar()
        (pasta / SCRIPT).write_text(original, encoding="utf-8")
    print("FIM", ordem, flush=True)


def parada(pasta, saida):
    """Três sessões com o script original e sem o mod: gera uma ilha Genesis nova e dá stop em seguida."""
    (pasta / "mods/integracao.jar").unlink(missing_ok=True)
    shutil.rmtree(pasta / "w_parada", ignore_errors=True)
    configurar(pasta, "w_parada")
    ilhas, resultado = [], []
    de = [(2920, -840), (-9000, -9000), (9000, 9000)]
    for i, (px, pz) in enumerate(de):
        s = Servidor(pasta, saida / f"parada{i}.log")
        try:
            s.pronto()
            time.sleep(30)
            s.cmd(f"execute positioned {px} 64 {pz} run locate structure ascension:genesis_island_complex")
            m = re.search(r"\[(-?\d+), ~, (-?\d+)\]", s.esperar("The nearest ascension:genesis_island_complex", 900))
            x, z = int(m[1]), int(m[2])
            assert (x, z) not in ilhas, "ilha repetida"
            ilhas.append((x, z))
            t = time.time()
            s.cmd(f"forceload add {x - 112} {z - 112} {x + 112} {z + 112}")
            s.esperar("Marked ", 900)
            item = {"ilha": [x, z], "geracao_s": round(time.time() - t, 1), **s.parar(saida)}
            # a área não pode continuar forçada na sessão seguinte
            resultado.append(item)
            print(item, flush=True)
        finally:
            s.matar()
        if i < len(de) - 1:
            s = Servidor(pasta, saida / f"limpa{i}.log")
            try:
                s.pronto()
                s.cmd("forceload remove all")
                time.sleep(20)
                s.parar()
            finally:
                s.matar()
    (saida / "parada.json").write_text(json.dumps(resultado, indent=1))
    print("FIM parada", flush=True)


if __name__ == "__main__":
    pasta, saida, ordem = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve(), sys.argv[3]
    saida.mkdir(parents=True, exist_ok=True)
    parada(pasta, saida) if ordem == "parada" else medir(pasta, saida, ordem, sys.argv[4:])
