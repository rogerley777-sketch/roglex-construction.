from pathlib import Path
import xml.etree.ElementTree as ET

manifest = Path("android/app/src/main/AndroidManifest.xml")
if not manifest.exists():
    raise SystemExit("AndroidManifest.xml no existe; se detuvo sin modificar.")

ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
A = "{http://schemas.android.com/apk/res/android}"
tree = ET.parse(manifest)
root = tree.getroot()

required = {
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.ACCESS_COARSE_LOCATION",
}
existing = {
    node.attrib.get(A + "name")
    for node in root.findall("uses-permission")
}
for permission in sorted(required - existing):
    node = ET.Element("uses-permission")
    node.set(A + "name", permission)
    # Insert permissions before <application>, as Android requires.
    app = root.find("application")
    if app is None:
        root.append(node)
    else:
        root.insert(list(root).index(app), node)

features = root.findall("uses-feature")
has_gps = any(x.attrib.get(A + "name") == "android.hardware.location.gps" for x in features)
if not has_gps:
    node = ET.Element("uses-feature")
    node.set(A + "name", "android.hardware.location.gps")
    node.set(A + "required", "false")
    app = root.find("application")
    if app is None:
        root.append(node)
    else:
        root.insert(list(root).index(app), node)

tree.write(manifest, encoding="utf-8", xml_declaration=True)
# Fail closed: verify both permissions exist in the final manifest.
check = ET.parse(manifest).getroot()
names = {n.attrib.get(A + "name") for n in check.findall("uses-permission")}
missing = required - names
if missing:
    raise SystemExit("Permisos GPS no quedaron en manifest: " + ", ".join(sorted(missing)))
print("Manifest verificado: ACCESS_FINE_LOCATION y ACCESS_COARSE_LOCATION presentes.")
