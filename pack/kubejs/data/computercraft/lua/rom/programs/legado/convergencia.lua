-- legado convergencia: recebe a frase de sete palavras e abre a carta cifrada com ela.
local tela = require("legado.tela")
local dados = require("legado.dados")
local u = tela.u

local function selo(texto)
  local valor = 7
  for i = 1, #texto do valor = (valor * 131 + texto:byte(i)) % 1000003 end
  return valor
end

local function decifrar(chave)
  local semente = 7
  for i = 1, #chave do semente = (semente * 31 + chave:byte(i)) % 65521 end
  local saida = {}
  for i, b in ipairs(dados.carta) do
    semente = (semente * 75 + 74) % 65537
    saida[i] = string.char((b - semente) % 256)
  end
  return table.concat(saida)
end

local frase = tela.simples(table.concat({ ... }, " "))
if frase == "" then
  tela.titulo(u("CONVERGÊNCIA"))
  tela.ler(u("Sete casas, sete palavras, na ordem das fundações. Os fragmentos levam o número 061. A ordem está em NEX-045."))
  print()
  frase = tela.simples(tela.perguntar("Frase:"))
end

local palavras = {}
for palavra in frase:gmatch("%S+") do palavras[#palavras + 1] = palavra end
if selo(frase) ~= dados.selo then
  local certas = 0
  for i, esperado in ipairs(dados.selos) do
    if palavras[i] and selo(palavras[i]) == esperado then certas = certas + 1 end
  end
  print(u("A frase não fecha. Palavras no lugar certo: ") .. certas .. u(" de 7."))
  return
end

local memoria = tela.memoria()
memoria.convergencia = true
tela.guardar(memoria)
tela.titulo(u("CARTA SEM NÚMERO"))
tela.ler(decifrar(frase))
