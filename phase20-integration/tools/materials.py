"""Gera matrizes dos dados efetivamente empacotados pelo build do Core."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

phase = Path(__file__).resolve().parents[1]
core = phase.parent / 'ascension-core'
docs = phase / 'docs'
namespace = 'ascensioncore:'
sys.path.insert(0, str(core/'generate'))
from processes import NATURAL, ALLOYS, metal
from gear import SUITS, TOOLS, SPECIAL_TOOLS, ARMOR

read = lambda p: json.loads(p.read_text(encoding='utf8'))


def identifier(name):
    return namespace + name


def ingredient(value):
    if isinstance(value, list):
        return '(' + ' ou '.join(ingredient(v) for v in value) + ')'
    if 'item' in value:
        return value['item']
    if 'tag' in value:
        return '#' + value['tag']
    raise ValueError(f'Ingrediente não reconhecido: {value}')


def csv_write(path, fields, rows):
    with path.open('w', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def recipe_inputs(obj):
    if 'pattern' in obj:
        return Counter(ingredient(obj['key'][symbol]) for row in obj['pattern']
                       for symbol in row if symbol != ' ')
    return Counter(ingredient(v) for v in obj.get('ingredients', []))


def joined(counter):
    return ' | '.join(f'{n} × {k}' for k, n in sorted(counter.items()))


def generate(root, source_label, docs):
    assets = root / 'assets/ascensioncore'
    data = root / 'data/ascensioncore'
    docs.mkdir(parents=True, exist_ok=True)
    catalog = read(root/'ascensioncore/catalog.json')
    jobs = read(root/'ascensioncore/processes.json')
    models = {p.stem for p in (assets/'models/item').glob('*.json')}
    # Item models cover both registered catalog entries and separately registered gear.
    names = {identifier(n) for n in models}
    assert all(identifier(n) in names for n in catalog['items'] + catalog['blocks'])
    translations = read(assets/'lang/pt_br.json')
    labels = {k.split('.', 2)[-1]: v for k, v in translations.items()
              if k.startswith(('item.ascensioncore.', 'block.ascensioncore.'))}
    types = {}
    vanilla = data.parent/'minecraft/tags/item'
    for tag, label in [('pickaxes', 'picareta'), ('axes', 'machado'), ('shovels', 'pá'),
                       ('hoes', 'enxada'), ('swords', 'espada'), ('head_armor', 'capacete'),
                       ('chest_armor', 'peitoral'), ('leg_armor', 'calças'), ('foot_armor', 'botas')]:
        path = vanilla/(tag+'.json')
        if path.exists():
            for value in read(path)['values']:
                if isinstance(value, str) and value.startswith(namespace):
                    types[value] = label
    machine_ids = {identifier(j['machine']) for j in jobs}
    layouts = {
        'precision_casing': '6 no piso da refinaria ou 8 no piso da montadora',
        'sealed_retort': '1 sob o painel, 4 nas torres laterais e 1 opcional atrás do painel para −25% FE/t',
        'assembly_head': '2 na linha da montadora, mais 1 opcional para até 2 lotes',
        'resonant_casing': '10 no piso do Fabricador e 3 na ponte acima das bobinas traseiras',
        'induction_coil': '4 nos cantos do anel do Fabricador e 2 acima dos cantos traseiros',
    }
    modules={identifier(m['id']):m for m in read(root/'ascensioncore/modules.json')}
    specials={row[0] for row in SPECIAL_TOOLS}
    def category(item):
        n = item.removeprefix(namespace)
        if item in modules:
            return 'módulo de equipamento'
        if n=='modification_station':
            return 'estação'
        if n in specials:
            return 'equipamento: ferramenta especial'
        if n in layouts and not n.endswith('_casing'):
            return 'módulo estrutural'
        if item in types:
            return 'equipamento: ' + types[item]
        if item in machine_ids:
            return 'controlador'
        if n.endswith('_ore'):
            return 'minério'
        if n.endswith('_block'):
            return 'armazenamento'
        if n.endswith('_sample'):
            return 'certificado'
        if n.startswith('raw_'):
            return 'bruto'
        if n.endswith('_domain'):
            return 'domínio'
        if n.endswith('_alloy') or n in ('lunasteel',):
            return 'liga'
        if n.endswith(('_ingot', '_crystal')):
            return 'material refinado'
        if n.endswith('_casing'):
            return 'carcaça'
        if n in ('energy_ring', 'orbital_amulet', 'magnetizer', 'vital_core', 'thermal_stabilizer', 'dimensional_ring'):
            return 'acessório'
        if n == 'prospector':
            return 'sonda'
        if n == 'ascension_star':
            return 'síntese final'
        return 'componente ou equipamento especial'

    recipes = []
    produced, used, catalysts = defaultdict(list), defaultdict(list), defaultdict(list)
    automation = defaultdict(set)

    def add(rid, method, inputs, outputs, sample=None, ticks=None, power=None, condition=''):
        for item in [*outputs, *inputs]:
            if item.startswith(namespace) and item not in names:
                raise ValueError(f'{rid}: item ausente {item}')
        if sample and sample not in names:
            raise ValueError(f'{rid}: certificado ausente {sample}')
        for item, n in outputs.items():
            produced[item].append(f'{rid} ({n})')
        for item, n in inputs.items():
            used[item].append((rid, n, outputs))
        if sample:
            catalysts[sample].append(rid)
        mode = ('capacidade de itens + FE no controlador' if power else
                'bacia e misturador do Create' if method == 'create:mixing' else 'bancada')
        for item in set(inputs) | set(outputs):
            automation[item].add(mode)
        recipes.append(dict(id=rid, processo=method, entradas=joined(inputs),
                            reutilizado=sample or '', saidas=joined(outputs),
                            ticks=ticks or '', fe_por_tick=power or '',
                            fe_por_lote=ticks*power if power is not None else '',
                            condicao=condition))

    for p in sorted((data/'recipe').rglob('*.json')):
        obj = read(p)
        rid = namespace + p.relative_to(data/'recipe').with_suffix('').as_posix()
        typ = obj['type']
        output = obj.get('result')
        outputs = Counter()
        for result in ([output] if output else obj.get('results', [])):
            if isinstance(result, str):
                outputs[result] += 1
            else:
                outputs[result.get('id', result.get('item'))] += result.get('count', 1)
        if not outputs:
            raise ValueError(f'Saída desconhecida: {rid}')
        conditions = []
        if 'neoforge:conditions' in obj:
            conditions.append(json.dumps(obj['neoforge:conditions'], ensure_ascii=False))
        if 'heat_requirement' in obj:
            conditions.append(f"calor={obj['heat_requirement']}")
        add(rid, typ, recipe_inputs(obj), outputs, condition=' | '.join(conditions))
    for job in jobs:
        external = sorted(value for value in job['inputs']
            if value.partition(':')[0] not in ('minecraft', 'ascensioncore'))
        add('ascensioncore:industrial/' + job['id'], job['machine'],
            Counter(job['inputs']), Counter({job['result']: job['count']}) + Counter([job['residue']] if job.get('residue') else []),
            job.get('sample'), job['ticks'], job['power'],
            'requer registro de ' + ', '.join(external) if external else '')

    quests = phase/'overlay/config/ftbquests/quests/chapters'
    quest_refs = defaultdict(list)
    for p in sorted(quests.glob('ascensioncore_*.snbt')):
        for item in sorted(set(re.findall(r'ascensioncore:[a-z0-9_]+', p.read_text(encoding='utf8')))):
            quest_refs[item].append(p.stem)
            if item not in names:
                raise ValueError(f'{p.name}: referência desconhecida {item}')

    # Quest dependencies point to own quests or the campaign's era progression.
    campaign = (phase.parent/'pack/config/ftbquests/quests/chapters/era_progression_mvp.snbt').read_text(encoding='utf8')
    campaign_ids = set(re.findall(r'^\t{3}id: "(\w+)"', campaign, re.M))
    edges = {}
    for p in sorted(quests.glob('ascensioncore_*.snbt')):
        for section in p.read_text(encoding='utf8').split('\n\t\t{')[1:]:
            qid = re.search(r'^\t{3}id: "(\w+)"', section, re.M)
            deps = re.search(r'^\t{3}dependencies: (\[[^\n]*\])', section, re.M)
            if not qid or not deps:
                raise ValueError(f'Quest sem ID ou dependências: {p.name}')
            if qid[1] in edges:
                raise ValueError(f'Quest duplicada: {qid[1]}')
            edges[qid[1]] = json.loads(deps[1])

    def check_quest(qid, path):
        if qid in campaign_ids:
            return
        if qid in path or qid not in edges:
            raise ValueError(f'Dependência de quest inválida: {path} -> {qid}')
        for parent in edges[qid]:
            check_quest(parent, path + [qid])

    for qid in edges:
        check_quest(qid, [])

    boss_sources = defaultdict(list)
    for p in sorted((phase/'boss-rewards/data/ascensioncore/loot_table').rglob('*.json')):
        def loot_names(node):
            if isinstance(node, dict):
                if node.get('type') == 'minecraft:item' and 'name' in node:
                    yield node['name']
                for value in node.values():
                    yield from loot_names(value)
            elif isinstance(node, list):
                for value in node:
                    yield from loot_names(value)
        for item in loot_names(read(p)):
            boss_sources[item].append(p.relative_to(phase/'boss-rewards/data').as_posix())

    def indirect(item):
        seen = {item}
        frontier = [item]
        routes = []
        for _ in range(3):
            following = []
            for current in frontier:
                for rid, _, outputs in used.get(current, []):
                    if rid.endswith('_unpack') or all(o.endswith('_block') for o in outputs):
                        continue
                    for output in outputs:
                        if output.startswith(namespace) and output not in seen:
                            seen.add(output)
                            following.append(output)
                            routes.append(f'{output} via {rid}')
            frontier = following
        return ' | '.join(routes)

    # IDs das alterações opt-in nos scripts 22 e 23. Inclui moldes reutilizáveis.
    overlay_uses = {
        'ascendium_alloy': ('mekanism:atomic_disassembler', 'mekanism:digital_miner'),
        'interplanetary_alloy': tuple('mekanism:mekasuit_' + part for part in
            ('helmet', 'bodyarmor', 'pants', 'boots')),
        'astral_alloy': ('mekanism:meka_tool', 'draconicevolution:tools/draconic_staff',
                         'draconicevolution:tools/chaotic_staff', 'draconicevolution:tools/chaotic_pickaxe'),
        'void_alloy': ('mekanism:module_gravitational_modulating_unit',),
        'solar_alloy': ('powah:energizing/nitro_crystal',),
        'cryogenic_alloy': ('megacells:cells/cell_component_256m', 'justdirethings:time_wand'),
        'quantum_alloy': ('megacells:cells/cell_component_256m', 'draconicevolution:tools/chaotic_bow',
                          'draconicevolution:tools/chaotic_chestpiece'),
        'ascension_alloy': ('ascensioncore:infinity_batch',),
        'precision_rotor': ('buildinggadgets2:gadget_destruction',),
        'thermal_cell': ('draconicevolution:tools/draconic_chestpiece',),
    }
    workshop_uses = {
        'drill_batch': ('ascendium_ingot', 'ascendium_pickaxe'),
        'scuba_upgrade': ('abyssium_ingot', 'abyssal_helmet'),
        'wireless_boosters': ('lunarium_ingot', 'orbital_amulet'),
        'spirited_batch': ('solarite_ingot',),
        'eclipse_template': ('solarite_ingot', 'cryonite_crystal'),
        'mekasuit_helmet': ('interplanetary_alloy', 'abyssal_helmet'),
        'mekasuit_bodyarmor': ('interplanetary_alloy', 'lunar_chestplate'),
        'mekasuit_pants': ('interplanetary_alloy', 'solar_leggings'),
        'mekasuit_boots': ('interplanetary_alloy', 'cryogenic_boots'),
        'quantum_rings': ('voidium_ingot', 'astralium_ingot', 'dimensional_ring'),
    }
    for recipe, items in workshop_uses.items():
        for name in items:
            overlay_uses[name] = (*overlay_uses.get(name, ()), identifier('workshop_' + recipe))
    silent_gear = set()
    for material in (root/'data/ascensioncore/silentgear_materials').rglob('*.json'):
        payload = material.read_text(encoding='utf8')
        silent_gear.update(name for name in ALLOYS if f'"{identifier(name)}"' in payload)

    eras = {}
    families = {}
    for name, (_, _, _, era, _) in NATURAL.items():
        for form in (name+'_ore', 'raw_'+name, metal(name), name+'_sample',
                     'raw_'+name+'_block', metal(name)+'_block'):
            eras[identifier(form)] = era
            families[identifier(form)] = name
    for name, (_, _, era, *_) in ALLOYS.items():
        for form in (name, name+'_block'):
            eras[identifier(form)] = era
            families[identifier(form)] = name

    # Intended campaign milestones. A workstation can have later gates than
    # any of its individual ingredients. No stage check is claimed in the JAR.
    for era, ids in {
        3: ['prospector','precision_casing'],
        5: ['sealed_retort','exotic_refinery','precision_assembler','assembly_head','precision_rotor'],
        7: ['orbital_sensor'],
        8: ['thermal_cell','resonant_casing','thermal_stabilizer'],
        9: ['induction_coil','ascension_fabricator','resonator','dimensional_ring','ancestral_shard',
            *(n.split(':')[1] for n in names if n.endswith('_domain'))],
        10: ['ascension_insignia','ascension_sample','ascension_star','ascension_star_block'],
    }.items():
        for name in ids:
            eras[identifier(name)] = era

    gear_family = {identifier(name): family for name, _, _, family, _ in TOOLS} | {
        identifier(family + '_' + part): family for family in SUITS for part in ARMOR}
    area_tools = {
        identifier(name): (limit, cost) for name, limit, cost in (
            ('interplanetary_drill', 160_000, 320), ('interplanetary_excavator', 160_000, 256),
            ('astral_multitool', 384_000, 240), ('ascension_multitool', 640_000, 192))
    }

    def recipe_family(item):
        if item in modules:
            spec = modules[item]
            base_era = {1:4, 2:5, 3:7, 4:9, 5:10}[spec['tier']]
            required = [ALLOYS[m][2] for m in spec['materials'] if m in ALLOYS]
            if 'thermal_cell' in spec['materials']:
                required.append(8)
            return spec['group'], max([base_era, *required])
        if item==identifier('modification_station'):
            return 'indústria',4
        if item in gear_family:
            family = gear_family[item]
            return family, ALLOYS[SUITS[family][2]][2]
        if item in eras and item not in families:
            return category(item), eras[item]
        if item in families:
            return families[item], eras[item]
        for route in produced.get(item, []):
            rid = route.split(' (')[0]
            for source, consumers in used.items():
                if source not in families:
                    continue
                if any(r == rid for r, _, _ in consumers):
                    return families[source], eras[source]
        return '', ''

    def recharge(item, name, family):
        if item in area_tools:
            capacity, cost = area_tools[item]
            return f"{capacity} FE · {cost} FE/bloco em área"
        if name == 'energy_ring':
            return '256.000 FE'
        if name == 'dimensional_ring':
            return '128.000 FE, 8.000 FE por impulso'
        if family in ('astral', 'ascension') and item in gear_family:
            if name.endswith('_chestplate'):
                return '80.000 FE' if family == 'astral' else '120.000 FE'
            if types.get(item) in ('picareta', 'machado', 'pá', 'enxada', 'espada'):
                return '64.000 FE' if family == 'astral' else '96.000 FE'
        if name == 'lunar_chestplate':
            return '24.000 FE e 2.400 mB no Oxygen Loader com Ad Astra'
        if item in gear_family:
            return '48.000 FE' if name.endswith('_chestplate') else '24.000 FE'
        if name=='modification_station':
            return '256.000 FE, 8192 FE por transferência'
        return ''

    rows = []
    for item in sorted(names):
        n = item.removeprefix(namespace)
        cat = category(item)
        source = []
        if n.endswith('_ore'):
            source.append('geração em chunks novos pelo overlay; ver MATERIAL_AUDIT.md')
        if n.startswith('raw_') and not n.endswith('_block'):
            source.append('drop do minério no JAR, geração natural pelo overlay')
        if n.endswith('_sample'):
            source.append('comando ascension_amostra via overlay, marco da era e ametista')
        if item in produced:
            source.append('receita interna')
        if item in boss_sources:
            source.append('loot opcional de chefes: ' + ' | '.join(boss_sources[item]))
        model=read(assets/f'models/item/{n}.json')
        surface=model.get('textures',{}).get('surface','')
        if surface.startswith(('ascensioncore:item/mineral/', 'ascensioncore:item/star/')):
            texture=assets/('textures/'+surface.split(':',1)[1]+'.png')
            assert texture.is_file(), n
        else:
            texture = next((p for p in (assets/f'textures/item/device/{n}.png',
                                         assets/f'textures/item/{n}.png',
                                         assets/f'textures/block/{n}.png') if p.exists()), None)
        uses = used.get(item, [])
        nonpack = [rid for rid, _, outputs in uses
                   if not any(o.endswith('_block') or rid.endswith('_unpack') for o in outputs)]
        cross = [rid for rid, _, outputs in uses
                 if any(not category(o).startswith('equipamento:') and not o.endswith('_block')
                        for o in outputs) and not rid.endswith('_unpack')]
        if item in modules:
            status = 'instalação na estação · '+modules[item]['pt']
        elif cat=='estação':
            status = 'instalação, carga, extração e evolução'
        elif cat == 'minério':
            status = 'geração condicionada ao overlay'
        elif cat == 'certificado':
            status = 'emissão condicionada ao overlay'
        elif n in layouts:
            status = 'peça de montagem reutilizável'
        elif source and (nonpack or item in catalysts or cat.startswith('equipamento:') or cat in
                         ('controlador', 'acessório', 'sonda', 'síntese final', 'armazenamento', 'bruto')):
            status = 'uso próprio registrado'
        elif source:
            status = 'sem consumidor não reversível identificado'
        else:
            status = 'obtenção não identificada nos dados locais'
        family, era = recipe_family(item)
        modes = sorted(automation[item])
        if item in catalysts:
            modes.append('amostra pela entrada ou menu, retirada pelo menu')
        if item in machine_ids:
            modes.append('recebe FE e distribui itens por faces')
        rows.append(dict(id=item, nome=labels.get(n, n), categoria=cat, familia=family,
                         era_material=era, status=status,
                         uso_na_estrutura=layouts.get(n, ''),
                         origem=' | '.join(source), receitas_origem=' | '.join(produced[item]),
                         receitas_consumo=' | '.join(f'{rid} ({count})' for rid, count, _ in uses),
                         usos_consumo_irreversivel=' | '.join(nonpack),
                         receitas_reutilizado=' | '.join(catalysts[item]),
                         usos_cruzados=' | '.join(cross),
                         automacao=' | '.join(modes),
                         usos_indiretos_ate_3_etapas=indirect(item),
                         reparo=('inquebrável' if family in ('astral','ascension') else 'bigorna: ' + identifier(SUITS[family][2])) if item in gear_family else '',
                         recarga=recharge(item, n, family),
                         reciclagem='1 bloco ↔ 9 unidades' if n.endswith('_block') or any(
                             route.split(' (')[0].endswith('_unpack') for route in produced[item])
                         else '',
                         integracao_condicional='material Silent Gear incluso no JAR' if n in silent_gear else '',
                         receitas_terceiros_overlay_inativo=' | '.join(overlay_uses.get(n, ())),
                         referencias_quests=' | '.join(quest_refs[item]),
                         textura=str(texture.relative_to(assets)) if texture else '',
                         sha256_textura=hashlib.sha256(texture.read_bytes()).hexdigest() if texture else ''))
    module_rows = []
    for item, spec in modules.items():
        route = next(job for job in jobs if job['result']==item)
        conflicts = {'area':'Apotheosis Radial, Ultimine ativo', 'silk':'fortune, smelt', 'smelt':'silk', 'fortune':'silk',
                     'eternal':'repair, inquebrável natural', 'repair':'eternal, reparo natural'}
        module_rows.append(dict(id=item, nome=spec['label'], tier=spec['tier'], pontos=spec['points'],
            grupo=spec['group'], peca=translations['mod.ascensioncore.slot_'+spec['slot']],
            fe_por_acao=spec['cost'], efeito=spec['pt'], conflito=conflicts.get(spec['group'],''),
            maquina=route['machine'], insumos=' | '.join(route['inputs']), ticks=route['ticks'],
            fe_fabricacao=route['ticks']*route['power'], evolui_de=spec['previous']))
    csv_write(docs / 'MODULES.csv',list(module_rows[0]),module_rows)
    csv_write(docs / 'MATERIALS.csv', list(rows[0]), rows)
    csv_write(docs / 'RECIPES.csv', list(recipes[0]), sorted(recipes, key=lambda r: r['id']))
    csv_write(docs / 'EQUIPMENT.csv', list(rows[0]), [r for r in rows if r['categoria'].startswith('equipamento:')])
    report = [
        '# Matrizes do Ascension Core',
        '',
        f'Recursos lidos de `{source_label}`.',
        'Para atualizar, execute `python3 phase20-integration/tools/materials.py --jar CAMINHO_DO_JAR`.',
        'Os CSVs usam UTF-8 e IDs completos. Quantidades e FE correspondem ao lote básico.',
        '',
        f'- MATERIALS.csv inclui {len(rows)} itens e blocos com modelo de inventário.',
        f'- RECIPES.csv inclui {len(recipes)} rotas JSON e industriais Java.',
        f'- EQUIPMENT.csv inclui {sum(r["categoria"].startswith("equipamento:") for r in rows)} peças e ferramentas classificadas pelos tags vanilla.',
        '- As rotas reversíveis de armazenamento constam em receitas e reciclagem. O consumo irreversível e os usos cruzados excluem essas rotas.',
        '- Certificados são reutilizados nos processos indicados. A emissão exige o overlay inativo, estágio da equipe e ametista.',
        '- A era indica a etapa de projeto do material ou da estação. Para equipamento, a família identifica o prefixo do registro. As peças passivas constam em uso_na_estrutura, separadas das receitas que consomem itens.',
        '- A coluna de usos indiretos percorre até três etapas, sem compactação ou descompactação.',
        '- O campo de automação descreve a rota identificada, sem comprovar transporte por terceiros.',
        '- As substituições listadas na coluna de terceiros dependem do overlay inativo. A integração Silent Gear depende do mod e tem dados no próprio JAR.',
        '- O fragmento ancestral depende do pacote opcional de recompensas de chefes.',
        f'- O grafo dos {len(edges)} objetivos próprios foi conferido contra os IDs da campanha e não contém ciclos ou referências ausentes.',
        '- Referências de quests são ocorrências de IDs nos capítulos próprios e podem incluir ícones.',
        '- O catálogo estático não comprova obtenção survival externa, interface ou renderização.',
        '',
        '## Lacunas detectadas',
        '',
    ]
    gaps = [r for r in rows if r['status'] in (
        'sem consumidor não reversível identificado', 'obtenção não identificada nos dados locais')]
    report.extend(f'- `{r["id"]}` — {r["status"]}' for r in gaps)
    if not gaps:
        report.append('Nenhuma lacuna de origem ou consumidor detectada pela análise estática.')
    report += [
        '',
        '## Integração pendente',
        '',
        'A geração dos minérios ocorre em chunks novos pelo overlay. O primeiro certificado exige o bruto na mão, a era correspondente e uma ametista. O certificado final exige o Núcleo da Ascensão.',
        'As referências de quests e scripts permanecem em `phase20-integration/overlay`. A instalação não ativa esses arquivos no pacote compartilhado. As rotas externas e as condições de mods precisam ser validadas no perfil isolado.',
        'A tabela de geração e a evidência de biomas permanecem em MATERIAL_AUDIT.md. Consulte INDUSTRY.md e EQUIPMENT.md para operação e especializações.',
        '',
    ]
    (docs/'MATERIALS.md').write_text('\n'.join(report), encoding='utf8')
    print(f'{len(rows)} registros, {len(recipes)} receitas, {len(gaps)} lacunas estáticas.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument('--jar', type=Path)
    source.add_argument('--generated', type=Path, default=core/'build/generated')
    parser.add_argument('--output', type=Path, default=docs)
    args = parser.parse_args()
    if args.jar:
        with TemporaryDirectory(prefix='f20-materials-') as temp, ZipFile(args.jar) as jar:
            relevant = ('ascensioncore/', 'assets/ascensioncore/', 'data/')
            jar.extractall(temp, [name for name in jar.namelist() if name.startswith(relevant)])
            generate(Path(temp), args.jar.name, args.output)
    else:
        source = args.generated.resolve()
        if source.is_relative_to(core.parent):
            source = source.relative_to(core.parent)
        generate(args.generated, source.as_posix(), args.output)


if __name__ == '__main__':
    main()
