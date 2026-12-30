-- estoque <item> <minimo> [lado]: sinal de redstone quando a rede AE2 ou RS2 fica abaixo do minimo.
-- Precisa de ME Bridge ou RS Bridge (Advanced Peripherals) ligada a rede.
local base = require "ascension.base"

local item, minimo, lado = ...
minimo = tonumber(minimo)
lado = lado or "back"
if not item or not minimo then
  print("Uso: estoque <item> <minimo> [lado]")
  print("Ex.: estoque minecraft:iron_ingot 256 back")
  return
end

local ponte = base.achar("me_bridge")[1] or base.achar("rs_bridge")[1]
if not ponte then
  print("Nenhuma ME Bridge ou RS Bridge encontrada.")
  return
end

local function quantidade()
  local lista = base.ler(ponte, "getItems")
  if type(lista) ~= "table" then return nil end
  local soma = 0
  for _, entrada in pairs(lista) do
    if type(entrada) == "table" and entrada.name == item then
      soma = soma + (entrada.count or entrada.amount or 0)
    end
  end
  return soma
end

base.repetir(5, function()
  local n = quantidade()
  -- Sem resposta da rede, o sinal desliga: melhor parar do que produzir sem limite.
  local falta = n ~= nil and n < minimo
  redstone.setOutput(lado, falta)
  base.mostrar(term.current(), "ESTOQUE  (Q sai)", {
    item,
    n and ("Tem %s, minimo %s"):format(base.curto(n), base.curto(minimo)) or "A rede nao respondeu.",
    falta and ("PRODUZIR: sinal ligado em " .. lado) or ("Sinal desligado em " .. lado),
  })
end)
redstone.setOutput(lado, false)
