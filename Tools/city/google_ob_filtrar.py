# SPDX-License-Identifier: MIT
# Umbral - le o arquivo do Google Open Buildings v3 (celula S2 94cf, nivel 6) em streaming e guarda so o retangulo de Sao Paulo.
# Dados: Google Open Buildings v3, CC BY 4.0 ou ODbL. Uso: curl -s https://storage.googleapis.com/open-buildings-data/v3/polygons_s2_level_6_gzip_no_header/94cf_buildings.csv.gz | zcat | python google_ob_filtrar.py
import sys, csv, gzip, json
csv.field_size_limit(10**7)
W,S,E,N=-46.84,-24.01,-46.35,-23.35
n=0;k=0
out=gzip.open('gob_sp_v3.csv.gz','wt',encoding='utf-8',newline='')
w=csv.writer(out)
w.writerow(['lat','lon','area_m2','confidence','wkt'])
for r in csv.reader(sys.stdin):
    n+=1
    lat=float(r[0]);lon=float(r[1])
    if W<=lon<=E and S<=lat<=N:
        w.writerow([r[0],r[1],r[2],r[3],r[4]]);k+=1
    if n%1000000==0: print(n,k,flush=True)
print('total',n,'kept',k,flush=True)
out.close()
