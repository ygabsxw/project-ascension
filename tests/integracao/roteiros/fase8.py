# Roteiro usado na rodada: espera os servidores já instalados em /root/t/srv-main e /root/t/srv-091.
"""Item 8: mundo criado na c135a3a, atualizado como no guia e aberto na c8d083b."""
import json, shutil, sys, time, pathlib, subprocess, zipfile, glob
sys.path.insert(0, "/home/user/project-ascension/tests/integracao")
from servidor import Servidor, configurar, compilar
velho, novo = pathlib.Path("/root/t/srv-main"), pathlib.Path("/root/t/srv-upg")
jar = compilar(velho)
shutil.copy(jar, velho / "mods/integracao.jar")
for n in ("w_antigo", "itest"):
    shutil.rmtree(velho / n, ignore_errors=True)
configurar(velho, "w_antigo"); (velho / "itest").mkdir()
(velho / "itest/amostras.json").write_text(json.dumps({"quadrado": 120, "porRelevoPrimeiro": 0, "primeiro": [],
    "excluir": ["ascension:abandoned_nuclear_plant", "ascension:residential_suburb"],
    "so": ["ascension:" + x for x in ("field_lab industrial_bunker rail_depot medieval_hamlet deep_mining_shaft "
                                      "abandoned_hospital industrial_village abandoned_port").split()]}))
(velho / "itest/espaco.json").write_text(json.dumps({"estruturas": ["ascension:lunar_mining_colony", "ascension:orbital_derelict"]}))
s = Servidor(velho, "/root/t/antigo-criar.log")
def itest(s, cmd, fim, lim=3600):
    s.cmd(cmd); s.esperar(fim + "|ITEST ERRO", lim, mostrar=r"ITEST ERRO")
def regioes():
    r = [("minecraft:overworld", -4, -4, 4, 4)]
    for arq in ("amostras.jsonl", "espaco.jsonl"):
        for linha in (velho / "itest" / arq).read_text().splitlines():
            c = json.loads(linha)
            if "caixa" in c:
                a, b = c["caixa"].split(" .. ")
                x1, _, z1 = map(int, a.split()); x2, _, z2 = map(int, b.split())
                r.append((c.get("dimensao", "minecraft:overworld"), x1 >> 4, z1 >> 4, x2 >> 4, z2 >> 4))
    return r
try:
    s.pronto(); time.sleep(20)
    itest(s, "itest amostras amostras.json", "ITEST FIM amostras", 7200)
    itest(s, "itest espaco espaco.json", "ITEST FIM espaco")
    # o que um jogador teria deixado: baú, barril e blocos de mods
    for c in ('forceload add 0 0 15 15',
              'setblock 2 150 2 minecraft:chest{Items:[{Slot:0b,id:"minecraft:diamond",count:7},{Slot:1b,id:"create:brass_ingot",count:33}]}',
              'setblock 3 150 2 minecraft:barrel{Items:[{Slot:5b,id:"mekanism:ingot_osmium",count:12}]}',
              'setblock 4 150 2 minecraft:chest{LootTable:"ascension:chests/field_radio",LootTableSeed:42L}',
              'setblock 5 150 2 create:andesite_casing', 'setblock 6 150 2 mekanism:steel_casing', 'setblock 7 150 2 ad_astra:steel_plating',
              'setblock 8 150 2 immersiveengineering:wooden_barrel', 'forceload remove all'):
        s.cmd(c)
    time.sleep(10)
    regs = regioes()
    for i, r in enumerate(regs):
        itest(s, "itest foto %s %d %d %d %d antes%d.jsonl" % (*r, i), f"ITEST FIM antes{i}.jsonl")
    s.parar("/root/t")
finally:
    s.matar()
json.dump(regs, open("/root/t/regioes.json", "w"))
print("mundo antigo criado", len(regs), flush=True)
# atualização, seguindo docs/atualizacao-0.9.1.md
(velho / "mods/integracao.jar").unlink()
shutil.rmtree(novo, ignore_errors=True)
subprocess.run(["cp", "-a", str(velho), str(novo)], check=True)
backup = subprocess.run([sys.executable, "tools/backup.py", "save", ".", "/root/t/antes-0.9.1.zip"], cwd=novo, capture_output=True, text=True)
(pathlib.Path("/root/t/backup.txt")).write_text(f"{backup.returncode}\n{backup.stdout}\n{backup.stderr}")
for j in ("SSRD-2.1.3-1.21.1.jar", "xaerominimap-neoforge-1.21.1-26.6.0.jar", "xaeroworldmap-neoforge-1.21.1-1.47.0.jar"):
    (novo / "mods" / j).unlink()
(novo / "config/ssrd-common.toml").unlink(missing_ok=True)
z = sorted(glob.glob("/root/t/src-091/dist/*-core-server.zip"))[-1]
with zipfile.ZipFile(z) as arq:
    for nome in arq.namelist():
        if nome.split("/")[0] in ("config", "kubejs", "tools") or nome == "server-lock.json":
            arq.extract(nome, novo)
v = subprocess.run([sys.executable, "tools/install_server.py", "--verify"], cwd=novo, capture_output=True, text=True)
pathlib.Path("/root/t/verify.txt").write_text(f"{v.returncode}\n{v.stdout}\n{v.stderr}")
print("verify", v.returncode, v.stdout[-300:], v.stderr[-500:], flush=True)
shutil.copy(jar, novo / "mods/integracao.jar")
shutil.rmtree(novo / "itest", ignore_errors=True); (novo / "itest").mkdir()
configurar(novo, "w_antigo")
s = Servidor(novo, "/root/t/antigo-abrir.log")
try:
    s.pronto(); time.sleep(20)
    for i, r in enumerate(regs):
        itest(s, "itest foto %s %d %d %d %d depois%d.jsonl" % (*r, i), f"ITEST FIM depois{i}.jsonl")
    s.parar("/root/t")
finally:
    s.matar()
shutil.copytree(velho / "itest", "/root/t/fotos-antes", dirs_exist_ok=True)
shutil.copytree(novo / "itest", "/root/t/fotos-depois", dirs_exist_ok=True)
print("FIM", flush=True)
