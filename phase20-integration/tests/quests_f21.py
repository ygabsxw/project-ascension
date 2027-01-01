"""Verify F21 against an unmodified campaign and the committed V3 chapter IDs."""
import argparse
import csv
import graphlib
import json
from pathlib import Path
import re

phase = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--pack', type=Path, default=phase.parent / 'pack')
args = parser.parse_args()
folder = Path('config/ftbquests/quests')
base = args.pack / folder
own = phase / 'overlay' / folder / 'chapters'
ids = re.compile(r'^\s+id: "([0-9A-F]{16})"', re.M)
graph, used = {}, set()
assert 'default_consume_items: false' in (base/'data.snbt').read_text()
assert 'id: "113CF6BCDD285672"' in (base/'chapter_groups.snbt').read_text()

# Read only quest-level headers and dependencies in the campaign's canonical FTB layout.
for chapter in sorted((base/'chapters').glob('*.snbt')):
    raw = chapter.read_text()
    used.update(ids.findall(raw))
    # Quest links also have IDs at the same indentation, but are not quests.
    section = raw.split('\n\tquests: [', 1)[1].split('\n\t]', 1)[0]
    blocks = re.split(r'^\t\t\{\n', section, flags=re.M)[1:]
    assert blocks, chapter
    for block in blocks:
        qid = re.search(r'^\t\t\tid: "(\w+)"', block, re.M)[1]
        deps = re.search(r'^\t\t\tdependencies: \[(.*?)\]', block, re.M | re.S)
        assert qid not in graph
        graph[qid] = re.findall(r'[A-F0-9]{16}', deps[1]) if deps else []
base_count = len(graph)


def decode(text):
    """Parse the generator's SNBT subset, not arbitrary FTB or world data."""
    text = re.sub(r'(?m)(^\s*|[{,] )(\w+): ', r'\1"\2": ', text)
    text = re.sub(r'(?m)(^\s*"\w+": -?[0-9.]+)[Ld]$', r'\1', text)
    text = re.sub(r'(?<=[\]"0-9}e])\n(?=\s*["{])', ',\n', text)
    return json.loads(text)


with (phase / 'docs/F21_QUESTS.csv').open() as stream:
    rows = {row['quest_id']: row for row in csv.DictReader(stream)}
registered = {f'ascensioncore:{p.stem}' for p in
              (phase.parent/'ascension-core/build/generated/assets/ascensioncore/models/item').glob('*.json')}
registered.update(('create:sturdy_sheet', 'rocketnautics:titanium_alloy'))
# Snapshot of all V3 chapter, quest, task and reward IDs from 0905644.
# This commit is not in main's history. Never derive the fixture from the current overlay.
with Path(__file__).with_name('quests_v3.csv').open() as stream:
    legacy = {row['quest']: row for row in csv.DictReader(stream)}
assert len(legacy) == 77
previous = {row[k] for row in legacy.values() for k in ('chapter', 'quest', 'task', 'reward')}
targets, interactions = {}, 0
for chapter in sorted(own.glob('ascensioncore_*.snbt')):
    data = decode(chapter.read_text())
    assert data['filename'] == chapter.stem and data['group'] == '113CF6BCDD285672'
    fresh = ids.findall(chapter.read_text())
    assert len(fresh) == len(set(fresh)) and not used.intersection(fresh)
    used.update(fresh)
    for quest in data['quests']:
        qid = quest['id']
        row = rows.pop(qid)
        assert quest['optional'] and qid not in graph
        graph[qid] = quest['dependencies']
        assert ' | '.join(graph[qid]) == row['dependencias']
        assert len(quest['rewards']) == 1
        reward = quest['rewards'][0]
        assert reward['type'] == 'xp' and reward['xp'] == 25
        item, *extra = quest['tasks']
        assert item['type'] == 'item'
        primary, *alt = row['posse'].split(' | ')
        assert primary in registered
        if qid == '6A5FAF1D69F49518':
            assert primary == 'ascensioncore:ancestral_shard' and alt == ['minecraft:brewing_stand']
            assert item['item'] == {'count': 1, 'id': 'ftbfiltersystem:smart_filter', 'components': {
                'ftbfiltersystem:filter': 'or(item(ascensioncore:ancestral_shard) item(minecraft:brewing_stand))'}}
        else:
            assert not alt and item['item'] == {'count': 1, 'id': primary}
        assert item.get('count', 1) == int(row['quantidade'])
        assert len(extra) == int(bool(row['interacao_bloco']))
        for action in extra:
            assert action['type'] == 'interaction' and action['interaction_type'] == 'block'
            assert action['to_interact'] == row['interacao_bloco'] in registered
            interactions += 1
        if qid in legacy:
            old = legacy.pop(qid)
            assert data['id'] == old['chapter'] and reward['id'] == old['reward']
            assert item['id'] == old['task'] and primary == old['item']
            assert not extra and set(item) == {'id', 'type', 'item'}
        targets[primary.split(':')[1]] = qid
assert not rows and not legacy and len(previous) == 236 and interactions == 2
order = list(graphlib.TopologicalSorter(graph).static_order())
assert len(order) == len(graph), set(order) - graph.keys()
ancestors = {}
for node in order:
    parents = graph[node]
    ancestors[node] = set(parents).union(*(ancestors[p] for p in parents))
star = ancestors[targets['ascension_star']]
for mineral in ('ascendium','abyssium','lunarium','solarite','cryonite','voidium','astralium','ascension'):
    assert targets[mineral+'_sample'] in star
assert sum(q.endswith('_domain') and node in star for q, node in targets.items()) == 8
for optional in ('ancestral_shard','induction_coil','module_synthesis','module_flight','module_shield'):
    assert targets[optional] not in star
print(f'{base_count} + {len(targets)} quests, {len(previous)} legacy IDs, {interactions} interactions, '
      f'{len(graph)} nodes without missing dependencies or cycles')
