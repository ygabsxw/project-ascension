"""Run after bundle.py. No player directories or Minecraft runtime required."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

repo=Path(__file__).resolve().parents[2]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--bundle',type=Path,default=repo/'dist/f21/artifacts/phase21-0.21.1-dev.zip')
bundle=parser.parse_args().bundle
with TemporaryDirectory() as temp:
    root=Path(temp)
    with ZipFile(bundle) as archive:
        assert archive.testzip() is None
        archive.extractall(root/'bundle')
    profile=root/'profile'
    for path in ['mods','config/ProjectE','world']:
        (profile/path).mkdir(parents=True)
    (profile/'world/level.dat').touch()
    manifest=json.loads((root/'bundle/phase21-lock.json').read_text())
    def base(name):
        return run(['git','show',manifest['base']+':pack/'+name],cwd=repo,capture_output=True,check=True).stdout
    emc=profile/'config/ProjectE/custom_emc.json'
    emc.write_bytes(base('config/ProjectE/custom_emc.json'))
    for name in manifest['base_scripts']:
        dest=profile/name
        dest.parent.mkdir(exist_ok=True,parents=True)
        dest.write_bytes(base(name))
    command=[sys.executable,root/'bundle/install_test.py',profile]
    def reject(reason,*args):
        result=run([*command,*args],capture_output=True,text=True)
        assert result.returncode!=0 and reason in result.stderr,result
    def snapshot():
        return {p.relative_to(profile):hashlib.sha256(p.read_bytes()).hexdigest()
                for p in profile.rglob('*') if p.is_file()}
    reject('F21_DISPOSABLE')
    (profile/'F21_DISPOSABLE').touch()
    reject('Mods divergentes')
    reject('Mundo inválido','--world','../profile/world')
    # Synthetic lock for negative paths. Full published lock tested separately on a server copy.
    fixture=profile/'mods/fixture.jar'
    fixture.write_bytes(b'bad')
    assert len(manifest['base_chapters'])==121
    chapter_name=next(iter(manifest['base_chapters']))
    manifest['base_chapters']={chapter_name:manifest['base_chapters'][chapter_name]}
    shared=profile/chapter_name
    shared.parent.mkdir(parents=True)
    shared.write_bytes(base(chapter_name))
    manifest['base_profiles']={'server-core':[fixture.name]}
    manifest['base_mods']={fixture.name:hashlib.sha512(b'known').hexdigest()}
    (root/'bundle/phase21-lock.json').write_text(json.dumps(manifest))
    reject('Hash divergente')
    fixture.write_bytes(b'known')
    shared.write_text('changed by FTB')
    reject('Capítulo divergente')
    shared.write_bytes(base(chapter_name))
    extra=shared.parent/'extra.snbt'
    extra.touch()
    reject('Capítulo adicional')
    extra.unlink()
    original=emc.read_bytes()
    emc.write_bytes(b'{}')
    reject('EMC difere')
    assert not list((profile/'mods').glob('ascension-core*.jar'))
    emc.write_bytes(original)
    prior=snapshot()
    run([*command,'--core-only'],check=True)
    assert snapshot()=={**prior, Path('mods/ascension-core-0.21.1-dev.jar'):
        hashlib.sha256((root/'bundle/mods/ascension-core-0.21.1-dev.jar').read_bytes()).hexdigest()}
    reject('Use --core-only','--core-only','--world','world')
    run(command,check=True)
    before=snapshot()
    run(command,check=True)
    assert before==snapshot()
    chapter=next(profile.glob('config/ftbquests/quests/chapters/ascensioncore_*.snbt'))
    chapter.write_text('changed by FTB')
    reject('Conflito')
    run([*command,'--world','world','--bosses-only'],check=True)
    assert chapter.read_text()=='changed by FTB'
    assert (profile/'world/datapacks/phase20-boss-rewards/pack.mcmeta').is_file()
    assert len(list((profile/'mods').glob('*.jar')))==2
    (root/'bundle/overlay/kubejs/server_scripts/20_ascensioncore_discovery.js').write_text('altered')
    reject('Arquivo divergente','--world','world','--bosses-only')
    print('Test installation, idempotence, conflict handling, world-only patch and integrity OK')
