import sys, json, math, csv, os; sys.path.insert(0, sys.argv[1])
from osmlib import *
D=sys.argv[2]; OSMDIR=sys.argv[3]
def L(lon,lat): return xy(*en(lat,lon))
B=json.load(open(D+'/NC5_L6871.geojson'))['features']; P=json.load(open(D+'/NC5_L6911.geojson'))['features']
for f in ['L6875','L6885','L6938']:
    for ft in json.load(open(D+'/NC5_%s.geojson'%f))['features']:
        g=ft['geometry']; c=g['coordinates']
        while isinstance(c[0],list): c=c[0]
        print(f, ft['properties'].get('descr_manuf_ty') or {k:v for k,v in ft['properties'].items() if k.startswith('descr')}, '(%.1f;%.1f)'%L(c[0],c[1]), c[2] if len(c)>2 else '')
pts=[]
for p in P:
    lon,lat,z=p['geometry']['coordinates']; pts.append((L(lon,lat),z,p['properties']['descr_pt_quo_sed'],p['properties']['id1']))
# osm footprints
osm={}
for r in csv.DictReader(open(OSMDIR+'/edifici_impronte_locale.csv',encoding='utf-8')):
    osm.setdefault(r['osm'],[]).append((float(r['X']),float(r['Y'])))
osm_d={r['osm']:float(r['dist_piazza_m']) for r in csv.DictReader(open(OSMDIR+'/edifici_impronte_locale.csv',encoding='utf-8'))}
rows=[]
for b in B:
    ring=b['geometry']['coordinates'][0] if b['geometry']['type']=='Polygon' else b['geometry']['coordinates'][0][0]
    poly=[L(c[0],c[1]) for c in ring]; zpoly=ring[0][2] if len(ring[0])>2 else None
    if poly[0]!=poly[-1]: poly.append(poly[0])
    c=centroid(poly)
    if abs(c[0])>175 or abs(c[1])>110: continue
    gr=[z for (q,z,d,i) in pts if 'gronda' in d and inside(q,poly)]
    gq=[(q,z) for (q,z,d,i) in pts if 'gronda' in d and inside(q,poly)]
    pi=[z2 for (q,z) in gq for (q2,z2,d2,i2) in pts if 'piede' in d2 and math.hypot(q[0]-q2[0],q[1]-q2[1])<0.5]
    metodo='stesso punto'
    if not pi:
        cand=sorted([(min(poly_dist(q2,poly),999) if not inside(q2,poly) else 0,z2) for (q2,z2,d2,i2) in pts if 'piede' in d2 or d2=='suolo'])
        if cand and cand[0][0]<25: pi=[cand[0][1]]; metodo='piede piu vicino a %.0f m'%cand[0][0]
        else: metodo='nessun piede'
    m=[k for k,v in osm.items() if inside(c,v+[v[0]])] or [k for k,v in osm.items() if any(inside(q,poly) for q in v)]
    pr=b['properties']
    rows.append(dict(nc5_id=pr['id1'],osm=';'.join(m),dist_piazza_osm=min([osm_d[k] for k in m],default=''),cx=round(c[0],1),cy=round(c[1],1),area=round(abs(area(poly))),z_gronda_geom=zpoly,z_gronda_max=max(gr) if gr else '',z_gronda_min=min(gr) if gr else '',n_gronda=len(gr),z_piede_min=min(pi) if pi else '',z_piede_max=max(pi) if pi else '',n_piede=len(pi),metodo_piede=metodo,
      altezza_gronda=round((max(gr) if gr else zpoly)-min(pi),1) if pi and (gr or zpoly) else '',uso=pr.get('descr_edifc_uso'),tipo=pr.get('descr_edifc_ty'),monumentale=pr.get('descr_edifc_mon'),stato=pr.get('descr_edifc_stat')))
rows.sort(key=lambda r:(r['dist_piazza_osm'] if r['dist_piazza_osm']!='' else 999))
with open(D+'/nc5_altezze_edifici.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows:
    if r['dist_piazza_osm']!='' and r['dist_piazza_osm']<=40: print(r)
with open(D+'/nc5_punti_quotati_locale.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['nc5_id','X','Y','quota_m_slm','sede'])
    for (q,z,d,i) in pts: w.writerow([i,round(q[0],2),round(q[1],2),z,d])
print('--- punti suolo/piede nella piazza')
for (q,z,d,i) in sorted(pts,key=lambda t:t[0][0]):
    if -100<q[0]<100 and -26<q[1]<36 and 'gronda' not in d: print('(%.1f;%.1f) %.2f %s'%(q[0],q[1],z,d))
