from pathlib import Path
import base64
import gzip

root=Path(__file__).parent
three=(root/'three.min.js').read_text()
body,exports=three.rsplit('export{',1)
items={}
for entry in exports.removesuffix('};\n').split(','):
    internal,public=entry.split(' as ') if ' as ' in entry else (entry,entry)
    items[public]=internal
names='WebGLRenderer SRGBColorSpace ACESFilmicToneMapping Scene PerspectiveCamera HemisphereLight DirectionalLight BufferGeometry BufferAttribute MeshStandardMaterial Mesh Group Vector3'.split()
bindings=','.join(f'{name}:{items[name]}' for name in names)
license_text=(root/'three-LICENSE').read_text()
bundle='/*\n'+license_text+'\n*/\n'+'const THREE = (() => {\n'+body+'\nreturn {'+bindings+'};\n})();'
bundle=bundle.replace('</script','<\\/script')
model=gzip.compress((root/'map-data.json').read_bytes(),compresslevel=6,mtime=0)
html=(root/'viewer.html').read_text().replace('@@THREE@@',bundle).replace('@@DATA@@',base64.b64encode(model).decode('ascii'))
path=root.parent/'output'/'Gazipasa-GZP-3D.html'
path.write_text(html)
print(path,len(html))
