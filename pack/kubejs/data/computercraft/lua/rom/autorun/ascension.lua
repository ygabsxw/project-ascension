-- Project Ascension: deixa os programas de /rom/programs/ascension acessiveis pelo nome.
local pasta = "/rom/programs/ascension"
if fs.isDir(pasta) and not shell.path():find(pasta, 1, true) then
  shell.setPath(shell.path() .. ":" .. pasta)
end
