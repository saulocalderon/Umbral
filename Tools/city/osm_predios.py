# SPDX-License-Identifier: MIT
# Extrai predios do OSM (centroide, area, altura, andares) de um .pbf dentro de um bbox. Dados: ODbL.
import sys, osmium, math, numpy as np, json
W,S,E,N=-46.84,-24.01,-46.35,-23.35
class H(osmium.SimpleHandler):
    def __init__(self):
        super().__init__(); self.lon=[];self.lat=[];self.ar=[];self.h=[];self.lv=[];self.tall=[];self.n=0
    def area(self,a):
        t=a.tags
        if 'building' not in t: return
        self.n+=1
        try:
            ring=next(iter(a.outer_rings()))
            xs=np.fromiter((n.lon for n in ring),float); ys=np.fromiter((n.lat for n in ring),float)
        except Exception: return
        cx,cy=xs.mean(),ys.mean()
        if not(W<=cx<=E and S<=cy<=N): return
        k=111320.0; X=(xs-cx)*k*math.cos(math.radians(cy)); Y=(ys-cy)*k
        ar=abs(0.5*np.sum(X[:-1]*Y[1:]-X[1:]*Y[:-1]))
        def num(s):
            try: return float(str(s).lower().replace('m','').replace(',','.').strip())
            except: return float('nan')
        h=num(t.get('height')) if 'height' in t else float('nan'); lv=num(t.get('building:levels')) if 'building:levels' in t else float('nan')
        self.lon.append(cx);self.lat.append(cy);self.ar.append(ar);self.h.append(h);self.lv.append(lv)
        if (h==h and h>=100) or 'name' in t and (h==h and h>=60): self.tall.append({'lon':cx,'lat':cy,'h':h,'name':t.get('name'),'area':ar})
h=H(); h.apply_file(sys.argv[1],locations=True,idx='flex_mem')
np.savez_compressed(sys.argv[2],lon=np.array(h.lon),lat=np.array(h.lat),area=np.array(h.ar),h=np.array(h.h),lv=np.array(h.lv))
json.dump(h.tall,open(sys.argv[2]+'.tall.json','w',encoding='utf-8'),ensure_ascii=False)
print('predios totais regiao',h.n,'no bbox',len(h.lon))
