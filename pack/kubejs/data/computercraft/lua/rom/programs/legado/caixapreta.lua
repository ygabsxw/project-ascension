-- legado caixapreta [CODIGO]: toca um gravador. O trecho final pede o atraso dos relogios, citado em mais de um documento.
local tela = require("legado.tela")
local u = tela.u

local ATRASO = 11
local GRAVADORES = {
  ["ATL-042"] = {
    nome = "Nave 3, descida na Lua",
    { "00:00", "Separação normal. Quatro a bordo." },
    { "01:52", "Aviso de pressão no tanque 2." },
    { "02:10", "Mensagem da Terra. Rádio aberto, ninguém fala." },
    { "02:14", "Sobral: a gente pousa e organiza." },
    { "03:31", "Motor principal desligado. Descida em reserva." },
    { "03:58", "Contato com o solo. Todos respondem à chamada." },
    final = {
      "Sobral: gravador, anote. O abrigo aguenta doze.",
      "Somos dezenove. Vamos fazer aguentar dezenove.",
    },
  },
  ["ABY-034"] = {
    nome = "Submarino 7, permanência no fundo",
    { "Dia 190", "Ordem de subir recebida. Tripulação vota ficar." },
    { "Dia 193", "Lastro cheio, casco apoiado. Cabo do medidor firme." },
    { "Dia 197", "Motor desligado para não atrapalhar a leitura." },
    { "Dia 199", "O gráfico ficou reto. Ninguém comemora ainda." },
    final = {
      "Dia 200. O som parou e voltou, mais agudo, como corda afinada.",
      "Nadia: deu certo. Podem subir. Não havia mais ninguém no porto.",
    },
  },
  ["ATL-035"] = {
    nome = "Relé orbital, seis horas sem Terra",
    { "09:00", "Sinal da Terra some. A luz das cidades continua." },
    { "11:20", "Três relógios conferidos. Diferença crescente." },
    { "15:00", "Sinal volta no meio de uma frase." },
    final = {
      "Fita recuperada: o sinal que voltou respondia a uma pergunta",
      "que o operador só fez no dia seguinte.",
    },
  },
}

local codigo = tela.simples((...) or "")
if codigo == "" then
  tela.titulo("GRAVADORES")
  print(u("Digite o código do documento que fala do gravador."))
  codigo = tela.simples(tela.perguntar(u("Código:")))
end
local fita = GRAVADORES[codigo]
if not fita then
  printError(u("Nenhum gravador com esse código neste terminal."))
  return
end

tela.titulo("GRAVADOR " .. codigo)
print(u(fita.nome))
print()
for _, trecho in ipairs(fita) do
  tela.cor(colors.lightGray)
  write("[" .. trecho[1] .. "] ")
  tela.cor(colors.white)
  tela.ler(u(trecho[2]))
  sleep(0.6)
end
print()
local minutos = tonumber(tela.perguntar(u("Último trecho fora de tempo. Atraso em minutos:")))
if minutos ~= ATRASO then
  print(u("Ainda fora de tempo. O valor está em GEN-047 e ATL-035."))
  return
end
print()
for _, linha in ipairs(fita.final) do
  tela.ler(u(linha))
  sleep(0.6)
end
