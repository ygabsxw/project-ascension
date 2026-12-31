"""Build the isolated, redistributable-by-owner delta. Does not modify any profile."""
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

phase=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(phase))
from protect_projecte import protected_items

repo=phase.parent
base=repo/'pack/lock.json'
build=repo/'ascension-core/build'
dest=repo/'dist/f20/artifacts'
dest.mkdir(parents=True,exist_ok=True)
jar=build/'distributions/ascension-core-0.20.0-dev.jar'
expected=set(json.loads((phase/'overlay/kubejs/data/ascensioncore/tags/item/protected.json').read_text())['values'])
if expected != protected_items(jar):
    raise ValueError('Regenere as tags com tools/replication.py antes de empacotar.')
files={'mods/'+jar.name:jar.read_bytes()}
for part in ['overlay','boss-rewards','docs']:
    for src in sorted((phase/part).rglob('*')):
        if src.is_file():
            assert not src.is_symlink() and src.suffix in {'.md','.snbt','.js','.json','.mcmeta'},src
            files[src.relative_to(phase).as_posix()]=src.read_bytes()
for name in ('install_test.py','protect_projecte.py'):
    files[name]=(phase/name).read_bytes()
digest=lambda data:hashlib.sha256(data).hexdigest()
files['phase20-lock.json']=(json.dumps({
    'base_sha256':digest(base.read_bytes()),
    'platform':{k:v for k,v in json.loads(base.read_text())['platform'].items() if k!='installer'},
    'local_mod':{'modId':'ascensioncore','version':'0.20.0-dev','path':'mods/'+jar.name,
                 'sides':['client','server'],'profiles':['core','visual','fallback'],'active':False,
                 'source':'ascension-core/','sha256':digest(files['mods/'+jar.name])},
    'files':{k:digest(v) for k,v in sorted(files.items())}},indent=2)+'\n').encode()
bundle=dest/'phase20-0.20.0-dev.zip'
with ZipFile(bundle,'w') as archive:
    from zipfile import ZipInfo
    for name,data in sorted(files.items()):
        archive.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED)
with ZipFile(bundle) as archive:
    assert archive.testzip() is None
    assert [n for n in archive.namelist() if n.endswith('.jar')]==['mods/'+jar.name]
(dest/jar.name).write_bytes(jar.read_bytes())
(dest/'phase20-lock.json').write_bytes(files['phase20-lock.json'])
(dest/'gallery.png').write_bytes((build/'gallery.png').read_bytes())
checks=[jar.name,bundle.name,'phase20-lock.json','gallery.png']
(dest/'SHA256SUMS').write_text(''.join(digest((dest/k).read_bytes())+'  '+k+'\n' for k in checks))
print(bundle)
