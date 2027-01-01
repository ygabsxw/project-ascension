"""Apply a verified F21 bundle only to a marked, offline test profile."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import os
from protect_projecte import set_zero_emc, protected_items


def writable_parent(path):
    folder=path.parent
    while not folder.exists():
        folder=folder.parent
    if folder.resolve()!=folder or not folder.is_dir() or not os.access(folder,os.W_OK|os.X_OK):
        raise ValueError(f'Diretório sem permissão ou vinculado: {folder}')


def verify_base(target, manifest, jar, check_chapters):
    installed={p.name:p for p in (target/'mods').iterdir() if p.suffix.lower()=='.jar' and p.name!=jar.name}
    matches=[key for key, names in manifest['base_profiles'].items() if sorted(installed)==names]
    if not matches:
        raise ValueError('Mods divergentes da base 0.9.1. Use uma cópia limpa sem sondas.')
    for name, path in installed.items():
        if path.resolve()!=path or not path.is_file():
            raise ValueError(f'Mod vinculado ou ausente: {name}')
        with path.open('rb') as stream:
            if hashlib.file_digest(stream,'sha512').hexdigest()!=manifest['base_mods'][name]:
                raise ValueError(f'Hash divergente: {name}')
    for name, expected in manifest['base_scripts'].items():
        path=target/name
        if path.resolve()!=path or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError(f'Script divergente da base: {name}')
    known=set(manifest['base_scripts'])|{n.removeprefix('overlay/') for n in manifest['files']}
    for script in (target/'kubejs/server_scripts').rglob('*.js'):
        if script.relative_to(target).as_posix() not in known:
            raise ValueError(f'Script adicional na base: {script}')
    if check_chapters:
        for name, expected in manifest['base_chapters'].items():
            path=target/name
            if path.resolve()!=path or not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
                raise ValueError(f'Capítulo divergente da base: {name}')
        for chapter in (target/'config/ftbquests/quests/chapters').rglob('*.snbt'):
            name=chapter.relative_to(target).as_posix()
            if name not in manifest['base_chapters'] and 'overlay/'+name not in manifest['files']:
                raise ValueError(f'Capítulo adicional na base: {chapter}')
    print('Perfil compatível com o lock de mods:', ', '.join(matches))


def install(source, target, world=None, bosses_only=False, core_only=False):
    if target.is_symlink():
        raise ValueError('O destino não pode ser um link.')
    target=target.resolve(strict=True)
    if world and (world.is_absolute() or '..' in world.parts or not world.parts or (target/world).resolve()!=target/world):
        raise ValueError('Mundo inválido. Use um caminho relativo sem links.')
    if (target/'F21_DISPOSABLE').is_symlink() or (target/'mods').is_symlink():
        raise ValueError('Marcador ou mods vinculados.')
    if not (target/'F21_DISPOSABLE').is_file() or not (target/'mods').is_dir():
        raise ValueError('A cópia de teste precisa de mods/ e do marcador F21_DISPOSABLE.')
    manifest=json.loads((source/'phase21-lock.json').read_text())
    mod=manifest['local_mod']
    jar=source/mod['path']
    if (mod['active'] or jar.parent!=source/'mods' or jar.is_symlink()
            or manifest['files'].get(mod['path'])!=mod['sha256']):
        raise ValueError('Manifesto do Core inválido.')
    if bosses_only and (not world or not (target/'mods'/jar.name).is_file()
                        or (target/'mods'/jar.name).read_bytes()!=jar.read_bytes()):
        raise ValueError('Informe --world em uma cópia de teste com o mesmo JAR instalado.')
    if core_only and (world or bosses_only):
        raise ValueError('Use --core-only sem --world e sem --bosses-only.')
    actions=[]
    for rel,expected in manifest['files'].items():
        path=source/rel
        if not path.resolve().is_relative_to(source) or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError(f'Arquivo divergente no pacote: {rel}')
        if core_only and rel != manifest['local_mod']['path']:
            continue
        if bosses_only and not rel.startswith('boss-rewards/'):
            continue
        if rel.startswith('overlay/'):
            dest=target/rel.removeprefix('overlay/')
        elif rel.startswith('mods/'):
            dest=target/rel
        elif rel.startswith('boss-rewards/') and world:
            dest=target/world/'datapacks/phase20-boss-rewards'/rel.removeprefix('boss-rewards/')
        else:
            continue
        if dest.resolve()!=dest or not dest.is_relative_to(target):
            raise ValueError(f'Destino inválido ou symlink: {dest}')
        if dest.exists() and dest.read_bytes()!=path.read_bytes():
            raise ValueError(f'Conflito com arquivo existente: {dest}')
        writable_parent(dest)
        actions.append((path,dest))
    if world and not (target/world/'level.dat').is_file():
        raise ValueError('Informe o caminho relativo de uma cópia de mundo já criada.')
    if any(p.name!=jar.name for p in (target/'mods').glob('ascension-core*.jar')):
        raise ValueError('Já existe outra versão do Core na cópia.')
    config=target/'config/ProjectE/custom_emc.json'
    if not core_only and (config.resolve()!=config or not config.is_file()):
        raise ValueError('Configuração local do ProjectE ausente ou vinculada.')
    verify_base(target,manifest,jar,not (bosses_only or core_only))
    if not core_only and not bosses_only:
        writable_parent(config)
        if hashlib.sha256(config.read_bytes()).hexdigest() not in manifest['emc_sha256']:
            raise ValueError('Configuração EMC difere da base e do overlay.')
        set_zero_emc(config, protected_items(jar))
    for src,dst in actions:
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            shutil.copyfile(src,dst)
    status = '1 arquivo verificado' if len(actions) == 1 else f'{len(actions)} arquivos verificados'
    print(f'{status} em {target}.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('profile',type=Path)
    parser.add_argument('--world',type=Path,help='Ex.: world ou saves/MundoTeste')
    parser.add_argument('--bosses-only',action='store_true',help='Somente recompensas no mundo após a primeira abertura')
    parser.add_argument('--core-only',action='store_true',help='Somente o JAR, sem aplicar overlay nem editar configurações')
    args=parser.parse_args()
    install(Path(__file__).resolve().parent,args.profile,args.world,args.bosses_only,args.core_only)
