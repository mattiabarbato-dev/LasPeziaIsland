import xml.etree.ElementTree as ET, math
LAT0, LON0 = 44.1062178, 9.8258703
def load(path):
    t = ET.parse(path).getroot()
    nodes, ways, rels = {}, {}, {}
    for n in t.findall('node'):
        nodes[n.get('id')] = (float(n.get('lat')), float(n.get('lon')), {k.get('k'):k.get('v') for k in n.findall('tag')})
    for w in t.findall('way'):
        ways[w.get('id')] = ([nd.get('ref') for nd in w.findall('nd')], {k.get('k'):k.get('v') for k in w.findall('tag')})
    for r in t.findall('relation'):
        rels[r.get('id')] = ([(m.get('type'), m.get('ref'), m.get('role')) for m in r.findall('member')], {k.get('k'):k.get('v') for k in r.findall('tag')})
    return nodes, ways, rels
R = 6378137.0
def en(lat, lon, lat0=None, lon0=None):
    lat0 = LAT0 if lat0 is None else lat0; lon0 = LON0 if lon0 is None else lon0
    e = math.radians(lon-lon0)*R*math.cos(math.radians(lat0)); n = math.radians(lat-lat0)*R
    return e, n
S, C = math.sin(math.radians(41.3)), math.cos(math.radians(41.3))
def xy(e, n):
    return (S*e + C*n, -C*e + S*n)
def area(poly):
    a = 0
    for i in range(len(poly)-1):
        a += poly[i][0]*poly[i+1][1]-poly[i+1][0]*poly[i][1]
    return a/2
def centroid(poly):
    A = area(poly); cx = cy = 0
    for i in range(len(poly)-1):
        f = poly[i][0]*poly[i+1][1]-poly[i+1][0]*poly[i][1]
        cx += (poly[i][0]+poly[i+1][0])*f; cy += (poly[i][1]+poly[i+1][1])*f
    return cx/(6*A), cy/(6*A)
def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx-ax, by-ay; L = dx*dx+dy*dy
    t = 0 if L == 0 else max(0, min(1, ((px-ax)*dx+(py-ay)*dy)/L))
    return math.hypot(px-ax-t*dx, py-ay-t*dy)
def poly_dist(p, poly):
    return min(seg_dist(p, poly[i], poly[i+1]) for i in range(len(poly)-1))
def inside(p, poly):
    x, y = p; c = False
    for i in range(len(poly)-1):
        x1, y1 = poly[i]; x2, y2 = poly[i+1]
        if (y1 > y) != (y2 > y) and x < (x2-x1)*(y-y1)/(y2-y1)+x1: c = not c
    return c
