"""Afasta as construções naturais umas das outras, preservando a raridade.

    python tools/f19/spacing.py --write   recalcula alcances, grava pack/structures/spacing.json e os registros
    python tools/f19/spacing.py           confere se os arquivos do pack batem com o cálculo
    python tools/f19/spacing.py --aprender PASTA   relê o alcance e a altura das construções dos outros mods numa
                                          medição de tests/phase19/spacing.py (depois rode com --write)

O jogo sorteia cada conjunto sem olhar os outros, e uma exclusion_zone não sabe se o vizinho vai mesmo nascer.
Aqui a construção menor cede lugar: antes de nascer, o Lithostitched refaz o sorteio de cada construção maior nos
chunks em volta e confere o bioma dela. Três partes:

1. A peça inicial gira em torno de um encaixe central (start_jigsaw_name). Sem isso ela gira pelo canto e pode
   cair em qualquer um dos quatro lados, o que dobraria a distância necessária.
2. lithostitched/worldgen_modifier traz, para cada construção, as maiores que têm preferência e a distância.
   As construções dos outros mods que chegam à altura das nossas também cedem lugar: são muitas e as nossas são raras.
   Exceções, em que as nossas cedem ou nada muda: ver ACIMA, INTOCADOS e as fortalezas em anel.
3. Entre as nossas, quem cede ganha espaçamento menor, na medida do que perde, para a quantidade por área continuar igual.

As fichas e os geradores continuam declarando o espaçamento nominal. Este módulo é o único que escreve o final.
"""
import gzip, importlib.util, json, math, struct, sys, zlib
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import nbt_lib as N

DATA = ROOT / 'pack/kubejs/data/ascension'
TABELA = ROOT / 'pack/structures/spacing.json'
CENTRO = 'ascension:centro'
FOLGA = 8  # blocos livres entre duas construções, além das caixas
# Em órbita e na Lua o bioma é fixo (ad_astra:orbit e ad_astra:lunar_wastelands):
# um raio Euclidiano em chunks (18.5 ch = 296 blocos) evita aglomeração com custo mínimo no /locate.
# Vale só entre as nossas. Aplicar o mesmo raio aos conjuntos do Ad Astra (ad_astra:moon_dungeon,
# lunarian_village, lunar_tower) travava o jogo em "Saving worlds" (testes K2 a K4 do Dev Mine): não recolocar
# sem repetir esses testes. O moon_dungeon segue cedendo pela regra comum de terceiros(), só sem sobrepor.
AF_ESPACO = {'orbita': 18.5, 'lua': 18.5}
CHAO = 'lithostitched:'
USINA = 'abandoned_nuclear_plant'
MONTAGEM_FIXA = {USINA, 'field_lab'}  # um elemento por pool de ligação: o alcance medido é o real
NETHER = {'nether_wastes', 'soul_sand_valley', 'crimson_forest', 'warped_forest', 'basalt_deltas'}
END = {'the_end', 'end_highlands', 'end_midlands', 'end_barrens', 'small_end_islands'}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    compacto = path.parent.name == 'worldgen_modifier'  # dezenas de vizinhas por arquivo: com recuo passam de 10 MB
    path.write_text(json.dumps(obj, indent=None if compacto else 2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')


# ---------------------------------------------------------------- encaixe central
def _typed(r, t):
    """Lê NBT guardando os tipos, para regravar sem perder nada."""
    if t == N.TAG_COMPOUND:
        out = {}
        while (ct := r.read(1)[0]) != N.TAG_END:
            nome = r.read_str()
            out[nome] = _typed(r, ct)
        return N.NbtTag(t, out)
    if t == N.TAG_LIST:
        et, n = struct.unpack('>bi', r.read(5))
        return N.NbtTag(t, [_typed(r, et) for _ in range(n)], et)
    return N.NbtTag(t, r.read_payload(t))


def _estado(p):
    props = p.get('Properties')
    return p['Name'] + ('[' + ','.join(f'{k}={v}' for k, v in sorted(props.items())) + ']' if props else '')


def centralizar(path):
    """Troca um bloco comum da coluna central por um encaixe que volta a ser o mesmo bloco ao nascer."""
    nbt = N.read_gzip_nbt(path)
    pal = nbt['palette']
    for b in nbt['blocks']:
        if b.get('nbt', {}).get('name') == CENTRO:
            return False
    sx, _, sz = nbt['size']
    cx, cz = (sx - 1) / 2, (sz - 1) / 2
    melhor = None
    for i, b in enumerate(nbt['blocks']):
        nome = pal[b['state']]['Name']
        x, y, z = b['pos']
        d = max(abs(x - cx), abs(z - cz))
        if d > 4 or 'nbt' in b or nome in ('minecraft:jigsaw', 'minecraft:air', 'minecraft:cave_air', 'minecraft:water', 'minecraft:lava'):
            continue
        nota = (d > 1, not nome.startswith('minecraft:'), bool(pal[b['state']].get('Properties')), d, y)
        if melhor is None or nota < melhor[0]:
            melhor = (nota, i)
    if melhor is None:
        raise ValueError(f'{path.name}: sem bloco comum perto do centro')
    r = N._Reader(gzip.decompress(path.read_bytes()))
    r.read(1); r.read_str()
    raiz = _typed(r, N.TAG_COMPOUND)
    paleta, bloco = raiz.value['palette'].value, raiz.value['blocks'].value[melhor[1]]
    final = _estado(pal[nbt['blocks'][melhor[1]]['state']])
    alvo = {'Name': 'minecraft:jigsaw', 'Properties': {'orientation': 'up_north'}}
    if alvo in pal:
        indice = pal.index(alvo)
    else:
        indice = len(paleta)
        paleta.append(N.nbt_compound({'Name': N.nbt_string(alvo['Name']),
                                      'Properties': N.nbt_compound({'orientation': N.nbt_string('up_north')})}))
    bloco.value['state'] = N.nbt_int(indice)
    bloco.value['nbt'] = N.nbt_compound({k: N.nbt_string(v) for k, v in dict(
        id='minecraft:jigsaw', pool='minecraft:empty', name=CENTRO, target='minecraft:empty', final_state=final, joint='aligned').items()})
    novo = path.with_suffix('.tmp')  # troca de uma vez: um corte no meio não deixa a peça pela metade
    N.write_gzip_nbt(novo, raiz)
    novo.replace(path)
    return True


def iniciais(slug, spec):
    pool = read(DATA / f"worldgen/template_pool/{spec['start_pool'].split(':')[1]}.json")
    return [e['element']['location'] for e in pool['elements']]


# ---------------------------------------------------------------- alcance
def medir(slug, spec):
    """(alcance horizontal em blocos a partir do encaixe, altura do encaixe na peça inicial)."""
    from structures_p12 import jigsaw_preview as P
    alcance, altura = 0, set()
    for loc in iniciais(slug, spec):
        t = P.load_template(loc)
        (x, y, z), (sx, _, sz) = t['centro'], t['size']
        altura.add(y)
        alcance = max(alcance, x, z, sx - 1 - x, sz - 1 - z)
    from structures_p12.talude import RAIO_OBRA
    limite = RAIO_OBRA.get(slug, spec['max_distance_from_center'])
    pecas = 0
    for seed in range(40):
        m = P.assemble('ascension:' + slug, seed, spec=spec, blocks_too=False)
        pecas = max(pecas, len(m['boxes']))
        ax, az = m['centro']
        # O talude passa do raio da obra, mas só corta terreno: não reserva área na grade.
        alcance = max(alcance, *(max(ax - b[0], b[3] - ax, az - b[2], b[5] - az)
                                 for p, b in zip(m['pieces'], m['boxes']) if '/talude' not in p[0] and ':talude_' not in p[0]))
        if len(m['boxes']) == 1 and seed > 7:  # peça única: as rotações não mudam o alcance
            break
    # Nas vilas as escolhas do último lote têm dimensões idênticas e o
    # pivô fica no meio exato da rua. A caixa é invariante sob rotação.
    if slug in ('p19_city_rescue_hq', 'p19_city_sports_ground', 'p19_city_mangrove_clinic'):
        assert alcance == limite
    elif pecas > 5 and slug not in MONTAGEM_FIXA:  # montagem variada: vale o limite do próprio jogo
        assert alcance <= limite, (slug, alcance, limite)
        alcance = limite + 4
    return alcance, sorted(altura)


# ---------------------------------------------------------------- plano
def dimensoes(biomas):
    out = set()
    for b in biomas:
        ns, nome = b.split(':')
        if ns == 'ad_astra':
            out.add('orbita' if nome == 'orbit' else 'lua' if nome.startswith('lunar') else 'marte' if nome.startswith('martian')
                    else 'mercurio' if nome.startswith('mercury') else 'glacio' if nome.startswith('glacio') else 'venus')
        elif ns in ('adastraplanets', 'aether', 'deep_aether', 'rocketnautics'):
            out.add(ns.replace('deep_', ''))
        else:
            out.add('nether' if nome in NETHER else 'end' if nome in END else 'terra')
    return out


# Alcance, espaçamento nominal, separação e zona de vilas antes dos bairros.
ANTES = {
    'residential_suburb': (27, 66, 28, 5),
    'abandoned_hospital': (30, 74, 32, 5),
    'shopping_arcade': (31, 72, 32, 5),
    'metro_station_ruin': (32, 70, 30, 5),
    'p19_city_rescue_hq': (34, 64, 32, 8),
    'p19_city_sports_ground': (29, 96, 48, 8),
    'p19_city_mangrove_clinic': (27, 48, 24, 8),
}


# 01c3322 mediu 16/30 no subúrbio: a vantagem prevista por subir na ordem de
# preferência não se confirmou. Estas cidades conservam o sorteio da base,
# com o quadrado de 7 das vilas mais a distância radial de 8.
GRADE_DA_BASE = ('residential_suburb', 'abandoned_hospital', 'shopping_arcade', 'metro_station_ruin')


def plano(nominal, tabela):
    """Compare cada vizinha com a configuração anterior ao primeiro bairro.
    Mantenha o sorteio quando a perda acumulada prevista não passar de 5%.
    A ordem por alcance garante que cada compensação já vale para as menores.
    """
    base, raios = dict(nominal), dict(tabela['alcance'])
    mudou = set()
    for k, (r, s, sep, zona) in ANTES.items():
        if k not in base or raios[k][0] <= r:
            continue
        spec, conjunto, biomas = base[k]
        antiga = dict(conjunto['placement'], spacing=s, separation=sep,
                      exclusion_zone=dict(other_set='minecraft:villages', chunk_count=zona))
        base[k] = spec, dict(conjunto, placement=antiga), biomas
        raios[k] = [r, [0]]
        mudou.add(k)
    grades = _plano(base, dict(tabela, alcance=raios), {})
    return _plano(nominal, tabela, grades, mudou)


def _plano(nominal, tabela, grades, mudou=()):
    alcance, dims = tabela['alcance'], {k: dimensoes(v[2]) for k, v in nominal.items()}
    ordem = sorted(nominal, key=lambda k: (-alcance[k][0], k))
    out = {}
    for i, k in enumerate(ordem):
        p, cede, perda = nominal[k][1]['placement'], [], 0.0
        espaco_dim = next((d for d in ('orbita', 'lua') if d in dims[k]), None)
        if espaco_dim:
            r_espaco = AF_ESPACO[espaco_dim]
            for j in ordem[:i]:
                if espaco_dim not in dims[j]:
                    continue
                cede.append((j, r_espaco, 'euclid'))
                perda += math.pi * r_espaco ** 2 / out[j]['spacing'] ** 2
            fator = math.exp(-perda / 2)
            minimo = max(math.ceil(r_espaco) + 1, (2 * alcance[k][0] + FOLGA) // 16 + 1)
            s = max(minimo + 4, round(p['spacing'] * fator))
            out[k] = dict(spacing=s, separation=min(s - 2, max(minimo, round(p['separation'] * fator))), cede=cede, perda=round(perda, 3))
            continue
        for j in ordem[:i]:
            if not dims[k] & dims[j]:
                continue
            r = (alcance[k][0] + alcance[j][0] + FOLGA) // 16
            # O centro de dados cruzou o hospital a quatro chunks mesmo com
            # raio cinco. Reserve o sorteio inteiro, inclusive em borda de bioma.
            if (k, j) == ('abandoned_data_center', HOSPITAL):
                cede.append((j, (alcance[k][0] + CAMPUS + 8) // 16, 'reserva'))
            else:
                cede.append((j, r, NOSSA))
            comum = len(nominal[k][2] & nominal[j][2]) / len(nominal[k][2])
            livre = 1 - math.pi * nominal[j][1]['placement'].get('exclusion_zone', {'chunk_count': 0})['chunk_count'] ** 2 / VILAS['spacing'] ** 2
            perda += comum * livre * (2 * r + 1) ** 2 / out[j]['spacing'] ** 2
        for t, v in tabela.get('acima', {}).items():
            degrau = nivel(tabela, k)
            if dims[k] & set(v['dims']) and v['alcance'][degrau]:
                r, caverna = (alcance[k][0] + v['alcance'][degrau]) // 16, v['slug'] in CAVERNAS
                leitura = CAVERNA if caverna else None
                if k == HOSPITAL and v['slug'] == 'ocean_trench':
                    # OceanTrenchStructure.getGenerateYHeight = -16. No litoral,
                    # Y da superfície - 30 lia acima da fenda. Consultar o bioma
                    # profundo no centro de cada chunk candidato sem carregar chunks.
                    leitura = (0, -80, 8, 8)
                    r = (CAMPUS + v['alcance'][degrau] + 8) // 16
                cede.append((v['slug'], r, leitura))
                # As cavernas vêm em grupos dentro do bioma delas: vale a parte medida. A fortaleza sai em qualquer bioma do Nether.
                perda += v['perda'] if caverna else (2 * r + 1) ** 2 / v['placement']['spacing'] ** 2
        fator = math.exp(-perda / 2)
        minimo = (2 * alcance[k][0] + FOLGA) // 16 + 1
        s = max(minimo + 2, round(p['spacing'] * fator))
        separacao = min(s - 1, max(minimo, round(p['separation'] * fator)))
        if k in grades:
            original = grades[k]
            razao = math.exp(original['perda'] - perda)
            if k in mudou:
                antes = ANTES[k][3]
                depois = p['exclusion_zone']['chunk_count']
                razao *= (VILAS['spacing']**2 - math.pi * depois**2) / (VILAS['spacing']**2 - math.pi * antes**2)
            if k in GRADE_DA_BASE or k not in mudou and .951 <= razao <= 1.049:
                s, separacao = original['spacing'], original['separation']
            else:
                alvo = original['spacing'] * math.sqrt(razao)
                # Em prados o subúrbio, shopping, hospital e metrô disputam os
                # mesmos biomas. Um chunk adicional reduz a pressão sobre terceiros.
                reserva = int(k in mudou and k in ('abandoned_hospital', 'shopping_arcade', 'metro_station_ruin'))
                s = max(minimo + 2, round(alvo) + reserva)
                separacao = min(s-1, max(minimo, round(original['separation'] * s / original['spacing'])))
            # 25b9a91: 11/14 estações. 52 -> 49 dá margem de 12,6% nos
            # candidatos, sem diminuir a separação mínima ou a proteção de vilas.
            if k == 'metro_station_ruin' and k in mudou:
                s = 49
            assert minimo <= separacao < s
        out[k] = dict(spacing=s, separation=separacao, cede=cede, perda=round(perda, 3))
    return out


def terreno_usina(spec, alturas):
    """O Y do GenerationStub é a superfície + start_height + Y do encaixe."""
    if spec.get('project_start_to_heightmap') != 'WORLD_SURFACE_WG' or len(alturas) != 1:
        raise ValueError('Usina: revisar a referência vertical do filtro')
    base = spec['start_height']['absolute'] + alturas[0]
    def altura(tipo, minimo, maximo):
        return dict(type=CHAO + 'height_filter', range_type=tipo, heightmap='OCEAN_FLOOR_WG',
                    permitted_range=dict(min_inclusive=minimo, max_inclusive=maximo))

    # Profundidade no centro (superfície menos fundo), inclusive lagos acima do mar.
    # Só o núcleo precisa de um patamar. As alas têm suas próprias cotas.
    # Quatro sondas curtas evitam uma quebra abrupta através do prédio central.
    penhasco = altura('heightmap_relative', base - 32, base + 32)
    return [altura('heightmap_relative', base, base + 2)] + [
        dict(type=CHAO + 'offset', offset=[x, 0, z], condition=penhasco)
        for x, z in ((24, 0), (-24, 0), (0, 24), (0, -24))]


def terreno_bairro(slug, spec, alturas):
    """Sonda a soleira lateral nas quatro rotações possíveis da avenida.

    A posição do stub é a superfície no pivô. O jigsaw da rua também usa
    WORLD_SURFACE_WG, inclusive sobre a água. Não comparar com o leito.
    """
    if (spec.get('project_start_to_heightmap') != 'WORLD_SURFACE_WG'
            or spec['start_height'] != {'absolute': 0} or alturas != [0]):
        raise ValueError(f'{slug}: revisar a origem das sondas de encosta')
    def sonda(x, z, minimo, maximo, mapa='WORLD_SURFACE_WG', tipo='heightmap_relative'):
        altura = dict(type=CHAO + 'height_filter', range_type=tipo, heightmap=mapa,
                      permitted_range=dict(min_inclusive=minimo, max_inclusive=maximo))
        return dict(type=CHAO + 'offset', offset=[x, 0, z], condition=altura)

    # A sonda recebe Y do pivô menos a altura local: o limite negativo
    # controla a subida. Manter veto a quebras laterais de -25 e +29.
    limites = {
        'metro_station_ruin': ((-28,24), (-22,18), (-28,24)),
        'residential_suburb': ((-20,20), (-14,14), (-21,21)),
        'abandoned_hospital': ((-18,18), (-12,12), (-19,19)),
        'p19_city_mangrove_clinic': ((-7,7),)*3,
    }.get(slug, ((-18,18), (-11,11), (-19,19)))
    # O terreno pode despencar só na junção de uma peça. Amostrar o
    # encaixe do pai, não o centro do lote. As duas travessas do subúrbio
    # ficam em X ±30, começam em Z 6 e têm ramais em X ±4, Z 28.
    soleiras = {
        'metro_station_ruin': [(38,4)],  # bicicletas
        'residential_suburb': [(26,34), (34,34), (-26,34)],
        'abandoned_hospital': [(18,4)],  # campanha
    }
    regras = [sonda(x,z,52,320,tipo='absolute') for x,z in rotacoes(soleiras.get(slug, ()))]
    if slug == 'metro_station_ruin':
        regras.append(sonda(0,0,-2,2,'OCEAN_FLOOR_WG'))
    for (u,v), faixa in zip(((40,0),(16,16),(40,24),(40,-24)), (*limites,limites[2]), strict=True):
        regras.extend(sonda(x,z,*faixa) for x,z in rotacoes([(u,v)]))
    return regras


def rotacoes(pontos):
    for x, z in pontos:
        for _ in range(4):
            yield x, z
            x, z = -z, x


# Vértices das alas da ilha e flancos do domo, incluindo a transição do
# beard_thin. Offsets em blocos a partir do pivô, nas quatro orientações.
SONDAS = {
    'genesis_island_complex': [(0, 0), *rotacoes([(96, 0), (44, 20), (44, -20)])],
    'mars_biosphere': [(0, 0), *rotacoes([(28, 0), (28, 28), (36, 20), (36, -20)])],
}
QUEDA = {'genesis_island_complex': 16, 'mars_biosphere': 14}
SUBIDA = {'genesis_island_complex': 32, 'mars_biosphere': 16}


def terreno_piloto(slug, spec, alturas):
    """O Lithostitched testa Y da origem menos altura do chão na sonda."""
    if (spec.get('project_start_to_heightmap') != 'WORLD_SURFACE_WG'
            or spec['start_height'] != {'absolute': 0} or alturas != [0]
            or spec['terrain_adaptation'] != 'beard_thin'):
        raise ValueError(f'{slug}: revisar as sondas de encosta')
    def sonda(x, z, subida=SUBIDA[slug], queda=QUEDA[slug]):
        altura = dict(type=CHAO + 'height_filter', range_type='heightmap_relative',
                      heightmap='OCEAN_FLOOR_WG',
                      permitted_range=dict(min_inclusive=-subida, max_inclusive=queda))
        return dict(type=CHAO + 'offset', offset=[x, 0, z], condition=altura)

    regras = [sonda(x, z) for x, z in SONDAS[slug]]
    if slug == 'genesis_island_complex':
        # Uma elevação isolada pode passar. Recusar se os dois flancos
        # da mesma ala subirem mais de 16, ou se a ilha inteira estiver
        # em rampa (uma ponta cai >10 e a oposta sobe >10).
        for (x, z), (a, b), (c, d) in zip(rotacoes([(96, 0)]), rotacoes([(44, 20)]),
                                            rotacoes([(44, -20)]), strict=True):
            regras.append(dict(type=CHAO + 'any_of', conditions=[
                sonda(x, z, queda=10), sonda(-x, -z, subida=10)]))
            regras.append(dict(type=CHAO + 'any_of', conditions=[
                sonda(a, b, subida=16), sonda(c, d, subida=16)]))
    return regras


def sem(vizinhas, zona):
    """Condição: nenhuma das vizinhas [(slug, raio em chunks, regra)] nasce dentro do raio.

    regra diz como ler o bioma da vizinha: (deslocamento horizontal, vertical, alcance e passo da malha), None se nasce em qualquer um ou 'reserva' para guardar o sorteio bruto.
    """
    perto = []
    for j, r, leitura in vizinhas:
        sorteio = lambda ate: dict(type=CHAO + 'sample_density', density_function='ascension:espaco/' + j, max_inclusive=ate)
        if leitura == 'euclid':
            perto.append(sorteio(r))
            continue
        aqui = [sorteio(.01)]
        if leitura and leitura != 'reserva':  # o sorteio diz o chunk; o bioma da vizinha diz se ela nasce mesmo ali
            lado, y, malha, passo = leitura
            em = dict(type=CHAO + 'in_biome', biomes='#ascension:' + (f'cavernas/{j}' if j in CAVERNAS else f'has_structure/{j}'))
            aqui.append(dict(type=CHAO + 'offset', offset=[lado, y, lado], condition=dict(
                type=CHAO + 'grid', radius=malha, distance_between_points=passo, condition=em, allowed_count=dict(min_inclusive=1, max_inclusive=999))))
        if leitura != 'reserva' and zona.get(j):  # e, se houver uma vila sorteada mais perto que isto, ela não nasce
            aqui.insert(1, dict(type=CHAO + 'sample_density', density_function='ascension:espaco/vilas', min_inclusive=zona[j]))
        aqui = dict(type=CHAO + 'all_of', conditions=aqui) if len(aqui) > 1 else aqui[0]
        r, grade = max(r, 1), lambda raio, passo, cond: dict(type=CHAO + 'grid', radius=16 * raio, distance_between_points=16 * passo,
                                                             condition=cond, allowed_count=dict(min_inclusive=1, max_inclusive=9999))
        # Cada sorteio lido custa: a primeira conta descarta quase tudo, a malha larga acha o canto e só ali se olha chunk a chunk.
        busca = grade(1, 1, aqui)
        if r > 1:
            busca = grade(r - 1, 2, dict(type=CHAO + 'all_of', conditions=[sorteio(1.42), busca]))
        perto.append(dict(type=CHAO + 'all_of', conditions=[sorteio(round(r * 2 ** .5 + .01, 2)), busca]))
    return dict(type=CHAO + 'not', condition=dict(type=CHAO + 'any_of', conditions=perto))


def sorteio_de(placement):
    """O mesmo sorteio do random_spread, como distância em chunks até o ponto sorteado mais próximo."""
    s, e = placement['spacing'], placement['separation']
    return dict(type=CHAO + 'shift', input=dict(type=CHAO + 'cellular', grid_dimensions=dict(horizontal=s), jitter=round((s - e - .5) / s, 6),
                                                return_type='distance_1', salt=placement['salt']),
                shift_x='ascension:espaco/chunk_x', shift_y=0.0, shift_z='ascension:espaco/chunk_z')


# (deslocamento horizontal, vertical, alcance e passo da malha). Lê acima do chão, onde não há bioma de caverna. As nossas
# nascem com o centro no canto do chunk; o ponto dos outros mods varia dentro do chunk e pode estar no fundo.
HOSPITAL, CAMPUS = 'abandoned_hospital', 80  # max_distance_from_center, inclui os taludes
PIXIE = 'iceandfire:pixie_village'
NOSSA, OUTRO, CAVERNA = (-8, 64, 4, 4), (0, 160, 16, 8), (0, -30, 8, 8)
VILAS = dict(spacing=34, separation=8, salt=10387312)  # minecraft:villages, como no jogo


def zonas(nominal):
    # GRADE_DA_BASE usa o quadrado de 7 mais a distância radial de 8.
    # Vizinhas consultam a mesma distância radial na função de densidade.
    return {k: (8 if k in GRADE_DA_BASE else v[1]['placement']['exclusion_zone']['chunk_count']) + .01
            for k, v in nominal.items() if 'exclusion_zone' in v[1]['placement']}


def saidas(nominal, tabela, modificadores):
    """Arquivos finais de worldgen. modificadores: condições que a construção já tinha, por slug."""
    alcance, p, files = tabela['alcance'], plano(nominal, tabela), {}
    df = DATA / 'worldgen/density_function/espaco'
    for eixo in 'xz':  # coordenada do chunk menos a do bloco: leva a conta para a escala em que o jogo sorteia
        eix = dict(type=CHAO + 'axis', axis=eixo)
        files[df / 'vilas.json'] = sorteio_de(VILAS)
        files[df / f'chunk_{eixo}.json'] = dict(type='minecraft:add', argument1=dict(type=CHAO + 'floor', argument=dict(
            type='minecraft:mul', argument1=eix, argument2=0.0625)), argument2=dict(type='minecraft:mul', argument1=eix, argument2=-1.0))
    for k, (spec, conj, _) in nominal.items():
        spec, conj = dict(spec), json.loads(json.dumps(conj))
        if 'project_start_to_heightmap' not in spec:  # sem superfície, o encaixe é quem fica na altura pedida
            ys = alcance[k][1]
            if ys[-1] - ys[0] > 2:  # as variantes dividem a mesma altura pedida; 2 blocos não se notam no vazio
                raise ValueError(f'{k}: variantes com encaixe em alturas diferentes {ys}')
            spec['start_height'] = {'absolute': spec['start_height']['absolute'] + ys[0]}
        spec['start_jigsaw_name'] = CENTRO
        if k in ANTES:
            # Colocar os moldes depois da vegetação do chunk: o ar explícito
            # limpa as copas. A gravidade da rua usa o mapa WORLD_SURFACE_WG
            # da geração, que não é atualizado durante a decoração.
            spec['step'] = 'top_layer_modification'
        files[DATA / f'worldgen/structure/{k}.json'] = spec
        pl = conj['placement']
        pl.update(spacing=p[k]['spacing'], separation=p[k]['separation'])
        files[DATA / f'worldgen/structure_set/{k}.json'] = conj
        files[df / f'{k}.json'] = sorteio_de(pl)
        regras = modificadores.get(k, []) + ([dict(type=CHAO + 'offset', offset=[8, 0, 8], condition=sem(p[k]['cede'], zonas(nominal)))] if p[k]['cede'] else [])
        if k == USINA:
            regras.extend(terreno_usina(spec, alcance[k][1]))
        elif k in ANTES:
            if k in GRADE_DA_BASE:
                regras.append(dict(type=CHAO + 'sample_density', density_function='ascension:espaco/vilas',
                                   min_inclusive=zonas(nominal)[k]))
            regras.extend(terreno_bairro(k, spec, alcance[k][1]))
        if k in SONDAS:
            regras.extend(terreno_piloto(k, spec, alcance[k][1]))
        if regras:
            files[DATA / f'lithostitched/worldgen_modifier/{k}.json'] = dict(
                type=CHAO + 'set_structure_spawn_condition', structures='ascension:' + k, append=True,
                spawn_condition=dict(type=CHAO + 'all_of', conditions=regras))
    return files, p


# ---------------------------------------------------------------- outros mods
NIVEIS = (-999, 0, 15, 30, 45, 57)  # alturas em que se mede o alcance: só conta o que chega à base das nossas
# O Lithostitched embrulha a construção que cede. Estes mods testam o tipo dela e perderiam o acabamento do terreno (YUNG),
# a progressão (Twilight Forest) ou a restrição de dimensão (Ice and Fire). Só o covil de gelo tem guarda equivalente abaixo.
INTOCADOS = ('betterfortresses:', 'betterstrongholds:', 'twilightforest:', 'iceandfire:ice_dragon_')
# Estas têm preferência sobre as nossas: a fortaleza do Nether e as cavernas que formam os biomas do Alex's Caves.
CAVERNAS = {'dino_bowl': 'primordial_caves', 'ferrocave': 'magnetic_caves', 'acid_pit': 'toxic_caves', 'cake_cave': 'candy_cavity',
            'ocean_trench': 'abyssal_chasm', 'forlorn_canyon': 'forlorn_hollows'}
# Elas nunca cedem: em teste, a caverna cedia ao sorteio de uma construção nossa que não nascia ali, e o bioma ficava vazio.
ACIMA = ('betterfortresses:fortress', *('alexscaves:' + k for k in CAVERNAS))
RARO = .02  # parte mínima de um conjunto que cruzava as nossas para ele passar a ceder
DIMENSAO = {'minecraft:overworld': 'terra', 'minecraft:the_nether': 'nether'}


def nivel(tabela, slug):
    """Degrau de NIVEIS da base mais baixa já medida da construção."""
    base = tabela.get('altura', {}).get(slug, [40])[0]
    return max(i for i, n in enumerate(NIVEIS) if n <= base or i == 0)


def aprender(pasta):
    """Guarda na tabela o que a medição diz dos outros mods: alcance por altura, dimensões e as que têm preferência."""
    conj, mede, cruzou, quantos = read(pasta / 'conjuntos.json')['conjuntos'], {}, Counter(), Counter()
    medidor = importlib.util.spec_from_file_location('medidor', ROOT / 'tests/phase19/spacing.py')
    medidor.loader.exec_module(pares := importlib.util.module_from_spec(medidor))
    for f in sorted(pasta.glob('[0-9]*.json')):
        for chave, d in read(f).items():
            dim = chave.split(' ', 1)[1]
            quantos.update(s[0] for s in d['starts'])
            for par in pares.pares(d['starts']):
                fora = [s[0] for s in par if not s[0].startswith('ascension:')]
                if len(fora) == 1:
                    cruzou.update(fora)
            for nome, cx, cz, caixas in d['starts']:
                x, z = cx * 16, cz * 16
                m = mede.setdefault(nome, dict(alcance=[0] * len(NIVEIS), base=999, dims=set(), onde=[]))
                m['dims'].add(dim)
                m['onde'].append((f.stem + chave, dim, cx, cz))
                for b in caixas:
                    r = max(x - b[0], b[3] - x, z - b[2], b[5] - z)
                    m['base'] = min(m['base'], b[1])
                    m['alcance'] = [max(a, r) if b[4] >= n else a for a, n in zip(m['alcance'], NIVEIS)]
    nossas = {k[10:]: m for k, m in mede.items() if k.startswith('ascension:')}
    dims = set().union(*(m['dims'] for m in nossas.values()))
    tabela = read(TABELA)
    tabela['altura'] = {k: [m['base'], sorted(m['dims'])] for k, m in sorted(nossas.items())}
    # Quando uma variante do conjunto cede, o jogo tenta outra do mesmo conjunto: todas precisam da regra, mesmo as nunca vistas.
    outros = {}
    for nome, c in sorted(conj.items()):
        membros = [e['structure'] for e in c['structures']]
        vistos = [mede[m] for m in membros if m in mede and mede[m]['dims'] & dims]
        # Em anéis o número é fixo por mundo, e perder uma faria falta. Quem quase nunca cruza as nossas não precisa ceder.
        if nome.startswith('ascension:') or not vistos or c['placement']['type'] == 'minecraft:concentric_rings' \
                or sum(cruzou[m] for m in membros) < RARO * sum(quantos[m] for m in membros):
            continue
        geral = dict(alcance=[max(v) for v in zip(*(m['alcance'] for m in vistos))], dims=set().union(*(m['dims'] for m in vistos)))
        for t in membros if any(cruzou[m] for m in membros) else ():
            if not t.startswith(INTOCADOS) and t not in ACIMA:
                m = mede.get(t, geral)
                outros[t] = dict(alcance=m['alcance'], dims=sorted(m['dims'] & dims), **({'vilas': True} if nome == 'minecraft:villages' else {}))
    tabela['terceiros'] = dict(sorted(outros.items()))
    tabela['acima'] = {}
    for t in ACIMA:
        if t not in mede:
            continue
        c = next(c['placement'] for c in conj.values() if [e['structure'] for e in c['structures']] == [t])
        onde, alvo = {}, DIMENSAO[next(iter(mede[t]['dims'] & set(DIMENSAO)))]
        for s, d, x, z in mede[t]['onde']:
            onde.setdefault((s, d), []).append((x, z))
        perto = total = 0  # parte das nossas que tinha esta por perto
        for k, m in nossas.items():
            r = (tabela['alcance'][k][0] + mede[t]['alcance'][nivel(tabela, k)]) // 16
            for s, d, x, z in m['onde']:
                if DIMENSAO.get(d) == alvo and (s, d) in onde and mede[t]['alcance'][nivel(tabela, k)]:
                    total += 1
                    perto += any(max(abs(x - a), abs(z - b)) <= r for a, b in onde[s, d])
        tabela['acima'][t] = dict(slug=t.split(':')[1], dims=[alvo], alcance=mede[t]['alcance'],
                                  perda=round(-math.log(1 - perto / total), 3) if perto else 0,
                                  placement={k: c[k] for k in ('spacing', 'separation', 'salt')})
    save(TABELA, tabela)
    print(len(tabela['altura']), 'nossas,', len(outros), 'de outros mods que cedem; acima:', {k: v['perda'] for k, v in tabela['acima'].items()})


# Grupos de superfície que escapam à amostra de aprender(). Raio em blocos a partir
# da origem do chunk (inclui o deslocamento interno). Limites de projeto, não o tamanho do único bloco que
# DragonRoostPiece anuncia antes de postProcess. Incluir todas as variantes do set.
PROTECAO = {
    16: ('apotheosis:tower_leaf', 'apotheosis:tower_main', 'apotheosis:tower_sand', 'apotheosis:tower_spruce'),
    24: ('iceandfire:cyclops_cave', 'iceandfire:hydra_cave', 'iceandfire:graveyard'),
    40: ('iceandfire:fire_dragon_roost', 'iceandfire:lightning_dragon_roost', 'iceandfire:ice_dragon_roost',
         'iceandfire:pixie_village'),
    48: ('iceandfire:gorgon_temple', 'iceandfire:mausoleum', 'unusual_prehistory:abandoned_lab',
         'minecolonies:ship', 'cataclysm:desert_temple', 'cataclysm:desert_site', 'cataclysm:desert_occupied_village'),
    64: ('alexscaves:volcano', 'jurassicreborn:visitor_centre', 'jurassicreborn:desert_digsite'),
    86: tuple('repurposed_structures:mineshaft_' + t for t in
              ('birch', 'dark_forest', 'desert', 'icy', 'jungle', 'savanna', 'stone', 'swamp', 'taiga')),
    104: ('cataclysm:cursed_pyramid', 'ars_additions:arcane_library'),
    128: ('cataclysm:sunken_city',
          'dungeons_arise_seven_seas:unicorn_galleon', 'dungeons_arise_seven_seas:pirate_junk',
          'dungeons_arise_seven_seas:small_yacht', 'dungeons_arise_seven_seas:victory_frigate',
          'dungeons_arise_seven_seas:corsair_corvette'),
}
GELO = 'iceandfire:ice_dragon_roost'

# Nascem em cima das construções grandes (usina: docs/teste-geracao-resultado-3.md; o fóssil também cruzou um
# bairro do subúrbio; o de penhasco entra por ser da mesma família). Cedem às de alcance >= GRANDE: ceder a todas
# as nossas deixaria a torre com 6% da frequência, e o fóssil, que é alvo de missão, com 19%. Assim ficam com
# pelo menos 63% e 67% (sem contar biomas) e as nossas não mudam.
GRANDE = 64
CEDEM_AS_GRANDES = {'ars_additions:nexus_tower': 32,
            'unusual_prehistory:plains_fossil': 24, 'unusual_prehistory:cliff_fossil': 24}

# A torre de piromante caía sobre o bunker e cede só a ele: raio de 5 chunks, até uns 10% menos torres. Achar a torre é missão.
TORRE = 'irons_spellbooks:pyromancer_tower'

# (altura máxima da peça, alcance horizontal máximo) não dominados dos
# 35 inícios arquivados em espaco-depois, lista do Overworld. O ponto mais
# alto de uma mina raramente está na sua extremidade. Savana sem amostra.
GALERIAS = {
    'birch': [(46, 26), (43, 35), (42, 68), (38, 79), (32, 80), (27, 84)],
    'dark_forest': [(32, 55), (25, 57), (20, 64), (19, 75), (16, 81)],
    'desert': [(54, 36), (51, 39), (50, 52), (48, 71), (42, 74), (41, 79), (33, 85)],
    'icy': [(58, 20), (54, 40), (51, 44), (50, 63), (49, 74), (42, 80), (30, 82)],
    'jungle': [(54, 37), (52, 52), (49, 57), (48, 63), (47, 67), (46, 72), (37, 74), (35, 83), (26, 85)],
    'stone': [(105, 33), (101, 62), (96, 72), (92, 77), (85, 82), (51, 85)],
    'swamp': [(42, 20), (38, 34), (37, 38), (33, 60), (27, 71), (21, 83), (15, 84)],
    'taiga': [(60, 45), (55, 46), (52, 71), (47, 79), (43, 84)],
}
MINA = 'repurposed_structures:mineshaft_'


def protegidos(tabela):
    """Complementa a amostra sem perder alcance ou dimensões já medidos."""
    outros = dict(tabela.get('terceiros', {}))
    for raio, nomes in PROTECAO.items():
        for t in nomes:
            anterior = outros.get(t, {})
            alcance = anterior.get('alcance', [0] * len(NIVEIS))
            outros[t] = dict(alcance=[max(raio, a) for a in alcance],
                             dims=sorted(set(anterior.get('dims', ())) | {'minecraft:overworld'}))
    return outros


def terceiros(tabela, nominal):
    """Arquivos que fazem os outros mods ceder lugar, com uma tag opcional por grupo (o mod pode faltar num perfil)."""
    grupos, files, zona = {}, {}, zonas(nominal)
    for t, v in tabela.get('acima', {}).items():
        files[DATA / f"worldgen/density_function/espaco/{v['slug']}.json"] = sorteio_de(v['placement'])
        if v['slug'] in CAVERNAS:
            files[DATA / f"tags/worldgen/biome/cavernas/{v['slug']}.json"] = dict(
                replace=False, values=[dict(id='alexscaves:' + CAVERNAS[v['slug']], required=False)])
    grandes = [k for k in sorted(nominal) if tabela['alcance'][k][0] >= GRANDE]
    # Cedem só a parte das nossas: tipo: (alcance, a quais).
    so_a = {t: (raio, grandes) for t, raio in CEDEM_AS_GRANDES.items()} \
        | {TORRE: (48, ['industrial_bunker'])}
    pontuais = {t: dict(alcance=[raio] * len(NIVEIS), dims=['minecraft:overworld']) for t, (raio, _) in so_a.items()}
    for t, v in (protegidos(tabela) | pontuais).items():
        perto = []
        for j in so_a[t][1] if t in so_a else sorted(nominal):
            alc = v['alcance'][nivel(tabela, j)]
            if t.startswith(MINA) and (pontos := GALERIAS.get(t.removeprefix(MINA))):
                base = tabela['altura'].get(j, [40])[0]
                medido = tabela.get('terceiros', {}).get(t, {}).get('alcance', [0] * len(NIVEIS))
                alc = max((a for y, a in pontos if y >= base), default=0)
                alc = max(alc, medido[nivel(tabela, j)])
            r = (alc + tabela['alcance'][j][0] + 1) // 16
            if (t, j) == (PIXIE, HOSPITAL):
                r = (alc + CAMPUS + 8) // 16
            # Das vilas, a exclusion_zone das nossas já cuida; se a vila também cedesse, sumiriam as duas.
            if alc and set(tabela['altura'].get(j, (0, v['dims']))[1]) & set(v['dims']) and not (v.get('vilas') and zona.get(j, 0) >= r):
                perto.append((j, r))
        if perto:
            grupos.setdefault((t == GELO, tuple(perto)), []).append(t)
    for (gelo, perto), nomes in sorted(grupos.items()):
        nome = f'outros_{zlib.crc32(repr((gelo, perto)).encode()):08x}'
        # O ponto delas pode estar no fundo: lê o bioma bem acima, onde vale o da superfície.
        if PIXIE in nomes and len(nomes) != 1:
            raise ValueError('A reserva do hospital deve ficar isolada para pixie_village')
        regra = sem([(j, r, 'reserva' if PIXIE in nomes and j == HOSPITAL else OUTRO)
                     for j, r in perto], zona)
        if gelo:
            # O wrapper esconde o tipo de StructureManagerMixin do Ice and Fire.
            # Repor a proibição no End (inclusive os biomas frios dos outros mods).
            fim = ['#minecraft:is_end', 'nullscape:crystal_peaks', 'nullscape:shadowlands', 'nullscape:void_barrens',
                   'biomesoplenty:end_corruption', 'biomesoplenty:end_reef', 'biomesoplenty:end_wilds']
            files[DATA / 'tags/worldgen/biome/espaco/fim.json'] = dict(
                replace=False, values=[fim[0]] + [dict(id=b, required=False) for b in fim[1:]])
            no_fim = dict(type=CHAO + 'in_biome', biomes='#ascension:espaco/fim')
            regra = dict(type=CHAO + 'all_of', conditions=[dict(type=CHAO + 'not', condition=no_fim), regra])
        files[DATA / f'tags/worldgen/structure/cede_lugar/{nome}.json'] = dict(replace=False, values=[dict(id=t, required=False) for t in sorted(nomes)])
        files[DATA / f'lithostitched/worldgen_modifier/{nome}.json'] = dict(
            type=CHAO + 'set_structure_spawn_condition', structures='#ascension:cede_lugar/' + nome, append=True, spawn_condition=regra)
    return files


# ---------------------------------------------------------------- fontes
def antigas():
    """Nominais das construções das fases 6 a 17, guardados na tabela pelo gerador."""
    out = {}
    for k, v in read(TABELA)['antigas'].items():
        spec = read(DATA / f'worldgen/structure/{k}.json')
        spec.pop('start_jigsaw_name', None)
        spec['start_height'] = {'absolute': v['start_y']}
        tag = read(DATA / f'tags/worldgen/biome/has_structure/{k}.json')['values']
        out[k] = (spec, dict(structures=[dict(structure='ascension:' + k, weight=1)], placement=v['placement']),
                  {b if isinstance(b, str) else b['id'] for b in tag})
    return out


def registrar_antigas():
    """Chamado pelo gerador logo depois de escrever os registros nominais, e na primeira vez."""
    velha = read(TABELA) if TABELA.exists() else dict(antigas={}, alcance={})
    for f in sorted((DATA / 'worldgen/structure').glob('*.json')):
        spec = read(f)
        if f.stem.startswith('p19_') or spec.get('start_jigsaw_name') == CENTRO:
            continue
        velha['antigas'][f.stem] = dict(start_y=spec['start_height']['absolute'], placement=read(DATA / f'worldgen/structure_set/{f.name}')['placement'])
    save(TABELA, velha)


def tamanho(path):
    # Os NBT do gerador começam por DataVersion e size. Outros formatos usam o leitor geral.
    with gzip.open(path, 'rb') as f:
        cab = f.read(45)
    if cab[21:33] == b'\x09\x00\x04size\x03\x00\x00\x00\x03':
        return list(struct.unpack('>iii', cab[33:45]))
    return N.read_gzip_nbt(path)['size']


def tudo(write=False, medir_nbts=True, somente=None):
    """Registros finais das construções naturais. Com write, recentra as peças e mede os alcances antes."""
    from f19 import catalog
    nominal, mods = {}, {}
    for f in sorted((ROOT / 'pack/structures/f19').glob('*.json')):
        m = catalog.read(f)
        if m['kind'] != 'natural':
            continue
        m['size'] = tamanho(DATA / f'structure/{f.stem}.nbt')
        arq = catalog.registration(m)
        g = lambda pasta: arq[DATA / f'{pasta}/{f.stem}.json']
        nominal[f.stem] = (g('worldgen/structure'), g('worldgen/structure_set'), set(m['biomes']))
        extra = arq.get(DATA / f'lithostitched/worldgen_modifier/{f.stem}.json')
        if extra:
            mods[f.stem] = extra['spawn_condition']['conditions']
    if write:
        registrar_antigas()
    nominal.update(antigas())
    tabela = read(TABELA)
    if write and medir_nbts:
        from structures_p12 import jigsaw_preview
        pecas = sorted({DATA / f"structure/{loc.split(':')[1]}.nbt" for k, v in nominal.items() if somente is None or k in somente for loc in iniciais(k, v[0])})
        if somente is not None:
            n = sum(map(centralizar, pecas))
            for k in sorted(somente & nominal.keys()):
                tabela['alcance'][k] = list(medir(k, nominal[k][0]))
        else:
            with ProcessPoolExecutor(6) as ex:
                n = sum(ex.map(centralizar, pecas))
                ks = sorted(nominal)
                tabela['alcance'] = dict(zip(ks, map(list, ex.map(medir, ks, [nominal[k][0] for k in ks]))))
        jigsaw_preview._cache.clear()
        print(n, 'peças centralizadas')
    files, p = saidas(nominal, tabela, mods)
    files |= terceiros(tabela, nominal)
    if write:
        tabela['final'] = {k: dict(nominal=nominal[k][1]['placement']['spacing'], **{c: v[c] for c in ('spacing', 'separation', 'perda')},
                                   cede=len(v['cede'])) for k, v in sorted(p.items())}
        save(TABELA, tabela)
    return files


def aplicar(write=False, medir_nbts=True, somente=None):
    files = tudo(write, medir_nbts=medir_nbts, somente=somente)
    for path, obj in files.items():
        if write:
            save(path, obj)
        elif not path.exists() or read(path) != obj:
            raise SystemExit(f'registro divergente: {path.relative_to(ROOT)}')
    pastas = ('tags/worldgen/biome/espaco', 'worldgen/density_function/espaco', 'lithostitched/worldgen_modifier', 'tags/worldgen/structure/cede_lugar', 'tags/worldgen/biome/cavernas')
    if write:  # os grupos dos outros mods mudam de nome com a medição
        for d in pastas:
            for f in (DATA / d).glob('outros_*.json'):
                if f not in files:
                    f.unlink()
    sobra = [f.name for d in pastas
             for f in (DATA / d).glob('*.json') if f not in files]
    if sobra:
        raise SystemExit(f'arquivos sem dono: {sobra}')
    print(len(files), 'registros de espaçamento')


if __name__ == '__main__':
    if '--aprender' in sys.argv:
        aprender(Path(sys.argv[sys.argv.index('--aprender') + 1]))
        raise SystemExit
    aplicar('--write' in sys.argv, medir_nbts='--sem-medir' not in sys.argv)
