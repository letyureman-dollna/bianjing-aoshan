"""从门额原稿提取笔画。字面、磨圆的外缘、侧壁及背面共用边界。"""
from pathlib import Path
from xml.etree import ElementTree
import json,re,sys,math
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'data/qa/shape-tools'))
from fontTools.svgLib.path import parse_path
from fontTools.pens.basePen import BasePen
import shapely as sh
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
class Trace(BasePen):
    def __init__(self,x,y,a,b):
        super().__init__(None)
        self.pose=lambda p:((x+p[0]*a)/2048-.5,.5-(y+b*p[1])/256)
        self.rings=[]
    def _moveTo(self,p):self.rings.append([p])
    def _lineTo(self,p):self.rings[-1].append(p)
    def _qCurveToOne(self,b,c):
        a=self.rings[-1][-1]
        n=max(2,min(14,math.ceil((math.dist(a,b)+math.dist(b,c))**.52*.55)))
        for i in range(n):
            t=(i+1)/n
            self._lineTo(tuple(x*(1-t)**2+2*y*(1-t)*t+z*t*t for x,y,z in zip(a,b,c)))
    def _curveToOne(self,b,c,d):
        a=self.rings[-1][-1]
        for i in range(12):
            t=(i+1)/12
            self._lineTo(tuple(x*(1-t)**3+3*y*(1-t)**2*t+3*z*(1-t)*t*t+w*t**3 for x,y,z,w in zip(a,b,c,d)))
    def draw(self):
        ink=sh.Polygon()
        for ring in self.rings:
            if len(ring)>2:ink=ink.symmetric_difference(sh.Polygon(ring).buffer(0))
        p=ink.buffer(3.33,quad_segs=3).simplify(.56)
        return [orient(sh.Polygon([self.pose(v) for v in poly.exterior.coords],
                      [[self.pose(v) for v in edge.coords] for edge in poly.interiors]))
                for poly in sh.get_parts(p) if poly.area>8]
def relief(outline,ratio):
    # 在实际长宽比下收边，横竖笔画的倒角等宽。
    from shapely.affinity import scale
    ink=scale(outline,xfact=ratio,yfact=1,origin=(0,0))
    contours=[ink,ink.buffer(-.0028,quad_segs=2),ink.buffer(-.0063,quad_segs=3)]
    heights=[.027,.0321,.0334]
    vertices={};faces=[]
    def vertex(pt,z):
        v=(round(pt[0]/ratio,8),round(pt[1],8),z)
        return vertices.setdefault(v,len(vertices))
    def mesh(p,low,hi,source=None,mat=0):
        for tri in sh.get_parts(sh.constrained_delaunay_triangles(p)):
            if tri.area<1e-13:continue
            ps=list(orient(tri).exterior.coords)[:3]
            ids=[vertex(q,low if source is not None and source.distance(sh.Point(q))<.0000005 else hi) for q in ps]
            if len(set(ids))<3:continue
            faces.append([mat,*ids])
    for i in [0,1]:
        mesh(contours[i].difference(contours[i+1]),heights[i],heights[i+1],contours[i].boundary,1)
    mesh(contours[-1],0,heights[-1])
    for s in (ink.exterior,*ink.interiors):
        for a,b in zip(s.coords,list(s.coords)[1:]):
            row=[vertex(a,-.004),vertex(b,-.004),vertex(b,heights[0]),vertex(a,heights[0])]
            if len(set(row))==4:faces.append([2,*row])
    for tri in sh.get_parts(sh.constrained_delaunay_triangles(ink)):
        ids=[vertex(q,-.004) for q in list(orient(tri,sign=-1).exterior.coords)[:3]]
        if len(set(ids))==3:faces.append([2,*ids])
    return [list(vertices),faces]
signs=[]
for i,g in enumerate(ElementTree.parse(root/'art/paint/signs.svg').getroot()):
    strokes=[]
    for p in g:
        if 'transform' not in p.attrib:continue
        params=[float(v) for v in re.findall(r'-?[\d.]+',p.attrib['transform'])]
        pen=Trace(*params)
        parse_path(p.attrib['d'],pen)
        outline=pen.draw()
        assert outline and all(q.is_valid for q in outline)
        ratio=[9.023/1.627,8.17*.704/1.41,5.78*.704/.98,5.78*.704/.98][i]
        strokes.append([relief(poly,ratio) for poly in outline])
    print('门额',i,len(strokes),sum(len(q[1]) for glyph in strokes for q in glyph))
    signs.append(strokes)
assert [len(z) for z in signs]==[6,3,5,5]
(root/'art/paint/lintels.json').write_text(json.dumps(signs,separators=(',',':')))
