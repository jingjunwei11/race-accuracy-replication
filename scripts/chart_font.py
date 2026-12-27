"""Use a small local TrueType subset for searchable Chinese labels in Matplotlib PDFs."""
from pathlib import Path
from hashlib import sha256
import subprocess

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from matplotlib import font_manager

CACHE = Path(__file__).resolve().parents[1] / '.cache'
NAME = 'FandolSong-Regular.otf'
DIGEST = 'a3820003227d4abe31fe28b493200d94a849ccfd078b50a019264f70353020b0'


def source():
    CACHE.mkdir(exist_ok=True)
    target = CACHE / NAME
    if not target.is_file():
        part = target.with_suffix('.part')
        for host in ['https://mirrors.ctan.org/', 'https://mirrors.tuna.tsinghua.edu.cn/CTAN/']:
            url = host + 'obsolete/fonts/fandol/' + NAME
            ret = subprocess.run(['curl', '-fsSL', '--retry', '2', '--max-time', '100', url, '-o', str(part)])
            if not ret.returncode and sha256(part.read_bytes()).hexdigest() == DIGEST:
                part.replace(target)
                break
    if not target.exists() or sha256(target.read_bytes()).hexdigest() != DIGEST:
        raise ValueError(f'Place the verified CTAN {NAME} in .cache/ (see README).')
    return target


def song_family(script):
    # Type 42 embedding needs quadratic TrueType outlines, not the source OTF's CFF.
    codes = sorted({ord(c) for c in Path(script).read_text(encoding='utf-8') if '\u4e00' <= c <= '\u9fff'})
    key = sha256(str(codes).encode()).hexdigest()[:12]
    path = CACHE / f'chart-song-{key}.ttf'
    if not path.exists():
        src = TTFont(source())
        cmap = {cp: src.getBestCmap()[cp] for cp in codes + [32]}
        names = ['.notdef'] + sorted(set(cmap.values()))
        glyphs = src.getGlyphSet()
        outlines = {}
        for name in names:
            pen = TTGlyphPen(None)
            glyphs[name].draw(Cu2QuPen(pen, max_err=0.5, reverse_direction=True))
            outlines[name] = pen.glyph()
        builder = FontBuilder(src['head'].unitsPerEm, isTTF=True)
        builder.setupGlyphOrder(names)
        builder.setupCharacterMap(cmap)
        builder.setupGlyf(outlines)
        builder.setupHorizontalMetrics({k: src['hmtx'][k] for k in names})
        builder.setupHorizontalHeader(ascent=880, descent=-120)
        builder.setupNameTable({'familyName': 'Chart Song', 'styleName': 'Regular',
                                'psName': 'ChartSong-Regular', 'fullName': 'Chart Song Regular',
                                'copyright': src['name'].getDebugName(0),
                                'licenseDescription': 'FandolSong subset, GPL-3.0 with font exception'})
        builder.setupOS2(sTypoAscender=880, sTypoDescender=-120, usWinAscent=900, usWinDescent=200)
        builder.setupPost()
        builder.font.recalcTimestamp = False
        builder.font['head'].created = builder.font['head'].modified = 3786912000
        builder.save(path)
    font_manager.fontManager.addfont(path)
    return font_manager.FontProperties(fname=path).get_name()
