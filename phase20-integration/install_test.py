"""Apply a verified F20 bundle only to a marked, offline test profile."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
from protect_projecte import set_zero_emc, protected_items


def install(source, target, world=None, bosses_only=False):
    target=target.resolve(strict=True)
    if not (target/'F20_DISPOSABLE').is_file() or not (target/'mods').is_dir():
        raise ValueError('A cópia de teste precisa de mods/ e do marcador F20_DISPOSABLE.')
    manifest=json.loads((source/'phase20-lock.json').read_text())
    jar=source/manifest['local_mod']['path']
    if bosses_only and (not world or not (target/'mods'/jar.name).is_file()
                        or (target/'mods'/jar.name).read_bytes()!=jar.read_bytes()):
        raise ValueError('Informe --world em uma cópia de teste com o mesmo JAR instalado.')
    actions=[]
    for rel,expected in manifest['files'].items():
        path=source/rel
        if not path.resolve().is_relative_to(source) or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError(f'Arquivo divergente no pacote: {rel}')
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
        actions.append((path,dest))
    if world and not (target/world/'level.dat').is_file():
        raise ValueError('Informe o caminho relativo de uma cópia de mundo já criada.')
    if any(p.name!=jar.name for p in (target/'mods').glob('ascension-core*.jar')):
        raise ValueError('Já existe outra versão do Core na cópia.')
    config=target/'config/ProjectE/custom_emc.json'
    if config.resolve()!=config or not config.is_file():
        raise ValueError('Configuração local do ProjectE ausente ou vinculada.')
    if not bosses_only:
        set_zero_emc(config, protected_items(jar))
    for src,dst in actions:
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            shutil.copyfile(src,dst)
    print(f'{len(actions)} arquivos verificados em {target}.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('profile',type=Path)
    parser.add_argument('--world',type=Path,help='Ex.: world ou saves/MundoTeste')
    parser.add_argument('--bosses-only',action='store_true',help='Somente recompensas no mundo após a primeira abertura')
    args=parser.parse_args()
    install(Path(__file__).resolve().parent,args.profile,args.world,args.bosses_only)
