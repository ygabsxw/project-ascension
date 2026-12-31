"""Run after bundle.py. No player directories or Minecraft runtime required."""
import hashlib
from pathlib import Path
import shutil
from subprocess import run
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

repo=Path(__file__).resolve().parents[2]
with TemporaryDirectory() as temp:
    root=Path(temp)
    with ZipFile(repo/'dist/f20/artifacts/phase20-0.20.0-dev.zip') as archive:
        assert archive.testzip() is None
        archive.extractall(root/'bundle')
    profile=root/'profile'
    for path in ['mods','config/ProjectE','world']:
        (profile/path).mkdir(parents=True)
    (profile/'world/level.dat').touch()
    shutil.copy(repo/'pack/config/ProjectE/custom_emc.json',profile/'config/ProjectE')
    command=[sys.executable,root/'bundle/install_test.py',profile]
    def reject(reason,*args):
        result=run([*command,*args],capture_output=True,text=True)
        assert result.returncode!=0 and reason in result.stderr,result
    def snapshot():
        return {p.relative_to(profile):hashlib.sha256(p.read_bytes()).hexdigest()
                for p in profile.rglob('*') if p.is_file()}
    reject('F20_DISPOSABLE')
    (profile/'F20_DISPOSABLE').touch()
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
    assert len(list((profile/'mods').glob('*.jar')))==1
    (root/'bundle/overlay/kubejs/server_scripts/20_ascensioncore_discovery.js').write_text('altered')
    reject('Arquivo divergente','--world','world','--bosses-only')
    print('Test installation, idempotence, conflict handling, world-only patch and integrity OK')
