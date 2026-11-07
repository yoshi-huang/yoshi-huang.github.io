import sys
from pathlib import Path
root=Path(__file__).parent
sys.path.insert(0,str(next(root.glob('fonttools*.whl')).resolve()))
from fontTools.ttLib import TTFont
from fontTools import subset
from fontTools.varLib.instancer import instantiateVariableFont
chars=set(map(ord,''.join(f.read_text(encoding="utf-8") for f in root.glob('*.py'))))|set(range(32,127))
font=TTFont('C:/Windows/Fonts/NotoSansTC-VF.ttf')
subopts=subset.Options()
subopts.layout_features=[]
subopts.hinting=True
subsetter=subset.Subsetter(options=subopts)
subsetter.populate(unicodes=chars & set(font.getBestCmap()))
subsetter.subset(font)
for style,w in (('Book',455),('Bold',665)):
    face=instantiateVariableFont(font,{'wght':w},inplace=False)
    family='Noto Sans TC'
    ps='NotoSansTC-'+style
    n=face['name']
    for nameID,s in [(1,family),(2,style),(3,ps),(4,family+' '+style),(6,ps),(16,family),(17,style)]:
        n.removeNames(nameID=nameID)
        n.setName(s,nameID,3,1,0x409)
    dest=root/(style+'.ttf')
    face['OS/2'].usWeightClass=w
    face.save(dest)
    print(w,len(face.getBestCmap()),dest.stat().st_size,ps)
