# 1brau - teste visual do MASP: prepara scene.json a partir de um extrato do OpenStreetMap.
# Dados: (c) colaboradores do OpenStreetMap, licenca ODbL 1.0. O extrato e o scene.json ficam
# fora do repositorio.
# Uso: python prep_scene.py --osm <pasta-de-trabalho>/osm.json --out <pasta-de-trabalho>/scene.json
# Requer: shapely 2.x
import argparse, json, math, random, re
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union, linemerge
from shapely import affinity
ap = argparse.ArgumentParser(description='Converte um extrato Overpass (JSON) do entorno do MASP em scene.json para o Unreal.')
ap.add_argument('--osm', default='osm.json', help='extrato Overpass JSON (consulta em overpass_masp.ql)')
ap.add_argument('--out', default='scene.json', help='arquivo de cena gerado (dados OSM, ODbL: nao vai para o Git)')
ap.add_argument('--masp-way', type=int, default=1370081491, help='id do way do MASP no OSM')
args = ap.parse_args()
d=json.load(open(args.osm, encoding='utf-8'))['elements']
masp=[e for e in d if e['type']=='way' and e['id']==args.masp_way][0]
lat0=sum(p['lat'] for p in masp['geometry'])/len(masp['geometry'])
lon0=sum(p['lon'] for p in masp['geometry'])/len(masp['geometry'])
R=6378137.0
def xy(p): return ((p['lon']-lon0)*math.pi/180*R*math.cos(lat0*math.pi/180),(p['lat']-lat0)*math.pi/180*R)
def ringpoly(geom): 
    pts=[xy(p) for p in geom]
    return Polygon(pts) if len(pts)>=3 else None
def elpoly(e):
    if e['type']=='way':
        return ringpoly(e['geometry'])
    outers=[m for m in e.get('members',[]) if m.get('role')=='outer' and 'geometry' in m]
    lines=[LineString([xy(p) for p in m['geometry']]) for m in outers]
    from shapely.ops import polygonize
    polys=list(polygonize(unary_union(lines)))
    return unary_union(polys) if polys else None
def num(s):
    if not s: return None
    vals=[float(x.replace(',','.')) for x in re.findall(r'[\d.,]+',s) if re.match(r'^\d',x)]
    return max(vals) if vals else None
def rects(poly, res=2.0):
    """approximate polygon by oriented boxes: returns list of (cx,cy,sx,sy,yaw_deg_enu)"""
    mrr=poly.minimum_rotated_rectangle
    c=list(mrr.exterior.coords)
    e1=(c[1][0]-c[0][0],c[1][1]-c[0][1]); e2=(c[2][0]-c[1][0],c[2][1]-c[1][1])
    ang=math.atan2(e1[1],e1[0])
    if poly.area/ max(mrr.area,1e-6) > 0.85:
        cx,cy=mrr.centroid.x,mrr.centroid.y
        return [(cx,cy,math.hypot(*e1),math.hypot(*e2),math.degrees(ang))]
    # rasterize in rotated frame
    p=affinity.rotate(poly,-ang,origin=(0,0),use_radians=True)
    minx,miny,maxx,maxy=p.bounds
    out=[]; y=miny
    while y<maxy:
        strip=p.intersection(box(minx-1,y,maxx+1,min(y+res,maxy)))
        geoms=getattr(strip,'geoms',[strip])
        for g in geoms:
            if g.is_empty or g.area<1: continue
            bx0,by0,bx1,by1=g.bounds
            # use the width that covers majority: shrink by area ratio
            w=g.area/(by1-by0); cxr=(bx0+bx1)/2
            # rotate back center
            ca,sa=math.cos(ang),math.sin(ang); cyr=(by0+by1)/2
            out.append((cxr*ca-cyr*sa, cxr*sa+cyr*ca, w, by1-by0, math.degrees(ang)))
        y+=res
    return out
scene={'origin':[lat0,lon0],'buildings':[],'roads':[],'parks':[],'trees':[]}
# MASP frame from its footprint
mp=ringpoly(masp['geometry']); mrr=mp.minimum_rotated_rectangle; c=list(mrr.exterior.coords)
edges=[(c[i],c[i+1]) for i in range(4)]
L=max(edges,key=lambda e:math.hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]))
mang=math.degrees(math.atan2(L[1][1]-L[0][1],L[1][0]-L[0][0]))
dims=sorted([math.hypot(e[1][0]-e[0][0],e[1][1]-e[0][1]) for e in edges[:2]])
scene['masp']={'cx':mrr.centroid.x,'cy':mrr.centroid.y,'yaw_enu':mang,'osm_dims':dims,'osm_min_h':8.4,'osm_h':24.75}
# paulista direction: which side
pl=[e for e in d if e.get('tags',{}).get('name')=='Avenida Paulista']
pline=unary_union([LineString([xy(p) for p in e['geometry']]) for e in pl])
np_=pline.interpolate(pline.project(Point(mrr.centroid.x,mrr.centroid.y)))
scene['masp']['paulista_pt']=[np_.x,np_.y]
skip={args.masp_way}
random.seed(7)
for e in d:
    t=e.get('tags',{})
    if 'building' in t and e['id'] not in skip:
        g=elpoly(e)
        if g is None or g.is_empty: continue
        if not g.is_valid: g=g.buffer(0)
        h=num(t.get('height')) or (num(t.get('building:levels')) or 3)*3.2
        mh=num(t.get('min_height')) or 0
        if mh>=h: mh=0
        if t.get('layer','').startswith('-'): continue
        for pg in getattr(g,'geoms',[g]):
            if pg.area<6: continue
            if pg.centroid.distance(Point(0,0))>290: continue
            for r in rects(pg,res=3.0):
                scene['buildings'].append({'r':[round(v,2) for v in r],'h':h,'mh':mh,'name':t.get('name',''),'id':e['id']})
    elif 'highway' in t:
        hw=t['highway']
        w={'trunk':14,'primary':12,'secondary':10,'tertiary':9,'residential':7,'unclassified':7,'living_street':6,'pedestrian':5}.get(hw,7)
        if t.get('name')=='Avenida Paulista': w=13.5
        if hw=='pedestrian' or t.get('tunnel') in ('yes','building_passage') or t.get('layer','').startswith('-'): continue
        pts=[xy(p) for p in e['geometry']]
        for a,b in zip(pts,pts[1:]):
            L_=math.hypot(b[0]-a[0],b[1]-a[1])
            if L_<0.5: continue
            scene['roads'].append([round((a[0]+b[0])/2,2),round((a[1]+b[1])/2,2),round(L_+w*0.5,2),w,round(math.degrees(math.atan2(b[1]-a[1],b[0]-a[0])),2),1 if t.get('name')=='Avenida Paulista' else 0])
    elif t.get('leisure')=='park' and not t.get('layer','').startswith('-'):
        g=elpoly(e)
        if g is None or g.is_empty: continue
        g=g.buffer(0)
        for r in rects(g,res=4.0): scene['parks'].append([round(v,2) for v in r])
        # trees
        dens=1/90 if 'Trianon' in t.get('name','') else 1/200
        n=min(int(g.area*dens),260)
        minx,miny,maxx,maxy=g.bounds; k=0; tries=0
        while k<n and tries<20000:
            tries+=1
            p=Point(random.uniform(minx,maxx),random.uniform(miny,maxy))
            if g.contains(p):
                scene['trees'].append([round(p.x,1),round(p.y,1),round(random.uniform(9,18),1),round(random.uniform(5,9),1)]); k+=1
        print('park',t.get('name'),round(g.area),n)
json.dump(scene,open(args.out,'w', encoding='utf-8'))
print('masp',scene['masp'])
print(len(scene['buildings']),len(scene['roads']),len(scene['parks']),len(scene['trees']))
