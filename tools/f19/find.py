"""Search verified block IDs and inspect placeable states without opening jars."""
import argparse
import json
from pathlib import Path

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('term',nargs='*')
    ap.add_argument('--role')
    ap.add_argument('--limit',type=int,default=30)
    ap.add_argument('--all',action='store_true',help='Incluir restritos e sem item, apenas para inspeção')
    args=ap.parse_args()
    blocks=json.loads((Path(__file__).resolve().parents[2]/'dist/p19/blocks.json').read_text(encoding='utf-8'))
    matches=[b for b,info in blocks.items() if all(t in b for t in args.term)
             and (not args.role or args.role in info['roles'])
             and (args.all or not info['restricted'] and info['item']!='minecraft:air')]
    print(len(matches),'blocos. Confirmar obtenção, recuperação e operação no jogo.')
    for b in matches[:args.limit]:
        info=blocks[b]
        print(b,'→',info['item'],json.dumps(info['states'],ensure_ascii=False))
