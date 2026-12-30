-- telemetria: dados reais do Sputnik (Create Cosmonautics).
local base = require "ascension.base"

local sonda = base.achar("sputnik")[1]
if not sonda then
  print("Nenhum Sputnik encontrado.")
  print("Encoste o computador nele ou use Wired Modem.")
  return
end

-- Transforma tabelas dentro de tabelas em linhas "a.b = valor".
local function achatar(prefixo, valor, linhas, nivel)
  if type(valor) == "table" and nivel < 4 then
    local chaves = {}
    for chave in pairs(valor) do chaves[#chaves + 1] = chave end
    table.sort(chaves, function(a, b) return tostring(a) < tostring(b) end)
    for _, chave in ipairs(chaves) do
      achatar(prefixo == "" and tostring(chave) or prefixo .. "." .. tostring(chave), valor[chave], linhas, nivel + 1)
    end
  elseif type(valor) == "number" then
    linhas[#linhas + 1] = ("%s = %.2f"):format(prefixo, valor)
  else
    linhas[#linhas + 1] = prefixo .. " = " .. tostring(valor)
  end
end

local paginas = { "getPhysics", "getDeepSpaceData", "getBiomeInfo" }
local vez = 0

base.repetir(3, function()
  local metodo = paginas[vez % #paginas + 1]
  vez = vez + 1
  local linhas = {}
  local dados = base.ler(sonda, metodo)
  if dados == nil then
    linhas[1] = "Sem resposta agora."
  else
    achatar("", dados, linhas, 0)
  end
  base.mostrar(base.tela(), metodo .. "  (Q sai)", linhas)
end)
