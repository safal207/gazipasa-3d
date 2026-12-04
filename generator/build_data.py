from pathlib import Path
from collections import Counter
import math
import re
import json
import base64
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
import shapely
from shapely.geometry import LineString, Polygon, box
from shapely.ops import polygonize, unary_union, linemerge

HERE = Path(__file__).parent
DATA = HERE / 'data'
W, S, E, N = 32.235, 36.233, 32.354, 36.331
ORIGIN = ((W+E)/2, (S+N)/2)
SCALE = (111195 * math.cos(math.radians(ORIGIN[1])), 111195)
EXAG = 1.65

def project(lon,lat):
    return ((lon-ORIGIN[0])*SCALE[0], (lat-ORIGIN[1])*SCALE[1])

def tags(element):
    return {t.get('k'): t.get('v') for t in element.iter('tag')}

nodes, ways = {}, {}
for file in sorted(DATA.glob('osm-*.xml')):
    root = ET.parse(file).getroot()
    for node in root.iter('node'):
        nodes[node.get('id')] = project(float(node.get('lon')), float(node.get('lat')))
    for way in root.iter('way'):
        ways[way.get('id')] = ([nd.get('ref') for nd in way.iter('nd')], tags(way))
features = {key: (np.array([nodes[p] for p in refs]), info)
            for key, (refs, info) in ways.items()
            if len(refs)>1 and all(p in nodes for p in refs)}
x0,y0 = project(W,S)
x1,y1 = project(E,N)
bounds = box(x0,y0,x1,y1)
counts = Counter()
coasts = [LineString(pts) for pts,t in features.values() if t.get('natural') == 'coastline']
coast = unary_union(coasts).intersection(bounds)
polygons = list(polygonize(unary_union([bounds.boundary,coast])))
assert len(polygons) >= 2, 'The coast must divide land from water'
sea = next(p for p in polygons if p.covers(shapely.Point(x0+10,y0+10)))
coast_parts = list(shapely.get_parts(coast))
print('Coast parts',len(coast_parts),'sea fraction',round(sea.area/bounds.area,3))

nx,ny = 353,361
xs,ys = np.linspace(x0,x1,nx),np.linspace(y0,y1,ny)
dx,dy = xs[1]-xs[0],ys[1]-ys[0]
xx,yy = np.meshgrid(xs,ys)
gx = (xx/SCALE[0]+ORIGIN[0]+180)/360*(2**13)*256
lat = (yy/SCALE[1]+ORIGIN[1])*np.pi/180
gy = (1-np.arcsinh(np.tan(lat))/np.pi)/2*(2**13)*256
tiles = {}
for path in DATA.glob('terrain-13-*.png'):
    _,_,x,y = path.stem.split('-')
    rgb = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    tiles[int(x),int(y)] = rgb[:,:,0]*256+rgb[:,:,1]+rgb[:,:,2]/256-32768
mx,my=min(x for x,y in tiles),min(y for x,y in tiles)
raster = np.zeros(((max(y for x,y in tiles)-my+1)*256,(max(x for x,y in tiles)-mx+1)*256),np.float32)
for (x,y),tile in tiles.items():
    raster[(y-my)*256:(y-my+1)*256,(x-mx)*256:(x-mx+1)*256]=tile
raw = map_coordinates(raster,[gy-my*256-.5,gx-mx*256-.5],order=1,mode='nearest')
ocean = shapely.contains_xy(sea,np.clip(xx,x0+.001,x1-.001),np.clip(yy,y0+.001,y1-.001))
assert .23 < np.mean(ocean) < .50
distance = shapely.distance(shapely.points(xx,yy),coast)
runway,rt = features['103010309']
start,end = runway[0],runway[-1]
# Use the published threshold elevations as a longitudinal grade for the runway.
if start[0]>end[0]:
    start,end=end,start
segment=end-start
runlen=float(np.linalg.norm(segment))
direction=segment/runlen
normal=np.array([-direction[1],direction[0]])
fraction=np.clip(((xx-start[0])*direction[0]+(yy-start[1])*direction[1])/runlen,0,1)
offset=np.hypot(xx-start[0]-fraction*segment[0], yy-start[1]-fraction*segment[1])
graded=15.85+fraction*(38.40-15.85)
mix=np.clip((119-offset)/82,0,1)
raw=raw*(1-mix)+graded*mix
h = np.where(ocean,0,np.maximum(.45,raw))*EXAG

def ground(points):
    pts=np.asarray(points)
    gx=np.clip((pts[...,0]-x0)/dx,0,nx-1.00001)
    gy=np.clip((pts[...,1]-y0)/dy,0,ny-1.00001)
    ix,iy=gx.astype(int),gy.astype(int)
    fx,fy=gx-ix,gy-iy
    a,b,c,d=h[iy,ix],h[iy,ix+1],h[iy+1,ix+1],h[iy+1,ix]
    return np.where(fx>=fy,a+(b-a)*fx+(c-b)*fy,a+(c-d)*fx+(d-a)*fy)

def to_rgb(html):
    return np.array([int(html[i:i+2],16) for i in (0,2,4)],dtype=float)

def ramp(values,stops,colors):
    colors=np.array([to_rgb(c) for c in colors])
    return np.stack([np.interp(values,stops,channel) for channel in colors.T],axis=-1)

land = ramp(np.maximum(raw,0),[0,16,80,170,325,610,1000],
            ['c1c89b','b0c495','97b285','799b76','6f906d','8b9b75','b2ab8b'])
sand = np.clip((125-distance)/125,0,1) * np.clip((34-raw)/34,0,1)*.84
land = land*(1-sand[...,None])+to_rgb('dcc797')*sand[...,None]
noise = np.sin(xx*.009+np.cos(yy*.006))*np.cos(yy*.007)*2.1
land = land+noise[...,None]
water = ramp(distance,[0,80,250,650,1600,5000],['6ec8bc','48aca9','2e8d96','237381','1d6276','143c59'])
swells=(np.sin(xx*.019+yy*.027+2*np.sin(xx*.0015))+np.sin(xx*.011-yy*.036))*.7
water = water + swells[...,None]
col = np.where(ocean[...,None],water,land)
verts = np.column_stack((xx.ravel(),yy.ravel(),h.ravel()))
v=np.arange(nx*ny).reshape(ny,nx)
a,b,c,d=(v[:-1,:-1].ravel(),v[:-1,1:].ravel(),v[1:,1:].ravel(),v[1:,:-1].ravel())
faces=np.column_stack((a,b,c,a,c,d)).reshape(-1,3)
layers = {}
class Mesh:
    def __init__(self,name,group,color,smooth=False):
        self.name,self.group,self.color,self.smooth=name,group,color,smooth
        self.v, self.f = [], []
        self.cv = None
    def add(self,vertices,faces):
        base=len(self.v)
        self.v.extend(vertices)
        self.f.extend(np.array(faces)+base)
    def quad(self,points):
        self.add(points,[(0,1,2),(0,2,3)])
    def out(self):
        return dict(name=self.name,group=self.group,color=self.color,smooth=self.smooth,
                    p=b64(self.v,'<f4'),i=b64(self.f,'<u4'),
                    c=b64(self.cv,'u1') if self.cv is not None else None)

def get(name,group,color,smooth=False):
    if name not in layers: layers[name]=Mesh(name,group,color,smooth)
    return layers[name]

def b64(values,dtype):
    return base64.b64encode(np.asarray(values,dtype=dtype).tobytes()).decode('ascii')

m=get('Рельеф и море','terrain','ffffff',True)
m.v,m.f,m.cv=verts,faces,np.clip(np.round(col),0,255).astype('u1').reshape(-1,3)
base=get('Срез карты','terrain','294d59')
perim=np.r_[v[0,:],v[1:,-1],v[-1,-2::-1],v[-2:0:-1,0]]
for a,b in zip(verts[perim],verts[np.roll(perim,-1)]):
    bottom_a=[a[0],a[1],-122]
    bottom_b=[b[0],b[1],-122]
    base.quad([bottom_a,bottom_b,b,a])
base.quad([(x0,y1,-122),(x1,y1,-122),(x1,y0,-122),(x0,y0,-122)])

def triangle_polygons(poly):
    if poly.geom_type not in ('Polygon','MultiPolygon','GeometryCollection'): return
    for part in shapely.get_parts(poly):
        if part.geom_type!='Polygon' or part.area < 1: continue
        part=shapely.orient_polygons(part)
        for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(part)):
            pts=np.array(tri.exterior.coords)[:3]
            cross=(pts[1,0]-pts[0,0])*(pts[2,1]-pts[0,1])-(pts[1,1]-pts[0,1])*(pts[2,0]-pts[0,0])
            yield pts if cross>0 else pts[::-1]

def patch(mesh,poly,lift,dense=None):
    if poly.is_empty: return
    if dense:
        if poly.area > 10000:
            for a in range(int(poly.bounds[0]//100),int(poly.bounds[2]//100)+1):
                for b in range(int(poly.bounds[1]//100),int(poly.bounds[3]//100)+1):
                    chunk=poly.intersection(box(a*100,b*100,a*100+100,b*100+100))
                    if not chunk.is_empty: patch(mesh,chunk,lift,dense)
            return
        poly=shapely.segmentize(poly,dense)
    for tri in triangle_polygons(poly):
        mesh.add(np.column_stack((tri,ground(tri)+lift)),[(0,1,2)])

def strip(mesh,line,width,lift,segment_length=13,surface=ground):
    if line.length<.05: return
    shape=line.buffer(width/2,quad_segs=1,cap_style='flat',join_style='mitre').intersection(bounds)
    if shape.is_empty: return
    # Short quads follow the elevation mesh even along straight lanes.
    pts=np.array(shapely.segmentize(line,segment_length).coords)
    offsets=np.diff(pts,axis=0)
    lengths=np.linalg.norm(offsets,axis=1)
    if (lengths<1e-5).any():
        pts=pts[np.r_[True,lengths>=1e-5]]
        offsets=np.diff(pts,axis=0)
        lengths=np.linalg.norm(offsets,axis=1)
    if not lengths.size: return
    normals=np.column_stack((-offsets[:,1],offsets[:,0]))/lengths[:,None]
    local=np.vstack((normals[0],(normals[:-1]+normals[1:])/2,normals[-1]))
    local=local*width/2
    pts_a=np.clip(pts+local,[x0,y0],[x1,y1])
    pts_b=np.clip(pts-local,[x0,y0],[x1,y1])
    z1,z2=surface(pts_a)+lift,surface(pts_b)+lift
    a,b=np.column_stack((pts_a,z1)),np.column_stack((pts_b,z2))
    seq=np.arange(len(a)-1)*2
    f=np.column_stack((seq,seq+1,seq+3,seq,seq+3,seq+2)).reshape(-1,3)
    vtx=np.stack((a,b),axis=1).reshape(-1,3)
    mesh.add(vtx,f)

def ribbon(mesh,points,width,lift,segment_length=13,surface=ground):
    for line in shapely.get_parts(LineString(points).intersection(bounds)):
        if line.geom_type=='LineString': strip(mesh,line,width,lift,segment_length,surface)

def runway_surface(points):
    progress=np.clip((points-start) @ direction/runlen,0,1)
    return (15.85+progress*(38.40-15.85))*EXAG

def building_height(tags):
    for k,mult in [('height',1),('building:levels',3.15)]:
        value=tags.get(k,'').replace(',','.')
        match=re.fullmatch(r'\s*(\d+(?:\.\d+)?)\s*(m|ft)?\s*',value)
        if match:
            return max(2,min(110,float(match[1])*mult*(.3048 if match[2]=='ft' else 1))),True
    small = tags.get('building') in ('shed','garage','garages','hut','roof','service')
    if tags.get('aeroway')=='terminal': return 12,False
    return (3.4 if small else 7.5),False

def building(key,poly,info):
    hgt,measured=building_height(info)
    terminal=info.get('aeroway')=='terminal'
    choice=int(key)%17
    color = 'efdac1' if terminal else ('c18469' if choice<2 else ['e2d4b8','e9ddc9','d7ccbc'][choice%3])
    wallcolor='c3a78a' if terminal else 'bcb4a3'
    roof=get('Крыши • '+color,'buildings',color)
    walls=get('Стены • '+wallcolor,'buildings',wallcolor)
    for part in shapely.get_parts(poly):
        if part.geom_type!='Polygon' or part.area<6: continue
        part=shapely.orient_polygons(part)
        xy=np.array(part.exterior.coords)[:-1]
        z=ground(xy)
        gz=float(np.median(z))
        top=max(gz+hgt,float(max(z))+.5)
        for tri in triangle_polygons(part):
            roof.add(np.column_stack((tri,np.full(3,top))),[(0,1,2)])
        for ring in [part.exterior,*part.interiors]:
            seq=np.array(ring.coords)
            for a,b,lo_a,lo_b in zip(seq[:-1],seq[1:],ground(seq[:-1]),ground(seq[1:])):
                za=min(lo_a-.65,gz)
                zb=min(lo_b-.65,gz)
                walls.quad([(*a,za),(*b,zb),(*b,top),(*a,top)])
        counts['buildings']+=1
        counts['heights_tagged']+=int(measured)

for key,(pts,t) in features.items():
    if not shapely.intersects_xy(bounds,pts[:,0],pts[:,1]).any() and not LineString(pts).intersects(bounds):
        continue
    natural=t.get('natural')
    aero=t.get('aeroway')
    highway=t.get('highway')
    closed=len(pts)>3 and np.array_equal(pts[0],pts[-1])
    if closed and (t.get('building') not in (None,'no') or natural in ('beach','water') or aero in ('aerodrome','apron')):
        poly=shapely.make_valid(Polygon(pts)).intersection(bounds)
        if t.get('building') not in (None,'no'):
            building(key,poly,t)
        elif natural=='beach':
            patch(get('Пляжи','terrain','e7c796'),poly,1.05,16)
        elif natural=='water':
            patch(get('Внутренние воды','terrain','579a9e'),poly,1.0,13)
        elif aero=='apron':
            patch(get('Перрон','airport','abb6b3'),poly,2.4,11)
        elif aero=='aerodrome':
            patch(get('Территория аэропорта','airport','95ae87'),poly,1.5,23)
    if aero=='runway':
        ribbon(get('ВПП 08/26','airport','52676d'),pts,float(t.get('width','45')),6.6,10,surface=runway_surface)
        counts['runways']+=1
    elif aero=='taxiway':
        ribbon(get('Рулёжные дорожки','airport','879899'),pts,13,3,10)
    if t.get('waterway') in ('river','stream'):
        ribbon(get('Реки и ручьи','terrain','61a8ab'),pts,8 if t['waterway']=='river' else 4,1.6)
    if not highway or t.get('tunnel') not in (None,'no'): continue
    if 'D400' in t.get('ref','').replace(' ','') or highway in ('trunk','trunk_link'):
        ribbon(get('D400 • главная дорога','roads','efb55b'),pts,21,3.8)
        counts['trunk_ways']+=1
    elif highway in ('secondary','tertiary','secondary_link','tertiary_link'):
        ribbon(get('Основные улицы','roads','ebd7a7'),pts,12,2.7)
        counts['main_ways']+=1
    elif highway in ('residential','unclassified','living_street','service','pedestrian'):
        ribbon(get('Местные улицы','roads','d7d4a9'),pts,6,2.0)
        counts['local_ways']+=1

mark=get('Разметка ВПП','airport','f1edde')
for d in np.arange(100,runlen-65,69):
    ribbon(mark,[start+direction*d,start+direction*(d+30)],2.8,7.8,surface=runway_surface)
for origin,axis in [(start,direction),(end,-direction)]:
    for side in (-14,-9,-4,4,9,14):
        ribbon(mark,[origin+axis*24+normal*side,origin+axis*48+normal*side],2.65,7.8,surface=runway_surface)
for side in (-20.5,20.5):
    ribbon(mark,[start+direction*15+normal*side,end-direction*15+normal*side],1.2,7.8,surface=runway_surface)

def feature_center(key):
    pts,_=features[key]
    p=Polygon(pts).representative_point()
    return (p.x,p.y)

def point(id, name, subtitle, kind, xy, dist, bearing, pitch, description):
    p=np.asarray(xy)
    return dict(id=id,name=name,subtitle=subtitle,kind=kind,x=round(float(p[0]),2),y=round(float(p[1]),2),
                z=round(float(ground(p)),2),dist=dist,bearing=bearing,pitch=pitch,description=description,
                lon=round(float(p[0]/SCALE[0]+ORIGIN[0]),5),lat=round(float(p[1]/SCALE[1]+ORIGIN[1]),5))

airport=tuple((start+end)/2)
points=[
    point('airport','Аэропорт GZP','Gazipaşa Havalimanı','airport',airport,3750,-152,43,
          'Взлётно-посадочная полоса 08/26, перрон, рулёжные дорожки и пассажирский терминал.'),
    point('city','Газипаша','Gazipaşa','city',project(32.3175066,36.2682712),3600,-151,44,
          'Центр Газипаши и городские кварталы к востоку от побережья.'),
    point('selinus','Пляж Селинус','Selinus Plajı','coast',project(32.27838,36.27356),2800,-124,43,
          'Пляж у устья реки Bıçkıcı Çayı на Средиземном море.'),
    point('koru','Пляж Кору','Koru Plajı','coast',feature_center('206579046'),2500,-142,43,
          'Участок побережья к югу от центра Газипаши.')
]
assert counts['buildings'] > 500 and counts['runways'] == 1
out=dict(bounds=[W,S,E,N],origin=ORIGIN,exaggeration=EXAG,extent=[x0,y0,x1,y1],
         counts=dict(counts),landMax=int(max(raw[~ocean])),points=points,
         meshes=[m.out() for m in layers.values() if len(m.f)])
(HERE/'map-data.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')))
print(json.dumps({k:v for k,v in out.items() if k!='meshes'},ensure_ascii=False,indent=2))
for m in layers.values(): print(m.name,len(m.v),len(m.f))
