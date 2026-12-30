-- painel: resumo da base (energia, tanques e baus) em um monitor.
local base = require "ascension.base"

base.repetir(5, function()
  local energia, limite, fluido, itens = 0, 0, 0, 0
  local baterias, tanques, baus = base.achar("energy_storage"), base.achar("fluid_storage"), base.achar("inventory")
  for _, nome in ipairs(baterias) do
    energia = energia + (base.ler(nome, "getEnergy") or 0)
    limite = limite + (base.ler(nome, "getEnergyCapacity") or 0)
  end
  for _, nome in ipairs(tanques) do
    for _, tanque in pairs(base.ler(nome, "tanks") or {}) do fluido = fluido + (tanque.amount or 0) end
  end
  for _, nome in ipairs(baus) do
    for _, item in pairs(base.ler(nome, "list") or {}) do itens = itens + item.count end
  end
  base.mostrar(base.tela(), "PAINEL DA BASE  (Q sai)", {
    textutils.formatTime(os.time(), true) .. "  dia " .. os.day(),
    "",
    ("Energia: %s FE em %d"):format(base.curto(energia), #baterias),
    limite > 0 and base.barra(energia / limite, 20) or "sem bateria ligada",
    ("Fluidos: %s baldes em %d"):format(base.curto(fluido / 1000), #tanques),
    ("Itens: %s em %d"):format(base.curto(itens), #baus),
  })
end)
