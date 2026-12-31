from pathlib import Path
import sys

phase=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(phase.parent/'ascension-core/generate'))
from processes import processes, NATURAL, metal

rows=['''# Catálogo de produção

Todos os caminhos sem namespace abaixo pertencem a `ascensioncore`. Os equipamentos estão em EQUIPMENT.md. O catálogo operacional no JAR fica em `ascensioncore/catalog.json` e `ascensioncore/processes.json`. Nenhuma construção recebe estes blocos automaticamente.

## Coleta

Consulte MATERIAL_AUDIT.md para biomas, rochas e alturas. A picareta de diamante é o mínimo vanilla em todos os veios. Outras ferramentas podem coletar antes do marco. O refino exige a amostra. Cada bruto rende duas unidades e o cultivo tardio no Fabricador rende uma unidade com alimentação externa. A sonda usa bússola, luneta, fragmento de ametista e cobre.

| Era | Veio | Bruto | Produto | Amostra |
|---|---|---|---|---|''']
for m,(_,_,_,era,_) in NATURAL.items():
    rows.append(f'| {era} | {m}_ore | raw_{m} | {metal(m)} | {m}_sample |')
rows.append('''
## Metalurgia e síntese

A chapa `create:sturdy_sheet` e a liga `rocketnautics:titanium_alloy` cumprem as duas primeiras funções. A carcaça aceita chapa reforçada ou a alternativa de aço com obsidiana. A liga de titânio vem do misturador superaquecido com três titânios e um fragmento de netherita. As nove ligas da refinaria também podem sair do misturador com as mesmas quantidades, aquecido até a era VII e superaquecido nas eras VIII e IX.

A base da refinaria pede quatro carcaças de precisão dispostas em cruz sem centro. A do Fabricador pede oito ressonantes em anel 3×3. O controlador fica no plano logo acima do centro vazio. A máquina de era IX já produz recursos cultivados e os domínios. Liga da Ascensão e Estrela exigem a amostra X. Cada entrada na tabela custa uma unidade. A coluna de amostra indica o catalisador reutilizável.

| Máquina | Entradas | Amostra | Saída | FE/t | Segundos |
|---|---|---|---|---:|---:|''')
def short(name):
    return name.removeprefix('ascensioncore:')
for j in processes():
    machine='Refinaria' if j['machine']=='exotic_refinery' else 'Fabricador'
    materials=' + '.join(map(short,j['inputs']))
    rows.append(f"| {machine} | {materials} | {short(j['sample'] or '—')} | {j['count']} × {short(j['result'])} | {j['power']} | {j['ticks']//20} |")
rows.append('''
## Custo e armazenamento

Uma Star pela rota industrial de tests/verify.py usa 3.431.680 FE dentro das máquinas próprias. Partindo de estoque vazio para o lote, são dois brutos de Vóidio, um de cada um dos demais materiais e oito certificados. A conta aproveita sobras, escolhe o Controlador Industrial em vez da estrela do Nether e usa o processador do RS. Exclui infraestrutura, combustível de expedição e a fabricação de itens de outros mods. O núcleo anterior e os marcos não são gastos na certificação. Outra Star pode aproveitar ligas remanescentes.

A broca usa duas ligas interplanetárias, um rotor de precisão, uma célula térmica, dois cobres e um graveto. O custo de área é 320 FE por bloco. A Estrela pode virar oito insígnias, uma por peça final. O bloco de nove estrelas é reversível e opcional. Para cada bruto, metal e liga própria há um bloco de nove unidades com sufixo `_block`. Carcaças e controladores têm função industrial. Nenhuma liga possui minério próprio.
''')
(phase/'docs/MATERIALS.md').write_text('\n'.join(rows),encoding='utf8')
