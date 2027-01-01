"""Single source for the shop, JEI and the phase handbook. Quantities are per batch."""
NATURAL = {
    # Portuguese, colour, gangue, era, renewal feed
    'ascendium': ('Ascêndio', '34e7bd', '454450', 5, 'minecraft:deepslate'),
    'abyssium': ('Abíssio', '257cdb', '434653', 6, 'minecraft:prismarine'),
    'lunarium': ('Lunário', 'cebdfd', '81828b', 7, 'ad_astra:desh_ingot'),
    'solarite': ('Solarita', 'ff8e23', '955f41', 8, 'ad_astra:calorite_ingot'),
    'cryonite': ('Crionita', '7bf3ff', '718293', 8, 'minecraft:packed_ice'),
    'voidium': ('Vóidio', '953bcc', 'e2de9e', 9, 'minecraft:chorus_fruit'),
    'astralium': ('Astrálio', '6865ff', '393842', 9, 'ad_astra:ostrum_ingot'),
}
ALLOYS = {
    'ascendium_alloy': ('Liga de Ascêndio','23c484',5,'ascendium_ingot','minecraft:netherite_scrap'),
    'abyssal_alloy': ('Liga Abissal','2754bb',6,'abyssium_ingot','ascendium_alloy'),
    'lunasteel': ('Aço Lunar','b1a0e2',7,'lunarium_ingot','rocketnautics:titanium_alloy'),
    'solar_alloy': ('Liga Solar','ff6839',8,'solarite_ingot','lunasteel'),
    'cryogenic_alloy': ('Liga Criogênica','5ccfe9',8,'cryonite_crystal','minecraft:copper_ingot'),
    'interplanetary_alloy': ('Liga Interplanetária','f4aa65',8,'solar_alloy','cryogenic_alloy','lunasteel'),
    'void_alloy': ('Liga do Vazio','70259c',9,'voidium_ingot','ascendium_alloy'),
    'astral_alloy': ('Liga Astral','5643df',9,'astralium_ingot','interplanetary_alloy'),
    'quantum_alloy': ('Liga Quântica','cc6cfa',9,'voidium_ingot','astralium_ingot','cryogenic_alloy'),
    'ascension_alloy': ('Liga da Ascensão','ffd679',10,'abyssal_alloy','astral_alloy','quantum_alloy','resonator'),
}
DOMAINS = {
    'industrial': ('Industrial','45c798','precision_rotor','abyssal_alloy'),
    'energy': ('Energético','f98a32','thermal_cell','minecraft:redstone_block'),
    'space': ('Espacial','b7b4ec','orbital_sensor','interplanetary_alloy'),
    'quantum': ('Quântico','d16cff','quantum_alloy','minecraft:echo_shard'),
    'arcane': ('Arcano','f257a7','void_alloy','minecraft:enchanted_book'),
    'biotic': ('Biológico','9dd456','cryogenic_alloy','minecraft:honey_block','minecraft:moss_block'),
    'dimensional': ('Dimensional','794ce1','void_alloy','minecraft:ender_eye'),
    'computing': ('Computacional','69e2ff','quantum_alloy','ae2:engineering_processor'),
}
PARTS = {
    'precision_rotor': ('Rotor de precisão','8acac1','ascendium_alloy','minecraft:piston'),
    'thermal_cell': ('Célula térmica','fa683a','solar_alloy','cryogenic_alloy'),
    'orbital_sensor': ('Sensor orbital','baacf4','lunasteel','minecraft:spyglass'),
    'resonator': ('Ressonador','ffdd72','void_alloy','astral_alloy','minecraft:nether_star'),
}
MACHINES = {
    'exotic_refinery': ('Refinaria de materiais exóticos','2dddb3'),
    'precision_assembler': ('Montadora de precisão','78a2ec'),
    'ascension_fabricator': ('Fabricador da Ascensão','ffcb58'),
}

# Batch fabrication upgrades use the existing part IDs and leave the first
# machine obtainable via the original recipes.
PRODUCTION_ROUTES = (
    ('sealed_retort', '_abyssal', 2, ('precision_casing', 'abyssal_alloy',
        'minecraft:glass', 'minecraft:copper_ingot')),
    ('assembly_head', '_aerospace', 4, ('precision_casing', 'ascendium_alloy',
        'rocketnautics:titanium_alloy', 'minecraft:piston', 'minecraft:observer')),
)


def key(name):
    return name if ':' in name else 'ascensioncore:' + name


def metal(m):
    return m + ('_crystal' if m == 'cryonite' else '_ingot')


def processes():
    jobs = []
    def job(machine, output, n, ticks, power, *inputs, sample=None, variant='', catalyst=None):
        assert not (sample and catalyst)
        assert len(inputs) == len(set(inputs))
        jobs.append(dict(id=output.removeprefix('minecraft:')+variant, machine=machine, result=key(output), count=n,
                         ticks=ticks, power=power, inputs=list(map(key, inputs)),
                         sample=key(sample+'_sample') if sample else (key(catalyst) if catalyst else None)))
    r, assembly, f = MACHINES
    gangue = dict(ascendium='cobbled_deepslate', abyssium='prismarine_shard', lunarium='calcite',
                  solarite='terracotta', cryonite='snowball', voidium='end_stone', astralium='basalt')
    for m, (_, _, _, era, feed) in NATURAL.items():
        job(r, metal(m), 2, 20*era, 32*(era-3), 'raw_'+m, sample=m)
        jobs[-1]['residue']='minecraft:'+gangue[m]
        # No ore input: the certificate survives. Renewal costs substantially more FE.
        job(f, metal(m), 1, 60*era, 128*(era-3), feed, 'minecraft:diamond',
            'minecraft:amethyst_shard', sample=m, variant='_cultured')
    for a, (_, _, era, *inputs) in ALLOYS.items():
        job(f if era == 10 else r, a, len(inputs), 20*era, 64*(era-3), *inputs,
            sample='ascension' if era == 10 else None)
    for part, (_, _, *inputs) in PARTS.items():
        job(assembly, part, 1, 120, 256, *inputs)
    job(assembly, 'resonator', 1, 400, 1024, 'void_alloy', 'astral_alloy',
        'ascension:industrial_controller', variant='_industrial')
    for domain, (_, _, *inputs) in DOMAINS.items():
        job(f, domain+'_domain', 1, 200, 512, *inputs)
    for name, alt in [('computing','refinedstorage:advanced_processor'), ('quantum','minecraft:end_crystal'),
                      ('arcane','ancestral_shard'), ('arcane','minecraft:brewing_stand'),
                      ('energy','minecraft:glowstone')]:
        job(f, name+'_domain', 1, 200, 512, DOMAINS[name][2], alt, variant='_'+alt.split(':')[-1])
    # Optional specialization routes keep the same alloy gate and output.
    job(f, 'arcane_domain', 1, 200, 512, 'void_alloy', 'ars_nouveau:conjuration_essence',
        variant='_conjuration')
    job(f, 'biotic_domain', 1, 200, 512, 'cryogenic_alloy', 'jurassicreborn:amber',
        'minecraft:glass_bottle', variant='_amber')
    job(f, 'ascension_star', 1, 600, 2048, 'ascension_alloy',
        *(d+'_domain' for d in DOMAINS), sample='ascension')
    from modules import jobs as module_jobs
    module_jobs(job, assembly, f)
    job(assembly,'precision_casing',4,100,80,'minecraft:iron_block','minecraft:copper_ingot','minecraft:obsidian')
    job(assembly,'assembly_head',2,140,120,'precision_rotor','minecraft:observer','minecraft:piston')
    job(r,'minecraft:quartz',2,100,80,'minecraft:amethyst_shard','minecraft:calcite',sample='ascendium',variant='_residue')
    # Reuse the first Star's insignia while expanding a factory. The same
    # catalyst slot and JEI role as discovery samples, never a consumed part.
    job(f, 'resonant_casing', 4, 240, 1024, 'precision_casing', 'interplanetary_alloy',
        'minecraft:ender_pearl', 'minecraft:iron_block', catalyst='ascension_insignia', variant='_series')
    job(f, 'induction_coil', 4, 240, 1024, 'resonant_casing', 'quantum_alloy',
        'minecraft:copper_block', 'minecraft:redstone_block', catalyst='ascension_insignia', variant='_series')
    return jobs
