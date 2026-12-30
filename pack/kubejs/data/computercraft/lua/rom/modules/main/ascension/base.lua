-- Funcoes comuns da biblioteca cientifica do Project Ascension.
-- Textos sem acento: a fonte do computador nao segue UTF-8.
local base = {}

-- Chama um metodo sem derrubar o programa. Devolve nil quando o bloco nao responde.
function base.ler(nome, metodo, ...)
  local ok, valor = pcall(peripheral.call, nome, metodo, ...)
  if ok then return valor end
  return nil
end

-- Nomes de todos os perifericos de um tipo, em ordem.
function base.achar(tipo)
  local nomes = {}
  for _, nome in ipairs(peripheral.getNames()) do
    if peripheral.hasType(nome, tipo) then nomes[#nomes + 1] = nome end
  end
  table.sort(nomes)
  return nomes
end

-- 12500 -> "12.5k"
function base.curto(n)
  n = tonumber(n) or 0
  for _, faixa in ipairs({ { 1e12, "T" }, { 1e9, "G" }, { 1e6, "M" }, { 1e3, "k" } }) do
    if math.abs(n) >= faixa[1] then return ("%.1f%s"):format(n / faixa[1], faixa[2]) end
  end
  return ("%d"):format(math.floor(n + 0.5))
end

function base.barra(fracao, largura)
  fracao = math.max(0, math.min(1, tonumber(fracao) or 0))
  local cheio = math.floor(fracao * largura + 0.5)
  return "[" .. ("#"):rep(cheio) .. ("-"):rep(largura - cheio) .. "]"
end

-- Usa o monitor ligado, se houver; senao, a tela do computador.
function base.tela()
  local monitor = peripheral.find("monitor")
  if monitor then
    monitor.setTextScale(0.5)
    return monitor
  end
  return term.current()
end

-- Escreve uma lista de linhas, sem passar da altura da tela.
function base.mostrar(tela, titulo, linhas)
  local largura, altura = tela.getSize()
  tela.setBackgroundColor(colors.black)
  tela.clear()
  tela.setCursorPos(1, 1)
  tela.setTextColor(colors.yellow)
  tela.write(titulo:sub(1, largura))
  tela.setTextColor(colors.white)
  for i = 1, math.min(#linhas, altura - 1) do
    tela.setCursorPos(1, i + 1)
    tela.write(tostring(linhas[i]):sub(1, largura))
  end
end

-- Repete ler() a cada intervalo ate o jogador apertar Q.
function base.repetir(intervalo, ler)
  local relogio = os.startTimer(0)
  while true do
    local evento, valor = os.pullEvent()
    if evento == "timer" and valor == relogio then
      ler()
      relogio = os.startTimer(intervalo)
    elseif evento == "char" and valor:lower() == "q" then
      term.setCursorPos(1, select(2, term.getSize()))
      print("Encerrado.")
      return
    end
  end
end

return base
