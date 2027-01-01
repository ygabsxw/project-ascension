// Somente no servidor descartável (teste092b.py): fluidos das tags do Cosmonautics e blocos com
// tag de tronco/folha. Não faz parte do pack.
function medLaco(lista) {
  var saida = []
  for (const item of lista) { saida.push(item) }
  return saida.join(',')
}

ServerEvents.loaded(event => {
  var reg = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries')
  var id = Java.loadClass('net.minecraft.resources.ResourceLocation')
  var lista = reg.FLUID.holders().toList(), i, tags, nome
  var combustivel = [], oxidante = [], parecidos = []
  for (i = 0; i < lista.size(); i++) {
    tags = String(lista.get(i).tags().toList())
    nome = String(lista.get(i).key().location())
    if (tags.indexOf('rocketnautics:rocket_fuel]') >= 0) combustivel.push(nome)
    if (tags.indexOf('rocketnautics:oxidizer]') >= 0) oxidante.push(nome)
    if (/fuel|oxygen|kerosene|diesel|gasoline/.test(nome)) parecidos.push(nome)
  }
  console.info('MED_FUEL ' + combustivel.sort().join(' '))
  console.info('MED_OXID ' + oxidante.sort().join(' '))
  console.info('MED_PARECIDOS ' + parecidos.sort().join(' '))
  var pedidos = ['ad_astra:fuel', 'ad_astra:cryo_fuel', 'oritech:still_fuel', 'modern_industrialization:boosted_diesel',
    'pneumaticcraft:kerosene', 'tfmg:kerosene', 'tfmg:gasoline', 'tfmg:diesel',
    'ad_astra:oxygen', 'mekanism:oxygen', 'modern_industrialization:oxygen']
  var existe = []
  for (i = 0; i < pedidos.length; i++) existe.push(pedidos[i] + '=' + reg.FLUID.containsKey(id.parse(pedidos[i])))
  console.info('MED_EXISTE ' + existe.join(' '))
  console.info('MED_LACO_FOR_CONST ' + medLaco(['a', 'b', 'c']))
  var blocos = reg.BLOCK.holders().toList(), vegetais = []
  for (i = 0; i < blocos.size(); i++) {
    tags = String(blocos.get(i).tags().toList())
    if (tags.indexOf('minecraft:leaves]') >= 0) vegetais.push('F=' + blocos.get(i).key().location())
    if (tags.indexOf('minecraft:logs]') >= 0) vegetais.push('T=' + blocos.get(i).key().location())
  }
  console.info('MED_VEGETAIS ' + vegetais.join(' '))
})
