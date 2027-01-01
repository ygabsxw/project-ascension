"""Build the isolated, redistributable-by-owner delta. Does not modify any profile."""
import argparse
import hashlib
import io
import tarfile
import json
import sys
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

phase=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(phase))
from protect_projecte import protected_items

repo=phase.parent
revision = "7b7886a40235547f1b39b0384eed920788412b46"
def base_file(name):
    return subprocess.check_output(['git','show',revision+':pack/'+name], cwd=repo)
base=base_file('lock.json')
lock=json.loads(base)
assert lock['version']=='0.9.1-core'
mods={m['filename']: m for m in lock['mods'] if m.get('folder','mods')=='mods'}
assert len(mods)==sum(m.get('folder','mods')=='mods' for m in lock['mods'])
profiles={}
for side in ['server','client']:
    for profile, excluded in [('visual',set()),('core',{'uCdwusMi'}),('fallback',{'uCdwusMi','YL57xq9U','ndHYMY2K'})]:
        profiles[side+'-'+profile]=sorted(n for n,m in mods.items()
            if m['project_id'] not in excluded and side in m['sides'])
build=repo/'ascension-core/build'
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output-dir',type=Path,default=repo/'dist/f21/artifacts')
dest=parser.parse_args().output_dir
dest.mkdir(parents=True,exist_ok=True)
jar=build/'distributions/ascension-core-0.21.1-dev.jar'
expected=set(json.loads((phase/'overlay/kubejs/data/ascensioncore/tags/item/protected.json').read_text())['values'])
if expected != protected_items(jar):
    raise ValueError('Regenere as tags com tools/replication.py antes de empacotar.')
files={'mods/'+jar.name:jar.read_bytes()}
for part in ['overlay','boss-rewards','docs']:
    for src in sorted((phase/part).rglob('*')):
        if part=='docs' and not (src.name.startswith(('F21_', 'PROGRESS_F21_', 'ECONOMY_AUDIT_F21'))
            or src.stem in {'EQUIPMENT','MATERIALS','MATERIAL_AUDIT','MODULES','RECIPES','INDUSTRY'}):
            continue
        if src.is_file() and src.name!='.DS_Store':
            assert not src.is_symlink() and src.suffix in {'.md','.csv','.snbt','.js','.json','.mcmeta'},src
            files[src.relative_to(phase).as_posix()]=src.read_bytes()
for name in ('install_test.py','protect_projecte.py'):
    files[name]=(phase/name).read_bytes()
digest=lambda data:hashlib.sha256(data).hexdigest()
with tempfile.TemporaryDirectory() as tmp:
    from protect_projecte import set_zero_emc
    emc=Path(tmp)/'custom_emc.json'
    emc.write_bytes(base_file('config/ProjectE/custom_emc.json'))
    before=digest(emc.read_bytes())
    set_zero_emc(emc, expected)
    after=digest(emc.read_bytes())
scripts=subprocess.check_output(['git','ls-tree','-r','--name-only',revision,'pack/kubejs/server_scripts'],cwd=repo).decode().splitlines()
chapters='pack/config/ftbquests/quests/chapters'
snapshot=subprocess.check_output(['git','archive',revision,chapters],cwd=repo)
with tarfile.open(fileobj=io.BytesIO(snapshot)) as archive:
    base_chapters={m.name[5:]:digest(archive.extractfile(m).read()) for m in archive if m.isfile()}
assert len(base_chapters)==121
files['phase21-lock.json']=(json.dumps({
    'base':revision, 'base_sha256':digest(base), 'base_version':lock['version'],
    'base_chapters':base_chapters,
    'base_scripts':{n[5:]:digest(base_file(n[5:])) for n in scripts},
    'base_profiles':profiles, 'base_mods':{n:m['hashes']['sha512'] for n,m in mods.items()},
    'emc_sha256':[before,after],
    'platform':{k:v for k,v in lock['platform'].items() if k!='installer'},
    'local_mod':{'modId':'ascensioncore','version':'0.21.1-dev','path':'mods/'+jar.name,
                 'sides':['client','server'],'profiles':['core','visual','fallback'],'active':False,
                 'source':'ascension-core/','sha256':digest(files['mods/'+jar.name])},
    'files':{k:digest(v) for k,v in sorted(files.items())}},indent=2)+'\n').encode()
bundle=dest/'phase21-0.21.1-dev.zip'
with ZipFile(bundle,'w') as archive:
    from zipfile import ZipInfo
    for name,data in sorted(files.items()):
        archive.writestr(ZipInfo(name),data,compress_type=ZIP_DEFLATED)
with ZipFile(bundle) as archive:
    assert archive.testzip() is None
    assert [n for n in archive.namelist() if n.endswith('.jar')]==['mods/'+jar.name]
(dest/jar.name).write_bytes(jar.read_bytes())
(dest/'phase21-lock.json').write_bytes(files['phase21-lock.json'])
checks=[jar.name,bundle.name,'phase21-lock.json']
(dest/'SHA256SUMS').write_text(''.join(digest((dest/k).read_bytes())+'  '+k+'\n' for k in checks))
print(bundle)
