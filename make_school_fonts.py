"""Static Roboto Flex cuts with Kazakh letters for make_school_reel.py (npm pack @fontsource-variable/roboto-flex
into WORK/rf first).

usage: make_school_fonts.py WORK
"""
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.merge import Merger
S=sys.argv[1]
for name,want in (("Wide",dict(wght=1000,wdth=151,opsz=60)),("Tight",dict(wght=760,wdth=25,opsz=144))):
    parts=[]
    for sub in ("latin","cyrillic","cyrillic-ext"):
        f=TTFont(f"{S}/rf/package/files/roboto-flex-{sub}-full-normal.woff2")
        f=instantiateVariableFont(f,{a.axisTag:want.get(a.axisTag,a.defaultValue) for a in f["fvar"].axes})
        f.flavor=None
        for t in ("GSUB","GPOS","GDEF","STAT","avar"):
            if t in f: del f[t]
        p=f"{S}/rf/{name}-{sub}.ttf"; f.save(p); parts.append(p)
    m=Merger().merge(parts); m.save(f"{S}/fonts/School{name}.ttf")
    c=m.getBestCmap(); print(name,"missing",[x for x in "ӘІҢҒҮҰҚӨҺАЯ0159-" if ord(x) not in c])
