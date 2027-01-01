"""Build a standalone local review from the shipping JAR, QA captures and matrices."""
import base64
import csv
import hashlib
from html import escape
import json
from pathlib import Path
import subprocess
from zipfile import ZipFile

from gallery import groups, read, render, repo

base = repo/'dist/f20'
out = base/'v3'
docs = repo/'phase20-integration/docs'
old = base/'v2/artifacts/ascension-core-0.20.2-dev.jar'
new = repo/'ascension-core/build/distributions/ascension-core-0.20.3-dev.jar'
sheets = out/'sheets'
sheets.mkdir(parents=True,exist_ok=True)
photos = out/'photos'
photos.mkdir(exist_ok=True)


SPECIALS = {
    'interplanetary_drill': ('Broca', 'A ponta em espiral perfura rocha. No modo de área, os dois cortadores laterais se afastam do motor.'),
    'interplanetary_excavator': ('Escavadeira', 'A caçamba serve para terra, areia e outros blocos de pá. Ao abrir, ela passa de três para cinco dentes.'),
    'astral_multitool': ('Astral', 'Uma estrela une o machado e a ponta de picareta. As duas extremidades se estendem no modo de área. Também escava como pá.'),
    'ascension_multitool': ('Ascensão', 'Duas garras brancas se abrem ao redor do núcleo turquesa. Combina as funções de picareta, machado e pá.'),
    'prospector': ('Sonda', 'Use o botão direito para localizar o minério exótico mais próximo em até 16 blocos, em regiões carregadas. A sonda tem um único modo.'),
}


ACCESSORIES = {
    'energy_ring': ('Energia', 'Anel · As bobinas de cobre envolvem uma célula de 256.000 FE. Transfere até 1.024 FE por segundo ao equipamento compatível na mão principal.'),
    'orbital_amulet': ('Orbital', 'Colar · Um pequeno satélite dourado acompanha o planeta de aço lunar. O amuleto aumenta em dois blocos a distância de queda segura.'),
    'magnetizer': ('Magnetizador', 'Talismã · Agache e clique com o botão direito para ligar ou desligar. O arco entre os polos indica que o ímã atrai itens visíveis a até quatro blocos.'),
    'vital_core': ('Vital', 'Talismã · Um traço de pulso cruza o coração de cristal com borda dourada. Concede dois corações de vida máxima.'),
    'thermal_stabilizer': ('Térmico', 'Talismã · As aletas separam as ligas criogênica e solar. Reduz em 25% o tempo em chamas e o dano de congelamento.'),
    'dimensional_ring': ('Dimensional', 'Anel · A armação violeta envolve uma pérola do End. Com o anel na mão, agache e clique com o botão direito para avançar até quatro blocos. Consome 8.000 FE e recarrega em 20 segundos.'),
}


STAR_DOMAINS = {
    'industrial_domain': ('Industrial', 'Uma engrenagem de oito dentes protege o núcleo verde. O Fabricador combina um rotor de precisão com liga abissal.'),
    'energy_domain': ('Energético', 'Um raio atravessa o arco de cobre. Combine a célula térmica com um bloco de redstone ou de pedra luminosa.'),
    'space_domain': ('Espacial', 'Duas luas acompanham o planeta de anéis dourados. Use o sensor orbital e a liga interplanetária.'),
    'quantum_domain': ('Quântico', 'Dois elos se cruzam em torno de um cristal. Use liga quântica e um fragmento de eco ou cristal do End.'),
    'arcane_domain': ('Arcano', 'Um selo rosa paira sobre o livro aberto. Combine liga do Vazio com um livro encantado, um fragmento ancestral ou um suporte de poções.'),
    'biotic_domain': ('Biológico', 'Um broto rompe uma semente de âmbar. Use liga criogênica, um bloco de mel e um de musgo.'),
    'dimensional_domain': ('Dimensional', 'Um olho verde ocupa o centro de um portal violeta. Combine liga do Vazio com um olho do End.'),
    'computing_domain': ('Computacional', 'Doze contatos dourados cercam o processador azul. Use liga quântica e um processador de engenharia do AE2 ou avançado do Refined Storage.'),
}
STAR_PARTS = {
    'precision_rotor': ('Rotor', 'Quatro pás de Ascêndio cercam um eixo acobreado. A Montadora usa liga de Ascêndio e um pistão. É a base do Domínio Industrial.'),
    'thermal_cell': ('Célula', 'Dois canais unem o calor da liga solar ao frio da liga criogênica. A célula alimenta a fabricação do Domínio Energético.'),
    'orbital_sensor': ('Sensor', 'A antena de aço lunar concentra o sinal na ponta dourada. Combine aço lunar com uma luneta na Montadora para chegar ao Domínio Espacial.'),
    'resonator': ('Ressonador', 'Um cristal entre as hastes do diapasão une as ligas astral e do Vazio. A receita aceita uma estrela do Nether ou um controlador industrial. Entra na liga da Ascensão.'),
    'ancestral_shard': ('Fragmento', 'O cristal rosado é uma recompensa opcional de chefes. Substitui o livro na fabricação do Domínio Arcano ou a lágrima de ghast no Núcleo Vital.'),
    'ascension_star': ('Estrela', 'Cada ponta carrega a cor de um Domínio, começando no topo pelo Industrial e seguindo no sentido horário. Uma estrela rende oito insígnias.'),
    'ascension_insignia': ('Insígnia', 'As asas douradas repetem os raios da Estrela. A insígnia entra na forja dos equipamentos da Ascensão.'),
    'ascension_star_block': ('Bloco', 'Oito raios cercam o centro azul em relevo. Nove estrelas formam um bloco de armazenamento que pode ser desfeito sem perdas.'),
}


def data(raw, mime='png'):
    return 'data:image/'+mime+';base64,'+base64.b64encode(raw).decode()


def shot(name, caption):
    file=photos/(name+'.jpg')
    return f'<figure><img loading="lazy" src="{data(file.read_bytes(),"jpeg")}" alt="{escape(caption)}"><figcaption>{caption}</figcaption></figure>'


def compress():
    for folder in ('v3-studio','v3-surfaces','v3-controls','v3-families','v3-thickness','v3-specials-final','v3-accessories','v3-minerals-final','v3-star-final','v3-modules-final','v3-coil-tip','v3-lens-final'):
        for src in (base/folder/'screenshots/core').glob('*.png'):
            dest=photos/(src.stem+'.jpg')
            if not dest.exists() or src.stat().st_mtime>dest.stat().st_mtime:
                subprocess.run(['sips','-Z','1280','-s','format','jpeg','-s','formatOptions','89',
                                str(src),'--out',str(dest)],check=True,stdout=subprocess.DEVNULL)


def rows(file):
    with (docs/file).open(encoding='utf8') as handle:
        return list(csv.DictReader(handle))


def audit():
    with ZipFile(old) as before, ZipFile(new) as after:
        previous = {p for p in before.namelist() if p.startswith('assets/ascensioncore/') and not p.endswith('/')}
        assert previous <= set(after.namelist())
        frozen=[]
        edited=[]
        for path in sorted(previous):
            if before.read(path)==after.read(path):
                frozen.append(hashlib.sha256(after.read(path)).hexdigest()+'  '+path)
            else:
                edited.append(path)
        expected={'assets/ascensioncore/models/item/'+name+'.json' for name in (*SPECIALS,*ACCESSORIES)}
        expected.update('assets/ascensioncore/models/'+('block/' if n.endswith('_block') else 'item/')+n+'.json'
                        for n in (*STAR_DOMAINS,*STAR_PARTS))
        for name in ('interplanetary_drill','ascension_multitool'):
            expected.update(['assets/ascensioncore/models/device/'+name+'_area.json',
                             'assets/ascensioncore/textures/item/device/'+name+'.png'])
        for name in list(WORKSHOP)[:3]+list(WORKSHOP)[4:]:
            states=json.loads(before.read(f'assets/ascensioncore/blockstates/{name}.json'))
            expected.update('assets/ascensioncore/models/'+v['model'].split(':')[1]+'.json'
                            for v in states['variants'].values())
        from mineral_models import FORMS
        expected.update('assets/ascensioncore/models/item/'+n+'.json' for n in FORMS)
        expected.update('assets/ascensioncore/models/block/'+m+'_ore.json' for m in SITES)
        for group,_,items in groups():
            if group=='equipment':
                expected.update('assets/ascensioncore/textures/item/'+n+'.png' for _,names in items for n in names[:5] if n)
                expected.update('assets/ascensioncore/models/item/'+n+'.json' for _,names in items for n in names if n)
            if group=='materials':
                expected.update('assets/ascensioncore/textures/'+('block/' if n.endswith(('_block','_ore')) else 'item/')+n+'.png'
                                for _,names in items for n in names if n)
        expected.update(['assets/ascensioncore/textures/item/ascension_sample.png',
                         'assets/ascensioncore/textures/block/ascension_star_block.png',
                         'assets/ascensioncore/lang/pt_br.json','assets/ascensioncore/lang/en_us.json'])
        assert set(edited)==expected, (set(edited)-expected,expected-set(edited))
        (out/'preservados.sha256').write_text('\n'.join(frozen)+'\n')
        print(len(frozen),'identical V2 assets,',sum(n.endswith('.png') for n in edited),'redrawn sprites')
        for jar,stage in [(before,'antes'),(after,'depois')]:
            for group,headers,items in groups():
                render(jar,sheets,stage,group,headers,items)


def compare(group):
    return '<div class="compare">'+''.join(
        '<figure><img class="pixel" loading="lazy" src="'+data((sheets/(group+'-'+stage+'.png')).read_bytes())+
        '" alt="'+group+' '+stage+'"><figcaption>'+label+'</figcaption></figure>'
        for stage,label in [('antes','V2 · 0.20.2'),('depois','V3 · 0.20.3')])+'</div>'


def tiles(jar, texture):
    atlas=read(jar,texture)
    return [[atlas[4*(i//4)+v][4*(i%4)+u] for v in range(4) for u in range(4)] for i in range(16)]


def geometry(jar, name, folder='item', full_uv=False):
    model=json.loads(jar.read(f'assets/ascensioncore/models/{folder}/{name}.json'))
    parts=[]
    if model.get('parent')=='minecraft:block/cube_all':
        return [[0,0,0,16,16,16,0,[[0,0,16,16]]*6]]
    for box in model['elements']:
        if folder=='block' or full_uv:
            tile=[box['faces'].get(side,{}).get('uv') for side in ('south','north','west','east','up','down')]
        else:
            u,v,_,_=box['faces']['south']['uv']
            tile=v+u//4
        bounds=list(zip(box['from'],box['to']))
        parts.append([*[round((a+b)/2-8,4) for a,b in bounds],
                      *[round(b-a,4) for a,b in bounds],
                      box.get('rotation',{}).get('angle',0), tile])
    return parts


# Destination and elevation are for the opt-in campaign overlay.
SITES = {
    'ascendium': ('Ardósia profunda · Y −58 a −34', 'Degraus de metal verde com tons de cobre. A liga reforçada com netherita entra no rotor de precisão.'),
    'abyssium': ('Sob oceanos profundos · Y −24 a −5', 'Lâminas azul-cobalto em leque deixam uma onda turquesa no lingote. A liga abissal equipa o traje de mergulho.'),
    'lunarium': ('Lua · Y −32 a 32', 'O minério prateado se separa em folhas no regolito. Com titânio, forma o aço lunar usado no sensor orbital.'),
    'solarite': ('Vênus · Y 8 a 56', 'Pepitas douradas entre rochas ferruginosas dão uma barra de fundição. A liga solar fornece a metade quente da célula térmica.'),
    'cryonite': ('Glacio · Y −16 a 48', 'As agulhas de gelo formam um cristal lapidado. Com cobre, vira a liga criogênica da célula térmica.'),
    'voidium': ('Ilhas exteriores do End · Y 36 a 68', 'Um geodo violeta rompe a pedra clara. O lingote conserva uma fenda turquesa, repetida no anel dimensional.'),
    'astralium': ('Sulcos de Fobos · Y −36 a 24', 'Estrelas com traços dourados na rocha de carbono. A liga astral entra no ressonador e na liga da Ascensão.'),
}


def mineral_data(jar,labels):
    from mineral_models import FORMS, PRIMARY
    from processes import NATURAL, metal
    def entry(name,short):
        cube=name.endswith(('_ore','_block'))
        category='block' if cube else 'item'
        key='assets/ascensioncore/'
        if cube:
            atlas=read(jar,name)
            parts=geometry(jar,name,'block')
        else:
            atlas=tiles(jar,'mineral/'+FORMS[name][0])
            parts=geometry(jar,name)
        return dict(id='ascensioncore:'+name,title=labels[category+'.ascensioncore.'+name],
                    short=short,parts=parts,atlas=atlas,cube=cube,
                    sprite=data(jar.read(key+'textures/'+category+'/'+name+'.png')))
    rows=[]
    for m,(site,detail) in SITES.items():
        ore,raw,pure,alloy=m+'_ore','raw_'+m,metal(m),PRIMARY[m]
        items=[(ore,'Veio'),(raw,'Bruto'),(m+'_sample','Amostra'),(pure,'Cristal' if m=='cryonite' else 'Lingote'),
               (raw+'_block','Bloco bruto'),(pure+'_block','Bloco refinado'),(alloy,'Liga'),(alloy+'_block','Bloco de liga')]
        rows.append(dict(title=NATURAL[m][0],site=site,detail=detail,tools=[entry(*pair) for pair in items]))
    extra=[(n+'_alloy',label) for n,label in [('interplanetary','Interplanetária'),('quantum','Quântica'),('ascension','Ascensão')]]
    rows.append(dict(title='Ligas avançadas',site='Refinaria e Fabricador',
                     detail='A liga interplanetária combina as ligas solar e criogênica com aço lunar. A quântica une Vóidio, Astrálio e liga criogênica. A liga da Ascensão entra na Estrela.',
                     tools=[entry(*pair) for pair in extra]+[entry('ascension_sample','Amostra')]+
                           [entry(k+'_block','Bloco · '+label) for k,label in extra]))
    return rows


WORKSHOP = {
    'exotic_refinery': ('Refinaria','As retortas borbulham antes da saída de vapor. O raio no topo acende a cada lote pronto. A demonstração repete a cada cinco segundos.'),
    'precision_assembler': ('Montadora','As prensas descem em sequência e as luzes verdes sobem pelas grades da base. O terceiro cabeçote permite processar dois lotes juntos.'),
    'ascension_fabricator': ('Fabricador','A luz sobe pelas bobinas dianteiras e pelas torres. Nas carcaças, quatro pulsos convergem no centro e se repetem na ponte superior.'),
    'modification_station': ('Estação','Escolha um módulo e um equipamento compatível sem outras melhorias. Quando o cartucho encaixa, os dois apoios se iluminam por inteiro na cor do módulo e a peça brilha.'),
    'sealed_retort': ('Retorta','O nível do líquido oscila e bolhas sobem pelo visor. Na coluna dupla, a câmara de baixo aquece primeiro.'),
    'assembly_head': ('Cabeçote','O punção desce pelas quatro guias, pressiona a matriz e retorna mais devagar. Na Montadora, os cabeçotes trabalham em sequência.'),
    'induction_coil': ('Bobina','A faixa âmbar sobe pelas espiras. Na bobina de uma unidade, o terminal do topo acende quando a faixa chega à última volta.'),
    'precision_casing': ('Precisão','Uma faixa verde sobe pelos quatro níveis de cada grade. O mesmo movimento aparece na base da Montadora e da Refinaria.'),
    'resonant_casing': ('Ressonante','Quatro sinais laranja partem dos cantos, fecham o anel e acendem o núcleo. As três carcaças da ponte respondem logo depois da base.'),
}


def bench_models(jar,labels):
    # The disposable client runs Modules.check on each empty piece of gear.
    fits={}
    for line in (out/'lens-final.log').read_text().splitlines():
        if line.startswith('F20 FIT '):
            _,_,item,codes=line.split()
            fits[item]=['ascensioncore:'+code for code in codes.split(',')]
    gear=json.loads(jar.read('ascensioncore/bench_items.json'))
    assert set(fits)=={piece['id'] for piece in gear}
    assert set().union(*fits.values())=={row['id'] for row in rows('MODULES.csv')}
    suits=json.loads((base/'v3-lens-final/screenshots/core/suits.json').read_text())
    assert len(suits)==36
    for piece in gear:
        name=piece['id']
        path='item/'+name
        model=json.loads(jar.read('assets/ascensioncore/models/'+path+'.json'))
        if piece['area']:
            path=model['overrides'][0]['model'].split(':')[1]
            model=json.loads(jar.read('assets/ascensioncore/models/'+path+'.json'))
        if 'elements' in model:
            atlas=read(jar,model['textures']['surface'].split('/',1)[1])
            parts=geometry(jar,path.split('/')[1],path.split('/')[0],full_uv=True)
        else:
            # These are the quads baked in the client from Suits, with the
            # same normalized pose and texture coordinates as the inventory.
            data=suits[name]
            atlas=read(jar,model['textures']['particle'].split('/',1)[1])
            piece['depth']=data['depth']
            piece['upright']=data['upright']
            assert piece['upright']==name.endswith('_helmet')
            parts=[]
            for face in data['faces']:
                a,b,c,d=face
                assert a[4]==b[4] and a[3]==d[3] and a[3]!=b[3] and a[4]!=d[4]
                uv=[int(b[3]),int(b[4]),int(d[3]),int(d[4])]
                points=[[round(x,4) for x in pt[:3]] for pt in (b,a,c)]
                parts.append([0,0,0,0,0,0,0,[uv],points])
            slot=name.split('_')[-1]
            piece['short']=dict(helmet='Capacete',chestplate='Peitoral',leggings='Calças',boots='Botas')[slot]
        piece.update(title=labels['item.ascensioncore.'+name]+(' · Área' if piece['area'] else ''),
                     fits=fits[name],parts=parts,atlas=atlas)
    return gear


def workshop_models(jar,labels):
    # Gallery records the actual assembly offsets and connected states with
    # the operator facing north. Use them to select the shipped block models.
    layouts={name:[] for name in list(WORKSHOP)[:3]}
    for line in (out/'coil-tip.log').read_text().splitlines():
        if not line.startswith('F20 LAYOUT '):
            continue
        _,_,panel,name,x,y,z,state=line.split()
        variants=json.loads(jar.read(f'assets/ascensioncore/blockstates/{name}.json'))['variants']
        match,=[v for k,v in variants.items() if not k or set(k.split(','))<=set(state.split(','))]
        layouts[panel].append((match['model'].split('/')[-1],int(x),int(y),int(z)))
    assert [len(parts) for parts in layouts.values()]==[12,11,19]
    atlas=[]
    offsets={}

    def block(name):
        model=json.loads(jar.read(f'assets/ascensioncore/models/block/{name}.json'))
        parts=geometry(jar,name,'block')
        reverse=name.removesuffix('_on') in layouts or name in ('rotor','gripper','refined')
        for box,p in zip(model['elements'],parts):
            for face,uv in zip(('south','north','west','east','up','down'),p[-1]):
                if not uv:
                    continue
                tex=model['textures'][box['faces'][face]['texture'][1:]].split('/',1)[1]
                if tex not in offsets:
                    offsets[tex]=len(atlas)
                    pixels=read(jar,tex)
                    # Sample the peak frame of the active animation.
                    atlas.extend(pixels[32:48] if len(pixels)==64 else pixels)
                uv[1]+=offsets[tex]
                uv[3]+=offsets[tex]
            if reverse:
                p[0],p[2]=-p[0],-p[2]
                a,b,c,d,top,bottom=p[-1]
                p[-1]=[b,a,d,c,top,bottom]
                for uv in (top,bottom):
                    if uv:
                        uv[:]=uv[2:]+uv[:2]
        return parts

    effects=dict(resonance=[block('resonance_'+str(i)) for i in range(10)],
                 retort=[block('retort_'+str(i)) for i in range(8)],
                 bolt=block('refined'),band=block('coil_light'),tip=block('coil_tip'),
                 punch=block('punch'),green=block('vent_light'))
    singles={'induction_coil':'coil','sealed_retort':'retort','resonant_casing':'resonance',
             'assembly_head':'press','precision_casing':'grille'}
    cards=[]
    for name,(short,detail) in WORKSHOP.items():
        card=dict(id='ascensioncore:'+name,title=labels['block.ascensioncore.'+name],
                  short=short,detail=detail,cube=True,parts=block(name))
        if name in singles:
            card['effect']=singles[name]
            if name in ('sealed_retort','induction_coil'):
                card['stack']=[]
                for suffix,y in [('_10',-8),('_01',8)]:
                    for box in block(name+suffix):
                        box[1]+=y
                        card['stack'].append(box)
        if name=='modification_station':
            card['rails']=[block('station/rail'+suffix) for suffix in ('_start','','_end')]
            card['screens']={}
            for module in rows('MODULES.csv'):
                module_id=module['id']
                texture='station/'+module_id.split(':')[1]
                faces=block(texture)
                # Read the tier colour directly from the lit indicator.
                signal=atlas[offsets[texture]+2][9]
                card['screens'][module_id]=dict(parts=faces,signal=signal)
            card['contacts']=[block('station/contact_'+str(i)) for i in range(4)]
        if name in layouts:
            card['variant']=block(name+'_on')
            if name=='precision_assembler':
                card['gripper']=block('gripper')
            elif name=='ascension_fabricator':
                card['rotor']=block('rotor')
            # Keep a shared set of passive elements for both controller states.
            pieces=layouts[name]
            center=[8*(min(axis)+max(axis)) for axis in zip((0,0,0),*(p[1:] for p in pieces))]
            structure=[]
            bases=[(part,x,y,z) for part,x,y,z in pieces if part.startswith('precision_casing')]
            if bases:
                card['bases']=[[x*16,y*16,z*16] for _,x,y,z in bases]
                card['closeup']=block(max(bases,key=lambda part:part[3])[0])
            else:
                card['closeup']=[]
                for part,x,y,z in pieces:
                    if part.startswith('induction_coil') and x==1 and z==-1:
                        for box in block(part):
                            box[1]+=16*y-8
                            card['closeup'].append(box)
            card['heads']=[[x*16,y*16,z*16] for part,x,y,z in pieces if part=='assembly_head']
            for field,prefix in [('casings','resonant_casing'),('retorts','sealed_retort'),('coils','induction_coil')]:
                card[field]=[[x*16,y*16,z*16] for part,x,y,z in pieces if part.startswith(prefix)]
            if name=='ascension_fabricator':
                assert len(card['casings'])==13 and len(card['coils'])==6
            if name=='exotic_refinery':
                assert len(card['retorts'])==6
            card['vents']=[[x*16,y*16+8,z*16] for part,x,y,z in pieces if part.startswith('sealed_retort') and y==1]
            for part,x,y,z in pieces:
                for box in block(part):
                    box[:3]=[v+16*u for v,u in zip(box,(x,y,z))]
                    structure.append(box)
            radius=max(sum((abs(pos-c)+w/2)**2 for pos,c,w in zip(box[:3],center,box[3:6]))**.5
                       for box in structure+card['parts'])
            card.update(structure=structure,center=center,span=radius*2.08)
        cards.append(card)
    return dict(items=cards,atlas=atlas,effects=effects,gear=bench_models(jar,labels))


def module_models(jar):
    cards=[]
    for row in rows('MODULES.csv'):
        name=row['id'].split(':')[1]
        cards.append(dict(id=row['id'],title=row['nome'],tier=row['tier'],target=row['peca'],
                          points=row['pontos'],detail=row['efeito'],atlas=read(jar,name),
                          parts=geometry(jar,name,full_uv=True),
                          sprite=data(jar.read('assets/ascensioncore/textures/item/'+name+'.png'))))
    return cards


def forge_data(jar, previous=None, earlier_heads=None):
    """Export the model geometry and its actual texels, without a second set of designs."""
    labels=json.loads(jar.read('assets/ascensioncore/lang/pt_br.json'))
    items=next(rows for group,_,rows in groups() if group=='equipment')
    result=[]
    for family,names in items:
        if not names[0]:
            result.append(dict(title='Interplanetária',tools=[],family='interplanetary',
                               detail='O traje Interplanetário usa a broca e a escavadeira da linha especial.'))
            continue
        tools=[]
        for name in names[:5]:
            parts=geometry(jar,name)
            source=earlier_heads if earlier_heads and name in (names[0],names[4]) else previous
            tools.append(dict(id='ascensioncore:'+name,title=labels['item.ascensioncore.'+name],parts=parts,
                              previous=geometry(source,name) if source else None,
                              sprite=data(jar.read('assets/ascensioncore/textures/item/'+name+'.png'))))
        title={'ascendium':'Ascêndio','abyssal':'Abissal','cryogenic':'Criogênica','void':'Vazio',
               'ascension':'Ascensão'}.get(family,family.title())
        detail={
            'ascendium':'O farol do capacete aparece sobre o encaixe de grafite. O cabo mantém a madeira exposta.',
            'abyssal':'Aletas recuadas e faixas de luz azul acompanham o desenho do escafandro.',
            'lunar':'Os encaixes retos e os indicadores âmbar repetem os fechos do traje lunar.',
            'solar':'Placas de cobre sobrepostas deixam à vista as linhas de calor da armadura.',
            'cryogenic':'Cristais inclinados repetem as ombreiras de gelo e a gema azul do capacete.',
            'void':'Placas escuras assimétricas envolvem o núcleo turquesa do peitoral.',
            'astral':'As pontas aladas e os losangos dourados retomam a crista e os ombros do traje.',
            'ascension':'O núcleo turquesa do peitoral fica entre placas brancas com bordas douradas.',
        }[family]
        result.append(dict(title=title,atlas=tiles(jar,'forge/'+family),tools=tools,family=family,detail=detail))
    def collection(items,folder="device"):
        models=[]
        for name,(short,detail) in items.items():
            if name.endswith('_block'):
                models.append(dict(id='ascensioncore:'+name,title=labels['block.ascensioncore.'+name],
                                   short=short,detail=detail,atlas=read(jar,name),cube=True,
                                   parts=geometry(jar,name,'block')))
                continue
            model=json.loads(jar.read('assets/ascensioncore/models/item/'+name+'.json'))
            alt=None
            if 'overrides' in model:
                variant,=model['overrides']
                alt=geometry(jar,variant['model'].split('/')[-1],'device')
            models.append(dict(id='ascensioncore:'+name,title=labels['item.ascensioncore.'+name],
                               short=short,detail=detail,atlas=tiles(jar,folder+'/'+name),
                               parts=geometry(jar,name),variant=alt,
                               sprite=data(jar.read('assets/ascensioncore/textures/item/'+name+'.png'))))
        return models
    return json.dumps(dict(families=result,workshop=workshop_models(jar,labels),cartridges=module_models(jar),minerals=mineral_data(jar,labels),specials=collection(SPECIALS),accessories=collection(ACCESSORIES),
                           star=[collection(STAR_DOMAINS,'star'),collection(STAR_PARTS,'star')]),
                      separators=(',',':')).replace('<',r'\u003c')


def tool_revision():
    previous=out/'pre-tools'/new.name
    if not previous.exists():
        return ''
    items=next(rows for group,_,rows in groups() if group=='equipment')
    tools=[(family,names[:5]) for family,names in items if names[0]]
    assert len(tools)==8
    cards=[]
    for path,stage,label in [(new,'agora','V3 · Referência 2D'),(previous,'antes','V3 · Primeiro desenho')]:
        with ZipFile(path) as jar:
            render(jar,sheets,stage,'ferramentas',('PICARETA','MACHADO','ESPADA','PA','ENXADA'),tools)
        uri=data((sheets/f'ferramentas-{stage}.png').read_bytes())
        cards.append(f'<figure><figcaption>{label}</figcaption><img class="pixel" src="{uri}" alt="{label}"></figure>')
    return '<div class="compare">'+''.join(cards)+'</div>'


def item_grid(jar,items,modules):
    cards=[]
    for entry in items:
        key=entry['id']
        image=data(jar.read('assets/ascensioncore/'+entry['textura']))
        title=escape(entry['nome'])
        details=escape(entry['origem'])
        if key in modules:
            m=modules[key]
            details=f"T{m['tier']} · {m['pontos']} pt · {m['peca']}<br>{m['efeito']}"
        cards.append(f'<details class="card" data-item="{key}" data-search="{title} {key} {entry["categoria"]}"><summary><img class="pixel" src="{image}" alt="">'
                     f'<span>{title}<small>{details}</small></span></summary><code>{key}</code>'
                     + ''.join(f'<p><b>{label}</b> {escape(entry[field])}</p>' for field,label in [
                         ('era_material','Era'),('recarga','Carga'),('reparo','Reparo'),('receitas_origem','Produção'),
                         ('receitas_consumo','Consumo'),('receitas_reutilizado','Catalisador'),('automacao','Automação')]
                               if entry[field])+'</details>')
    return ''.join(cards)


def module_cards(jar,modules):
    items=[]
    for key,m in sorted(modules.items(),key=lambda pair:(pair[1]['tier'],pair[1]['nome'])):
        icon=data(jar.read('assets/ascensioncore/textures/item/'+key.split(':')[1]+'.png'))
        name=escape(m['nome'])
        machine='Fabricador' if m['maquina']=='ascension_fabricator' else 'Montadora'
        recipe=escape(m['insumos'].replace('ascensioncore:','').replace('minecraft:','').replace(' | ',' + '))
        constraint='<p>Exclui '+escape(m['conflito'])+'</p>' if m['conflito'] else ''
        items.append(f"""<article class="card" data-module="{key}" data-search="{name} {key} {m['peca']} {recipe}">
          <div class="head"><img class="pixel" src="{icon}" alt=""><div><h3>{name}</h3>
          <small>T{m['tier']} · {m['pontos']} pt · {m['peca']}</small></div></div>
          <p>{m['efeito']}</p>{constraint}<small>{m['fe_por_acao']} FE por ativação · grupo {m['grupo']}</small>
          <p><b>{machine}</b> · {int(m['ticks'])//20} s · {m['fe_fabricacao']} FE</p>
          <code>{recipe}</code></article>""")
    return ''.join(items)


def processes(jar):
    labels=json.loads(jar.read('assets/ascensioncore/lang/pt_br.json'))
    def pretty(value):
        name=value.split(':')[1]
        return escape(labels.get('item.ascensioncore.'+name,labels.get('block.ascensioncore.'+name,value)))
    lines=[]
    for b in json.loads(jar.read('ascensioncore/processes.json')):
        title=pretty(b['result'])
        parts=' + '.join(map(pretty,b['inputs']))
        if b['sample']: parts+='<br>↻ '+pretty(b['sample'])
        if b.get('residue'): title+=' + '+pretty(b['residue'])
        machine=pretty('ascensioncore:'+b['machine'])
        search=escape(b['id']+' '+machine+' '+title+' '+' '.join(b['inputs']))
        lines.append(f"""<tr data-search="{search}"><td>{machine}</td><td>{parts}</td><td>{b['count']} × {title}</td>
            <td>{b['power']} FE/t<br>{b['ticks']/20:g} s</td><td>{b['ticks']*b['power']} FE</td></tr>""")
    return ''.join(lines)


def main():
    audit()
    compress()
    items=rows('MATERIALS.csv')
    modules={m['id']:m for m in rows('MODULES.csv')}
    surfaces=[e for e in items if e['categoria']=='armazenamento']
    assert len(items)==206 and len(modules)==31 and len(surfaces)==25
    baseline=out/'base-models'/new.name
    thin=out/'pre-thickness'/new.name
    with ZipFile(new) as jar:
        if baseline.exists():
            with ZipFile(baseline) as previous:
                if thin.exists():
                    with ZipFile(thin) as earlier_heads:
                        models=forge_data(jar,previous,earlier_heads)
                else:
                    models=forge_data(jar,previous)
        else:
            models=forge_data(jar)
        content={
            'materials':compare('materials'),
            'mineralWall':shot('mineral-frames','De cima para baixo, brutos, amostras, refinados e ligas das sete famílias.'),
            'mineralPhotos':''.join(shot('mineral-'+n,title) for n,title in [
                ('devices','Solarita · pepitas e lingote'),('area','Crionita · agulhas e cristal'),
                ('hand','Amostra de Vóidio e liga astral'),('inventory','Inventário do jogo')]),
            'revision':tool_revision(),
            'forgeData':models,
            'forgeJS':Path(__file__).with_name('forge_view.js').read_text(),
            'walltools':shot('frames','Ascêndio, Abissal, Lunar, Solar, Criogênica, Vazio, Astral e Ascensão'),
            'accessoryWall':shot('accessory-frames','Anel energético, amuleto orbital e magnetizador acima. Núcleo vital, estabilizador térmico e anel dimensional abaixo.'),
            'accessoryPhotos':''.join(shot('accessory-'+n,title) for n,title in [
                ('devices','Anéis energético e dimensional'),('area','Amuleto orbital e núcleo vital'),
                ('farm','Estabilizador térmico e magnetizador desligado'),('hand','Magnetizador ligado'),
                ('inventory','Inventário'),('drop','Itens no chão')]),
            'starWall':shot('star-frames','Os oito Domínios na fileira superior. Abaixo, os componentes, o fragmento, a Estrela, a insígnia e o bloco.'),
            'starPhotos':''.join(shot('star-'+n,title) for n,title in [
                ('devices','Rotor de precisão e célula térmica'),('area','Sensor orbital e ressonador'),
                ('farm','Domínios Arcano e Biológico'),('implements','Domínios Quântico e Dimensional'),
                ('hand','Insígnia e Estrela da Ascensão'),('inventory','Inventário do jogo')]),
            'specialWall':shot('special-frames','Acima, os cinco especiais. Abaixo, os quatro equipamentos no modo de área.'),
            'specialPhotos':''.join(shot('special-'+n,title) for n,title in [
                ('devices','Ascensão e broca · Individual'),('area','Ascensão e broca · Área'),
                ('farm','Astral e escavadeira · Individual'),('implements','Astral e escavadeira · Área'),
                ('hand','Sonda de prospecção'),('third','Traje e ferramentas interplanetárias'),
                ('inventory','Inventário'),('drop','Itens no chão')]),
            'tools':compare('equipment')+compare('equipment-cinza'),
            'gallery':''.join('<div data-search="'+e['nome']+' '+e['id']+'">'+shot('surface-'+e['id'].split(':')[1].removesuffix('_block'),e['nome'])+'</div>' for e in surfaces),
            'workshop':compare('workshop'),
            'moduleWall':shot('module-frames','Os 31 módulos na mesma ordem do visor, da esquerda para a direita.'),
            'modulePhotos':''.join(shot('module-'+n,title) for n,title in [
                ('devices','Reserva e Velocidade'),('area','Proteção térmica e Isolamento criogênico'),
                ('farm','Escudo e Escudo II'),('implements','Área 3×3 e Área 5×5'),
                ('hand','Visão noturna e Síntese'),('inventory','Inventário'),
                ('drop','Um módulo de cada nível'),('configuration','Estação de modificação')]),
            'suitInventory':shot('bench-inventory','As 36 peças no inventário, uma coluna por traje.'),
            'benchPhotos':''.join(shot('bench-'+n,title) for n,title in [
                ('installed','Eficiência · T4'),('confirmed','Instalação confirmada no menu'),
                ('sequence-6','Proteção térmica · luz nos apoios'),('sequence-7','Brilho do peitoral'),
                ('helmet','Visão noturna · capacete'),('evolution','Evolução para Escudo II · T5')]),
            'modules':module_cards(jar,modules),
            'all':item_grid(jar,items,modules),
            'recipes':processes(jar),
            'equipment':''.join(shot(n,t) for n,t in [
                ('hand','Picareta de Ascêndio e Lâmina da Ascensão'),
                ('farm','Enxada do Vazio e pá criogênica'),('implements','Machado solar e picareta de resgate abissal'),('drop','Itens no chão'),('inventory','Inventário'),
                ('a-front','Ascêndio, Abissal e Lunar'),
                ('b-front','Solar, Criogênica e Vazio'),('c-front','Astral, Interplanetária e Ascensão'),('third','Terceira pessoa')]),
        }
    for n,title in [('configuration','Estação · configuração'),('station','Estação · bancada'),('materials','Veios, brutos e refinados'),
                    ('wall','Paredes de 5×5'),('floor','Pisos de 5×5'),('refinery','Refinaria'),('assembler','Montadora'),('fabricator','Fabricador'),
                    ('column','Colunas de refino'),('line','Linha industrial'),('ring','Anel de síntese'),('star','Estrela da Ascensão')]:
        photo=n if n in ('materials','wall','floor') else 'workshop-'+n
        if n in ('column','ring'):
            photo='workshop-'+n+'-0'
        if n in ('station','configuration'):
            photo='bench-'+n
        content['photo_'+n]=shot(photo,title)
    template=Path(__file__).with_name('review_v3.html').read_text()
    for key,html in content.items():
        template=template.replace('<!--'+key+'-->',html)
    (out/'revisao-visual.html').write_text(template,encoding='utf8')


if __name__=='__main__':
    main()
