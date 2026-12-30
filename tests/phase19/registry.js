// Somente no servidor descartável. Não distribuir em pack/kubejs.
ServerEvents.loaded(event => {
  let output = {}
  event.server.registryAccess().registries().forEach(entry => {
    let key = String(entry.key().location())
    if (['minecraft:block','minecraft:item','minecraft:fluid','minecraft:worldgen/biome','minecraft:dimension','minecraft:worldgen/structure','minecraft:worldgen/structure_set'].indexOf(key) < 0) return
    let ids = []
    entry.value().keySet().forEach(id => ids.push(String(id)))
    output[key] = ids.sort()
  })
  JsonIO.write('kubejs/f19_registry.json', output)
})

// Include block properties invisible to resource pack models, including generated variants.
ServerEvents.loaded(event => {
  event.server.registryAccess().registries().forEach(entry => {
    if (String(entry.key().location()) !== 'minecraft:block') return
    let blocks = entry.value()
    let states = {}
    let itemMapping = {}
    blocks.keySet().forEach(id => {
      let block = blocks.get(id)
      let fields = {}
      block.getStateDefinition().getProperties().forEach(prop => {
        let values = []
        prop.getPossibleValues().forEach(v => values.push(String(prop.getName(v))))
        fields[String(prop.getName())] = values
      })
      states[String(id)] = fields
      itemMapping[String(id)] = String(block.asItem().id)
    })
    JsonIO.write('kubejs/f19_states.json', states)
    JsonIO.write('kubejs/f19_items.json', itemMapping)
  })
})
