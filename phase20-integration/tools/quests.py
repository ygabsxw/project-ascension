"""Write independent FTB chapters, checking the real campaign before linking to it."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

phase = Path(__file__).resolve().parents[1]
core = phase.parent/'ascension-core'
sys.path.insert(0,str(core/'generate'))
from processes import NATURAL, ALLOYS, DOMAINS, PARTS, key, metal, processes
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--pack', type=Path, default=phase.parent/'pack',
                    help='Campanha de referência, somente leitura')
parser.add_argument('--generated', type=Path, default=core/'build/generated')
args = parser.parse_args()
folder = Path('config/ftbquests/quests/chapters')
base = args.pack/folder
dest = phase/'overlay'/folder
dest.mkdir(parents=True, exist_ok=True)
lang = json.loads((args.generated/'assets/ascensioncore/lang/pt_br.json').read_text(encoding='utf8'))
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
    'minecraft:glass_bottle':'frasco de vidro', 'jurassicreborn:amber':'Âmbar simples do Jurassic Reborn',
    'ars_nouveau:conjuration_essence':'Conjuration Essence do Ars Nouveau',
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
ledger = []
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


def quest(item,x,y,title,lines,*deps,open_block=None,qty=1,alternative=None):
    assert item not in seen and (':' in item or item in names), item
    assert not any((x,y)==pos for pos,_ in page)
    seen.add(item)
    parents=[eras[d] if isinstance(d,int) else uid(d) for d in deps]
    desc='\n'.join('\t\t\t\t'+json.dumps(s,ensure_ascii=False) for s in lines)
    target = f'{{ count: 1, id: "{key(item)}" }}'
    possession = key(item)
    if alternative:
        rule = f'or(item({key(item)}) item({alternative}))'
        target = ('{ count: 1, id: "ftbfiltersystem:smart_filter", components: '
                  + '{"ftbfiltersystem:filter": "' + rule + '"} }')
        possession += ' | ' + alternative
    actions = [f'''id: "{uid('task/'+item)}"
                item: {target}
                type: "item"''']
    if qty != 1:
        actions[0] += f'\n                count: {qty}L'
    if open_block:
        assert open_block in names
        actions.append(f'''id: "{uid('open/'+item)}"
                interaction_type: "block"
                to_interact: "{key(open_block)}"
                type: "interaction"''')
    tasks = '\n            }, {\n                '.join(actions)
    ledger.append([next(reversed(chapters)),uid(item),title,possession,qty,
                   key(open_block) if open_block else '', ' | '.join(parents),25])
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
                {tasks}
            }}]
            title: "{title}"
            x: {float(x)}d
            y: {float(y)}d
        }}'''.replace('    ','\t')))


locations={
 'ascendium':('ardósia do mundo normal, entre Y −58 e −34','Desça por uma escada, marque a volta com tochas e leve água contra a lava.','a primeira liga de ferramentas'),
 'abyssium':('ardósia sob oceanos profundos, entre Y −24 e −5','Vá de barco com Respiração Aquática. Procure oceano profundo comum, frio, congelado ou morno. Abra uma galeria seca e sinalize a subida.','a picareta de salvamento'),
 'lunarium':('rocha lunar, entre Y −32 e 32, na Lua do Ad Astra ou na Lua física','Priorize a Lua do Ad Astra. O marco do Farol Orbital exige pisar nela. A Lua física também gera Lunário, mas não cumpre essa visita.','o sensor orbital'),
 'solarite':('rocha de Vênus, entre Y 8 e 56','Com Ostrum de Marte, prepare o foguete T3 e os quatro forros II no Curios. Vista o Netherite Space Suit completo com O₂. Faça um teto contra a chuva ácida.','a célula térmica'),
 'cryonite':('rocha de Glacio, entre Y −16 e 48','Use Calorite de Vênus no foguete T4. Em Proxima Centauri, mantenha os quatro forros II. Há ar na superfície, mas guarde traje e O₂ para sair.','a refrigeração do domínio biológico'),
 'voidium':('pedra do End nas terras altas e médias das ilhas exteriores, entre Y 36 e 68','Após o Dragão, atravesse o portal pequeno com uma pérola. Marque a passagem de volta, leve outra pérola e evite cavar para baixo.','o ressonador'),
 'astralium':('rocha de carbono nos sulcos de Fobos, entre Y −36 e 24','Com Desh lunar, faça o foguete T2. Vista o traje pressurizado com O₂ e os quatro forros I do Curios. Se vier cedo, guarde o bruto até a Era IX.','a liga astral e a quântica'),
}
chapter('prospeccao','Expedições e amostras','prospector')
quest('prospector',0,0,'Sinais na rocha',[
    'Monte sua equipe antes de certificar. As missões de item detectam posse. Passe o produto pelo inventário antes de automatizar. A confirmação de uma missão não substitui o comando.',
    'Combine bússola, luneta, fragmento de ametista e cobre. A cada cinco segundos, a sonda aponta o minério mais próximo em até 16 blocos carregados. Siga a direção e a diferença de altura. Mesmo nível indica até dois blocos acima ou abaixo.',
    'Procure chunks novos. Leve picareta de diamante ou superior e use Fortuna para obter mais bruto. Toque Suave guarda o bloco. Se o destino estiver ausente, confira o perfil e o overlay antes de viajar.'],3)
quest('exotic_refinery',2,0,'A primeira cuba',[
    'Faça o painel com processador digital, alto-forno, funil e carcaça de precisão. Para a primeira estrutura, fabrique as retortas com caldeirão, vidro, cobre e carcaça.',
    'Prepare seis carcaças de precisão e cinco retortas. Ponha o painel sobre a retorta central, faça uma cruz de carcaças e complete os dois cantos traseiros. Sobre cada canto traseiro, empilhe duas retortas.',
    'Uma retorta opcional diretamente atrás do painel economiza 25% de FE. A rota abissal rende duas retortas por receita.',
    'Clique com a mão vazia para abrir o painel. Agache e clique para ver a montagem e as coordenadas da peça ausente. Confira o sentido do painel e a carga dos chunks. Redstone pausa o processo.',
    'Olhando para o painel, ligue FE em cima, insira pela esquerda e extraia pela direita. Retire produto e resíduo pela mesma face. Se uma encher, o ciclo para. Retire a amostra pelo menu.'],5)
for i,(m,(pt,_,_,era,feed)) in enumerate(NATURAL.items()):
    loc,prep,use=locations[m]
    y=2+i*1.6
    route=[f'Procure em {loc}. {prep}']
    if m=='lunarium':
        route.append('Use a NASA Workbench para o foguete T1. Equipe o traje espacial completo, encha o tanque no Oxygen Loader e vista quatro forros I de lã e aço no Curios.')
    if m in ('lunarium','solarite','cryonite','astralium'):
        route.append('No Ad Astra, leve Launch Pad, combustível de volta e O₂ reserva. Marque o pouso, recupere a nave e reabasteça antes de partir para a Terra.')
    route.append(f'Siga a direção e a altura da sonda. Extraia com diamante ou melhor e leve o bruto de volta para certificar. Você vai usá-lo para {use}.')
    quest('raw_'+m,0,y,'Veios de '+pt,route,'prospector',era)
    quest(m+'_sample',2,y,'Certificar '+pt,[
          f'Segure o bruto na mão principal. Com um fragmento de ametista no inventário, digite /ascension_amostra {m}.',
          'A análise deixa o bruto intacto. Na mesma equipe, repita o comando com outra ametista, sem o bruto. Se falhar, confira seu marco no Mapa Geral. Leve a amostra à Refinaria.'], 'raw_'+m)
    b=next(b for b in jobs if b['id']==metal(m))
    quest(metal(m),4,y,'Refinar '+pt,[
          f'Na refinaria, combine o bruto com a amostra. A {b["power"]} FE/t por {b["ticks"]//20} s você obtém duas unidades para {use}. A amostra fica na máquina.',
          f'Para produção contínua no Fabricador, use a mesma amostra, diamante, fragmento de ametista e {names[feed]}. Rende uma unidade por ciclo.'],m+'_sample','exotic_refinery')
chapter('industria','Metalurgia e produção','exotic_refinery')
quest('create:sturdy_sheet',0,0,'Chapa reforçada',[
    'Processe obsidiana com Create ou misture pó de obsidiana e placa de aço com aquecimento. Essa chapa entra nas carcaças de precisão. A rota alternativa usa placa de aço e obsidiana diretamente.'],3)
quest('rocketnautics:titanium_alloy',2,0,'Liga aeroespacial',[
    'Misture três lingotes de titânio e um fragmento de netherita com superaquecimento para obter quatro unidades. Outra rota da campanha usa quatro placas de aço do Ad Astra, quatro titânios de MI e uma liga reforçada do Mekanism.',
    'Use a liga para o Aço Lunar ou para dobrar o lote de cabeçotes de montagem, de dois para quatro.'],4)
quest('precision_assembler',4,0,'Do lingote ao módulo',[
    'Combine uma carcaça, uma Liga de Ascêndio, uma bancada de trabalho e um processador digital. Guarde mais oito carcaças e dois cabeçotes para formar a máquina.',
    'No piso, siga em linha reta por quatro blocos a partir da frente. Acrescente uma carcaça de cada lado do segundo e do quarto bloco. Ponha o painel no primeiro e os cabeçotes no segundo e no canto traseiro esquerdo.',
    'Tenha o painel no inventário e clique nele depois de colocá-lo. A missão detecta a interação. Passe o cursor sobre o título para conferir a formação antes de fabricar o rotor.',
    'Com um terceiro cabeçote na terceira posição e insumos em dobro, faça dois rotores a 512 FE/t. Deixe espaço para o lote completo.'], 'ascendium_alloy',open_block='precision_assembler')
uses={
    'ascendium_alloy':'cabeçotes e rotor. Consulte no JEI o Digital Miner e o Atomic Disassembler',
    'abyssal_alloy':'retortas duplas, salvamento e Domínio Industrial',
    'lunasteel':'traje, sensor orbital e módulos de proteção',
    'solar_alloy':'células térmicas e proteção contra fogo. Consulte o Nitro Crystal do Powah no JEI',
    'cryogenic_alloy':'células térmicas e Domínio Biológico. Confira também a Time Wand no JEI',
    'interplanetary_alloy':'broca e carcaças ressonantes. Confira as quatro peças da MekaSuit no JEI',
    'void_alloy':'ressonador e Domínio Dimensional. Confira o módulo gravitacional do Mekanism no JEI',
    'astral_alloy':'multiferramenta e ressonador. Veja a Meka-Tool e os cajados Draconic e Chaotic no JEI',
    'quantum_alloy':'bobinas e Domínio Computacional. Confira o componente 256M e o Chaotic Bow no JEI',
    'ascension_alloy':'síntese da Estrela. Consulte também a rota alternativa de Infinity Ingot no JEI',
}
for i,(a,(pt,_,era,*sources)) in enumerate(ALLOYS.items()):
    b=next(b for b in jobs if b['id']==a)
    inputs=' + '.join(names.get(v,v) for v in sources)
    machine=names[b['machine']]
    tip=('Use também a amostra da Ascensão. Ela permanece no Fabricador.' if era==10 else
         'A mesma mistura no Mechanical Mixer rende o mesmo lote com '+('aquecimento.' if era<=7 else 'superaquecimento.'))
    deps=[s for s in sources if s in ALLOYS or s.endswith(('_ingot','_crystal')) and ':' not in s]
    if a=='lunasteel':
        deps.append('rocketnautics:titanium_alloy')
    if era==10:
        deps+=['ascension_sample','resonator']
    quest(a,2*(i%3),2+2*(i//3),pt,[
        f'{machine} • {inputs}. Forneça {b["power"]} FE/t por {b["ticks"]//20} s para obter {b["count"]} unidades.',
        f'{tip} Use o lote em {uses[a]}.'],*deps)
for i,(item,(pt,_,*inputs)) in enumerate(PARTS.items()):
    quest(item,6,2+i*2,pt,[
         'Na Montadora, combine '+' e '.join(names.get(s,s) for s in inputs)+'.',
         'Com um de cada insumo, forneça 256 FE/t por seis segundos. Confira o produto à direita e retire-o antes de iniciar outra receita.',
         'Pode trocar a estrela do Nether por um Controlador Industrial com mais energia. Guarde o ressonador para a liga final.' if i==3 else 'Faça uma unidade para o Fabricador e guarde o padrão de produção para os domínios.'],*(s for s in inputs if s in ALLOYS))
quest('ascension_fabricator',6,10,'O anel de síntese',[
    'Faça o painel com Núcleo Quântico, carcaça ressonante, rotor, célula e sensor. Reserve mais treze carcaças e seis bobinas. Use Liga Quântica nas bobinas.',
    'Disponha oito carcaças ressonantes em um anel de 3×3 com o centro vazio. Estenda uma carcaça de cada lado, na fileira do meio. Coloque o painel acima do centro e uma bobina em cada canto do anel.',
    'Complete cada torre traseira com uma segunda bobina e una os topos com uma ponte de três carcaças. A tela indica se a estrutura formou, se falta uma peça e se o ciclo já pode iniciar.',
    'Entregue FE por cabo e deixe a saída livre. Prepare uma linha por amostra para o cultivo. O último ciclo exige uma reserva de 1.228.800 FE e consome 2.048 FE/t.'],'precision_rotor','thermal_cell','orbital_sensor','quantum_alloy','interplanetary_alloy',9)
chapter('sintese','Os oito domínios','ascension_star')
quest('ascension_sample',0,0,'Depois do Núcleo',[
    'Com a Era X liberada, segure o Núcleo da Ascensão da campanha, guarde uma ametista no inventário e digite /ascension_amostra ascension.',
    'A prova preserva o Núcleo. A equipe pode repetir o comando por outro fragmento de ametista. A amostra certificada entra no Fabricador para produzir a liga e a Estrela.'],10)
guides={
    'industrial':'A linha começa no fundo do mar. Alimente a Montadora com pistões e Liga de Ascêndio e reserve a Liga Abissal para o Fabricador.',
    'energy':'Combine calor e refrigeração na Montadora. Separe o fluxo de células entre esta linha e os módulos.',
    'space':'Use uma luneta para montar o sensor. Guarde Aço Lunar extra para unir as duas ligas térmicas à produção espacial.',
    'quantum':'Se faltarem fragmentos de eco, fabrique o cristal do End. Reserve outra Liga Quântica para computação.',
    'arcane':'Para usar Ars Nouveau, coloque uma Source Gem na Imbuement Chamber. Use Wilden Horn, Starbuncle Shards e livro nos pedestais, com 2.000 Source. Se preferir alquimia, basta o suporte de poções com a Liga do Vazio.',
    'biotic':'Automatize mel com garrafas em colmeias e cultive musgo com farinha de osso. Outra opção é trocar papel por Âmbar simples com um paleontólogo do Jurassic Reborn. O âmbar com inseto é outro item.',
    'dimensional':'Leve uma pérola e pó de blaze para criar o olho. Reserve Liga do Vazio para o ressonador e para magia.',
    'computing':'Escolha o processador da sua rede. Cadastre o domínio como produto de processamento e envie apenas os insumos da rota escolhida.',
}
for i,(domain,(pt,_,*materials)) in enumerate(DOMAINS.items()):
    item=domain+'_domain'
    options=[b for b in jobs if b['result']==key(item)]
    routes=[' + '.join(names.get(k.removeprefix('ascensioncore:'),k) for k in b['inputs']) for b in options]
    quest(item,2+2*(i%4),2*(i//4),'Domínio '+pt,[
        guides[domain], 'No Fabricador, reserve 102.400 FE por lote. Cada ciclo leva dez segundos a 512 FE/t.',
        *routes,'Retire o domínio e envie para um estoque separado. A Estrela usa uma unidade de cada tipo.'],'ascension_fabricator',*(m for m in materials if m in ALLOYS or m in PARTS))
quest('ascension_star',10,1,'Uma estrela da sua indústria',[
    'Adicione os oito domínios, uma Liga da Ascensão e a amostra da Era X. Forneça 2.048 FE/t por 30 segundos. A amostra fica na entrada.',
    'Retire a Estrela antes de iniciar outro lote. Com nove entradas diferentes e uma amostra, não sobra posição para um segundo tipo de receita.',
    'Guarde como troféu ou converta em insígnias. Nove estrelas podem formar um bloco reversível. Essa compactação é opcional.'],
    'ascension_alloy',*(d+'_domain' for d in DOMAINS))
quest('ancestral_shard',2,4,'Dois caminhos para o Domínio Arcano',[
    'Tenha um Fragmento ancestral ou um suporte de poções no inventário. Basta um deles para concluir a missão.',
    'Com as recompensas de chefes ativas, o Wither rende um fragmento e Ignis rende três em mortes creditadas a jogadores. Sem esse bônus, faça o suporte com uma vara de blaze e três pedregulhos.',
    'No Fabricador, combine o item escolhido com uma Liga do Vazio para produzir o Domínio Arcano.'],9,alternative='minecraft:brewing_stand')
quest('induction_coil',12,1,'Uma segunda linha de síntese',[
    'Antes de gastar a última insígnia, coloque-a no Fabricador como catalisador. Retire a amostra da Era X. Faça quatro carcaças ressonantes com uma carcaça de precisão, uma Liga Interplanetária, uma pérola do End e um bloco de ferro.',
    'Deixe a insígnia na máquina. Para quatro bobinas, envie uma carcaça ressonante, uma Liga Quântica, um bloco de cobre e um de redstone. Cada lote usa 245.760 FE em 12 segundos.',
    'Clique no painel e pegue quatro bobinas juntas. A tarefa detecta o clique e a posse. Recupere a insígnia no menu. Separe o cultivo da linha de domínios para as duas trabalharem em paralelo.'],
    'ascension_insignia',qty=4,open_block='ascension_fabricator')
chapter('oficina','Oficina de expedição','astral_sword')
workshop={
    'ascendium_pickaxe':'Use três Ligas de Ascêndio e dois gravetos. Reserve as próximas ligas para a Montadora.',
    'magnetizer':'Combine duas ligas de Ascêndio com ferro, cobre e redstone. Veja o desenho no JEI e equipe pelo Curios.',
    'abyssal_salvage_pick':'Junte três Ligas Abissais, dois gravetos e o fragmento de prismarinho que sobra do refino.',
    'vital_core':'Combine quatro Ligas Abissais e quatro pepitas de ouro com uma lágrima de ghast. Há uma alternativa com fragmento ancestral.',
    'lunar_chestplate':'Use sete Aços Lunares e cobre. Complete o traje e encha o peitoral no Oxygen Loader antes de voltar à Lua.',
    'orbital_amulet':'Combine uma corrente e três Aços Lunares com o sensor orbital. No colar do Curios, ele acrescenta dois blocos de queda segura.',
    'thermal_stabilizer':'Na bancada, combine quatro Ligas Criogênicas, uma Solar e quatro lingotes de cobre. Confira no JEI a posição de cada uma.',
    'energy_ring':'Conecte três ligas de Ascêndio e dois lingotes de cobre a um rotor. O anel também funciona na mão secundária.',
    'interplanetary_drill':'Combine duas Ligas Interplanetárias, rotor, célula térmica, dois cobres e um graveto. Na versão escavadeira, experimente o corte em terra.',
    'astral_multitool':'Junte três Ligas Astrais, uma Quântica, rotor, cobre e graveto. Confira no JEI a forma da cabeça.',
    'astral_sword':'Alinhe duas Ligas Astrais e um graveto. Guarde uma liga para o ressonador.',
    'dimensional_ring':'Use três Ligas do Vazio, uma Quântica e duas pérolas do End. Tire o anel do Curios e segure-o para ativar.',
    'ascension_insignia':'Coloque a Estrela sozinha na grade. Confira o resultado antes de retirar as oito peças.',
    'ascension_multitool':'Use uma insígnia, duas Ligas da Ascensão, rotor, célula, cobre e graveto. Agache e use no ar para alternar o modo.',
    'ascension_sword':'Use uma insígnia, três Ligas da Ascensão, uma Astral e um graveto. Abra o desenho no JEI antes de montar.',
}
for i,(item,dep,title,hint) in enumerate([
 ('ascendium_pickaxe','ascendium_alloy','A primeira ferramenta','Teste na ardósia profunda. Repare na bigorna com a liga de origem. A família também inclui espada, pá, machado, enxada e armadura.'),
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
 ('ascension_insignia','ascension_star','Forja suprema','Uma Estrela rende oito insígnias. Quatro vestem o conjunto. Com as outras quatro, faça uma multiferramenta, uma espada e o módulo de Síntese. Use a última para ampliar a fábrica antes de escolher a próxima peça.'),
 ('ascension_multitool','ascension_insignia','Corte de precisão','Conecte ao carregador de FE. Em modo de área o custo cai para 192 FE por bloco. A proteção de terreno continua valendo.'),
 ('ascension_sword','ascension_insignia','A última lâmina','A lâmina já é inquebrável. Use os pontos para especializar o equipamento e reserve FE para habilidades ativas.')]):
    extra={'interplanetary_drill':('thermal_cell','precision_rotor'),'thermal_stabilizer':('solar_alloy',),
           'astral_multitool':('quantum_alloy','precision_rotor'),'dimensional_ring':('void_alloy',),'orbital_amulet':('orbital_sensor',)}.get(item,())
    quest(item,2*(i%3),2*(i//3),title,[workshop[item],hint],dep,*extra)

chapter('modular','Equipamento modular','modification_station')
# Split the optional lessons by material. A player following the flight line
# can skip a visor or a filter, and the late-game lines never gate the Star.
lessons = [
    ('modification_station','A bancada energizada',[4],[
        'Monte a estação com carcaça de precisão, bancada de ferraria, comparador e bloco de cobre. Ligue FE em qualquer face.',
        'Abra com a mão vazia e confira se a reserva da estação aumenta. Faça uma Reserva na grade enquanto prepara a primeira ferramenta.']),
    ('module_battery','Uma reserva maior',['modification_station'],[
        'Na bancada, use bloco de cobre, bloco de redstone, quartzo e repetidor. Mais tarde, a Montadora dispensa o repetidor.',
        'O módulo aumenta o limite de FE da peça em 50%. A carga vem da estação. Confira o total antes e depois de instalar.']),
    ('ascendium_helmet','Instalar na peça',['module_battery','ascendium_alloy'],[
        'Monte o capacete com cinco Ligas de Ascêndio e um lingote de cobre. Na estação, deixe o capacete à esquerda e a Reserva no centro.',
        'Use Instalar com 1.000 FE. Confira a lista. O capacete tem um ponto, independente das demais peças. Desativar mantém o ponto ocupado.']),
    ('module_regeneration','Transferir energia',['precision_rotor','modification_station'],[
        'Na Montadora, combine rotor, Liga de Ascêndio e maçã dourada. Instale Regeneração no peitoral e use Carregar. Cada clique transfere até 8.192 FE.',
        'A cura gasta 700 FE por ponto a cada quatro segundos. Para cuidar da fome, Alimentação exige comida simples no inventário.']),
    ('module_vision','Controle de campo',['ascendium_helmet','abyssal_alloy'],[
        'Na Montadora, junte a Liga Abissal, cenoura dourada e luneta. Retire a Reserva do capacete de Ascêndio para liberar o ponto.',
        'Instale Visão e selecione a linha para Alternar. Se escurecer, confira os 60 FE/s. Para mergulho, troque pela Respiração Aquática.']),
    ('module_collect','Extrair e reaproveitar',['abyssal_alloy','modification_station'],[
        'Combine Liga Abissal, funil e baú na Montadora. Instale em uma picareta carregada e teste um bloco. O que não couber fica no chão.',
        'Selecione Coleta e use Retirar com a saída direita livre. Reinstale a unidade em outra ferramenta compatível.']),
    ('module_battery_plus','Evoluir a reserva',['module_battery','thermal_cell'],[
        'Selecione a Reserva instalada, coloque uma célula térmica no centro e use Evoluir. Para automatizar, envie o módulo anterior e a célula à Montadora.',
        'Confira se Reserva II substituiu a anterior e dobrou a capacidade original. Gaste a carga excedente. Libere a saída e use Retirar. Passe a Reserva II pelo inventário para a missão registrar a posse, depois reinstale.']),
    ('module_filter','Definir o corte',['interplanetary_alloy','modification_station'],[
        'Na Montadora, use Liga Interplanetária, comparador e papel. Instale na broca ou numa ferramenta com Área e pontos disponíveis.',
        'Selecione Filtro, ponha um bloco no centro e alterne inclusão ou exclusão. Uma amostra vazia bloqueia o corte. Teste com duas rochas distintas.']),
    ('module_eternal','Preservar a peça',['ascension_fabricator','resonator'],[
        'Produza no Fabricador com ligas Astral e Quântica, ressonador e fragmento de netherita. Gasta um ponto, funciona sem FE e restaura o desgaste anterior na remoção.',
        'Astral e Ascensão já são inquebráveis. Interplanetário e Vazio se reparam com FE quando vestidos ou na mão principal. Não combine os dois módulos de manutenção.']),
    ('module_area_wide','Ferramentas cósmicas',['ascension_fabricator','astral_alloy'],[
        'No Fabricador, combine ligas Astral e Quântica com um rotor. Use três pontos em uma picareta astral ou superior. Retire Área 3×3 antes de instalar.',
        'Clique com o botão direito na face do bloco. Em multiferramentas, ative o modo de área. O corte custa 480 FE por bloco. Desative Ultimine e respeite os claims. Afixos e gemas Radial do Apotheosis impedem a área do Core.',
        'Escolha Fortuna ou Toque Suave, inclusive nos encantamentos. Toque Suave também impede Fundição.']),
    ('module_synthesis','Reserva compartilhada',['ascension_insignia'],[
        'No Fabricador, combine a insígnia com Liga da Ascensão, ressonador e Liga Quântica. Aqui a insígnia é consumida. Use-a primeiro na fábrica se quiser ampliar a produção.',
        'Instale no peitoral final. A Síntese usa os três pontos e transfere até 512 FE por segundo a cada outra peça vestida. Confira a carga das botas e recarregue o peitoral.']),
    ('module_oxygen','Cada tanque conta',['lunar_chestplate','orbital_sensor'],[
        'Na Montadora, combine Aço Lunar, sensor orbital e vidro. Instale no peitoral lunar, vista o traje completo e encha o tanque.',
        'Com O₂ e FE o suporte economiza gás em ciclos alternados. Leve reserva. Respiração Aquática não funciona no vácuo.']),
    ('module_flight','O primeiro impulso',['interplanetary_alloy','precision_rotor'],[
        'Na Montadora, use Liga Interplanetária, rotor e carga de fogo. Instale no peitoral com dois pontos livres. No mundo normal, em área permitida, corra e salte olhando para cima.',
        'Se o servidor permitir voo, são até 20 ticks a 240 FE/t. Pouse para repor o tempo. Voo Orbital usa três pontos e até 120 ticks a 420 FE/t. Planeje a queda antes de testar.']),
    ('module_shield','Defesa em pulsos',['ascension_fabricator','astral_alloy'],[
        'No Fabricador, combine Liga Astral, célula térmica e escudo. Instale no peitoral com dois pontos livres. Cada ponto absorvido custa 400 FE.',
        'O Escudo reduz até 35% do golpe, com reserva de seis pontos. A reserva se recupera um ponto a cada dois segundos. Trocar de peitoral não a repõe. Escudo II ocupa três pontos e chega a 45%.']),
]
for index,(item,title,parents,lines) in enumerate(lessons):
    quest(item,(index%4)*2,(index//4)*2,title,lines,*parents)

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
with (phase/'docs/F21_QUESTS.csv').open('w', encoding='utf8', newline='') as stream:
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['capitulo','quest_id','titulo','posse','quantidade','interacao_bloco','dependencias','xp'])
    writer.writerows(ledger)
print(len(edges),'quests;',len(chapters),'chapters;',len(ids),'reserved IDs, no cycles')
