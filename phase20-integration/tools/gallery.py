"""Compare original, unfiltered RGBA atlas sprites inside two local Core JARs."""
import argparse
import base64
from pathlib import Path
import struct
import sys
from zipfile import ZipFile
import zlib

repo=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(repo/'ascension-core/generate'))
from pixels import png, rgb
from gear import CLASSIC_FAMILIES, ARMOR, ACCESSORIES, SUITS, SPECIAL_TOOLS
from processes import NATURAL, ALLOYS, DOMAINS, PARTS, MACHINES, metal

# Tiny 3x5 display alphabet for the contact sheets.
FONT=dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ',(
    '25755','65656','34443','65556','74747','74744','34553','55755','72227',
    '11152','55655','44447','57755','57775','25552','65644','25573','65655',
    '34216','72222','55557','55552','55775','55255','55222','71247')))
DARK=rgb('111822')
INK=rgb('d6dfed')
ACCENT=rgb('68dfcc')


def draw_text(pic,x,y,label,color,scale=2):
    for letter in label.upper():
        for j,row in enumerate(FONT.get(letter,'00000')):
            for i in range(3):
                if int(row)&(4>>i):
                    for v in range(scale):
                        for u in range(scale):
                            pic[y+j*scale+v][x+i*scale+u]=color
        x+=4*scale


def read(jar, name):
    for prefix in ['item','block','models/armor']:
        try:
            buf=jar.read('assets/ascensioncore/textures/'+prefix+'/'+name+'.png')
            break
        except KeyError:
            pass
    else:
        return None
    w,h=struct.unpack('>II',buf[16:24])
    assert buf[24:26]==bytes([8,6]) and buf[37:41]==b'IDAT'
    scan=zlib.decompress(buf[41:41+int.from_bytes(buf[33:37],'big')])
    assert len(scan)==(4*w+1)*h
    result=[]
    for j in range(h):
        row=scan[j*(4*w+1):(j+1)*(4*w+1)]
        assert row[0]==0
        result.append([tuple(row[i:i+3]) if row[i+3] else None for i in range(1,len(row),4)])
    return result


def equipment(family):
    return [('abyssal_salvage_pick' if family=='abyssal' and k=='pickaxe' else family+'_'+k)
            for k in ('pickaxe','axe','sword','shovel','hoe',*ARMOR)]


def groups():
    yield 'equipment',('PICK','AXE','SWORD','SHOVEL','HOE','HELM','CHEST','LEGS','BOOTS'),[
        (name,equipment(name)) for name in CLASSIC_FAMILIES]+[
        ('interplanet',[None]*5+['interplanetary_'+k for k in ARMOR])]
    yield 'materials',('ORE','RAW','SAMPLE','REFINED','RAW BLOCK','BLOCK','ALLOY','BILLET'),[
        (m,[m+'_ore','raw_'+m,m+'_sample',metal(m),'raw_'+m+'_block',metal(m)+'_block',a,a+'_block'])
        for m,f in zip(NATURAL,CLASSIC_FAMILIES) for a in [SUITS[f][2]]]+[
        (n,[None]*6+[n+'_alloy',n+'_alloy_block']) for n in ('interplanetary','quantum','ascension')]
    yield 'workshop',(),[
        ('panels',list(MACHINES)),
        ('modules',['precision_casing','sealed_retort','assembly_head','resonant_casing','induction_coil']),
        ('parts',list(PARTS)+['ancestral_shard','ascension_star','ascension_insignia','ascension_star_block']),
        ('domains',[d+'_domain' for d in DOMAINS]),
        ('special',[s[0] for s in SPECIAL_TOOLS]+['prospector']),
        ('curios',[a[0] for a in ACCESSORIES])]
    yield 'armor',('OUTER','INNER'),[(s,[s+'_layer_1',s+'_layer_2']) for s in SUITS]


def render(jar, dest, title, group, headers, rows):
    uv=group=='armor'
    scale=4 if uv else 5
    width,height=(268,138) if uv else (88,88)
    w,h=144+max(len(values) for _,values in rows)*width+14,60+len(rows)*height
    panel=[[DARK]*w for _ in range(h)]
    draw_text(panel,14,9,title+'   '+group,ACCENT,3)
    for i,head in enumerate(headers):
        draw_text(panel,144+i*width+8,34,head,INK)
    for j,(label,names) in enumerate(rows):
        top=50+j*height
        draw_text(panel,14,top+height//2-6,label,INK)
        for i,name in enumerate(names):
            if not name: continue
            icon=read(jar,name)
            left=144+i*width
            bg=rgb('253242' if j%2==0 else '35425a')
            if not icon:
                draw_text(panel,left+12,top+height//2-6,'ABSENT',rgb('6d7e91'))
                continue
            for y,row in enumerate(icon):
                for x,color in enumerate(row):
                    for yy in range(top+scale*y,top+scale*(y+1)):
                        xx=left+x*scale
                        panel[yy][xx:xx+scale]=[color or bg]*scale
    png(dest/(group+'-'+title+'.png'),panel)
    if group=='equipment':
        # Relative luma, same framing and value range for both builds.
        def luma(c):
            y=round(.2126*c[0]+.7152*c[1]+.0722*c[2])
            return (y,y,y)
        png(dest/('equipment-cinza-'+title+'.png'),[[luma(c) for c in row] for row in panel])


def visual_review(dest, photos, baseline, legacy):
    """Self-contained comparison. All in-game views are unmodified Minecraft captures."""
    def picture(file, caption):
        uri=base64.b64encode(file.read_bytes()).decode('ascii')
        return f'<figure><figcaption>{caption}</figcaption><img loading="lazy" src="data:image/png;base64,{uri}" alt="{caption}"></figure>'

    body=["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ascension Core · Oficina V2</title>
<style>
*{box-sizing:border-box}body{background:#10161f;color:#e5ecf4;max-width:1420px;margin:auto;padding:22px 4%;font:16px/1.5 system-ui}
header{border-bottom:1px solid #435069;padding:1em 0}h1{font-size:clamp(28px,5vw,54px);margin:0;letter-spacing:-.04em}
h2{margin:1.7em 0 .5em}p{color:#b0bfd2;max-width:85ch}figure{margin:0 0 20px}summary,figcaption,small{color:#78e3c8;letter-spacing:.04em}
figcaption,summary{font-size:14px;padding:.6em 0}summary{cursor:pointer}img{width:100%;height:auto;display:block}
details{border-top:1px solid #3a4554;padding:.4em 0}details img{image-rendering:pixelated;width:auto;max-width:100%}
nav{display:flex;gap:.7em 1.5em;flex-wrap:wrap;padding:1em 0}a{color:#78e3c8;text-underline-offset:4px}
section{scroll-margin-top:1em}section img{border-radius:3px}a:focus-visible,summary:focus-visible{outline:2px solid #ffc861}
.pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,450px),1fr));gap:1em}
input{accent-color:#78e3c8}label{margin-right:1em}#gray:checked~main img{filter:grayscale(1)}
#large:checked~main .pair{display:block}.pair figure:first-child:not(:only-child) figcaption{color:#dfb678}
</style><header><small>PROJECT ASCENSION　/　0.20.2-dev</small><h1>Ascension Core</h1>
<p>Oficina V2 · Minecraft 1.21.1 com NeoForge 21.1.269. As capturas usam iluminação vanilla, sem shaders.</p></header>"""]
    if photos:
        body.append("""<nav><a href="#catalogo">Catálogo</a><a href="#grupo1">Trajes</a>
<a href="#grupo4">Mãos e movimento</a><a href="#grupo5">Oficina</a><a href="#grupo6">Processamento</a></nav>""")
    body.append("""<input type="checkbox" id="gray"><label for="gray">Ver em cinza</label>
<input type="checkbox" id="large"><label for="large">Ampliar comparações</label><main>
<h2 id="catalogo">Catálogo de sprites</h2><p>Folhas na escala nativa ampliada, com os mesmos fundos nas duas versões.
Os mapas UV mostram as superfícies das peças. Na V2, a broca interplanetária e a multiferramenta da Ascensão usam geometria própria no jogo. A folha da oficina inclui os respectivos desenhos de referência.</p>""")
    for group, label in [('equipment','Ferramentas e armaduras'),('equipment-cinza','Teste de reconhecimento em cinza'),
                         ('materials','Minérios e ligas'),('workshop','Oficina e acessórios'),('armor','Camadas UV')]:
        body.append('<details'+(' open' if group=='equipment' else '')+'><summary>'+label+'</summary>')
        for suffix,caption in [('antes','Referência · 0.20.1-dev'),('depois','V2 · 0.20.2-dev')]:
            body.append(picture(dest/(group+'-'+suffix+'.png'),caption))
        body.append('</details>')
    if photos:
        body.append('<h2>Dentro do Minecraft</h2><p>Suportes de armadura em grupos de três. As legendas seguem a ordem da esquerda para a direita. As fotos da oficina mostram ciclos com insumos e energia fornecidos pela sonda de teste.</p>')
        outfits=[(names,[(key+'-'+view,title) for view,title in [('front','Frente'),('side','Lateral'),('back','Costas')]])
                 for key,names in [('a','Ascêndio, Abissal e Lunar'),('b','Solar, Criogênica e Vazio'),('c','Astral, Interplanetária e Ascensão')]]
        for index,(title,items) in enumerate([*outfits,
            ('Combinações e ferramentas',[('mixed','Passada e golpe com peças mistas e peitorais encantados'),
                ('inventory','Inventário com traje lunar e acessórios'),('hand','Picareta de Ascêndio e espada solar'),
                ('farm','Enxada do Vazio e pá lunar'),('implements','Machado solar e picareta criogênica'),
                ('devices','Broca e multiferramenta em modo simples'),('area','Modo 3×3, com lâminas abertas'),
                ('third','Traje de expedição em terceira pessoa'),('crouch','Agachado'),('drop','Itens no chão'),
                ('frames','Ferramentas em molduras'),('combat','Golpe com espada solar contra um zumbi do deserto sem IA')]),
            ('Materiais e fábrica',[('materials','Veios, brutos e refinados'),('industry','Três montagens em atividade'),
                ('idle','Linhas em repouso'),('column','Colunas de refino'),('refinery-idle','Refinaria parada'),
                ('line','Estações da montadora'),('press-idle','Montadora parada'),('ring','Câmara de síntese'),
                ('core-idle','Núcleo em repouso')]),
            ('Processamento',[('refinery','Ascêndio com recuperação térmica'),('assembler','Rotores em lote duplo'),
                ('fabricator','Síntese da Estrela'),('star','Estrela pronta e reserva insuficiente para o próximo lote'),
                ('formation','Diagnóstico de uma bobina removida')])],1):
            body.append(f'<section id="grupo{index}"><h2>{title}</h2>')
            if index == 5:
                body.append('<p>Da esquerda para a direita, procure as colunas de retortas da Refinaria, os cabeçotes em linha da Montadora e o núcleo entre as torres de indução do Fabricador. Os painéis acendem durante o processamento.</p>')
            if index == 6:
                body.append('<p>No painel da V2, o ícone acima da saída indica o produto previsto. O slot abaixo dele mostra a produção acumulada. A retorta reduz a taxa de 64 para 48 FE/t. A Montadora com o cabeçote adicional fabrica dois rotores em 120 ticks a 512 FE/t. A Estrela exige uma reserva inicial de 1.228.800 FE.</p>')
            for name,label in items:
                file=photos/(name+'.png')
                if not file.is_file():
                    raise FileNotFoundError(file)
                body.append('<div class="pair">')
                if baseline and (baseline/file.name).is_file():
                    body.append(picture(baseline/file.name,'0.20.1 · '+label.split(' com recuperação')[0].split(' em lote')[0]))
                body.append(picture(file,'V2 · '+label))
                body.append('</div>')
            body.append('<a href="#catalogo">Voltar ao catálogo</a></section>')
        if legacy:
            body.append('<h2>Atualização de mundo</h2><p>Conserve os painéis com seus estoques e complete as novas camadas em volta deles. Quebrar o controlador descarta o avanço e a energia.</p>')
            body.append(picture(legacy,'Cópia do mundo 0.20.1 aberta na V2 · painéis antigos aguardando as peças adicionais'))
    (dest.parent/'revisao-visual.html').write_text(''.join(body)+'</main></html>',encoding='utf8')


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('before',type=Path)
    parser.add_argument('after',type=Path)
    dest=repo/'dist/f20/v2/sheets'
    parser.add_argument('--photos',type=Path)
    parser.add_argument('--baseline',type=Path)
    parser.add_argument('--legacy',type=Path)
    args=parser.parse_args()
    with ZipFile(args.before) as old,ZipFile(args.after) as new:
        items=lambda z:{n for n in z.namelist() if n.startswith('assets/ascensioncore/models/item/') and n.endswith('.json')}
        assert not items(old)-items(new)
        print('Models retained',len(items(old)),'total',len(items(new)))
        for name in [row[0] for row in ACCESSORIES]+['ascension_insignia']:
            key='assets/ascensioncore/textures/item/'+name+'.png'
            assert old.read(key)==new.read(key),name
        for group,heads,rows in groups():
            for title,jar in [('antes',old),('depois',new)]:
                render(jar,dest,title,group,heads,rows)
    visual_review(dest,args.photos,args.baseline,args.legacy)
    print(dest)


if __name__=='__main__':
    main()
