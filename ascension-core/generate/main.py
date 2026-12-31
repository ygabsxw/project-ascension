"""Generate pack resources and the Java registry manifest from the same catalog."""
from pathlib import Path
import json
import shutil
import sys

import gear
import survey_lang
from pixels import sprite, png
from processes import ALLOYS, NATURAL, DOMAINS, MACHINES, PARTS, key, metal, processes

out = Path(sys.argv[1]).resolve()
assert out == Path(__file__).resolve().parents[1]/'build/generated'
if out.exists():
    shutil.rmtree(out)
assets = out/'assets/ascensioncore'
data = out/'data/ascensioncore'
lang = {'pt_br': {}, 'en_us': {}}
catalog = {'items': [], 'blocks': [], 'tips': {}}
gallery = []


def write(root, path, obj):
    f = root/(path+'.json')
    assert not f.exists(), f
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf8')


def text(k, pt, en):
    lang['pt_br'][k], lang['en_us'][k] = pt, en


def asset(name, pt, color, kind, *, stone=None, tip=None, en=None, special=False):
    block = kind in ('storage','ore','casing','fabricator','refinery')
    category = 'block' if block else 'item'
    path = category+'/'+name
    image = sprite(name, kind, color, stone)
    png(assets/('textures/'+path+'.png'), image)
    gallery.append(image)
    text(category+'.ascensioncore.'+name, pt, en or name.replace('_',' ').title())
    if not special:
        catalog[category+'s'].append(name)
    if tip:
        catalog['tips'][name] = tip
    if block:
        write(assets,'blockstates/'+name,{'variants':{'':{'model':key(path)}}})
        write(assets,'models/'+path,{'parent':'minecraft:block/cube_all','textures':{'all':key(path)}})
        write(assets,'models/item/'+name,{'parent':key(path)})
        if kind!='ore':
            write(data,'loot_table/blocks/'+name,{'type':'minecraft:block','pools':[{
                'rolls':1, 'conditions':[{'condition':'minecraft:survives_explosion'}],
                'entries':[{'type':'minecraft:item','name':key(name)}]}]})
    else:
        write(assets,'models/'+path,{'parent':'minecraft:item/generated','textures':{'layer0':key(path)}})


def ingredient(i):
    return {'tag':i[1:]} if i.startswith('#') else {'item':key(i)}


def craft(name, *inputs, count=1, variant=''):
    assert len(inputs)<=9
    write(data,'recipe/'+name+variant,{'type':'minecraft:crafting_shapeless',
        'ingredients':list(map(ingredient,inputs)), 'result':{'id':key(name),'count':count}})


def storage(name, pt, color):
    asset(name+'_block','Bloco de '+pt,color,'storage')
    craft(name+'_block', *([name]*9))
    craft(name, name+'_block',count=9,variant='_unpack')


text('tab.ascensioncore','Ascension Core','Ascension Core')
text('tip.ascensioncore.sample','Padrão reutilizável. Insira no controlador e mantenha durante o lote.',
     'Reusable standard. Leave inside the controller for the entire batch.')
text('tip.ascensioncore.raw','Com ametista na mochila, segure o bruto e use /ascension_amostra.',
     'Hold this ore with amethyst in your inventory and use /ascension_amostra.')
text('tip.ascensioncore.domain','Domínio da Estrela. Combine os oito no Fabricador.',
     'Star domain. Combine all eight in the Fabricator.')
text('tip.ascensioncore.part','Consulte os usos industriais com U no JEI.', 'Press U in JEI for industrial uses.')
text('tip.ascensioncore.star','Transforme em insígnias para forjar equipamento supremo.',
     'Convert into insignias to forge ultimate equipment.')
for m, (pt, c, host, era, _) in NATURAL.items():
    asset(m+'_ore','Minério de '+pt,c,'ore',stone=host)
    asset('raw_'+m,pt+' em bruto',c,'raw',tip='raw')
    asset(m+'_sample','Amostra certificada de '+pt,c,'sample',tip='sample')
    asset(metal(m),('Cristal de ' if m=='cryonite' else 'Lingote de ')+pt,c,'crystal' if m=='cryonite' else 'ingot')
    storage('raw_'+m,pt+' em bruto',c)
    storage(metal(m),pt,c)
for a, (pt, c, era, *inputs) in ALLOYS.items():
    asset(a,pt,c,'alloy',tip='part')
    storage(a,pt,c)
    if era<10:
        write(data,'recipe/mixing/'+a,{'type':'create:mixing',
            'neoforge:conditions':[{'type':'neoforge:mod_loaded','modid':'create'}],
            'heat_requirement':'heated' if era<=7 else 'superheated',
            'ingredients':list(map(ingredient,inputs)),'results':[{'id':key(a),'count':len(inputs)}]})
for n, (pt,c,*_) in PARTS.items():
    asset(n,pt,c,n.split('_')[-1],tip='part')
for n, (pt,c,*_) in DOMAINS.items():
    asset(n+'_domain','Domínio '+pt,c,'domain',tip='domain')
asset('ascension_sample','Amostra certificada da Ascensão','ffcf6b','sample',tip='sample')
asset('ancestral_shard','Fragmento ancestral','fa5591','crystal',tip='part')
asset('ascension_star','Estrela da Ascensão','ffe085','star',tip='star')
storage('ascension_star','Estrelas da Ascensão','ffde6e')
asset('precision_casing','Carcaça de precisão','38c3bb','casing')
asset('resonant_casing','Carcaça ressonante','efb656','casing')
for name,(pt,c) in MACHINES.items():
    asset(name,pt,c,name.split('_')[-1],special=True)
asset('prospector','Sonda de prospecção','5adce1','prospector',special=True)
craft('prospector','minecraft:compass','minecraft:spyglass','minecraft:amethyst_shard','minecraft:copper_ingot')
craft('precision_casing','create:sturdy_sheet','#c:ingots/steel','minecraft:copper_ingot',count=4)
craft('precision_casing','#c:plates/steel','minecraft:obsidian','minecraft:copper_ingot',count=4,variant='_steel')
craft('exotic_refinery','precision_casing','ascension:digital_processor','minecraft:blast_furnace','minecraft:hopper')
craft('resonant_casing','precision_casing','interplanetary_alloy','minecraft:ender_pearl',count=2)
craft('ascension_fabricator','resonant_casing','precision_rotor','thermal_cell','orbital_sensor','ascension:quantum_core')
for tag, blocks in [('mineable/pickaxe',catalog['blocks']+list(MACHINES)),
                    ('needs_diamond_tool',[m+'_ore' for m in NATURAL])]:
    write(out/'data/minecraft','tags/block/'+tag,{'replace':False,'values':list(map(key,blocks))})
# Relocation captures block NBT before onRemove would return the inventory.
for path in ('c/tags/block/relocation_not_supported','create/tags/block/non_movable',
             'sable/tags/block/silent_assembly_removal'):
    write(out/'data',path,{'replace':False,'values':list(map(key,MACHINES))})
write(out,'ascensioncore/catalog',catalog)
write(out,'ascensioncore/processes',processes())
text('machine.ascensioncore.cross','Base incompleta. Use quatro carcaças em cruz.', 'Place four casings in a cross below.')
text('machine.ascensioncore.ring','Base incompleta. Use oito carcaças em anel.', 'Place eight casings in a ring below.')
text('machine.ascensioncore.waiting','Confira as entradas e a amostra no JEI.', 'Check inputs and sample in JEI.')
text('machine.ascensioncore.full','Retire a saída.', 'Clear output.')
text('machine.ascensioncore.paused','Pausa por redstone.', 'Paused by redstone.')
survey_lang.add(lang)
gallery.extend(gear.generate(out, lang))
for code, words in lang.items():
    write(assets,'lang/'+code,words)
# Render a larger contact sheet outside of the JAR.
rows=[]
for i in range(0,len(gallery),12):
    for y in range(16):
        line=[c or (29,31,44) for pic in gallery[i:i+12] for c in pic[y] for _ in range(3)]
        rows.extend([line+[(29,31,44)]*(576-len(line))]*3)
png(out.parent/'gallery.png',rows)
