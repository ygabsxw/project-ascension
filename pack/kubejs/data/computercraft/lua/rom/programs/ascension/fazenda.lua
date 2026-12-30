-- fazenda <comprimento> <largura>: turtle que colhe o que esta maduro e replanta.
-- Comeca um bloco acima da plantacao, num canto, olhando para o comprimento; a largura segue para a direita.
-- Atras do ponto inicial pode haver um bau para a colheita.
if not turtle then
  print("Este programa so roda em uma turtle.")
  return
end

local comprimento, largura = tonumber((...)), tonumber((select(2, ...)))
if not comprimento or not largura or comprimento < 1 or largura < 1 then
  print("Uso: fazenda <comprimento> <largura>")
  return
end

-- Idade madura e item que replanta cada cultivo.
local CULTIVOS = {
  ["minecraft:wheat"] = { 7, "minecraft:wheat_seeds" },
  ["minecraft:carrots"] = { 7, "minecraft:carrot" },
  ["minecraft:potatoes"] = { 7, "minecraft:potato" },
  ["minecraft:beetroots"] = { 3, "minecraft:beetroot_seeds" },
}

local necessario = comprimento * largura + comprimento + largura
local combustivel = turtle.getFuelLevel()
if combustivel ~= "unlimited" and combustivel < necessario then
  print(("Falta combustivel: tem %d, precisa de %d."):format(combustivel, necessario))
  print("Coloque carvao e rode: refuel all")
  return
end

local function escolher(item)
  for vaga = 1, 16 do
    local pilha = turtle.getItemDetail(vaga)
    if pilha and pilha.name == item then
      turtle.select(vaga)
      return true
    end
  end
  return false
end

local colhidos = 0
local function cuidar()
  local ok, bloco = turtle.inspectDown()
  local cultivo = ok and CULTIVOS[bloco.name]
  if cultivo and bloco.state.age == cultivo[1] and turtle.digDown() then
    colhidos = colhidos + 1
    turtle.suckDown()
    if escolher(cultivo[2]) then turtle.placeDown() end
  end
end

local function andar(passos)
  for _ = 1, passos do
    local tentativas = 0
    while not turtle.forward() do
      tentativas = tentativas + 1
      if tentativas > 20 then error("Caminho bloqueado. Tire o bloco da frente.", 0) end
      sleep(0.5)
    end
  end
end

for coluna = 1, largura do
  cuidar()
  for _ = 2, comprimento do
    andar(1)
    cuidar()
  end
  if coluna < largura then
    local virar = coluna % 2 == 1 and turtle.turnRight or turtle.turnLeft
    virar()
    andar(1)
    virar()
  end
end

-- Volta ao canto inicial e fica de frente para o bau.
if largura % 2 == 1 then
  turtle.turnLeft()
  turtle.turnLeft()
  andar(comprimento - 1)
end
turtle.turnRight()
andar(largura - 1)
turtle.turnLeft()

local frente = peripheral.wrap("front")
if frente and peripheral.hasType("front", "inventory") then
  for vaga = 1, 16 do
    local pilha = turtle.getItemDetail(vaga)
    -- As vagas 1 a 4 ficam com a turtle: sao as mudas da proxima rodada.
    if pilha and vaga > 4 then
      turtle.select(vaga)
      turtle.drop()
    end
  end
end
turtle.select(1)
turtle.turnLeft()
turtle.turnLeft()
print(("Colhi e replantei %d plantas."):format(colhidos))
