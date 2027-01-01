"""Cruzamento de receitas e fontes estáticas do snapshot, sem instalar o overlay."""
from collections import Counter, defaultdict
from pathlib import Path
from zipfile import ZipFile
import argparse
import csv
import gzip
import hashlib
import json
import re
import subprocess
import tarfile
import sys
from tempfile import TemporaryDirectory

PHASE = Path(__file__).resolve().parents[1]
ROOT = PHASE.parent
sys.path.insert(0, str(PHASE))
from protect_projecte import EXTERNAL_ITEMS, set_zero_emc

# Por receita, pois vários mods usam caminho diferente do ID do produto.
targets = {}
def group(namespace, function, decision, paths):
    for path in paths.split():
        targets[namespace+':'+path] = function, decision

group('mekanism','Escavação','V3 · V, Liga de Ascêndio. Mantém a eletrônica e o refino manual.', 'atomic_disassembler digital_miner')
group('mekanism','Armadura energética','F21 · VIII, duas Ligas Interplanetárias ou uma com molde reutilizável. Polônio permanece.', 'mekasuit_helmet mekasuit_bodyarmor mekasuit_pants mekasuit_boots')
group('mekanism','Ferramenta universal','V3 · IX, Liga Astral. Mantém desintegrador.', 'meka_tool')
group('mekanism','Voo','F21 · IX, uma Liga do Vazio substitui uma liga ultimate. Preserva três pellets.', 'module_gravitational_modulating_unit')
group('mekanism','Mobilidade','Manter antimatéria e hospedeiro tardio.', 'module_teleportation_unit')
group('mekanism','Antimatéria','Manter para não atrasar Matriz Cósmica.', 'supercharged_coil')
group('mekanismgenerators','Fusão','Manter geração industrial nativa.', 'reactor/controller')
group('powah','Cristais energizados','V3 · VIII, acrescenta uma Liga Solar por 16. OR bloco, sementes e abelha após primeira produção.', 'energizing/nitro_crystal')
group('powah','Cristais energizados','F21 · VIII, lote Spirited com Solarita e 2,5 MFE. Primeira rota de uma esmeralda permanece.', 'energizing/spirited_crystal')
group('powah','Energia Nitro','Manter. A linha já depende do cristal.', 'crafting/reactor_nitro crafting/battery_nitro crafting/energy_cell_nitro crafting/thermo_generator_nitro')
group('megacells','Componente máximo','V3 · IX, Ligas Quântica e Criogênica substituem duas Matter Balls. OR desmontagem.', 'cells/cell_component_256m')
group('megacells','Armazenamento em massa','Manter. Já usa componente máximo ao fabricar.', 'cells/standard/item_storage_cell_256m cells/standard/fluid_storage_cell_256m')
group('ae2','Rede e armazenamento','Manter rede base e células 256k.', 'network/blocks/controller network/cells/item_storage_cell_256k')
group('ae2','Rede sem fio','F21 · VII, lote de quatro Boosters com Amuleto Orbital. Rota nativa mantida.', 'network/wireless_booster')
group('ae2','Rede interdimensional','F21 · IX, lote de dois anéis com Vóidio, Astrálio e molde dimensional. Rota nativa mantida.', 'network/blocks/quantum_ring')
group('refinedstorage','Armazenamento','Manter alternativa à rede ME.', '64k_storage_part 64k_storage_disk')
group('draconicevolution','Ferramenta universal','V3 · IX, Liga Astral substitui um dracônio desperto.', 'tools/draconic_staff')
group('draconicevolution','Combate a distância','V3 · X, Liga Quântica substitui um dracônio desperto.', 'tools/chaotic_bow')
group('draconicevolution','Ferramenta universal','F21 · X, um fragmento médio por Liga Astral. OR upgrade já usa Cajado Dracônico.', 'tools/chaotic_staff')
group('draconicevolution','Fusão e energia','Manter cadeia necessária antes do equipamento.', 'components/wyvern_core components/chaotic_core components/chaotic_energy_core machines/energy_core')
group('draconicevolution','Combate','Manter progressão entre tiers, sem custo de Chaos antes do Guardião.', 'tools/wyvern_chestpiece')
group('draconicevolution','Combate','F21 · IX, célula térmica substitui uma netherita. Preserva Wyvern e 32 MFE.', 'tools/draconic_chestpiece')
group('draconicevolution','Combate','F21 · X, Liga Quântica substitui um dracônio desperto. Preserva o tier e 128 MFE.', 'tools/chaotic_chestpiece')
group('draconicevolution','Escavação','F21 · X, Liga Astral substitui um dracônio desperto. Preserva o tier e 128 MFE.', 'tools/chaotic_pickaxe')
group('justdirethings','Aceleração','F21 · VIII, uma Liga Criogênica substitui um Ferricore. Limite de 256× preservado.', 'time_wand')
group('justdirethings','Equipamento modular','F21 · VIII, Solarita e Crionita substituem duas Eclipsealloy na rota alternativa do molde.', 'template_eclipsealloy')
group('create','Construção de máquinas','F21 · V, lote de quatro brocas com picareta como molde. Rota nativa mantida.', 'crafting/kinetics/mechanical_drill')
group('pneumaticcraft','Mergulho','F21 · VI, Abíssio e capacete como molde. Ainda exige regulador e tubo avançado.', 'scuba_upgrade')
group('buildinggadgets2','Construção','Manter colocação e troca acessíveis.', 'gadget_building gadget_exchanging')
group('buildinggadgets2','Demolição','F21 · V, rotor substitui uma redstone. Preserva a base de ferro e pérolas.', 'gadget_destruction')
group('apotheosis','Afixos','Manter. Medir combinação com Escudo antes de restringir.', 'reforging_table')
group('industrialforegoing','Extração','Manter. Laser sem tabela exótica. Ferramentas precisam de energia e tier.', 'laser_drill ore_laser_base dissolution_chamber/infinity_drill dissolution_chamber/infinity_saw')
group('quarryplus','Extração em massa','Manter. Exige duas pedreiras da base, com marco V.', 'adv_quarry')
group('rftoolsbuilder','Construção e extração','Manter. Coleta de bruto não emite certificado.', 'builder shape_card_quarry')
group('oritech','Energia e partículas','Manter alternativa à cadeia de antimatéria.', 'crafting/controller crafting/particlecontroller')
group('modern_industrialization','Fusão e mineração','Manter custo de implantação da fábrica. Conferir também bancada.', 'assembler_generated/electric_age/machine/electric_quarry assembler_generated/electric_age/machine/fusion_reactor')
group('botania','Magia natural','Manter requisito de mana ou de Gaia.', 'terra_plate/terrasteel_ingot gaia_ingot')
group('ars_nouveau','Magia de alto tier','Manter tributo e Nether Star.', 'archmage_book_upgrade')
group('projecte','EMC e tempo','Manter marco e whitelist. Medir aceleração com fábrica.', 'collector_mk3 condenser_mk2 watch_of_flowing_time')
group('avaritia','Neutrônios','Manter o acesso ao catalisador.', 'neutron_collector')
group('avaritia','Síntese final','V3 · X, mesa preservada. OR lote de 8 com catalisadores ou 4 com duas Ligas da Ascensão e núcleo reutilizável.', 'infinity_ingot')
group('avaritia','Equipamento final','Manter, já depende do Infinito.', 'infinity_helmet infinity_sword')
group('avaritia','Energia criativa','Manter mesa nativa condicional. Sem nova rota criativa.', 'mek_creative_energy_cube ae2_creative_energy_cell de_creative_capacitor')

def output(recipe):
    r=recipe.get('recipe',recipe)
    if not isinstance(r,dict): return None
    result=r.get('result',r.get('output'))
    if isinstance(r.get('item_outputs'),list) and r['item_outputs'] and isinstance(r['item_outputs'][0],dict):
        return r['item_outputs'][0].get('item')
    if isinstance(result,dict): return result.get('id',result.get('item'))
    return result if isinstance(result,str) else None

def cost(recipe):
    r=recipe.get('recipe',recipe)
    def item(v):
        if isinstance(v,str): return v
        if isinstance(v,list): return '('+' OU '.join(map(item,v))+')'
        if 'ingredient' in v: return item(v['ingredient'])
        return v.get('item') or ('#'+v['tag'] if 'tag' in v else json.dumps(v,ensure_ascii=False))
    if 'pattern' in r:
        parts=Counter(item(r['key'][symbol]) for symbol in ''.join(r['pattern']) if symbol!=' ')
    else:
        parts=Counter()
        for entry in r.get('ingredients',r.get('item_inputs',r.get('input',[]))):
            parts[item(entry)]+=entry.get('amount',1) if isinstance(entry,dict) else 1
    extra=[f'{k}={r[k]}' for k in ('energy','totalEnergy','mana','eu','duration','processingTime','tier','techLevel','inputFluid') if k in r]
    if 'catalyst' in r: extra.append('catalisador '+item(r['catalyst']))
    assert parts,recipe
    return ' + '.join([f'{n}× {value}' for value,n in parts.items()]+extra)

def audit(mods,base,registry_path):
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=ROOT)
    def source(path):
        return git('show',base+':pack/'+path)
    lock=json.loads(source('lock.json'))
    jars={f['filename']:f for f in lock['mods']}
    registry=set(json.loads(registry_path.read_text())['minecraft:item'])
    found={}
    routes=defaultdict(set)
    mod_loot=defaultdict(set)
    for jar in sorted(mods.glob('*.jar')):
        if jar.name not in jars: continue
        used=False
        with ZipFile(jar) as z:
            for name in z.namelist():
                if '/loot_table/' in name and name.endswith('.json'):
                    for item in re.findall(rb'"name"\s*:\s*"([a-z0-9_]+:[a-z0-9_]+)"',z.read(name)):
                        mod_loot[item.decode()].add(name[5:-5])
                if '/recipe/' not in name or not name.endswith('.json') or not name.startswith('data/'): continue
                key=name[5:-5].replace('/recipe/',':',1)
                try: r=json.loads(z.read(name))
                except (UnicodeDecodeError,json.JSONDecodeError): continue
                if not isinstance(r,dict): continue
                out=output(r)
                if isinstance(out,str): routes[out].add(key)
                if key in targets:
                    assert out in registry,(out,key)
                    assert key not in found,key
                    found[key]=(out,r,jar.name)
                    used=True
        if used:
            hashes=jars[jar.name]['hashes']
            algo='sha512' if 'sha512' in hashes else 'sha1'
            assert hashlib.new(algo,jar.read_bytes()).hexdigest()==hashes[algo],jar
    assert found.keys()==targets.keys(),targets.keys()-found.keys()
    ids=EXTERNAL_ITEMS|{r[0] for r in found.values()}
    assert ids<=registry,ids-registry
    stages={item:e for e in range(2,11) for item in json.loads(source(f'kubejs/data/ascension/chapters/stages/era_{e}.json'))['items']}
    hits=defaultdict(lambda:defaultdict(set))
    for item in ids:
        if item in mod_loot: hits[item]['loot de JAR']=mod_loot[item]
    counts=Counter()
    pattern=re.compile(rb'(?<![a-z0-9_:])[a-z][a-z0-9_]{1,32}:[a-z0-9_]{1,80}(?![a-z0-9_])')
    with subprocess.Popen(['git','archive',base,'pack/kubejs/data','pack/config/ftbquests/quests'],cwd=ROOT,stdout=subprocess.PIPE) as proc:
        with tarfile.open(fileobj=proc.stdout,mode='r|') as files:
            for f in files:
                if not f.isfile(): continue
                if f.name.endswith('.nbt'): kind='nbt'
                elif '/loot_table/' in f.name: kind='loot'
                elif f.name.endswith('.snbt'): kind='recompensa'
                else: continue
                counts[kind]+=1
                data=files.extractfile(f).read()
                if data.startswith(b'\x1f\x8b'): data=gzip.decompress(data)
                if kind=='recompensa':
                    data=b'\n'.join(re.findall(rb'(?ms)^\s*rewards: \[(.*?)^\t\t\t\]',data)) if '/chapters/' in f.name else data
                if b':' not in data: continue
                for match in pattern.findall(data):
                    if match.decode() in ids: hits[match.decode()][kind].add(Path(f.name).stem)
        assert proc.wait()==0
    assert counts['nbt'] and counts['recompensa'] and counts['loot']
    config=source('config/ProjectE/custom_emc.json')
    blocked=set(json.loads((PHASE/'overlay/kubejs/data/ascensioncore/tags/item/protected.json').read_text())['values'])
    assert {i for i in blocked if not i.startswith('ascensioncore:')}==EXTERNAL_ITEMS
    with TemporaryDirectory() as tmp:
        test=Path(tmp)/'custom_emc.json'
        test.write_bytes(config)
        set_zero_emc(test,blocked)
        snapshot=test.read_bytes()
        set_zero_emc(test,blocked)
        assert snapshot==test.read_bytes()
        entries=json.loads(snapshot)['entries']
        assert Counter(e['id'] for e in entries if e['id'] in blocked and e['emc']==0)==Counter(blocked)
        assert [e for e in entries if e['id'] not in blocked]==[e for e in json.loads(config)['entries'] if e['id'] not in blocked]
    print(base,counts,len(targets),'receitas,',len(blocked),'IDs protegidos',len(EXTERNAL_ITEMS),'externos')
    for i in sorted(hits): print(i,{k:sorted(v)[:3] for k,v in hits[i].items()})
    with (PHASE/'docs/F21_OP.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('resultado receita serializer jar marco_Chapters função custo_nativo decisão_e_era outras_saídas_JSON fontes_base proteção_F21 solo_e_grupo teste'.split())
        for key,(purpose,decision) in targets.items():
            out,r,jar=found[key]
            refs=' | '.join(f'{k} ({len(v)}) '+', '.join(sorted(v)[:3]) for k,v in hits.get(out,{}).items())
            w.writerow([out,key,r['type'],jar,stages.get(out,'sem trava direta'),purpose,cost(r),decision,
                        ' | '.join(sorted(routes[out]-{key})),refs or 'sem ID direto', 'EMC + Replication' if out in blocked else 'base',
                        'por equipamento' if purpose in ('Armadura energética','Ferramenta universal','Voo','Aceleração','Combate','Combate a distância','Equipamento final') else 'lote ou infraestrutura compartilhável',
                        'JAR + simulação JS' if decision.startswith(('V3','F21')) else 'JAR + registro'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mods',type=Path,default=ROOT/'dist/f20/v3-server/mods')
    parser.add_argument('--base',default='7b7886a')
    parser.add_argument('--registry',type=Path,default=ROOT/'dist/p19/registry.json')
    args=parser.parse_args()
    audit(args.mods,args.base,args.registry)
