"""Static pack tags. The KubeJS tag event does not enumerate every registered item."""
from pathlib import Path
import argparse
import json
import sys

phase=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(phase))
from protect_projecte import protected_items
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--jar',type=Path,
                    default=phase.parent/'ascension-core/build/distributions/ascension-core-0.21.1-dev.jar')
jar=parser.parse_args().jar
data=phase/'overlay/kubejs/data'


def tag(ns,name,values):
    path=data/ns/'tags/item'/(name+'.json')
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_text(json.dumps(dict(replace=False,values=values),indent=2)+'\n')


tag('ascensioncore','protected',sorted(protected_items(jar)))
for rule in ('skip_calculation','cant_be_scanned','cant_be_disintegrated'):
    tag('replication',rule,['#ascensioncore:protected'])
