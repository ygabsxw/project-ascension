"""Optional, independent structure visits. Stable ids even as the atlas grows."""
from structures_p12 import P12_STRUCTURE_SPECS
from .p11_common import make_track_chapter, step

CLUES = {
    "abandoned_modern_city":"Comece na praça. Procure tampas de manutenção nas avenidas e acessos sob os edifícios.",
    "residential_suburb":"Procure sinais de evacuação nas garagens. Explore o andar superior antes de sair.",
    "abandoned_hospital":"Faça o trajeto da triagem à farmácia. Marque a escada para conseguir voltar.",
    "shopping_arcade":"Passe das vitrines para os fundos das lojas e procure os depósitos de mercadorias.",
    "metro_station_ruin":"Siga as placas até os trilhos. A maleta está além das áreas públicas. Leve luz e respiração aquática.",
    "medieval_hamlet":"O mercado é uma boa referência. Visite as casas de enxaimel e procure os aposentos no alto.",
    "industrial_village":"Siga a tubulação dos tanques até a rua de serviço. Compare oficinas e alojamentos.",
    "abandoned_nuclear_plant":"Explore primeiro o comando e depois a área de contenção. Há componentes reais incompletos de reator/turbina (Mekanism/Extreme Reactors) recuperáveis.",
    "oil_refinery_complex":"Use os tubos como guia entre os tanques. Inspecione as passarelas antes de descer.",
    "automotive_factory":"Acompanhe a linha de montagem e procure peças no setor de expedição.",
    "deep_mining_shaft":"Leve blocos, luz e uma rota de subida. Investigue as galerias laterais e o laboratório.",
    "hydroelectric_dam":"Siga o conduto da casa de força até a tomada de água. Cuidado com a queda.",
    "abandoned_data_center":"Os corredores de servidores escondem racks AE2, Refined Storage, CC: Tweaked e Advanced Peripherals recuperáveis. Confira também o caminhão no pátio.",
    "submerged_atlantis_district":"Use o edifício central como referência e percorra uma ala por mergulho.",
    "cargo_shipwreck":"Investigue os porões e o passadiço. Reserve ar para sair pelo mesmo caminho.",
    "research_vessel_wreck":"Localize a ponte e procure suprimentos no laboratório marinho.",
    "crashed_submarine":"Inspecione o casco antes de entrar. Procure uma segunda saída para o mar.",
    "coastal_lighthouse_drydock":"Use a luz do farol para orientar a volta. Explore a doca e a oficina.",
    "genesis_island_complex":"Escolha uma estrada no centro de operações. Procure os rastros junto às cercas e as alas de pesquisa.",
    "genesis_visitor_center":"Use o esqueleto em exposição como referência e procure a ala técnica com equipamentos genéticos Jurassic Reborn recuperáveis.",
    "genesis_aviary_dome":"Circule a cobertura e depois suba até as áreas de observação. Evite cair entre os ninhos.",
    "genesis_aquatic_lagoon":"Procure o guindaste da jaula e investigue a galeria de vidro ou as arquibancadas.",
    "genesis_monorail_quarantine":"Compare as marcas de fuga na pista com o último trem. Ainda há bagagem a bordo.",
    "genesis_predator_isles":"Chegue de barco pelo cais. Siga as pegadas e suba a torre para reconhecer o cercado rompido.",
    "terrestrial_launch_center":"Investigue o comando e a torre de serviço. O foguete de exposição não decola.",
    "lunar_mining_colony":"Na Lua, siga o guincho até a cava. O módulo de apoio pode guardar amostras.",
    "venus_atmospheric_lab":"Em Vênus, verifique a proteção térmica e siga os tubos entre os coletores.",
    "mercury_solar_observatory":"Em Mercúrio, procure o refletor parabólico e a sala de dados no prédio de apoio.",
    "glacio_cryo_outpost":"Em Glacio, use o campo de gelo como referência. Investigue a enfermaria e a cúpula.",
    "outer_planets_sanctuary":"Nas luas exteriores, como Europa e Titã, compare as ruínas com os registros do acampamento. Há equipamentos espaciais e relíquias mágicas recuperáveis.",
    "orbital_derelict":"Em órbita, procure a passagem entre os painéis perto de Y 148. Tenha propulsão e retorno próprios.",
    "mars_biosphere":"Em Marte, inspecione os canteiros da estufa. Procure sementes e alimentos junto às bancadas.",
}


def expeditions():
    routes = []
    for spec in P12_STRUCTURE_SPECS:
        key = spec["id"]
        sid = "ascension:"+key
        title = spec["title"].split(" (")[0]
        hint = "Use Explorer’s Compass na dimensão correta. Pesquise pelo ID acima em regiões ainda não exploradas."
        if spec["category"] == "mar":
            hint += " Confira o oxigênio e a proteção para profundidade."
        elif spec["category"] == "espaco" and key != "terrestrial_launch_center":
            hint += " Leve traje, O₂ e combustível de retorno. Não conte com ar nos módulos."
        routes.append(step("p12_"+key,title,sid,CLUES[key],hint,
            "Biomas de referência — "+" ou ".join(spec["biomes"][:2])+". A visita é opcional.",
            struct=(sid,"Visitar "+title),deps=[],xp=35))
    return make_track_chapter("atlas_expedicoes","Atlas de expedições","Descobertas independentes em áreas novas",
                              "minecraft:compass",routes,cols=6)
