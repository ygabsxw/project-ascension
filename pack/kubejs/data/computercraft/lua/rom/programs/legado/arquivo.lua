-- legado arquivo [CODIGO]: le um documento pelo codigo escrito na capa ou citado em outra pista.
local tela = require("legado.tela")
local dados = require("legado.dados")
local u = tela.u

local memoria = tela.memoria()

local function mostrar(codigo)
  local doc = dados.docs[codigo]
  if not doc then
    printError(u("Sem registro com esse código. O formato é GEN-012."))
    return
  end
  tela.titulo(codigo .. "  " .. doc.titulo)
  tela.cor(colors.lightGray)
  print(doc.autor .. " - " .. doc.data)
  tela.cor(colors.white)
  print()
  tela.ler(doc.texto)
  memoria.lidos[codigo] = true
  tela.guardar(memoria)
end

local pedido = ...
if pedido then
  mostrar(tela.simples(pedido))
  return
end

tela.titulo("ARQUIVO LOCAL")
local lidos, total = 0, #dados.ordem
for _, org in ipairs(dados.orgs) do
  local achados, quantos = {}, 0
  for _, codigo in ipairs(dados.ordem) do
    if dados.docs[codigo].org == org.id then
      quantos = quantos + 1
      if memoria.lidos[codigo] then achados[#achados + 1] = codigo:sub(5) end
    end
  end
  lidos = lidos + #achados
  tela.cor(colors.yellow)
  write(org.id .. " ")
  tela.cor(colors.white)
  print(org.nome .. " " .. #achados .. "/" .. quantos .. (#achados > 0 and ": " .. table.concat(achados, " ") or ""))
end
print()
print(u("Lidos neste computador: ") .. lidos .. " de " .. total)
local codigo = tela.perguntar(u("Código (vazio sai):"))
if codigo ~= "" then mostrar(tela.simples(codigo)) end
