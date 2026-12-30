-- legado: entrada dos terminais do Projeto Ascension. Tudo roda neste computador, sem rede.
local tela = require("legado.tela")
local u = tela.u

local PARTES = {
  { "arquivo", "Documentos pelo código" },
  { "telemetria", "Últimos dias (simulação) e dados deste computador" },
  { "caixapreta", "Gravadores de voo e de mergulho" },
  { "convergencia", "Frase das sete casas" },
}

local pedido = ...
local resto = { select(2, ...) }

local function abrir(nome, ...)
  return shell.run("/rom/programs/legado/" .. nome .. ".lua", ...)
end

for _, parte in ipairs(PARTES) do
  if pedido == parte[1] then return abrir(parte[1], table.unpack(resto)) end
end
if pedido then
  printError(u("Uso: legado [arquivo|telemetria|caixapreta|convergencia]"))
  return
end

while true do
  tela.titulo("LEGADO - terminal local")
  for i, parte in ipairs(PARTES) do print(i .. "  " .. u(parte[2])) end
  print("0  Sair")
  print()
  local n = tonumber(tela.perguntar(u("Opção:")))
  if n == 0 then return end
  if n and PARTES[n] then
    abrir(PARTES[n][1])
    tela.pausa()
  end
end
