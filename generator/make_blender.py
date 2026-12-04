from pathlib import Path
import base64
import math
import json
import bpy
import numpy as np
from mathutils import Vector

HERE=Path(__file__).resolve().parent
data=json.loads((HERE/'map-data.json').read_text())
output=HERE.parent/'output'
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for collection in list(bpy.data.collections):
    if collection.name!='Collection' and collection.users==0: bpy.data.collections.remove(collection)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.name='Gazipaşa • GZP'
default=bpy.data.collections.get('Collection')
scene.collection.children.unlink(default)
bpy.data.collections.remove(default)

def collection(name):
    col=bpy.data.collections.new(name)
    scene.collection.children.link(col)
    return col

groups={
    'terrain': collection('Рельеф, берег и вода'),
    'airport': collection('Аэропорт GZP • 08/26'),
    'roads': collection('Дороги и улицы • D400'),
    'buildings': collection('Здания • OpenStreetMap'),
}
places=collection('Ориентиры')
rig=collection('Камеры и свет')

def linear(rgb):
    return np.where(rgb <= .04045,rgb/12.92,((rgb+.055)/1.055)**2.4)

def rgb(value):
    return linear(np.array([int(value[k:k+2],16)/255 for k in (0,2,4)]))

def material(name,color,vertex):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*color,1)
    mat.use_nodes=True
    shader=mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value=.82
    shader.inputs['Base Color'].default_value=(*color,1)
    if vertex:
        attr=mat.node_tree.nodes.new('ShaderNodeVertexColor')
        attr.layer_name='Картографический цвет'
        mat.node_tree.links.new(attr.outputs['Color'],shader.inputs['Base Color'])
    return mat

def unpack(value,dtype,shape):
    return np.frombuffer(base64.b64decode(value),dtype=dtype).reshape(shape)

for source in data['meshes']:
    name=source['name']
    coords=unpack(source['p'],'<f4',(-1,3))
    triangles=unpack(source['i'],'<u4',(-1,3))
    color=rgb(source['color'])
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(coords,[],triangles)
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',np.full(len(triangles),source['smooth'],dtype=bool))
    attr=mesh.color_attributes.new(name='Картографический цвет',type='BYTE_COLOR',domain='POINT')
    rgba=np.ones((len(coords),4),dtype=np.float32)
    if source['c']:
        rgba[:,:3]=unpack(source['c'],'u1',(-1,3))/255
    else:
        rgba[:,:3]=[int(source['color'][k:k+2],16)/255 for k in (0,2,4)]
    attr.data.foreach_set('color_srgb',rgba.ravel())
    mesh.materials.append(material(name,color,bool(source['c'])))
    obj=bpy.data.objects.new(name,mesh)
    groups[source['group']].objects.link(obj)

def position(target,dist,bearing,elevation):
    t,p=math.radians(bearing),math.radians(elevation)
    return Vector(target)+Vector((math.sin(t)*math.cos(p), math.cos(t)*math.cos(p),math.sin(p)))*dist

def camera(name,target,dist,bearing,elevation,ortho=None):
    camera_data=bpy.data.cameras.new(name)
    if ortho:
        camera_data.type='ORTHO'
        camera_data.ortho_scale=ortho
    else:
        camera_data.lens=37
    camera_data.clip_start=1
    camera_data.clip_end=160000
    obj=bpy.data.objects.new(name,camera_data)
    rig.objects.link(obj)
    obj.location=position(target,dist,bearing,elevation)
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
    return obj

overview=camera('Карта • общий вид',(0,200,40),20300,-148,53,17800)
airport=data['points'][0]
detail=camera('Аэропорт GZP • крупный план',(airport['x'],airport['y'],airport['z']),3950,-151,45)
scene.camera=overview

for p in data['points']:
    marker=bpy.data.objects.new(p['name'],None)
    marker.empty_display_type='SPHERE'
    marker.empty_display_size=25
    marker.location=(p['x'],p['y'],p['z']+28)
    marker.show_name=True
    marker['WGS84']=f"{p['lat']:.5f}, {p['lon']:.5f}"
    marker['Место']=p['subtitle']
    places.objects.link(marker)
places.hide_viewport=True

world=bpy.data.worlds.new('Мягкий свет над побережьем')
world.use_nodes=True
background=world.node_tree.nodes.get('Background')
background.inputs['Color'].default_value=(.105,.18,.24,1)
background.inputs['Strength'].default_value=.65
scene.world=world
sun_data=bpy.data.lights.new('Солнце с северо-запада','SUN')
sun_data.energy=2.1
sun_data.angle=math.radians(9)
sun=bpy.data.objects.new(sun_data.name,sun_data)
rig.objects.link(sun)
sun.location=(-6700,3800,7600)
sun.rotation_euler=(-sun.location).to_track_quat('-Z','Y').to_euler()

scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.cycles.use_denoising=False
scene.render.resolution_x=1500
scene.render.resolution_y=1100
scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.unit_settings.system='METRIC'
scene['Карта']='Газипаша и аэропорт GZP'
scene['Границы WGS84 (W, S, E, N)']=', '.join(map(str,data['bounds']))
scene['Начало координат WGS84 (lon, lat)']=', '.join(map(str,data['origin']))
scene['Масштаб рельефа']=data['exaggeration']
scene['Картография']='© OpenStreetMap contributors · ODbL'
scene['Рельеф']='Mapzen / AWS Terrain Tiles'
sources=bpy.data.texts.new('Карта — данные и навигация')
sources.write(f"""ГАЗИПАША / GAZİPAŞA
Картографическая 3D-модель · {abs(data['extent'][2]-data['extent'][0])/1000:.1f} × {abs(data['extent'][3]-data['extent'][1])/1000:.1f} км

Редактируемые коллекции содержат сетку рельефа, дороги, аэропорт и здания.
Камеры дают обзор карты и крупный план аэродрома. Коллекцию «Ориентиры» можно включить в Outliner.
Высоты рельефа увеличены в {data['exaggeration']:.2f} раза. Геометрия нанесена в метрах относительно указанного в свойствах сцены центра WGS84.
Контуры зданий взяты из OSM. Если в источнике есть height или building:levels, они использованы при построении. Остальные высоты оценены.
Разметка ВПП стилизована. Карта предназначена для визуализации местности.

Контуры, берег и дороги: © OpenStreetMap contributors, ODbL.
https://www.openstreetmap.org/copyright
https://opendatacommons.org/licenses/odbl/1-0/
Рельеф: Mapzen Terrain Tiles, SRTM и другие источники, AWS Open Data.
https://registry.opendata.aws/terrain-tiles/
https://github.com/tilezen/joerd/blob/master/docs/attribution.md
Аэродром: DHMİ, AIP Türkiye, AD 2 LTFG ADC.
https://www.dhmi.gov.tr/AIPDocuments/LT_AD_2_LTFG_ADC_en.pdf
""")
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D': continue
        space=area.spaces.active
        space.clip_start=1
        space.clip_end=150000
        space.shading.type='SOLID'
        space.shading.color_type='VERTEX'
        space.shading.light='STUDIO'
        space.shading.studiolight_rotate_z=math.radians(50)
        space.shading.show_cavity=True
        space.shading.cavity_type='WORLD'
        space.shading.cavity_ridge_factor=1.05
        space.shading.cavity_valley_factor=.80
        space.shading.background_type='WORLD'
        space.overlay.show_overlays=False
        space.region_3d.view_distance=18000
        space.region_3d.view_location=(0,200,35)
        space.region_3d.view_rotation=overview.rotation_euler.to_quaternion()
        space.region_3d.view_perspective='ORTHO'
scene.world.color=(.075,.095,.105)

bpy.ops.wm.save_as_mainfile(filepath=str(output/'Gazipasa-GZP-3D.blend'),compress=True)
print('Verified',len(scene.objects),'objects and',len(data['meshes']),'meshes')
