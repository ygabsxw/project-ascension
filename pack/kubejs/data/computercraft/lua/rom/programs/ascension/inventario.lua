-- inventario [texto]: soma os itens dos baus ligados; o texto filtra por nome.
local base = require "ascension.base"

local filtro = (...) and table.concat({ ... }, " "):lower() or nil
local total, baus = {}, base.achar("inventory")

if #baus == 0 then
  print("Nenhum bau encontrado.")
  print("Encoste o computador ou use Wired Modem.")
  return
end

for _, nome in ipairs(baus) do
  for _, item in pairs(base.ler(nome, "list") or {}) do
    if not filtro or item.name:lower():find(filtro, 1, true) then
      total[item.name] = (total[item.name] or 0) + item.count
    end
  end
end

local ordem = {}
for nome in pairs(total) do ordem[#ordem + 1] = nome end
table.sort(ordem, function(a, b)
  if total[a] == total[b] then return a < b end
  return total[a] > total[b]
end)

print(("%d inventarios, %d tipos de item"):format(#baus, #ordem))
local linhas = {}
for _, nome in ipairs(ordem) do linhas[#linhas + 1] = ("%7d  %s"):format(total[nome], nome) end
if #linhas > 0 then textutils.pagedPrint(table.concat(linhas, "\n")) end
