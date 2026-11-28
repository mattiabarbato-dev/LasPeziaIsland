import json, urllib.request, urllib.parse, sys, os, re, time
def get(req):
    for k in range(6):
        try: return urllib.request.urlopen(req).read()
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(10*(k+1)); continue
            raise

UA={'User-Agent':'geo-research-client/1.0'}
data=json.load(open(sys.argv[1],encoding='utf-8')); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
keep=['Piazza Giuseppe Verdi - La Spezia (IT42)','La Spezia - Comune di La Spezia - 2024-09-30','File:La Spezia piazza Verdi.jpg','Notturno della fontana','File:Piazza Verdi, La Spezia.jpg','File:La Spezia-palazzo poste.jpg','File:La Spezia - Palazzo delle Poste.jpg','File:Mazzoni Post La Spezia.JPG','Palais Gouvernement - La Spezia','Palais Studi Umberto I','File:La Spezia - Piazza Verdi.jpg','Grattacielo Bibbiani']
sel=[d for d in data if any(k in d['title'] for k in keep) and d['lic'] in ('CC BY-SA 4.0','CC BY-SA 3.0','CC BY-SA 3.0 de','Public domain','CC0','CC BY 2.0','CC BY 4.0')]
res=[]
for d in sel:
    name=re.sub(r'[^A-Za-z0-9._-]+','_',d['title'][5:])
    u=d['url']
    if d['w'] and d['w']>2560:
        r=json.loads(get(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',titles=d['title'],prop='imageinfo',iiprop='url',iiurlwidth=2560,format='json')),headers=UA)))
        u=list(r['query']['pages'].values())[0]['imageinfo'][0]['thumburl']
    p=os.path.join(out,name)
    if not os.path.exists(p):
        open(p,"wb").write(get(urllib.request.Request(u,headers=UA))); time.sleep(5)
    d['file']=name; res.append(d); print(d['lic'],name,os.path.getsize(p))
json.dump(res,open(os.path.join(sys.argv[3]),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
