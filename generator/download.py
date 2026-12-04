from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from math import asinh, tan, radians, pi, floor
import urllib.request, time
folder = Path(__file__).parent / 'data'
bounds = (32.235,36.233,32.354,36.331)
def tile(lon,lat,z):
 n=2**z
 return (lon+180)/360*n, (1-asinh(tan(radians(lat)))/pi)*n/2
tasks=[]
# Keep each map request below the per-request node limit.
xs=[32.223,32.267,32.311,32.356,32.368]
ys=[36.220,36.256,36.294,36.333,36.344]
for i,(w,e) in enumerate(zip(xs,xs[1:])):
 for j,(s,n) in enumerate(zip(ys,ys[1:])):
  if i==3 or j==3: continue
  tasks.append((f'osm-{i}-{j}.xml',f'https://www.openstreetmap.org/api/0.6/map?bbox={w},{s},{e},{n}'))
z=13
x0,y1=map(floor,tile(bounds[0],bounds[1],z))
x1,y0=map(floor,tile(bounds[2],bounds[3],z))
for x in range(x0,x1+1):
 for y in range(y0,y1+1):
  tasks.append((f'terrain-{z}-{x}-{y}.png',f'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png'))
def download(task):
 name,url=task
 target=folder/name
 if target.exists(): return
 for attempt in range(3):
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'Gazipasa3D/1.0 (small cartography project)'})
   with urllib.request.urlopen(req,timeout=22) as r:
    data=r.read()
   target.write_bytes(data)
   print(name,len(data),flush=True)
   return
  except Exception as e:
   print(name,str(e),flush=True)
   time.sleep(attempt+1)
 raise RuntimeError(name)
with ThreadPoolExecutor(5) as pool:
 list(pool.map(download,tasks))
