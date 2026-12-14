from pathlib import Path
from math import hypot
from collections import Counter
import hashlib, shutil, unicodedata as ud, ctypes
import freetype as ft
from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program

root=Path(__file__).resolve().parents[1]
out=root/'商用成品'
out.mkdir(exist_ok=True)
name='PuffArc CJK Pop'
file=out/'PuffArcCJKPop-Regular.ttf'
bo,ko,ja,en,sc,do,sy,ss='KNBobohei notosanskr zenkakugothicnew figtree notosanssc dongle notosanssymbols2 notosanssymbols'.split()
emoji='notoemoji'
keys=[bo,ko,ja,en,sc,do,sy,ss,emoji]
fonts={}
meta={}
paths={}
def init():
    for k in keys:
        p=next((root/'研究'/'候选'/k).glob('*.ttf'))
        paths[k]=p
        meta[k]=TTFont(p)
        f=ft.Face.from_bytes(p.read_bytes()); f.set_pixel_sizes(0,1000)
        if f.has_multiple_masters:
            w={en:800,sc:850,ss:700}.get(k,900)
            f.set_var_design_coords([min(w,a.maximum) if a.tag=='wght' else a.default for a in f.get_variation_info().axes])
        fonts[k]=f

def priority(i):
    ch=chr(i)
    if ch=='x':return [do]
    if ch in ',;':return [ja]
    if ch=='△':return [do]
    if 0x2460<=i<=0x246e or 0x249c<=i<=0x24e9 or 0x3260<=i<=0x327b:return [ko,bo,do]
    if 0xac00<=i<=0xd7a3 or 0x3130<=i<=0x318f:return [ko]
    if 0x3040<=i<=0x30ff and i not in (0x3099,0x309a,0x30fc):return [ja,bo,ko]
    if i<128 or ch in '×÷±€£¥':return [en,bo,ko]
    if ch in '★☆♡♥♠♣♧♤':return [do,ko]
    if ch in '，。！？￥％：；':return [ko,bo]
    if i>=0x1f000:return [sy,ss,sc,ko,bo,do,emoji]
    return [bo,ko,sc,do,en,sy,ss,emoji]

def smooth(points,flags,r):
    # Round straight corners, keeping existing quadratic curves intact.
    if not r:return points,flags
    pts=[]; tags=[]; n=len(points)
    for j,(x,y) in enumerate(points):
        nx=(j+1)%n
        if flags[j-1] and flags[j] and flags[nx]:
            a,b=points[j-1]; c,d=points[nx];l=hypot(a-x,b-y);h=hypot(c-x,d-y)
            if min(l,h)>13 and abs((a-x)*(d-y)-(b-y)*(c-x))>.32*l*h:
                p=min(l*.42,r)/l; q=min(h*.42,r)/h
                pts.extend([(x+(a-x)*p,y+(b-y)*p),(x,y),(x+(c-x)*q,y+(d-y)*q)]);tags.extend([1,0,1]);continue
        pts.append((x,y));tags.append(flags[j])
    return pts,tags

def lettering(ch):
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    pen=TTGlyphPen(None)
    if ch=='y':
        pen.moveTo((49,489));pen.qCurveTo((49,508),(69,508));pen.lineTo((197,508));pen.qCurveTo((217,508),(217,488))
        pen.lineTo((217,205));pen.qCurveTo((217,79),(313,79));pen.qCurveTo((432,79),(432,227))
        pen.lineTo((432,488));pen.qCurveTo((432,508),(452,508));pen.lineTo((578,508));pen.qCurveTo((598,508),(598,488))
        pen.lineTo((598,42));pen.qCurveTo((598,-251),(304,-251));pen.qCurveTo((165,-251),(64,-180));pen.qCurveTo((52,-171),(62,-155))
        pen.lineTo((120,-68));pen.qCurveTo((130,-52),(146,-63));pen.qCurveTo((216,-111),(300,-111));pen.qCurveTo((432,-111),(432,25))
        pen.lineTo((432,42));pen.qCurveTo((371,-64),(251,-64));pen.qCurveTo((49,-64),(49,192));pen.closePath();width=648
    else:
        width=671 if ch=='4' else 367
        pts=[(56,702),(226,702),(210,252),(375,252),(375,702),(551,702),(551,252),(645,252),(645,105),(551,105),(551,-58),(375,-58),(375,105),(40,105)] if ch=='4' else [(28,316),(180,745),(338,682),(211,316),(338,-52),(180,-115)]
        if ch=='>':pts=[(width-x,y) for x,y in reversed(pts)]
        a,t=smooth(pts,[1]*len(pts),25);pen.moveTo(a[0]);
        for j in range(1,len(a),3):pen.qCurveTo(a[j],a[j+1]);pen.lineTo(a[(j+2)%len(a)])
        pen.closePath()
    g=pen.glyph();g.recalcBounds(None);return g,(width,g.xMin)

def make(i,k,gid):
    f=fonts[k];ch=chr(i)
    if k==en and ch=='a':gid=f.get_name_index(b'a.ss01') or gid
    f.load_glyph(gid,ft.FT_LOAD_NO_HINTING|ft.FT_LOAD_NO_BITMAP)
    o=f.glyph.outline
    if not o.n_points:return
    adv=f.glyph.advance.x/64; sx=syy=1;dx=dy=r=0
    circled=0x2460<=i<=0x246e or 0x24d0<=i<=0x24e9 or 0x3260<=i<=0x327b
    if ch in '☆♡♧♤○◎□▷◁△▽♩♪♬×÷￥％':
        strength={'☆':34,'△':18,'□':96,'○':96,'♬':30}.get(ch,26 if k==do else 64 if ch in '▽♩♪' else 38 if ch in '×÷￥％' else 45)
        ft.FT_Outline_Embolden(ctypes.byref(o._FT_Outline),strength*64)
    points=[(x/64,y/64) for x,y in o.points];flags=[t&1 for t in o.tags]
    x0,y0,x1,y1=[v/64 for v in (o.get_bbox().xMin,o.get_bbox().yMin,o.get_bbox().xMax,o.get_bbox().yMax)]
    if 0xac00<=i<=0xd7a3:
        vowel=((i-0xac00)//28)%21; final=(i-0xac00)%28
        hor=vowel in (8,12,13,17,18)
        adv=810 if hor else 900
        sx=min((adv-48)/(x1-x0),.915 if hor else 1.03)
        syy=(930 if final else 795)/(y1-y0)
        dx=(adv-(x0+x1)*sx)/2;dy=(290 if final else 325)-(y0+y1)*syy/2;r=27
    elif k==en:
        sx=1.115 if ch.islower() else 1.045;syy=1.086;dy=-59;r=25
        adv=adv*sx
        if ch in 'gjpqy':syy=1.02;dy=-39
        if ch in 'ilI':adv=max(adv,285);dx=(adv-(x0+x1)*sx)/2
    elif k==ja:
        sx=.90;syy=.934;adv=900;dy=-42
        if ch in ',;':adv=260 if ch==',' else 300;dx=(adv-(x0+x1)*sx)/2
    elif k==do:
        sx=syy=1.61;adv*=sx;dy=-35
        if ch=='x':sx=1.79;syy=1.83;adv=600;dx=(adv-(x0+x1)*sx)/2;dy=-49
    elif k==ko and 0x3130<=i<=0x318f:
        sx=syy=.9;adv*=sx;r=26;dy=-22
    elif k in [ko,sc] and (0x3400<=i<=0x9fff or i>=0x20000):
        sx=syy=.94;dx=30;dy=-6
    if ch in '★☆♥♡♠♣♧♤→←↑↓↖↗↘↙▲△▼▽◀◁▶▷●○◆◇■□':
        adv=870;sx=syy=min(813/(x1-x0),790/(y1-y0));dx=435-(x1+x0)*sx/2;dy=329-(y1+y0)*syy/2;r=30
    if circled or 0x249c<=i<=0x24b5 or ch in '♩♪♬×÷' or k==emoji:
        sx=syy=min(830/(x1-x0),810/(y1-y0));adv=round((x1-x0)*sx+70)
        if ch in '×÷':sx=syy=.94;adv=round((x1-x0)*sx+95)
        dx=(adv-(x0+x1)*sx)/2;dy=328-(y1+y0)*syy/2;r=25
    if ch in '，。！？￥％：；…':
        adv=310 if ch=='。' else 760 if ch=='…' else 1000
        sx=syy=.78 if ch in '，。' else .94 if ch=='…' else 1
        dx=(adv-(x0+x1)*sx)/2;dy=-100 if ch=='，' else -44;r=26
    g=Glyph();g.program=Program();g.program.fromBytecode([]);g.endPtsOfContours=[];g.flags=bytearray();g.coordinates=GlyphCoordinates()
    start=0
    inner_scale=1
    if circled and k==ko:
        inner=[];first=0
        for last in o.contours:
            contour=points[first:last+1];first=last+1
            if max(x for x,y in contour)-min(x for x,y in contour)<840:inner.extend(contour)
        if inner:inner_scale=253/max(hypot(x-500,y-380) for x,y in inner)
    for end in o.contours:
        pts,tags=smooth(points[start:end+1],flags[start:end+1],r)
        start=end+1
        if circled and k==ko:
            span=max(x for x,y in pts)-min(x for x,y in pts)
            scale=820/950 if span>925 else 584/870 if span>840 else min(inner_scale,.58 if i>=0x326e else .73 if i>=0x3260 or 0x2469<=i<=0x246e else .84)
            adv=888;sx=syy=scale;dx=444-500*scale;dy=326-380*scale
        g.coordinates.extend([(round(x*sx+dx),round(y*syy+dy)) for x,y in pts]);g.flags.extend(tags);g.endPtsOfContours.append(len(g.flags)-1)
    g.numberOfContours=len(g.endPtsOfContours);g.recalcBounds(None)
    if g.xMin==g.xMax or g.yMin==g.yMax:return
    if k in (ko,en,sc,ss):g.flags[0]|=64
    return g,(round(adv),g.xMin)

def build():
    init();glyphs={};metrics={};cmap={};src={}
    glyphs['.notdef'],metrics['.notdef']=make(0,ko,0)
    spaces={32:230,160:230,0x3000:1000,0x3164:900,0x200b:0,0x200c:0,0x200d:0,0x2060:0,0xfeff:0}
    codes=set.union(*(set(t.getBestCmap()) for t in meta.values()),set(spaces))
    for i in sorted(codes):
        n=f'uni{i:04X}' if i<65536 else f'u{i:X}'
        if i in spaces:
            glyphs[n]=Glyph();metrics[n]=(spaces[i],0);cmap[i]=n;continue
        if chr(i) in 'y4<>':
            glyphs[n],metrics[n]=lettering(chr(i));cmap[i]=n;src[i]='PuffArc';continue
        if i<32 or (ud.category(chr(i)) in ('Cc','Cf','Zs') and i!=0xad):continue
        for k in priority(i):
            gid=fonts[k].get_char_index(i)
            if not gid:continue
            result=make(i,k,gid)
            if result:
                glyphs[n],metrics[n]=result;cmap[i]=n;src[i]=k;break
    print(len(cmap),Counter(src.values()),flush=True)
    upper=max(getattr(g,'yMax',0) for g in glyphs.values());lower=min(getattr(g,'yMin',0) for g in glyphs.values());print(upper,lower)
    b=FontBuilder(1000,isTTF=True);b.setupGlyphOrder(list(glyphs));b.setupCharacterMap(cmap);b.setupGlyf(glyphs,calcGlyphBounds=False);b.setupHorizontalMetrics(metrics);b.setupHorizontalHeader(ascent=1000,descent=-300,lineGap=0)
    copyrights=list(dict.fromkeys(meta[k]['name'].getDebugName(0) for k in keys));copyrights.append('Copyright 2026 PuffArc CJK Project Authors')
    b.setupNameTable({'familyName':name,'styleName':'Regular','uniqueFontIdentifier':'1.000;PFAC;'+file.stem,'fullName':name+' Regular','psName':file.stem,'version':'Version 1.000','copyright':'\n'.join(copyrights),'licenseDescription':'This Font Software is licensed under the SIL Open Font License, Version 1.1. See accompanying licenses.','licenseInfoURL':'https://openfontlicense.org/open-font-license-official-text/'},mac=False)
    b.setupOS2(sTypoAscender=1000,sTypoDescender=-300,sTypoLineGap=0,usWinAscent=max(upper,1000),usWinDescent=max(-lower,300),fsType=0,fsSelection=192,version=4,usWeightClass=800,sCapHeight=701,sxHeight=500)
    b.font['OS/2'].recalcCodePageRanges(b.font)
    b.setupPost(keepGlyphNames=False);b.setupMaxp();b.save(file)
    lic=out/'Licenses';lic.mkdir(exist_ok=True)
    lines=[name+' 1.000','SIL Open Font License 1.1','Modified compilation with adjusted outlines, spacing and metrics.','',*copyrights,'']
    for k in keys:
        p=paths[k];l=p.parent/'OFL.txt';assert 'SIL OPEN FONT LICENSE Version 1.1' in l.read_text(encoding='utf8')
        shutil.copyfile(l,lic/(k+'-OFL.txt'))
        url='https://github.com/maoken-fonts/KNBobohei/releases/tag/v1.710' if k==bo else 'https://github.com/google/fonts/tree/main/ofl/'+k
        lines.extend([p.name,meta[k]['name'].getDebugName(5),url,'SHA256 '+hashlib.sha256(p.read_bytes()).hexdigest(),''])
    (lic/'NOTICE.txt').write_text('\n'.join(lines),encoding='utf8')
    (root/'研究'/'来源.tsv').write_text(''.join(f'{i:X}\t{k}\n' for i,k in src.items()),encoding='utf8')
if __name__=='__main__':build()
