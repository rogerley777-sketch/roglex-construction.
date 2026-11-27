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


# Keep Android package metadata aligned with the repository's declared release.
# Version code is derived deterministically from MAJOR.MINOR.PATCH and is
# monotonic for the current 177.3.0 release line.
import json
import re

package = json.loads(Path("package.json").read_text(encoding="utf-8"))
version = package.get("version", "")
match = re.fullmatch(r"(\\d+)\\.(\\d+)\\.(\\d+)", version)
if not match:
    raise SystemExit("package.json version must be MAJOR.MINOR.PATCH; Android version was not changed.")
major, minor, patch = map(int, match.groups())
version_code = major * 10000 + minor * 100 + patch
if version_code < 1 or version_code > 2100000000:
    raise SystemExit("Derived Android versionCode is outside Google's supported range.")

gradle = Path("android/app/build.gradle")
if not gradle.exists():
    raise SystemExit("android/app/build.gradle does not exist; cannot set release version.")
gradle_text = gradle.read_text(encoding="utf-8")
if not re.search(r"(?m)^\\s*versionCode\\s+\\d+\\s*$", gradle_text):
    raise SystemExit("Could not safely locate versionCode in app/build.gradle; no version metadata changed.")
if not re.search(r'(?m)^\\s*versionName\\s+"[^"]*"\\s*$', gradle_text):
    raise SystemExit("Could not safely locate versionName in app/build.gradle; no version metadata changed.")
gradle_text = re.sub(r"(?m)^(\\s*)versionCode\\s+\\d+\\s*$", rf"\\g<1>versionCode {version_code}", gradle_text, count=1)
gradle_text = re.sub(r'(?m)^(\\s*)versionName\\s+"[^"]*"\\s*$', lambda m: m.group(1) + 'versionName "' + version + '"', gradle_text, count=1)
gradle.write_text(gradle_text, encoding="utf-8")

verified = gradle.read_text(encoding="utf-8")
if f"versionCode {version_code}" not in verified or f'versionName "{version}"' not in verified:
    raise SystemExit("Android version metadata verification failed.")
print(f"Android release metadata verified: versionName={version}, versionCode={version_code}.")
