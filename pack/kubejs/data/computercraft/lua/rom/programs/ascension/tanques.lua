-- tanques: fluido e volume de cada tanque ligado.
local base = require "ascension.base"

base.repetir(2, function()
  local linhas = {}
  for _, nome in ipairs(base.achar("fluid_storage")) do
    linhas[#linhas + 1] = nome
    local vazio = true
    for i, tanque in pairs(base.ler(nome, "tanks") or {}) do
      if tanque.amount and tanque.amount > 0 then
        vazio = false
        local fluido = tostring(tanque.name):gsub("^[^:]+:", "")
        linhas[#linhas + 1] = ("  %d. %s: %.1f baldes"):format(i, fluido, tanque.amount / 1000)
      end
    end
    if vazio then linhas[#linhas + 1] = "  vazio" end
  end
  if #linhas == 0 then
    linhas = { "Nenhum tanque encontrado.", "Ligue um Wired Modem nele", "e clique para ativar." }
  end
  base.mostrar(base.tela(), "TANQUES  (Q sai)", linhas)
end)
