-- Tela e memoria dos programas do legado. Uso: local tela = require("legado.tela")
local tela = {}

local MEMORIA = "/.legado"

-- O terminal usa um byte por letra (Latin-1); os textos deste arquivo estao em UTF-8.
function tela.u(texto)
  texto = texto:gsub("\194([\128-\191])", "%1")
  return (texto:gsub("\195([\128-\191])", function(c) return string.char(c:byte() + 64) end))
end

function tela.cor(cor)
  if term.isColor() then term.setTextColor(cor) end
end

function tela.titulo(texto)
  term.clear()
  term.setCursorPos(1, 1)
  tela.cor(colors.yellow)
  print(texto)
  tela.cor(colors.gray)
  print(("-"):rep(math.min(term.getSize(), #texto + 4)))
  tela.cor(colors.white)
end

-- Quebra o texto em linhas da largura da tela e pausa quando a tela enche.
function tela.ler(texto)
  local largura, altura = term.getSize()
  local linhas = {}
  for paragrafo in (texto .. "\n"):gmatch("(.-)\n") do
    local linha = ""
    for palavra in paragrafo:gmatch("%S+") do
      if #linha + #palavra + 1 > largura then
        linhas[#linhas + 1] = linha
        linha = palavra
      else
        linha = linha == "" and palavra or linha .. " " .. palavra
      end
    end
    linhas[#linhas + 1] = linha
  end
  local usadas = 0
  for i, linha in ipairs(linhas) do
    print(linha)
    usadas = usadas + 1
    if usadas >= altura - 4 and i < #linhas then
      tela.pausa()
      usadas = 0
    end
  end
end

function tela.pausa()
  tela.cor(colors.gray)
  write(tela.u("[qualquer tecla continua]"))
  os.pullEvent("key")
  sleep(0.05) -- descarta a letra da mesma tecla antes do proximo read
  local _, y = term.getCursorPos()
  term.setCursorPos(1, y)
  term.clearLine()
  tela.cor(colors.white)
end

function tela.perguntar(texto)
  tela.cor(colors.lightBlue)
  write(texto .. " ")
  tela.cor(colors.white)
  return read()
end

-- Maiusculas, sem acento e com um espaco entre palavras.
local SEM_ACENTO = {
  [192] = "A", [193] = "A", [194] = "A", [195] = "A", [199] = "C", [201] = "E", [202] = "E",
  [205] = "I", [211] = "O", [212] = "O", [213] = "O", [218] = "U",
}
function tela.simples(texto)
  local saida = {}
  for i = 1, #texto do
    local b = texto:byte(i)
    if b >= 224 then b = b - 32 end
    saida[#saida + 1] = SEM_ACENTO[b] or string.char(b)
  end
  return (table.concat(saida):upper():gsub("[^%w%-]+", " "):gsub("^ +", ""):gsub(" +$", ""))
end

function tela.memoria()
  if fs.exists(MEMORIA) then
    local arquivo = fs.open(MEMORIA, "r")
    if arquivo then
      local dados = textutils.unserialize(arquivo.readAll() or "")
      arquivo.close()
      if type(dados) == "table" then return dados end
    end
  end
  return { lidos = {} }
end

-- Sem espaco em disco, o programa segue funcionando e so nao lembra o que foi lido.
function tela.guardar(dados)
  local arquivo = fs.open(MEMORIA, "w")
  if not arquivo then return false end
  local ok = pcall(arquivo.write, textutils.serialize(dados))
  arquivo.close()
  return ok
end

return tela
