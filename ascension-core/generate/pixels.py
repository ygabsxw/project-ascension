"""Original 16 px sprites. Each pattern is a ramp from outline to glint."""
import struct
import zlib

PATTERNS = {
'crystal': [
'       1','      171','     16641','    1665421','    1755421','  1 1655421',
' 161165431 1',' 154165431151','  14465431541','  1245541541','   113431321','     12111','      1'],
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
    if kind in ('casing','fabricator','refinery','assembler'):
        from industrial_art import panel
        return panel(name, color)
    if kind in ('ingot','raw','ore','storage','alloy','sample') or name=='cryonite_crystal':
        from material_art import mineral
        return mineral(name,kind,color,stone)
    c = rgb(color)
    ramp = [tint(c, a) for a in (0,.22,.44,.62,.84,1,1.37,1.89)]
    pic = [[None]*16 for _ in range(16)]
    if kind in PATTERNS:
        pattern = PATTERNS[kind]
        for y,row in enumerate(pattern, (16-len(pattern))//2):
            for x,v in enumerate(row, (16-max(map(len,pattern)))//2):
                if v != ' ':
                    pic[y][x] = ramp[int(v)]
        if kind=='domain':
            from material_art import SYMBOLS
            for y,line in enumerate(SYMBOLS[name.removesuffix('_domain')].split('/'),5):
                for x,code in enumerate(line,5):
                    pic[y][x]=ramp[1 if code=='.' else int(code)]
    assert any(any(row) for row in pic)
    return pic
