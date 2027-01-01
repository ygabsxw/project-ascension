"""Source shared by the server, recipes, JEI, station and offline reference."""
from pixels import rgb
from gear_art import canvas, stamp, outline

# id, label, slot, points, tier, FE per operation, ingredient list, glyph, PT/EN effect
MODULES = []


def module(name, label, slot, points, tier, cost, materials, glyph, pt, en, previous=''):
    MODULES.append(dict(id='module_'+name, group=name.split('_')[0], label=label, slot=slot, points=points,
                        tier=tier, cost=cost, materials=materials.split(), glyph=glyph, pt=pt, en=en,
                        previous='module_'+previous if previous else ''))


module('battery','Reserva','all',1,1,0,'minecraft:copper_block minecraft:redstone_block minecraft:quartz',
       '.333./33333/3.3.3/33333/33333','+50% de capacidade FE.','+50% FE capacity.')
module('battery_plus','Reserva II','all',1,3,0,'thermal_cell',
       '.333./33333/3.3.3/33.33/33333','+100% de capacidade FE.','+100% FE capacity.','battery')
module('speed','Velocidade','dig',1,2,0,'ascendium_alloy precision_rotor minecraft:redstone',
       '3.3../.3.3./..3.3/.3.3./3.3..','+25% de velocidade no bloco adequado.','+25% speed on suitable blocks.')
module('speed_plus','Velocidade II','dig',2,3,0,'cryogenic_alloy',
       '3.3../33.3./.33.3/33.3./3.3..','+50% de velocidade no bloco adequado.','+50% speed on suitable blocks.','speed')
module('repair','Autorreparação','all',1,3,240,'interplanetary_alloy precision_rotor minecraft:anvil',
       '.3.3./.333./..3../..3../..3..','Repara 1/s na mão principal ou vestido.','Repairs 1/s in main hand or worn.')
module('eternal','Indestrutibilidade','all',1,4,0,'astral_alloy quantum_alloy resonator minecraft:netherite_scrap',
       '.333./3...3/3.3.3/3...3/.333.','Suspende desgaste. Remover preserva o dano.','Stops wear. Removal preserves damage.')
module('efficiency','Eficiência','all',1,4,0,'quantum_alloy cryogenic_alloy orbital_sensor',
       '...33/..33./.333./.33../33...','Reduz custos ativos em 25%.','Reduces operating costs by 25%.')
module('efficiency_plus','Eficiência II','all',1,5,0,'ascension_alloy',
       '..333/.33../33333/..33./333..','Reduz custos ativos em 40%.','Reduces operating costs by 40%.','efficiency')
module('regeneration','Regeneração','chestplate',1,2,700,'ascendium_alloy minecraft:golden_apple precision_rotor',
       '..3../..3../33333/..3../..3..','Cura 1 de vida a cada 4 s.','Restores 1 health every 4 s.')
module('aquatic','Respiração aquática','helmet',1,2,64,'abyssal_alloy minecraft:nautilus_shell minecraft:glass',
       '..3../.333./3...3/3...3/.333.','Recupera 30 de ar/s submerso.','Restores 30 air/s underwater.')
module('oxygen','Suporte à vida','lunar',1,3,96,'lunasteel orbital_sensor minecraft:glass',
       '.333./3...3/3.3.3/3.3.3/.333.','Traje lunar completo com O₂ gasta metade do gás.','Full lunar suit with O₂ uses half the gas.')
module('heat','Proteção térmica','chestplate',1,3,180,'solar_alloy thermal_cell minecraft:magma_cream',
       '..3../.33.3/.3333/33.33/.333.','Reduz dano de fogo em 40% por impacto.','40% less fire damage per hit.')
module('cold','Isolamento criogênico','leggings',1,3,90,'cryogenic_alloy minecraft:blue_ice minecraft:leather',
       '3.3.3/.333./33333/.333./3.3.3','Remove até 60 ticks de congelamento/s.','Removes up to 60 freeze ticks/s.')
module('dash','Salto dimensional','boots',2,4,8000,'void_alloy minecraft:ender_pearl orbital_sensor',
       '33.33/3...3/..3../3...3/33.33','Agache e salte no chão. Até 4 m a cada 20 s.','Sneak-jump on ground. Up to 4 m every 20 s.')
module('shield','Escudo','chestplate',2,4,400,'astral_alloy thermal_cell minecraft:shield',
       '33333/3...3/3...3/.3.3./..3..','Até 35% por golpe, reserva de 6. FE por ponto.','Up to 35% per hit, 6 reserve. FE per point.')
module('shield_plus','Escudo II','chestplate',3,5,400,'ascension_alloy',
       '33333/3.3.3/33333/.333./..3..','Até 45% por golpe, reserva de 10. FE por ponto.','Up to 45% per hit, 10 reserve. FE per point.','shield')
module('flight','Voo assistido','chestplate',2,3,240,'interplanetary_alloy precision_rotor minecraft:fire_charge',
       '..3../.333./3.3.3/..3../..3..','Salte correndo e olhe para cima. Até 1 s, FE/t.','Sprint-jump and look up. Up to 1 s, FE/t.')
module('flight_plus','Voo orbital','chestplate',3,5,420,'ascension_alloy',
       '..3../.333./33333/3.3.3/3.3.3','Corra no ar olhando para cima. Até 6 s, FE/t.','Sprint in air looking up. Up to 6 s, FE/t.','flight')
module('vision','Visão noturna','helmet',1,2,60,'abyssal_alloy minecraft:golden_carrot minecraft:spyglass',
       '...../.333./3.3.3/.333./.....','Visão noturna enquanto equipado. FE/s.','Night vision while equipped. FE/s.')
module('food','Alimentação','chestplate',1,2,120,'ascendium_alloy minecraft:hopper minecraft:bowl',
       '..3../.333./33333/.333./.3.3.','Consome alimento simples com fome ≤ 14, a cada 4 s.','Eats plain food at hunger ≤ 14 every 4 s.')
module('synthesis','Síntese','final',3,5,0,'ascension_alloy resonator quantum_alloy ascension_insignia',
       '..3../.3.3./3.3.3/.3.3./..3..','Repassa até 512 FE/s a cada outra peça vestida.','Routes up to 512 FE/s to each other worn piece.')
module('fall','Amortecimento','boots',1,3,180,'lunasteel minecraft:slime_ball minecraft:feather',
       '3...3/.3.3./..3../...../33333','Reduz dano de queda pela metade, até 6.','Halves fall damage, up to 6.')
module('fortune','Fortuna','dig',1,3,0,'lunasteel minecraft:lapis_block minecraft:diamond',
       '..3../.333./33333/.333./..3..','Fortuna I. Incompatível com Toque suave.','Fortune I. Excludes Silk Touch.')
module('fortune_plus','Fortuna II','dig',2,4,0,'astral_alloy',
       '.3.3./33333/33333/.333./..3..','Fortuna II. Incompatível com Toque suave.','Fortune II. Excludes Silk Touch.','fortune')
module('silk','Toque suave','dig',1,4,0,'void_alloy minecraft:cobweb minecraft:amethyst_shard',
       '3...3/3...3/.3.3./.3.3./..3..','Exclui Fortuna e fundição.','Excludes Fortune and smelting.')
module('area','Área 3×3','classic',2,3,300,'interplanetary_alloy precision_rotor minecraft:dispenser',
       '...../.333./.333./.333./.....','Clique direito no bloco. FE por bloco.','Right click block. FE per block.')
module('area_wide','Área 5×5','advanced',3,4,480,'astral_alloy quantum_alloy precision_rotor',
       '33333/33333/33.33/33333/33333','Clique direito. Especiais também exigem modo de área.','Right click. Powered tools also need area mode.')
module('collect','Coleta','dig',1,2,40,'abyssal_alloy minecraft:hopper minecraft:chest',
       '3...3/.3.3./..3../3...3/33333','Recolhe drops do bloco. Excedente fica no chão.','Collects drops. Overflow stays on ground.')
module('smelt','Fundição','dig',1,3,200,'solar_alloy minecraft:blast_furnace thermal_cell',
       '.333./3...3/33333/3.3.3/33333','Funde drops por receita de forno. FE/unidade.','Smelts drops by furnace recipe. FE/item.')
module('magnet','Magnetismo','dig',1,4,50,'quantum_alloy minecraft:iron_block minecraft:lodestone',
       '3...3/3...3/3...3/3...3/.333.','Atrai até 8 itens num raio de 4 m. FE por pulso.','Pulls up to 8 items within 4 m. FE/pulse.')
module('filter','Filtro de área','dig',1,3,0,'interplanetary_alloy minecraft:comparator minecraft:paper',
       '33333/.333./..3../..3../..3..','Amostra de bloco na estação define inclusão ou exclusão.','Use a block sample at the station to allow or deny.')

SLOTS = {
    'all':('Equipamento','Equipment'), 'dig':('Mineração','Mining'), 'classic':('Mineração clássica','Classic mining'),
    'advanced':('Mineração astral ou superior','Astral mining or better'), 'lunar':('Peitoral lunar · Ad Astra','Lunar chest · Ad Astra'),
    'final':('Peitoral da Ascensão','Ascension chest'), 'helmet':('Capacete','Helmet'),
    'chestplate':('Peitoral','Chestplate'), 'leggings':('Calças','Leggings'), 'boots':('Botas','Boots'),
}


SIGNALS = ('79e6bf','67b9ff','ffa967','ce96ff','ffe08a')


def icon(entry):
    tier = entry['tier']
    signal = SIGNALS[tier-1]
    colors = list(map(rgb,('101724','29364a','657589',signal,'bacad8','f1ffff','132331')))
    pic = canvas()
    stamp(pic,2,2,['..44444444','.4522222242','442111111244','421666666612','221666666612',
                   '321666666612','321666666612','221666666612','421666666612','242111111242',
                   '.2222222221','..5.5.5.5.'],colors)
    stamp(pic,6,5,entry['glyph'].split('/'),colors)
    for i in range(tier):
        pic[3][4+i] = colors[3]
    return outline(pic,colors[0])


def jobs(job, assembly, fabricator):
    for entry in MODULES:
        tier = entry['tier']
        inputs = ([entry['previous']] if entry['previous'] else []) + entry['materials']
        job(fabricator if tier>=4 else assembly,entry['id'],1,40*tier,64*tier,*inputs)




def translations(text):
    for m in MODULES:
        name = m['id']
        text('item.ascensioncore.'+name,'Módulo · '+m['label'],name[7:].replace('_',' ').title()+' Module')
        text('mod.ascensioncore.name_'+name,m['label'],name[7:].replace('_',' ').title())
        text('mod.ascensioncore.'+name,m['pt'],m['en'])
    for name,labels in SLOTS.items():
        text('mod.ascensioncore.slot_'+name,*labels)
    for k,pt,en in [
        ('points','%s/%s pts · %s/%s FE','%s/%s pts · %s/%s FE'),
        ('base','Inquebrável de fábrica','Inherently unbreakable'),
        ('auto','Reparo natural · 240 FE/s','Natural repair · 240 FE/s'),
        ('install','Instalar','Install'),('remove','Retirar','Remove'),('toggle','Alternar','Toggle'),
        ('upgrade','Evoluir','Upgrade'),('charge','Carregar','Charge'),('filter','Filtro','Filter'),
        ('empty','Insira uma peça e um módulo','Insert equipment and a module'),
        ('input','Módulo, material de evolução ou bloco do filtro','Module, upgrade material or filter block'),
        ('output','Módulo recuperado','Recovered module'),('full','Retire o módulo da saída','Clear the output slot'),
        ('invalid','Peça ou módulo incompatível','Incompatible gear or module'),
        ('duplicate','Grupo ocupado ou efeito natural','Occupied group or natural effect'),
        ('limit','Pontos insuficientes','Insufficient points'),('conflict','Conflito de efeitos','Effect conflict'),
        ('energy','FE insuficiente na estação','Station needs more FE'),('ready','Serviço · %s FE','Service · %s FE'),
        ('next','Evoluir com %s · %s FE','Upgrade with %s · %s FE'),('none','Selecione um módulo instalado','Select an installed module'),
        ('active','Ligado','Enabled'),('disabled','Desligado','Disabled'),('allow','Incluir','Allow'),('deny','Excluir','Deny'),
        ('five','Modo 5×5','5×5 mode'),('three','Modo 3×3','3×3 mode'),('single','Modo simples','Single mode'),
        ('mode','Modo','Mode'),('help','Instalar · 1000 FE | Retirar e configurar · grátis','Install · 1000 FE | Remove and configure · free'),
        ('tool','%s · %s pt · %s FE','%s · %s pt · %s FE'),
        ('power','Estação · %s FE','Station · %s FE'),('shield','Escudo · %s/%s (recarga compartilhada)','Shield · %s/%s (shared recovery)'),
        ('off','Sem FE · funções energizadas suspensas','No FE · powered abilities suspended'),
        ('repair_hint','Inquebrável · remendo e durabilidade redundantes','Unbreakable · Mending and Unbreaking redundant'),
        ('safe_repair','Repare com a liga na bigorna. Não combine duas peças.','Repair with alloy in an anvil. Do not combine two pieces.'),
        ('locked','Dados de outra versão. Serviço bloqueado.','Unknown version. Service locked.'),
        ('sample','Insira o bloco como amostra','Insert a sample block'),
        ('effect','%s · %s pt · T%s','%s · %s pt · T%s'),
        ('preview','%s → %s pts','%s → %s pts'),
        ('full_cell','Carga completa','Fully charged'),
        ('wear','Desgaste · %s/%s','Wear · %s/%s'),
    ]:
        text('mod.ascensioncore.'+k,pt,en)
