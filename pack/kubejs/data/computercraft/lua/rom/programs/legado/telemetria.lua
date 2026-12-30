-- legado telemetria: primeiro a SIMULACAO (historia), depois dados reais deste computador.
local tela = require("legado.tela")
local u = tela.u

-- Dias 187 a 200 do Ano 61. Numeros da historia, sem relacao com o mundo do jogador.
local DIAS = {
  { 187, 100, 100, 41 }, { 188, 96, 88, 41 }, { 189, 90, 71, 40 }, { 190, 83, 60, 40 },
  { 191, 74, 48, 39 }, { 192, 61, 33, 39 }, { 193, 50, 24, 38 }, { 194, 39, 17, 38 },
  { 195, 28, 11, 37 }, { 196, 17, 7, 37 }, { 197, 9, 4, 37 }, { 198, 4, 2, 37 },
  { 199, 1, 1, 37 }, { 200, 0, 0, nil },
}

tela.titulo(u("TELEMETRIA HISTÓRICA"))
tela.cor(colors.orange)
print(u("SIMULAÇÃO NARRATIVA: não mede nada do seu mundo."))
tela.cor(colors.white)
print()
print(u("Dia  Usinas  Estoque  Nota"))
for _, d in ipairs(DIAS) do
  print(("%d  %3d%%    %3d%%     %s"):format(d[1], d[2], d[3], d[4] and d[4] .. " Hz" or "---"))
  sleep(0.05)
end
print()
tela.pausa()

print(u("Estações, dia 201:"))
for _, linha in ipairs({
  "Terra .......... sem resposta", "Lua ............ transmitindo", "Marte .......... transmitindo",
  "Vênus .......... intermitente", "Relé orbital ... automático",
}) do print("  " .. u(linha)) end
print()
tela.pausa()

tela.titulo("DADOS REAIS DESTE COMPUTADOR")
print(u("Número: ") .. os.getComputerID() .. (os.getComputerLabel() and "  Nome: " .. os.getComputerLabel() or ""))
print("Dia do mundo: " .. os.day() .. "  Hora: " .. textutils.formatTime(os.time(), true))
print(u("Espaço livre: ") .. math.floor(fs.getFreeSpace("/") / 1024) .. " KB")
local nomes = peripheral.getNames()
print(u("Periféricos: ") .. #nomes)
for _, nome in ipairs(nomes) do
  print("  " .. nome .. "  " .. table.concat({ peripheral.getType(nome) }, ", "))
end
