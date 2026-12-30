-- reator [lado]: vigia a fissao do Mekanism pelo Logic Adapter, avisa e pode desligar.
-- E uma segunda protecao. Mantenha tambem o SCRAM por redstone do proprio adaptador.
local base = require "ascension.base"

local LIMITES = { dano = 1, refrigerante = 0.30, residuo = 0.85 }
local lado = ... or "back"
local reator = base.achar("fissionReactorLogicAdapter")[1]
if not reator then
  print("Nenhum Fission Reactor Logic Adapter ligado.")
  print("Ele precisa fazer parte do reator montado.")
  return
end

local function perigo(dano, refrigerante, residuo)
  if not (dano and refrigerante and residuo) then return "SEM LEITURA" end
  if dano >= LIMITES.dano then return "DANO NO NUCLEO" end
  if refrigerante < LIMITES.refrigerante then return "POUCO REFRIGERANTE" end
  if residuo > LIMITES.residuo then return "RESIDUO QUASE CHEIO" end
end

base.repetir(1, function()
  local ligado = base.ler(reator, "getStatus")
  local calor = base.ler(reator, "getTemperature")
  local dano = base.ler(reator, "getDamagePercent")
  local refrigerante = base.ler(reator, "getCoolantFilledPercentage")
  local residuo = base.ler(reator, "getWasteFilledPercentage")
  local motivo = perigo(dano, refrigerante, residuo)
  redstone.setOutput(lado, motivo ~= nil)
  if motivo and ligado then base.ler(reator, "scram") end
  base.mostrar(base.tela(), "REATOR DE FISSAO  (Q sai)", {
    "Estado: " .. (ligado == nil and "?" or ligado and "ligado" or "desligado"),
    ("Temperatura: %s K"):format(calor and base.curto(calor) or "?"),
    ("Dano: %s%%"):format(dano or "?"),
    "Refrigerante " .. base.barra(refrigerante, 12),
    "Residuo      " .. base.barra(residuo, 12),
    motivo and ("ALERTA: " .. motivo) or "Tudo dentro do limite.",
  })
end)
redstone.setOutput(lado, false)
