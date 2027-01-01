"""Generate pack resources and the Java registry manifest from the same catalog."""
from pathlib import Path
import json
import shutil
import sys

import gear
import device_models
import mineral_models
import star_models
from veins import ore_model, relief_model
import modules
import module_models
import survey_lang
import industrial_art
from pixels import sprite, png
from processes import ALLOYS, NATURAL, DOMAINS, MACHINES, PARTS, PRODUCTION_ROUTES, key, metal, processes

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
    block = kind in ('storage','ore','casing','fabricator','refinery','assembler')
    category = 'block' if block else 'item'
    path = category+'/'+name
    image = star_models.star_block() if name=='ascension_star_block' else sprite(name, kind, color, stone)
    png(assets/('textures/'+path+'.png'), image)
    gallery.append(image)
    text(category+'.ascensioncore.'+name, pt, en or name.replace('_',' ').title())
    if not special:
        catalog[category+'s'].append(name)
    if tip:
        catalog['tips'][name] = tip
    if block:
        if name in MACHINES:
            industrial_art.controller(name, image, assets, write)
        elif kind == 'casing':
            industrial_art.part(name, assets, write)
        else:
            write(assets,'blockstates/'+name,{'variants':{'':{'model':key(path)}}})
            if kind=='ore':
                model=ore_model(name.removesuffix('_ore'))
            elif name=='ascension_star_block':
                model=relief_model(key(path),star_models.RELIEF)
            else:
                model={'parent':'minecraft:block/cube_all','textures':{'all':key(path)}}
            write(assets,'models/'+path,model)
            write(assets,'models/item/'+name,{'parent':key(path)})
        if kind!='ore':
            write(data,'loot_table/blocks/'+name,{'type':'minecraft:block','pools':[{
                'rolls':1, 'conditions':[{'condition':'minecraft:survives_explosion'}],
                'entries':[{'type':'minecraft:item','name':key(name)}]}]})
    elif name in star_models.MODELS:
        write(assets,'models/'+path,star_models.create(name,out))
    elif name in mineral_models.FORMS:
        write(assets,'models/'+path,mineral_models.create(name))
    elif name == 'prospector':
        write(assets,'models/'+path,device_models.create(name,out,write))
    else:
        write(assets,'models/'+path,{'parent':'minecraft:item/generated','textures':{'layer0':key(path)}})


def ingredient(i):
    return {'tag':i[1:]} if i.startswith('#') else {'item':key(i)}


def item_conditions(inputs):
    required = sorted(item for item in set(inputs) if
                      not item.startswith(('#', 'minecraft:', 'ascensioncore:')) and ':' in item)
    return [{'type':'neoforge:item_exists','item':item} for item in required]


def craft(name, *inputs, count=1, variant=''):
    assert len(inputs)<=9
    recipe={'type':'minecraft:crafting_shapeless',
        'ingredients':list(map(ingredient,inputs)), 'result':{'id':key(name),'count':count}}
    # Campaign items live in the ascension namespace but are registered by KubeJS.
    conditions = item_conditions(inputs)
    if conditions:
        recipe['neoforge:conditions'] = conditions
    write(data,'recipe/'+name+variant,recipe)


def storage(name, pt, color):
    asset(name+'_block','Bloco de '+pt,color,'storage')
    craft(name+'_block', *([name]*9))
    craft(name, name+'_block',count=9,variant='_unpack')


text('tab.ascensioncore','Ascension Core','Ascension Core')
text('tab.ascensioncore.materials','Ascension Core · Materiais','Ascension Core · Materials')
text('tab.ascensioncore.industry','Ascension Core · Indústria','Ascension Core · Industry')
text('tab.ascensioncore.equipment','Ascension Core · Equipamentos','Ascension Core · Equipment')
text('tip.ascensioncore.sample','Padrão reutilizável. Insira no controlador e mantenha durante o lote.',
     'Reusable standard. Leave inside the controller for the entire batch.')
text('tip.ascensioncore.raw','Na campanha integrada, segure o bruto e use /ascension_amostra com ametista.',
     'In the integrated campaign, hold this ore and use /ascension_amostra with amethyst.')
text('tip.ascensioncore.domain','Domínio da Estrela. Combine os oito no Fabricador.',
     'Star domain. Combine all eight in the Fabricator.')
text('tip.ascensioncore.part','Consulte os usos industriais com U no JEI.', 'Press U in JEI for industrial uses.')
text('tip.ascensioncore.star','Transforme em insígnias para forjar equipamento supremo.',
     'Convert into insignias to forge ultimate equipment.')
for m in mineral_models.STRATA:
    device_models.write_atlas(out,m,mineral_models.palette(m),'mineral')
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
            'neoforge:conditions':[{'type':'neoforge:mod_loaded','modid':'create'}, *item_conditions(inputs)],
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
asset('sealed_retort','Retorta selada','2dddb3','casing')
asset('assembly_head','Cabeçote de montagem','78a2ec','casing')
asset('induction_coil','Bobina de indução','ffcb58','casing')
for name,(pt,c) in MACHINES.items():
    asset(name,pt,c,name.split('_')[-1],special=True)
asset('prospector','Sonda de prospecção','5adce1','prospector',special=True)
craft('prospector','minecraft:compass','minecraft:spyglass','minecraft:amethyst_shard','minecraft:copper_ingot')
craft('precision_casing','create:sturdy_sheet','#c:ingots/steel','minecraft:copper_ingot',count=4)
craft('precision_casing','#c:plates/steel','minecraft:obsidian','minecraft:copper_ingot',count=4,variant='_steel')
craft('exotic_refinery','precision_casing','ascension:digital_processor','minecraft:blast_furnace','minecraft:hopper')
craft('sealed_retort','precision_casing','minecraft:cauldron','minecraft:glass','minecraft:copper_ingot')
craft('precision_assembler','precision_casing','ascension:digital_processor','ascendium_alloy','minecraft:crafting_table')
craft('assembly_head','precision_casing','ascendium_alloy','minecraft:piston','minecraft:observer',count=2)
craft('induction_coil','resonant_casing','quantum_alloy','minecraft:copper_block','minecraft:redstone_block',count=2)
craft('resonant_casing','precision_casing','interplanetary_alloy','minecraft:ender_pearl',count=2)
craft('ascension_fabricator','resonant_casing','precision_rotor','thermal_cell','orbital_sensor','ascension:quantum_core')
for name, variant, count, inputs in PRODUCTION_ROUTES:
    craft(name, *inputs, count=count, variant=variant)
station = 'modification_station'
industrial_art.station(assets,write)
text('block.ascensioncore.'+station,'Estação de modificação','Ascension Modification Station')
write(data,'loot_table/blocks/'+station,{'type':'minecraft:block','pools':[{
    'rolls':1,'conditions':[{'condition':'minecraft:survives_explosion'}],
    'entries':[{'type':'minecraft:item','name':key(station)}]}]})
craft(station,'precision_casing','minecraft:smithing_table','minecraft:comparator','minecraft:copper_block')
craft('module_battery','minecraft:copper_block','minecraft:redstone_block','minecraft:quartz','minecraft:repeater')
for entry in modules.MODULES:
    name = entry['id']
    catalog['items'].append(name)
    png(assets/('textures/item/'+name+'.png'),modules.icon(entry))
    write(assets,'models/item/'+name,module_models.create(entry))
write(out,'ascensioncore/modules',modules.MODULES)
modules.translations(text)
for tag, blocks in [('mineable/pickaxe',catalog['blocks']+list(MACHINES)+[station]),
                    ('needs_diamond_tool',[m+'_ore' for m in NATURAL])]:
    write(out/'data/minecraft','tags/block/'+tag,{'replace':False,'values':list(map(key,blocks))})
# Relocation captures block NBT before onRemove would return the inventory.
for path in ('c/tags/block/relocation_not_supported','create/tags/block/non_movable',
             'sable/tags/block/silent_assembly_removal'):
    write(out/'data',path,{'replace':False,'values':list(map(key,[*MACHINES,station]))})
write(out,'ascensioncore/catalog',catalog)
write(out,'ascensioncore/processes',processes())
industrial_art.translations(text)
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
