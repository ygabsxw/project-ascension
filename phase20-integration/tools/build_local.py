"""Offline equivalent of build.gradle for environments without Gradle's lock socket."""
from pathlib import Path
import argparse
import os
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

repo = Path(__file__).resolve().parents[2]
core = repo / 'ascension-core'
build = core / 'build'
version = re.search(r"^version = '([^']+)'", (core/'build.gradle').read_text(), re.M)[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--server', type=Path, required=True)
parser.add_argument('--client', type=Path, default=Path.home()/'Documents/CurseForge/minecraft/Install/libraries')
parser.add_argument('--probe', action='store_true')
args = parser.parse_args()
libs = args.server/'libraries'
mods = args.server/'mods'
neo = libs/'net/neoforged/neoforge/21.1.269'
cp = [neo/'neoforge-21.1.269-server.jar', neo/'neoforge-21.1.269-universal.jar']
cp += sorted(p for p in libs.rglob('*.jar') if not p.relative_to(libs).as_posix().startswith(
    ('net/minecraft/', 'net/neoforged/neoforge/')))
cp += sorted((libs/'net/minecraft/server').rglob('*-srg.jar'))
for prefix in ('jei-1.21.1-', 'curios-', 'ftb-', 'adastra-', 'architectury-', 'silent-',
               'common-storage-lib-', 'Apotheosis-', 'Placebo-', 'resourcefulconfig-'):
    cp.extend(sorted(mods.glob(prefix+'*.jar')))
cp += sorted(args.client.glob('net/minecraft/client/1.21.1-20240808.144430/*-srg.jar'))
cp += sorted(args.client.glob('net/neoforged/neoforge/21.1.269/*-client.jar'))
assert all(p.is_file() for p in cp)
assert f'version="{version}"' in (core/'src/main/resources/META-INF/neoforge.mods.toml').read_text()
out = build/'distributions'
out.mkdir(parents=True, exist_ok=True)

def compile_to(folder, sources):
    subprocess.run(['javac','--release','21','-encoding','UTF-8','-proc:none','-classpath',
                    os.pathsep.join(map(str,cp)), '-d',folder,*sorted(sources)],check=True)

def package(name, *roots):
    entries = {}
    for root in roots:
        for path in root.rglob('*'):
            if path.is_file() and path.name != '.DS_Store':
                key = path.relative_to(root).as_posix()
                assert key not in entries, key
                entries[key] = path.read_bytes()
    entries['META-INF/MANIFEST.MF'] = b'Manifest-Version: 1.0\r\n\r\n'
    dest = out/f'{name}-{version}.jar'
    with ZipFile(dest.with_suffix('.tmp'),'w') as jar:
        for key, payload in sorted(entries.items()):
            jar.writestr(ZipInfo(key), payload, compress_type=ZIP_DEFLATED)
    dest.with_suffix('.tmp').replace(dest)
    print(dest)

with TemporaryDirectory(dir=build) as temp:
    classes = Path(temp)/'classes'
    compile_to(classes,(core/'src/main/java').rglob('*.java'))
    subprocess.run([sys.executable,core/'generate/main.py',build/'generated'],check=True)
    subprocess.run([sys.executable,core/'tests/verify.py'],check=True)
    package('ascension-core',classes,build/'generated',core/'src/main/resources')
    if args.probe:
        cp.append(classes)
        for prefix in ('chapters-', 'ProjectE-', 'appliedenergistics2-', 'create-1.21.1-'):
            cp.extend(sorted(mods.glob(prefix+'*.jar')))
        checks = Path(temp)/'compat'
        compile_to(checks, (core/'tests/compat').glob('*.java'))
        replication = mods/'Replication-1.21.1-1.2.8.jar'
        subprocess.run(['java','-ea','-cp',os.pathsep.join(map(str,[checks,*cp])),
                        'br.ascension.core.compat.CompatibilityCheck',replication],check=True)
        qa = Path(temp)/'qa'
        compile_to(qa,(core/'tests/server').glob('*.java'))
        import shutil
        shutil.copytree(core/'tests/server/META-INF',qa/'META-INF')
        package('local-test-only',qa)
