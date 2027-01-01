"""Instrumenta cópias para o servidor descartável, sem editar o pack.

python tests/geracao/perfil_bairros.py dist/perfil
python tests/geracao/perfil_bairros.py dist/perfil-antigo --antigo
python tests/geracao/perfil_bairros.py --log caminho/latest.log

Substituir apenas os scripts correspondentes na cópia de medição. Em df8e118
separam-se a leitura da origem, a varredura de colunas e a montagem das subidas.
Na revisão, medir o evento e os ticks ativos separadamente. O tempo de emissão
da linha fica fora do intervalo. Usar uma sessão sem perfil para medir o stop.
"""
import argparse
import math
import re
import statistics
import subprocess
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = Path("pack/kubejs/server_scripts")
RUAS = "08_ascension_ruas.js"
COMODOS = "09_ascension_comodos.js"


def trocar(texto, a, b):
    assert texto.count(a) == 1, a
    return texto.replace(a, b)


def instrumentar(texto, nome, antigo=False):
    tag = "via" if nome == RUAS else "sala"
    cabecalho = f"""const {tag}Relogio = Java.loadClass('java.time.Instant')
function {tag}Us() {{
  const agora = {tag}Relogio.now()
  return agora.getEpochSecond()*1000000 + agora.getNano()/1000
}}
"""
    if antigo:
        # Uma linha por referência do bairro. Sem chamada de relógio por coluna.
        texto = trocar(texto, "    let origem = fonte.", "    const viaA = viaUs()\n    let origem = fonte.")
        texto = trocar(texto, "    if (!origem) continue",
                       "    if (!origem) { console.info('BAIRRO_US sem_origem ' + Math.round(viaUs()-viaA)); continue }")
        texto = trocar(texto, "function ruaLigar(chunk, fonte, caixas, pisos) {",
                       "function ruaLigar(chunk, fonte, caixas, pisos, viaA) {\n  const viaB = viaUs()")
        texto = trocar(texto, "    ruaLigar(chunk, fonte, caixas, pisos)",
                       "    ruaLigar(chunk, fonte, caixas, pisos, viaA)")
        texto = trocar(texto, "  const linhas = {}", "  const viaC = viaUs()\n  const linhas = {}")
        texto = trocar(texto, "\n}\n\n// Desnível de 2", """
  const viaD = viaUs()
  console.info('BAIRRO_US antigo ' + Math.round(viaD-viaA) + ' ' + Math.round(viaB-viaA) + ' ' +
    Math.round(viaC-viaB) + ' ' + Math.round(viaD-viaC))
}

// Desnível de 2""")
    else:
        carga, passo, fila = (("ruaCarregar(event)", "ruaProcessar(event.server)", "ruaFila")
                              if nome == RUAS else ("comodosNovo(e)", "comodosPasso(e.server)", "comodosFila"))
        for fase, chamada in (("carga", carga), ("tick", passo)):
            # Só instrumentar o ponto de chamada no ouvinte.
            prefixo = "    " if nome == RUAS and fase == "carga" else "try { "
            codigo = (f"var {tag}N = {fila}.length, {tag}A = {tag}Us(); {chamada}; "
                      f"var {tag}B = {tag}Us(); ")
            cond = f"{fila}.length > {tag}N" if fase == "carga" else f"{tag}N > 0"
            codigo += (f"if ({cond}) console.info('BAIRRO_US {tag}_{fase} ' + "
                       f"Math.round({tag}B-{tag}A) + ' ' + {tag}N + ' ' + {fila}.length)")
            texto = trocar(texto, prefixo + chamada, prefixo + codigo)
    if not antigo:
        texto, extra = contar(texto, nome, tag)
        cabecalho += extra
    return cabecalho + texto


def contar(texto, nome, tag):
    """Fila: expirados sem trabalho ou pela metade, fila cheia, reentrada e carga aninhada."""
    C = f"{tag}C"
    relato = f"""const {C} = {{sem:0, parcial:0, cheia:0, reentrada:0, aninhada:0, sem_vizinho:0}}
let {tag}Dentro = false, {tag}Voltas = 0, {tag}Ultimo = ''
NativeEvents.onEvent(Java.loadClass('net.neoforged.neoforge.event.level.ChunkEvent$Load'), e => {{
  if ({tag}Dentro && !e.getLevel().isClientSide()) {C}.aninhada++
}})
ServerEvents.tick(e => {{
  if (++{tag}Voltas % 100) return
  const s = JSON.stringify({C})
  if (s !== {tag}Ultimo) console.info('BAIRRO_CONT {tag} ' + s)
  {tag}Ultimo = s
}})
"""
    if nome == RUAS:
        texto = trocar(texto, "if (t.fim < ruaTick) continue",
                       f"if (t.fim < ruaTick) {{ {C}[t.i?'parcial':'sem']++; continue }}")
        texto = trocar(texto, "if (!t.i && t.fim > ruaTick) ruaFila.push(t)",
                       f"if (!t.i && t.fim > ruaTick) ruaFila.push(t); else {C}[t.i?'parcial':'sem']++")
        texto = trocar(texto, "if (todas.isEmpty() || ruaFila.length >= 512) return",
                       f"if (todas.isEmpty()) return\n  if (ruaFila.length >= 512) {{ {C}.cheia++; return }}")
        texto = trocar(texto, "{ pendente = true; continue }", f"{{ pendente = true; {C}.sem_vizinho++; continue }}")
    else:
        texto = trocar(texto, "if (t.fim < comodosTempo) continue",
                       f"if (t.fim < comodosTempo) {{ {C}[t.partes?'parcial':'sem']++; continue }}")
        texto = trocar(texto, "if (!t.partes && t.fim > comodosTempo) comodosFila.push(t)",
                       f"if (!t.partes && t.fim > comodosTempo) comodosFila.push(t); else {C}[t.partes?'parcial':'sem']++")
        texto = trocar(texto, "if (t.fim-comodosTempo>0) comodosFila.push(t)",
                       f"if (t.fim-comodosTempo>0) comodosFila.push(t); else {C}.sem++")
        texto = trocar(texto, "comodosFila.push({x:", f"if (comodosFila.length >= 511) {C}.cheia++\n      comodosFila.push({{x:")
    chamadas = ("ruaCarregar(event)", "ruaProcessar(event.server)") if nome == RUAS else ("comodosNovo(e)", "comodosPasso(e.server)")
    for chamada in chamadas:
        texto = trocar(texto, f"Us(); {chamada}; ",
                       f"Us(); if ({tag}Dentro) {C}.reentrada++; {tag}Dentro = true; try {{ {chamada} }} finally {{ {tag}Dentro = false }}; ")
    return texto, relato


def corrigir(js, nome):
    """Só em cópias de medição. No Rhino, const dentro de laço guarda o primeiro valor, e
    BlockState.is (Block ou TagKey) é ambíguo com is(HolderSet)."""
    js = re.sub(r"(?m)^(\s+.*?)\bconst ", r"\1var ", js)
    js = re.sub(r"(?m)^(\s+(?:for \()?)let ", r"\1var ", js)
    if nome == RUAS:
        js = trocar(js, "!piso.is(ruaMateriais.POLISHED_TUFF)", "String(piso.getBlock()) !== 'Block{minecraft:polished_tuff}'")
    else:
        js = trocar(js, "return estado.is(comodosTags.LEAVES) || estado.is(comodosTags.LOGS)",
                    "var s = String(estado.getTags().toList())\n  return s.indexOf('minecraft:leaves]') >= 0 || s.indexOf('minecraft:logs]') >= 0")
        # JsonIO.read devolve como número os textos só de dígitos; ler o JSON sem converter.
        for a, b in (("JsonIO.read(", "JsonIO.readJson("), ("comodosMascaras[id[1]]", "comodosMascaras.get(id[1])"),
                     ("m[i0+','+j0]", "m.get(i0+','+j0)"), ("dados:String(s)", "dados:String(s.getAsString())")):
            js = trocar(js, a, b)
    return js


def resumir(log):
    amostras = defaultdict(list)
    for linha in log:
        m = re.search(r"BAIRRO_US (\w+) (\d+(?: \d+)*)", linha)
        if not m:
            continue
        tipo, valores = m.groups()
        us, *outros = map(int, valores.split())
        amostras[tipo].append(us)
        if tipo == "antigo":
            for k, v in zip(("origem", "colunas", "subidas"), outros, strict=True):
                amostras[k].append(v)
    if not amostras:
        raise ValueError("Nenhuma amostra BAIRRO_US")
    for k, a in sorted(amostras.items()):
        p95 = sorted(a)[math.ceil(.95 * len(a)) - 1]
        print(f"{k} n={len(a)} mediana={statistics.median(a)/1000:.3f}ms média={statistics.mean(a)/1000:.3f}ms "
              f"p95={p95/1000:.3f}ms máx={max(a)/1000:.3f}ms >50ms={sum(t > 50000 for t in a)} >500ms={sum(t > 500000 for t in a)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("saida", type=Path, nargs="?")
    ap.add_argument("--antigo", action="store_true")
    ap.add_argument("--log", type=Path)
    ap.add_argument("--corrigir", action="store_true", help="contorna na cópia o const em laço e o BlockState.is")
    args = ap.parse_args()
    if args.log:
        with args.log.open(encoding="utf8", errors="replace") as log:
            resumir(log)
    else:
        if not args.saida or args.saida.resolve().is_relative_to((ROOT / "pack").resolve()):
            ap.error("escolha uma pasta de saída fora do pack")
        args.saida.mkdir(parents=True, exist_ok=True)
        for nome in ([RUAS] if args.antigo else [RUAS, COMODOS]):
            caminho = SCRIPTS / nome
            base = (subprocess.check_output(["git", "show", "df8e118:" + caminho.as_posix()], cwd=ROOT)
                    if args.antigo else (ROOT / caminho).read_bytes())
            js = instrumentar(base.decode("utf8").replace("\r\n", "\n"), nome, args.antigo)
            if args.corrigir and not args.antigo:
                js = corrigir(js, nome)
            (args.saida / nome).write_text(js, encoding="utf8", newline="\n")
            print(args.saida / nome)
