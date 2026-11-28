import json, urllib.request, urllib.parse, sys
UA={'User-Agent':'geo-research-client/1.0'}
def api(**p):
    p.update(format='json'); u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p)
    return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA)))
titles=set()
for cat in ['Category:Piazza Giuseppe Verdi (La Spezia)','Category:Palazzo delle Poste (La Spezia)']:
    r=api(action='query',list='categorymembers',cmtitle=cat,cmlimit=500,cmtype='file|subcat')
    for m in r['query']['categorymembers']:
        if m['ns']==14:
            r2=api(action='query',list='categorymembers',cmtitle=m['title'],cmlimit=500,cmtype='file')
            for m2 in r2['query']['categorymembers']: titles.add((m2['title'],m['title']))
        else: titles.add((m['title'],cat))
for c in [(44.10619,9.82571,150),(44.10667,9.82644,100)]:
    r=api(action='query',list='geosearch',gscoord='%f|%f'%c[:2],gsradius=c[2],gslimit=100,gsnamespace=6)
    for m in r['query']['geosearch']: titles.add((m['title'],'geo %.0fm'%m['dist']))
# search
r=api(action='query',list='search',srsearch='Buren Spezia',srnamespace=6,srlimit=50)
for m in r['query']['search']: titles.add((m['title'],'search Buren'))
r=api(action='query',list='search',srsearch='"piazza Verdi" Spezia',srnamespace=6,srlimit=50)
for m in r['query']['search']: titles.add((m['title'],'search Verdi'))
out=[]
tl=sorted(titles)
seen={}
for t,src in tl: seen.setdefault(t,[]).append(src)
names=list(seen)
for i in range(0,len(names),40):
    r=api(action='query',titles='|'.join(names[i:i+40]),prop='imageinfo',iiprop='url|extmetadata|size',iiextmetadatafilter='LicenseShortName|Artist|DateTimeOriginal|ImageDescription|GPSLatitude|GPSLongitude')
    for pg in r['query']['pages'].values():
        ii=pg.get('imageinfo',[{}])[0]; md=ii.get('extmetadata',{})
        g=lambda k: md.get(k,{}).get('value','')
        out.append(dict(title=pg['title'],src=seen[pg['title']],lic=g('LicenseShortName'),artist=g('Artist'),date=g('DateTimeOriginal'),desc=g('ImageDescription')[:200],w=ii.get('width'),h=ii.get('height'),url=ii.get('url'),page=ii.get('descriptionurl'),lat=g('GPSLatitude'),lon=g('GPSLongitude')))
json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
for o in out: print(o['lic'],'|',o['w'],'x',o['h'],'|',o['title'],'|',o['src'],'|',o['date'][:10],'|',o['desc'][:90].replace('\n',' '))
