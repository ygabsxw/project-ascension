// Somente no servidor descartável (startup_scripts, teste092b.py): registra cada bloco escrito pelo
// editor de bairro. Só script de inicialização pode trocar um valor de global. Não faz parte do pack.
const medOriginal = global.ascensionEditorBairro
global.ascensionEditorBairro = (chunk, fonte) => {
  var escrever = medOriginal(chunk, fonte)
  if (!escrever) return escrever
  return (pos, estado) => {
    var antes = String(chunk.getBlockState(pos))
    var r = escrever(pos, estado)
    if (r) console.info('MED_ESCRITA ' + pos.getX() + ' ' + pos.getY() + ' ' + pos.getZ() + ' ' + String(estado) + ' ANTES ' + antes)
    return r
  }
}

