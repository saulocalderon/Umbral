# SPDX-License-Identifier: MIT
# Umbral - gera a tabela markdown das estatisticas do inventario GeoSampa.
# Uso: python geosampa_tabela.py D:\UmbralAssets\mapa-sp
import json, os, sys
out = sys.argv[1]
S = json.load(open(os.path.join(out, "estatisticas-subprefeituras.json"), encoding="utf-8"))
F = json.load(open(os.path.join(out, "estatisticas-favelas.json"), encoding="utf-8"))
def br(n): return f"{n:,}".replace(",", ".")
def dec(x): return f"{x:.1f}".replace(".", ",")
rows = sorted(S.items(), key=lambda kv: -kv[1]["edificacoes"])
tot = sum(v["edificacoes"] for v in S.values()); toth = sum(v["com_altura"] for v in S.values())
# favelas por subprefeitura
fs = {}
for nm, v in F.items():
    if not v.get("area_poligono_m2"): continue
    sub = v.get("subprefeitura") or "?"
    d = fs.setdefault(sub, {"fav": 0, "area": 0.0, "n": 0, "gap": 0})
    d["fav"] += 1; d["area"] += v["area_poligono_m2"]; d["n"] += v["n"]
    if (v.get("taxa_ocupacao") or 0) < 0.25: d["gap"] += 1
L = ["| Subprefeitura | Edificações | Com altura | Mediana | P90 | Máx. | ≥ 50 m | Em favela | Favelas c/ ocupação < 25 % |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
for sub, v in rows:
    L.append(f"| {sub.title()} | {br(v['edificacoes'])} | {100*v['com_altura']/max(1,v['edificacoes']):.0f} % | {dec(v['altura_mediana_m'])} m | {dec(v['altura_p90_m'])} m | {dec(v['altura_max_m'])} m | {br(v['ge_50m'])} | {br(v['em_favela'])} | {fs.get(sub,{}).get('gap',0)} |")
L.append(f"| **Total** | **{br(tot)}** | **{100*toth/max(1,tot):.0f} %** | | | | **{br(sum(v['ge_50m'] for v in S.values()))}** | **{br(sum(v['em_favela'] for v in S.values()))}** | **{sum(d['gap'] for d in fs.values())}** |")
nfav = len([v for v in F.values() if v.get("area_poligono_m2")])
zero = [nm for nm, v in F.items() if v.get("area_poligono_m2") and v["n"] == 0]
lowg = sorted([(nm, v) for nm, v in F.items() if v.get("area_poligono_m2", 0) > 20000 and (v.get("taxa_ocupacao") or 0) < 0.25], key=lambda kv: -kv[1]["area_poligono_m2"])[:15]
L2 = [f"Favelas na camada HABISP: {br(nfav)}; sem nenhuma edificação do GeoSampa dentro: {br(len(zero))}; com taxa de ocupação < 25 %: {br(sum(1 for v in F.values() if v.get('area_poligono_m2') and (v.get('taxa_ocupacao') or 0) < 0.25))}.", "", "Maiores lacunas (favelas > 2 ha com ocupação < 25 %):", "", "| Favela | Subprefeitura | Área (ha) | Edificações | Ocupação |", "|---|---|---:|---:|---:|"]
for nm, v in lowg:
    L2.append(f"| {nm} | {(v.get('subprefeitura') or '?').title()} | {dec(v['area_poligono_m2']/1e4)} | {br(v['n'])} | {100*(v.get('taxa_ocupacao') or 0):.0f} % |")
hel = {nm: v for nm, v in F.items() if "heli" in nm.lower()}
L2 += ["", "Heliópolis (polígonos HABISP com esse nome): " + "; ".join(f"{nm}: {br(v['n'])} edificações, {dec((v.get('area_poligono_m2') or 0)/1e4)} ha, ocupação {100*(v.get('taxa_ocupacao') or 0):.0f} %" for nm, v in hel.items())]
open(os.path.join(out, "tabela-subprefeituras.md"), "w", encoding="utf-8").write("\n".join(L) + "\n\n" + "\n".join(L2) + "\n")
print("\n".join(L)); print("\n".join(L2))
