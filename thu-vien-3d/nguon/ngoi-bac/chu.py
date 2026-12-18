"""Extract ornamental lettering from Noto Serif CJK (SIL OFL) with fontTools."""
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from pathlib import Path
import json
class Glyph(BasePen):
    def _moveTo(self,p):self.rows.append([p])
    def _lineTo(self,p):self.rows[-1].append(p)
    def _curveToOne(self,b,c,d):
        a=self.rows[-1][-1]
        for t in [.33,.67,1]:
            self._lineTo([round((1-t)**3*x+3*(1-t)**2*t*y+3*(1-t)*t*t*z+t**3*w)for x,y,z,w in zip(a,b,c,d)])
font=TTFont('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc',fontNumber=3)
table=font.getBestCmap()
glyphs=font.getGlyphSet()
out={}
for ch in '德流光祖宗功德千年盛子孫榮華萬代春福':
    g=Glyph(glyphs);g.rows=[]
    glyphs[table[ord(ch)]].draw(g)
    out[ch]=g.rows
Path(__file__).with_name('chu.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
