"""Reprova const dentro de laço nos scripts do KubeJS.

No Rhino, o const declarado num laço guarda o primeiro valor em todas as voltas.
O Node não reproduz isso, então os mocks passam e o jogo não escreve nada.
Declare a variável fora do laço e só atribua dentro.

python tests/geracao/sem_const_em_laco.py
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Achados fora do conserto das cidades (tags de fluido): relatar, sem reprovar.
PENDENTES = {"04_ascension_phase17_space.js": 2}
TOKEN = re.compile(r"""(?P<ignorar>\s+|//[^\n]*|/\*.*?\*/)
|(?P<texto>'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\])*`)
|(?P<nome>[A-Za-z_$][\w$]*|\d[\w.]*)
|(?P<sinal>=>|\+\+|--|.)""", re.S | re.X)
REGEX = re.compile(r"/(?:\\.|\[(?:\\.|[^\]\\\n])*\]|[^/\\\[\n])+/[a-z]*")
# Depois destes sinais, uma barra abre uma expressão regular, não uma divisão.
ANTES_DE_REGEX = set("( , = : [ ! & | ? { } ; + - * % < > ~ ^ => return typeof case".split()) | {""}


def sinais(js):
    i, linha, anterior = 0, 1, ""
    while i < len(js):
        r = js[i] == "/" and js[i:i + 2] not in ("//", "/*") and anterior in ANTES_DE_REGEX and REGEX.match(js, i)
        if r:
            tipo, valor = "texto", r.group()
        else:
            m = TOKEN.match(js, i)
            tipo, valor = m.lastgroup, m.group()
        if tipo != "ignorar":
            anterior = valor
            yield valor, linha
        linha += valor.count("\n")
        i += len(valor)


def conferir(js):
    """Linhas com const em laço, ou com bloco sem chaves num laço."""
    ruins = []
    chaves = []  # por chave aberta: estamos dentro de um laço desta função?
    parenteses = []  # palavra que abriu cada parêntese
    anterior, em_laco, cabecalho, corpo, funcao = "", False, 0, False, False
    for valor, linha in sinais(js):
        if corpo and valor in ("if", "for", "while", "switch", "try", "do"):
            ruins.append((linha, "laço sem chaves com bloco"))
        if valor == "const" and (em_laco or cabecalho):
            ruins.append((linha, "const em laço"))
        if valor == "(":
            dono = "for" if anterior == "for" else "while" if anterior == "while" else ""
            if "function" in (anterior, funcao):
                dono = "function"
            parenteses.append(dono)
            cabecalho += dono in ("for", "while")
        if valor == "{":
            # Corpo de função começa um escopo novo, mesmo definido dentro de laço.
            nova = anterior == "=>" or funcao == "corpo"
            chaves.append(em_laco)
            em_laco = False if nova else em_laco or corpo or anterior == "do"
            funcao = False
        corpo = False
        if valor == "function":
            funcao = "function"
        if valor == ")" and parenteses:
            dono = parenteses.pop()
            if dono in ("for", "while"):
                cabecalho -= 1
                corpo = True
            elif dono == "function":
                funcao = "corpo"
        if valor == "}" and chaves:
            em_laco = chaves.pop()
        anterior = valor
    return ruins


def testar():
    for js in ("for (let i=0;i<3;i++) { const a = i }",
               "while (x()) { if (y) { const a = 1 } }",
               "do { const a = 1 } while (x)",
               "for (const a of b) {}",
               "for (;;) { for (;;) {}\n const a = 1 }",
               "function f() { for (;;) { try { const a = 1 } catch (e) {} } }",
               "for (;;) if (a) { const b = 1 }"):
        assert conferir(js), js
    for js in ("const a = 1; for (;;) { a() } const b = 2",
               "function f() { const a = /for ({/.test('for (;;) { const x') }",
               "// for (;;) { const a }\n/* while (1) { const b } */",
               "for (;;) { l.forEach(x => { const a = x }) }",
               "for (;;) { g(function (x) { const a = x }) }",
               "if (a) { const b = 1 }"):
        assert not conferir(js), js


if __name__ == "__main__":
    testar()
    arquivos = [Path(a) for a in sys.argv[1:]] or sorted((ROOT / "pack/kubejs").rglob("*.js"))
    assert arquivos, "nenhum script encontrado"
    total = pendentes = 0
    for caminho in arquivos:
        ruins = conferir(caminho.read_text(encoding="utf-8"))
        conhecido = len(ruins) == PENDENTES.get(caminho.name)
        for linha, motivo in ruins:
            print(f"{'PENDENTE ' if conhecido else ''}{caminho.name}:{linha}: {motivo}")
        pendentes += len(ruins) if conhecido else 0
        total += 0 if conhecido else len(ruins)
    print(f"{len(arquivos)} scripts, {total} problema(s), {pendentes} pendente(s)")
    sys.exit(bool(total))
