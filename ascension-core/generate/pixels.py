"""Original 16 px sprites. Each pattern is a ramp from outline to glint."""
import struct
import zlib
from random import Random

PATTERNS = {
'ingot': [
'     11111111','    1576666651','   16665555321','  165554443321',
' 1554443332321','1766666661231','144444443121','12333333211','1111111111'],
'alloy': [
'     11111111','    1676655561','   16555445651','  164421125431',' 1554217514321',
'15654315112321','1744444141231','143666666121','12333333211','1111111111'],
'raw': [
'      11','   1115611','  145655521',' 16444333211',' 153211125531',
' 121661434321',' 11654312311','15433231551','14322213431',' 112211111','   11'],
'crystal': [
'       1','      171','     16641','    1665421','    1755421','  1 1655421',
' 161165431 1',' 154165431151','  14465431541','  1245541541','   113431321','     12111','      1'],
'sample': [
'   1111111','  165555551','  133333331','   1771421','   1711421','   1766521','   1755421',
'   1755321','   1443321','  155555441','  122222221','   1111111'],
'domain': [
'     11111','   117665411','  16542123451',' 1532111112451',' 1521165611231',
'162116777651231','152116777651231','142115676541231',' 1421144411231',' 1423111112341',
'  14322122331','   113333311','     11111'],
'rotor': [
'     11111','     16651','  11 1541  11',' 1651131111541',' 155167651431','  112744311',
'   11434211','  15311115651',' 1541 141 331','  11 1451 11','    15551','    11111'],
'cell': [
'    1111','  11555511',' 1655554431',' 1322222231',' 1476665431',' 1455544431',
' 1322222231',' 1476665431',' 1455544431',' 1322222231','  11333311'],
'sensor': [
'      11','    11661','   167641','  1644311',' 112331151','161111 141','161  11511',
' 11 1551','  11551',' 15431111111',' 143155555541',' 11111111111'],
'resonator': [
'      1','     171','     161','  1 16541 1',' 16115551161',' 14516661541',
'  113555311','    14341','  111353111',' 15555555551',' 13333333331','  111111111'],
'star': [
'       1','      171','  1   171   1','  16116561161','   146757641','  11574247511',
'116674151476611',' 1157517157511','   147151741','  11654745611','  15116561151',
'  1   151   1','      141','       1'],
'prospector': [
'     11','   115611','  15765431',' 1563332431',' 1711151321',' 1611541221',' 1514311321',
'  14333321','   112211','    1541','    1431','    1431','    1321','     11'],
}


def rgb(value):
    return tuple(bytes.fromhex(value))


def tint(color, factor):
    return tuple(min(255, max(0, round(c*factor if factor<=1 else c+(255-c)*(factor-1)))) for c in color)


def png(path, rows):
    def chunk(kind, data):
        return struct.pack('>I', len(data))+kind+data+struct.pack('>I', zlib.crc32(kind+data))
    data = b''.join(b'\0'+b''.join(bytes((*p,255)) if p else bytes(4) for p in row) for row in rows)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',len(rows[0]),len(rows),8,6,0,0,0))
                     +chunk(b'IDAT',zlib.compress(data,9))+chunk(b'IEND',b''))


def sprite(name, kind, color, stone=None):
    c = rgb(color)
    ramp = [tint(c, a) for a in (0,.22,.44,.62,.84,1,1.37,1.89)]
    rng = Random(name)
    pic = [[None]*16 for _ in range(16)]
    if kind in PATTERNS:
        pattern = PATTERNS[kind]
        for y,row in enumerate(pattern, (16-len(pattern))//2):
            for x,v in enumerate(row, (16-max(map(len,pattern)))//2):
                if v != ' ':
                    pic[y][x] = ramp[int(v)]
        if kind=='domain':
            for i in range(5):
                if rng.randrange(2):
                    pic[7+i%3-1][6+i//3] = ramp[2]
    elif kind=='ore':
        rock = rgb(stone)
        for y,row in enumerate(pic):
            for x in range(16):
                row[x] = tint(rock, rng.uniform(.74,1.05))
                if x and rng.random()<.48:
                    row[x]=row[x-1]
        for x,y in [(2,3),(9,2),(5,8),(12,10),(2,13)]:
            x+=rng.randrange(-1,2)
            y+=rng.randrange(-1,2)
            for i,j,k in [(0,-1,6),(-1,0,5),(0,0,4),(1,0,3),(0,1,2),(1,1,1)]:
                pic[y+j][x+i]=ramp[k]
    else:
        metal = rgb('415064')
        for y,row in enumerate(pic):
            for x in range(16):
                edge=min(x,y,15-x,15-y)
                light=x+y<15
                if kind=='storage':
                    if name.startswith('raw_'):
                        row[x]=ramp[rng.choice([2,3,4,5]) if edge else 1]
                        continue
                    k=1 if not edge else (6 if light else 3) if edge in (1,3) else 4 if edge==2 else 5
                    if edge>3 and (x+y)%9 in (1,2): k=6
                    row[x]=ramp[k]
                else:
                    row[x]=tint(metal, (.45,1.2,.8,.66)[min(edge,3)])
                    if x in (2,13) and y in (2,13): row[x]=ramp[6]
                    if kind=='casing':
                        if edge==3: row[x]=ramp[3]
                        if 5<=x<=10 and y in (5,7,9): row[x]=tint(metal,.32)
                    elif (abs(x-7.5)+abs(y-7.5) if kind=='fabricator' else max(abs(x-7.5),abs(y-7.5))*1.4)<6:
                        row[x]=ramp[5 if edge<5 else 1]
                        if 6<=x<=9 and 6<=y<=9: row[x]=ramp[7 if light else 4]
    assert any(any(row) for row in pic)
    return pic
