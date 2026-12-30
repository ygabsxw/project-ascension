"""Biome extensions, additive and scoped to the original habitats."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from f19.catalog import DATA, OUT, read, save, require

# No continental recarving or forced retrogen. Keep airports off cliffs.
HABITATS={
    'campinas':('biomesoplenty:field biomesoplenty:grassland biomesoplenty:prairie bloomingnature:cold_grassland',
                'aeronautics_hangar rail_depot residential_suburb'),
    'vales':('biomesoplenty:origin_valley biomesoplenty:pasture biomesoplenty:orchard regions_unexplored:orchard',
             'medieval_hamlet industrial_village'),
    'mineracao':('biomesoplenty:highland biomesoplenty:volcanic_plains biomesoplenty:crag regions_unexplored:mountains minecraft:eroded_badlands',
                 'deep_mining_shaft'),
    'geotermia':('biomesoplenty:hot_springs biomesoplenty:volcanic_plains regions_unexplored:frozen_tundra',
                 'field_lab'),
    'rios':('bloomingnature:cold_river bloomingnature:desert_river regions_unexplored:muddy_river regions_unexplored:tropical_river',
            'hydroelectric_dam'),
    'litoral':('biomesoplenty:gravel_beach biomesoplenty:dune_beach','coastal_lighthouse_drydock'),
    'bosques':('biomesoplenty:redwood_forest regions_unexplored:sparse_redwoods bloomingnature:highland_woods',
               'industrial_bunker'),
    'tropicos':('biomesoplenty:tropics biomesoplenty:rainforest regions_unexplored:sparse_rainforest',
                'genesis_visitor_center genesis_research_paddock'),
}


def expand(manifest):
    for _, (values,targets) in HABITATS.items():
        for item in manifest["worldgen_structures"]:
            if item["id"].split(":")[1] in targets.split():
                item["biomes"] = list(dict.fromkeys(item["biomes"]+values.split()))


def extend():
    biomes=set(read(OUT/'registry.json')['minecraft:worldgen/biome']) if (OUT/'registry.json').exists() else None
    for habitat,(values,targets) in HABITATS.items():
        require(biomes is None or set(values.split())<=biomes,habitat)
        for target in targets.split():
            path=DATA/f'tags/worldgen/biome/has_structure/{target}.json'
            biome_tag=read(path)
            known={v if isinstance(v,str) else v['id'] for v in biome_tag['values']}
            # Mesma regra da fase 18: bioma de outro mod é opcional, para a tag continuar válida sem ele.
            biome_tag['values']+=[b if b.startswith('minecraft:') else {'id':b,'required':False}
                                  for b in dict.fromkeys(values.split()) if b not in known]
            save(path,biome_tag)


if __name__=='__main__':
    extend()
