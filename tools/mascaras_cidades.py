"""Gera a lista de ar coberto a partir dos NBT finais. Não inclui mobília, pisos ou plantas do molde."""
import json
from pathlib import Path

from nbt_lib import read_gzip_nbt
from structures_p12.cidades import BAIRROS
from apply_interior_air import comodos

ROOT = Path(__file__).resolve().parents[1]
SAIDA = ROOT / 'pack/kubejs/config/ascension_comodos.json'
IDS = ('residential_suburb', *BAIRROS)


def mascara(path):
    n = read_gzip_nbt(path)
    paleta = [p['Name'] for p in n['palette']]
    blocos = {tuple(b['pos']): paleta[b['state']] for b in n['blocks']}
    if not any(b.get('nbt', {}).get('name', '').endswith('/entrada') for b in n['blocks']):
        return {}
    # Aplicar a mesma definição de cômodo inclusive em biomas sem brotos.
    ar = {p for p, b in blocos.items() if b == 'minecraft:cave_air'} | comodos(blocos, n['size'])
    # Faixas de 8 x 8 para consultar só os setores que tocam o chunk.
    setores = {}
    for y, z, x in sorted((y, z, x) for x, y, z in ar):
        linhas = setores.setdefault(f'{x//8},{z//8}', [])
        if linhas and linhas[-1][:2] == [y,z] and linhas[-1][3] == x-1:
            linhas[-1][3] = x
        else:
            linhas.append([y,z,x,x])
    return {k: ''.join('%02x%02x%02x%02x' % tuple(l) for l in linhas) for k, linhas in setores.items()}


def gerar():
    dados = {}
    for sid in IDS:
        for p in sorted((ROOT/'pack/kubejs/data/ascension/structure').glob(sid+'_*.nbt')):
            if p.stem.endswith(('_alameda','_curta','_longa','_travessa')) or '_avenida_' in p.stem:
                continue
            if setores := mascara(p):
                dados[p.stem] = setores
    return json.dumps(dados, indent=2, sort_keys=True)+'\n'


if __name__ == '__main__':
    import sys
    texto = gerar()
    if '--check' in sys.argv:
        assert SAIDA.read_text(encoding='utf8') == texto, 'Regerar com tools/mascaras_cidades.py'
    else:
        SAIDA.write_text(texto, encoding='utf8', newline='\n')
    print(len(json.loads(texto)), 'peças com ar protegido,', len(texto), 'bytes')
