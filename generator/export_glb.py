from pathlib import Path
import bpy

root=Path(__file__).resolve().parents[1]
bpy.ops.object.select_all(action='DESELECT')
for obj in bpy.context.scene.objects:
    if obj.type=='MESH':
        obj.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=str(root/'output/Gazipasa-GZP-3D.glb'),
    export_format='GLB',
    use_selection=True,
    export_cameras=False,
    export_lights=False,
    export_vertex_color='MATERIAL',
    export_extras=True,
)
