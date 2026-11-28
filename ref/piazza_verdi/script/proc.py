import sys, math, json, csv, os; sys.path.insert(0, sys.argv[1])
from osmlib import *
nodes, ways, rels = load(sys.argv[2]); OUT=sys.argv[3]; os.makedirs(OUT,exist_ok=True)
SQ='514984616'
def pts(nds): return [en(*nodes[i][:2]) for i in nds if i in nodes]
sqE=pts(ways[SQ][0]); sqL=[xy(*p) for p in sqE]
def r2(p): return [round(p[0],2),round(p[1],2)]
feats_L=[]; feats_E=[]
def add(geomtype, coordsE, props):
    if geomtype=='Point': cL=r2(xy(*coordsE)); cE=r2(coordsE)
    elif geomtype=='LineString': cL=[r2(xy(*p)) for p in coordsE]; cE=[r2(p) for p in coordsE]
    else: cL=[[r2(xy(*p)) for p in ring] for ring in coordsE]; cE=[[r2(p) for p in ring] for ring in coordsE]
    feats_L.append(dict(type='Feature',geometry=dict(type=geomtype,coordinates=cL),properties=props))
    feats_E.append(dict(type='Feature',geometry=dict(type=geomtype,coordinates=cE),properties=props))
# multipolygon building outers
mp={}
for rid,(mem,t) in rels.items():
    if t.get('building'):
        for typ,ref,role in mem:
            if typ=='way' and role=='outer' and ref in ways: mp[ref]=('rel'+rid,t)
add('Polygon',[sqE],dict(osm='way/'+SQ,kind='square',**ways[SQ][1]))
bcsv=[]; bl=[]
for wid,(nds,t) in ways.items():
    tt=t; src='way/'+wid
    if wid in mp: src,tt=mp[wid][0], {**mp[wid][1], **t}
    if not tt.get('building') or len(nds)<4 or nds[0]!=nds[-1]: continue
    P=pts(nds); L=[xy(*p) for p in P]
    d=min(min(poly_dist(p,sqL) for p in L), min(poly_dist(q,L) for q in sqL))
    if any(inside(p,sqL) for p in L) or any(inside(q,L) for q in sqL): d=0
    if d>70: continue
    c=centroid(L)
    props=dict(osm=src,kind='building',dist_piazza_m=round(d,1),building=tt.get('building'),levels=tt.get('building:levels',''),name=tt.get('name',''),wikidata=tt.get('wikidata',''),height=tt.get('height',''),roof_shape=tt.get('roof:shape',''),colour=tt.get('building:colour',''),material=tt.get('building:material',''))
    add('Polygon',[P],props)
    bl.append((src,d,abs(area(L)),c,tt))
    for k,(p,q) in enumerate(zip(L,P)): bcsv.append([src,k,round(p[0],2),round(p[1],2),round(q[0],2),round(q[1],2),tt.get('building'),tt.get('building:levels',''),tt.get('name',''),round(d,1)])
with open(os.path.join(OUT,'edifici_impronte_locale.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['osm','vertice','X','Y','E','N','building','building_levels_osm','nome','dist_piazza_m']); w.writerows(bcsv)
# roads & other linear/areal features within 120 m
vcsv=[]
for wid,(nds,t) in ways.items():
    if t.get('building'): continue
    keys=('highway','natural','leisure','landuse','amenity','barrier','man_made','area:highway','place','tourism','historic','railway','footway','landcover')
    if not any(k in t for k in keys): continue
    P=pts(nds); L=[xy(*p) for p in P]
    if not L or min(math.hypot(*p) for p in L)>160: continue
    closed = nds[0]==nds[-1] and len(nds)>3 and not t.get('highway') or t.get('area')=='yes'
    props=dict(osm='way/'+wid,kind='area' if closed else 'line',**t)
    add('Polygon' if closed else 'LineString',[P] if closed else P,props)
    if t.get('highway'):
        vcsv.append(['way/'+wid,t.get('name',''),t.get('highway',''),t.get('surface',''),t.get('width',''),t.get('lanes',''),t.get('oneway',''),' '.join('(%.2f;%.2f)'%p for p in L)])
with open(os.path.join(OUT,'vie_osm_locale.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['osm','nome','highway','surface','width','lanes','oneway','punti_XY_locali']); w.writerows(vcsv)
pc=[]
for nid,(la,lo,t) in nodes.items():
    if not t: continue
    if set(t)<= {'source','created_by'}: continue
    p=en(la,lo); X,Y=xy(*p)
    if math.hypot(X,Y)>150: continue
    if 'entrance' in t and len(t)<=8 and 'name' not in t: tipo='entrance'
    else:
        tipo=next((k+'='+t[k] for k in ('amenity','shop','tourism','highway','natural','man_made','leisure','office','historic','emergency','railway','public_transport','barrier','entrance','craft','healthcare','power','advertising','traffic_sign') if k in t),'altro')
    add('Point',p,dict(osm='node/'+nid,kind='point',tipo=tipo,**t))
    pc.append(['node/'+nid,round(X,2),round(Y,2),round(p[0],2),round(p[1],2),tipo,t.get('name',''),';'.join('%s=%s'%kv for kv in sorted(t.items()))])
pc.sort(key=lambda r:(r[5],r[1]))
with open(os.path.join(OUT,'punti_osm_locale.csv'),'w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['osm','X','Y','E','N','tipo','nome','tag']); w.writerows(pc)
note='Coordinate locali in metri: origine = centroide d area della Piazza Giuseppe Verdi (OSM way 514984616), lat 44.1062178 lon 9.8258703; terna LOCALE DI PROGETTO: X = azimut 41,3 gradi (come la passeggiata; coincide con l asse lungo della piazza), Y = azimut 311,3 gradi, Z in alto; X = 0,660 E + 0,751 N, Y = -0,751 E + 0,660 N. Dati (c) OpenStreetMap contributors, ODbL. Estratto Overpass 2026-11-28.'
json.dump(dict(type='FeatureCollection',name='piazza_verdi_locale_progetto',note=note,features=feats_L),open(os.path.join(OUT,'piazza_verdi_osm_locale.geojson'),'w',encoding='utf-8'),ensure_ascii=False,indent=0)
json.dump(dict(type='FeatureCollection',name='piazza_verdi_EN',note=note.replace('terna LOCALE DI PROGETTO','qui invece E/N (Est, Nord) in metri, stessa origine'),features=feats_E),open(os.path.join(OUT,'piazza_verdi_osm_EN.geojson'),'w',encoding='utf-8'),ensure_ascii=False,indent=0)
bl.sort(key=lambda b:b[1])
for b in bl:
    if b[1]<=25: print('B %-16s d=%5.1f A=%6.0f c=(%.1f;%.1f) %s'%(b[0],b[1],b[2],b[3][0],b[3][1],{k:v for k,v in b[4].items() if k in('building','building:levels','name','wikidata','addr:street','addr:housenumber','height')}))
