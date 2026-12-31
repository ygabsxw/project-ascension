"""Write independent FTB chapters, checking the real campaign before linking to it."""
import hashlib
import json
from pathlib import Path
import re
import sys

phase = Path(__file__).resolve().parents[1]
core = phase.parent/'ascension-core'
sys.path.insert(0,str(core/'generate'))
from processes import NATURAL, ALLOYS, DOMAINS, PARTS, key, metal, processes
folder = Path('config/ftbquests/quests/chapters')
base = phase.parent/'pack'/folder
dest = phase/'overlay'/folder
dest.mkdir(parents=True, exist_ok=True)
lang = json.loads((core/'build/generated/assets/ascensioncore/lang/pt_br.json').read_text())
names = {k.split('.')[-1]:v for k,v in lang.items() if k.startswith(('item.', 'block.'))}
names.update({
    'minecraft:deepslate':'ardósia','minecraft:prismarine':'prismarinho',
    'minecraft:packed_ice':'gelo compactado','minecraft:chorus_fruit':'fruta do coro',
    'minecraft:netherite_scrap':'fragmento de netherita','minecraft:copper_ingot':'lingote de cobre',
    'minecraft:nether_star':'estrela do Nether','minecraft:piston':'pistão','minecraft:spyglass':'luneta',
    'minecraft:echo_shard':'fragmento de eco','minecraft:end_crystal':'cristal do End',
    'minecraft:glowstone':'pedra luminosa','minecraft:redstone_block':'bloco de redstone',
    'minecraft:honey_block':'bloco de mel','minecraft:moss_block':'bloco de musgo',
    'minecraft:brewing_stand':'suporte de poções','minecraft:enchanted_book':'livro encantado',
    'minecraft:ender_eye':'olho do End','ae2:engineering_processor':'processador de engenharia do AE2',
    'refinedstorage:advanced_processor':'processador avançado do RS',
    'ad_astra:calorite_ingot':'lingote de Calorite','ad_astra:desh_ingot':'lingote de Desh',
    'ad_astra:ostrum_ingot':'lingote de Ostrum','rocketnautics:titanium_alloy':'liga de titânio',
})
campaign=(base/'era_progression_mvp.snbt').read_text()
reserved=set(re.findall(r'\b[0-9A-F]{16}\b',''.join(p.read_text() for p in base.parent.rglob('*.snbt'))))
eras={}
for section in campaign.split('\n\t\t{'):
    match=re.search(r'stage: "ascension:era_(\d+)"',section)
    if match:
        eras[int(match[1])]=re.search(r'\n\t\t\tid: "(\w+)"',section)[1]
assert set(range(3,11)) <= eras.keys()
jobs=processes()
ids, chapters, seen = {}, {}, set()
def uid(label):
    if label not in ids:
        candidate='6'+hashlib.sha256(('ascensioncore/'+label).encode()).hexdigest()[:15].upper()
        assert candidate not in reserved and candidate not in ids.values()
        ids[label]=candidate
    return ids[label]


def chapter(slug, title, icon):
    global page
    page=[]
    chapters[slug]=(title,icon,page)


def quest(item,x,y,title,lines,*deps):
    assert item not in seen and (':' in item or item in names), item
    assert not any((x,y)==pos for pos,_ in page)
    seen.add(item)
    parents=[eras[d] if isinstance(d,int) else uid(d) for d in deps]
    desc='\n'.join('\t\t\t\t'+json.dumps(s,ensure_ascii=False) for s in lines)
    page.append(((x,y),f'''\t\t{{
            dependencies: {json.dumps(parents)}
            description: [
{desc}
            ]
            icon: {{ id: "{key(item)}" }}
            id: "{uid(item)}"
            optional: true
            rewards: [{{
                id: "{uid('xp/'+item)}"
                xp: 25
                type: "xp"
            }}]
            tasks: [{{
                id: "{uid('task/'+item)}"
                item: {{ count: 1, id: "{key(item)}" }}
                type: "item"
            }}]
            title: "{title}"
            x: {float(x)}d
            y: {float(y)}d
        }}'''.replace('    ','\t')))


locations={
 'ascendium':('ardósia do mundo normal, entre Y −58 e −34','Abra galerias acima da lava e leve um balde de água.','a primeira liga de ferramentas'),
 'abyssium':('ardósia sob oceanos profundos, entre Y −24 e −5','Desça com respiração aquática e abra uma galeria seca abaixo do fundo.','a picareta de salvamento'),
 'lunarium':('rocha lunar, entre Y −32 e 32, na Lua do Ad Astra ou na Lua física','Leve traje, oxigênio e combustível de retorno já na primeira decolagem.','o sensor orbital'),
 'solarite':('rocha de Vênus, entre Y 8 e 56','Use o foguete de tier 3 e o traje térmico apropriado. Leve oxigênio.','a célula térmica'),
 'cryonite':('rocha de Glacio, entre Y −16 e 48','Use o foguete de tier 4 e reserve oxigênio para a volta.','a refrigeração do domínio biológico'),
 'voidium':('pedra do End nas terras altas e médias das ilhas exteriores, entre Y 36 e 68','Marque o portal e proteja as pontes sobre o vazio.','o ressonador'),
 'astralium':('rocha de carbono nos sulcos de Fobos, entre Y −36 e 24','Use o foguete de tier 2 e traje pressurizado. A coleta pode anteceder a certificação.','a liga astral e a quântica'),
}
chapter('prospeccao','Expedições e amostras','prospector')
quest('prospector',0,0,'Sinais na rocha',[
    'Combine bússola, luneta, fragmento de ametista e cobre. Use a sonda a cada cinco segundos. Ela aponta o veio mais próximo em até 16 blocos carregados.',
    'Procure chunks novos. Leve picareta de diamante ou superior e use Fortuna para obter mais bruto. Toque Suave guarda o bloco. Se o destino estiver ausente, confira o perfil e o overlay antes de viajar.'],3)
quest('exotic_refinery',2,0,'A primeira cuba',[
    'Coloque quatro carcaças de precisão nos braços de uma cruz, deixando o centro livre. Instale a refinaria um bloco acima do centro. Ligue FE em qualquer face.',
    'Clique com cada ingrediente para inserir uma unidade. Mão vazia recolhe a saída e mostra o estoque. Agache com a mão vazia para devolver entradas. Redstone pausa o processo.',
    'Tubos podem inserir nas dez entradas e extrair da saída. Reserve uma máquina por receita ou filtre os ingredientes. Sem energia, confira a taxa de entrada e a montagem.'],5)
for i,(m,(pt,_,_,era,feed)) in enumerate(NATURAL.items()):
    loc,prep,use=locations[m]
    y=2+i*1.6
    quest('raw_'+m,0,y,'Veios de '+pt,[f'Procure em {loc}. {prep}',
          'Use a sonda por etapas e extraia com diamante ou melhor. O minério pode ficar guardado até a era da certificação.'],'prospector',era)
    quest(m+'_sample',2,y,'Certificar '+pt,[
          f'Segure o bruto na mão principal. Com um fragmento de ametista no inventário, digite /ascension_amostra {m}.',
          'A primeira análise preserva o bruto e registra a descoberta para a equipe. Para emitir novamente, basta o marco e outra ametista.'], 'raw_'+m)
    b=next(b for b in jobs if b['id']==metal(m))
    quest(metal(m),4,y,'Refinar '+pt,[
          f'Na refinaria, combine o bruto com a amostra. A {b["power"]} FE/t por {b["ticks"]//20} s você obtém duas unidades para {use}. A amostra fica na máquina.',
          f'Para produção contínua no Fabricador, use a mesma amostra, diamante, fragmento de ametista e {names[feed]}. Rende uma unidade por ciclo.'],m+'_sample','exotic_refinery')
chapter('industria','Metalurgia e produção','exotic_refinery')
quest('create:sturdy_sheet',0,0,'Chapa reforçada',[
    'Processe obsidiana com Create ou misture pó de obsidiana e placa de aço com aquecimento. Essa chapa entra nas carcaças de precisão. A rota alternativa usa placa de aço e obsidiana diretamente.'],3)
quest('rocketnautics:titanium_alloy',2,0,'Liga aeroespacial',[
    'Misture três lingotes de titânio e um fragmento de netherita com superaquecimento para obter quatro unidades. Outra rota usa quatro placas de aço do Ad Astra, quatro titânios de MI e uma liga reforçada do Mekanism. Reserve uma unidade para o Aço Lunar.'],4)
uses=['ferramentas e rotor','salvamento e domínio industrial','traje e sensor lunar','células e cristais Nitro','refrigeração e computação','broca e MekaSuit','ressonador e alquimia','multiferramenta e Meka-Tool','computação e armazenamento','síntese da Estrela']
for i,(a,(pt,_,era,*sources)) in enumerate(ALLOYS.items()):
    b=next(b for b in jobs if b['id']==a)
    inputs=' + '.join(names.get(v,v) for v in sources)
    machine=names[b['machine']]
    tip=('Use também a amostra da Ascensão. Ela permanece no Fabricador.' if era==10 else
         'A mesma mistura no Mechanical Mixer rende o mesmo lote com '+('aquecimento.' if era<=7 else 'superaquecimento.'))
    deps=[s for s in sources if s in ALLOYS or s.endswith(('_ingot','_crystal')) and ':' not in s]
    if era==10:
        deps+=['ascension_sample','resonator']
    quest(a,2*(i%3),2+2*(i//3),pt,[
        f'{machine} • {inputs}. Forneça {b["power"]} FE/t por {b["ticks"]//20} s para obter {b["count"]} unidades.',
        f'{tip} Use o lote em {uses[i]}.'],*deps)
for i,(item,(pt,_,*inputs)) in enumerate(PARTS.items()):
    quest(item,6,2+i*2,pt,['Na refinaria, combine '+' e '.join(names.get(s,s) for s in inputs)+'.',
         'Pode trocar a estrela do Nether por um Controlador Industrial com mais energia. Guarde o ressonador para a liga final.' if i==3 else 'Faça uma unidade para o Fabricador e guarde o padrão de produção para os domínios.'],inputs[0])
quest('ascension_fabricator',6,10,'O anel de síntese',[
    'Disponha oito carcaças ressonantes em um quadrado 3×3 com o centro vazio. Coloque o Fabricador um bloco acima do centro. Use as mesmas faces e comandos da refinaria.',
    'Entregue FE por cabo e deixe a saída livre. Prepare uma linha por amostra para o cultivo. O último ciclo pede 2.048 FE/t.'],'precision_rotor','thermal_cell','orbital_sensor',9)
chapter('sintese','Os oito domínios','ascension_star')
quest('ascension_sample',0,0,'Depois do Núcleo',[
    'Com a Era X liberada, segure o Núcleo da Ascensão antigo, guarde uma ametista no inventário e digite /ascension_amostra ascension.',
    'O Núcleo volta a servir nas receitas originais. A amostra certificada entra no Fabricador para produzir a liga e a Estrela.'],10)
for i,(domain,(pt,_,*materials)) in enumerate(DOMAINS.items()):
    item=domain+'_domain'
    options=[b for b in jobs if b['result']==key(item)]
    routes=[' + '.join(names.get(k.removeprefix('ascensioncore:'),k) for k in b['inputs']) for b in options]
    quest(item,2+2*(i%4),2*(i//4),'Domínio '+pt,[
        'No Fabricador, use uma destas combinações. Cada lote leva dez segundos a 512 FE/t.',
        *routes,'Envie o domínio para um estoque separado. A receita da Estrela usa uma unidade de cada tipo.'],'ascension_fabricator')
quest('ascension_star',10,1,'Uma estrela da sua indústria',[
    'Adicione os oito domínios, uma Liga da Ascensão e a amostra da Era X. Forneça 2.048 FE/t por 30 segundos. A amostra fica na entrada.',
    'Guarde como troféu ou converta em insígnias. Nove estrelas podem formar um bloco reversível. Essa compactação é opcional.'],
    'ascension_alloy',*(d+'_domain' for d in DOMAINS))
quest('ancestral_shard',2,4,'Uma alternativa pelo combate',[
    'Com o pacote de recompensas ativo, derrote o Wither ou Ignis com participação de jogador. Prepare leite contra o Wither, cura e espaço de manobra.',
    'O fragmento substitui o suporte de poções na rota arcana. Compartilhe os drops com a equipe ou use a rota de bancada sem enfrentar esses chefes.'],9)
chapter('oficina','Oficina de expedição','astral_sword')
for i,(item,dep,title,hint) in enumerate([
 ('ascendium_pickaxe','ascendium_alloy','A primeira ferramenta','Repare na bigorna com a liga de origem. A família também inclui espada, pá, machado, enxada e armadura.'),
 ('magnetizer','ascendium_alloy','Coleta de proximidade','Alterne com agachar e usar. Verifique a permissão de coleta na área e se o acessório está equipado.'),
 ('abyssal_salvage_pick','abyssal_alloy','Trabalho de mergulho','A picareta acelera a extração submersa. Combine com o conjunto abissal e planeje o retorno à superfície.'),
 ('vital_core','abyssal_alloy','Reserva de saúde','Equipe pelo Curios. A saúde extra tem limite e núcleos repetidos não multiplicam o efeito.'),
 ('lunar_chestplate','lunasteel','Uma segunda viagem','Prepare o conjunto lunar após o retorno. Confira o oxigênio do tanque antes de sair e guarde o traje original até testar em segurança.'),
 ('orbital_amulet','lunasteel','Mobilidade orbital','Equipe o amuleto para as expedições. Mantenha a reserva de oxigênio e os equipamentos contra o ambiente.'),
 ('thermal_stabilizer','cryogenic_alloy','Frio e calor','Use após obter as duas ligas térmicas. O acessório auxilia contra o frio, mas não garante sobrevivência planetária.'),
 ('energy_ring','precision_rotor','Energia de reserva','Carregue o anel em uma fonte de FE. Equipe e segure uma ferramenta compatível para transferir a carga.'),
 ('interplanetary_drill','interplanetary_alloy','Plano de corte','Carregue com FE. Agache e use no ar para alternar o modo. Use no bloco para cortar até 3×3. Cada bloco custa 320 FE. Verifique claims e dureza se a área parar.'),
 ('astral_multitool','astral_alloy','Um kit em uma peça','O modo de área custa 240 FE por bloco. Mire a face que define o plano. Para cortes precisos, volte ao modo simples.'),
 ('astral_sword','astral_alloy','Ressonância no End','A lâmina possui bônus seletivo contra criaturas do vazio. Confira os encantamentos antes de entrar em combate.'),
 ('dimensional_ring','quantum_alloy','Impulso dimensional','Carregue com FE e use agachado. Reserve 8.000 FE por impulso. O deslocamento é local e tem intervalo entre usos.'),
 ('ascension_insignia','ascension_star','Forja suprema','Divida a primeira estrela em oito insígnias para o conjunto final. Consulte os usos com U antes de gastar a reserva.'),
 ('ascension_multitool','ascension_insignia','Corte de precisão','Conecte ao carregador de FE. Em modo de área o custo cai para 192 FE por bloco. A proteção de terreno continua valendo.'),
 ('ascension_sword','ascension_insignia','A última lâmina','Guarde liga para reparar a espada na bigorna e combine a peça com encantamentos e armadura de sua escolha.')]):
    quest(item,2*(i%3),2*(i//3),title,[hint],dep)

# Detect cycles, dangling parents and collisions even across the new chapters.
edges={}
for slug,(title,icon,page) in chapters.items():
    filename='ascensioncore_'+slug
    body='\n'.join(raw for _,raw in page)
    for _,raw in page:
        qid=re.search(r'^\t{3}id: "(\w+)"',raw,re.M)[1]
        edges[qid]=json.loads(re.search(r'dependencies: (.+)',raw)[1])
    text=f'''{{
    default_hide_dependency_lines: false
    default_quest_shape: "circle"
    filename: "{filename}"
    group: "113CF6BCDD285672"
    icon: {{ id: "{key(icon)}" }}
    id: "{uid('chapter/'+slug)}"
    order_index: {200+list(chapters).index(slug)}
    quest_links: []
    quests: [
{body}
    ]
    title: "{title}"
}}'''.replace('    ','\t')
    (dest/(filename+'.snbt')).write_text(text+'\n',encoding='utf8')
def walk(q,path):
    if q in eras.values():
        return
    assert q in edges and q not in path, (q,path)
    for parent in edges[q]:
        walk(parent,path+[q])
for q in edges:
    walk(q,[])
print(len(edges),'quests;',len(chapters),'chapters;',len(ids),'reserved IDs, no cycles')
