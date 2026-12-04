from argparse import ArgumentParser
import base64
import gzip
from hashlib import sha256
import json
from pathlib import Path


def asset_name(stem, data, extension):
    return f"{stem}.{sha256(data).hexdigest()[:12]}.{extension}"


def offline_three(source, license_text):
    body, exports = source.rsplit("export{", 1)
    items = {}
    for entry in exports.removesuffix("};\n").split(","):
        internal, public = entry.split(" as ") if " as " in entry else (entry, entry)
        items[public] = internal
    names = (
        "WebGLRenderer SRGBColorSpace ACESFilmicToneMapping Scene PerspectiveCamera "
        "HemisphereLight DirectionalLight BufferGeometry BufferAttribute "
        "MeshStandardMaterial Mesh Group Vector3"
    ).split()
    bindings = ",".join(f"{name}:{items[name]}" for name in names)
    bundle = f"/*\n{license_text}\n*/\nconst THREE = (() => {{\n{body}\nreturn {{{bindings}}};\n}})();"
    return bundle.replace("</script", r"<\/script")


def main():
    parser = ArgumentParser()
    parser.add_argument("--site-directory", type=Path, help="Also write a static website.")
    args = parser.parse_args()
    root = Path(__file__).parent
    template = (root / "viewer.html").read_text(encoding="utf-8")
    three = (root / "three.min.js").read_bytes()
    license_text = (root / "three-LICENSE").read_text(encoding="utf-8")
    translations = json.loads((root / "locales.json").read_text(encoding="utf-8"))
    locales = json.dumps(translations, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c")
    template = template.replace("@@LOCALES@@", locales)
    model = gzip.compress((root / "map-data.json").read_bytes(), compresslevel=6, mtime=0)

    standalone = template.replace("@@THREE@@", offline_three(three.decode(), license_text))
    payload = base64.b64encode(model).decode("ascii")
    standalone = standalone.replace("@@MAP_STREAM@@", f"new Blob([bytes('{payload}')]).stream()")
    output = root.parent / "output" / "Gazipasa-GZP-3D.html"
    output.write_text(standalone, encoding="utf-8")
    print(output, output.stat().st_size)

    if args.site_directory:
        site = args.site_directory
        site.mkdir(parents=True, exist_ok=True)
        three_filename = asset_name("three", three, "js")
        model_filename = asset_name("terrain", model, "bin")
        (site / three_filename).write_bytes(three)
        (site / model_filename).write_bytes(model)
        (site / "three-LICENSE.txt").write_text(license_text, encoding="utf-8")
        hosted = template.replace("@@THREE@@", f'import * as THREE from "./{three_filename}";')
        hosted = hosted.replace("@@MAP_STREAM@@", f'await openMapAsset("./{model_filename}")')
        helper = """async function openMapAsset(url) {
  const response = await fetch(url);
  if (!response.ok || !response.body) throw new Error("Map download failed: " + response.status);
  return response.body;
}
"""
        hosted = hosted.replace("async function init()", helper + "\nasync function init()")
        (site / "index.html").write_text(hosted, encoding="utf-8")
        print(site, "map payload", len(model), "bytes")


if __name__ == "__main__":
    main()
