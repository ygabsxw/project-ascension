-- energia: carga e saldo de cada bateria ligada ao computador.
local base = require "ascension.base"

local anterior = {}

base.repetir(2, function()
  local linhas, total, maximo = {}, 0, 0
  for _, nome in ipairs(base.achar("energy_storage")) do
    local carga = base.ler(nome, "getEnergy")
    local limite = base.ler(nome, "getEnergyCapacity")
    if carga and limite and limite > 0 then
      total, maximo = total + carga, maximo + limite
      -- Diferenca entre leituras (2 s = 40 ticks). E o saldo, nao a producao.
      local saldo = anterior[nome] and (carga - anterior[nome]) / 40 or 0
      anterior[nome] = carga
      linhas[#linhas + 1] = nome
      linhas[#linhas + 1] = ("%s %3d%% %s FE %+d/t"):format(
        base.barra(carga / limite, 12), math.floor(carga / limite * 100), base.curto(carga), math.floor(saldo))
    end
  end
  if #linhas == 0 then
    linhas = { "Nenhuma bateria encontrada.", "Encoste o computador nela", "ou use Wired Modem e cabo." }
  else
    table.insert(linhas, 1, ("Total: %s de %s FE"):format(base.curto(total), base.curto(maximo)))
  end
  base.mostrar(base.tela(), "ENERGIA  (Q sai)", linhas)
end)
