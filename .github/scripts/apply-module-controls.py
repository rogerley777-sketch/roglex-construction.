from pathlib import Path

p = Path("www/index.html")
s = p.read_text()

# Material issues were deducted from local stock but omitted from the inventory
# cloud snapshot and pull. Include them without replacing local records when an
# older server payload does not yet contain this field.
old = 'function inventorySnapshot(){return {stock:db.stock||[],warehouses:db.warehouses||[],lots:db.lots||[],movements:db.movements||[]}}'
new = 'function inventorySnapshot(){return {stock:db.stock||[],warehouses:db.warehouses||[],lots:db.lots||[],movements:db.movements||[],materialIssues:db.materialIssues||[]}}'
if old in s:
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit("No se encontró inventorySnapshot; se detuvo sin modificar.")

old = 'db.movements=c.payload.movements||[]}'
new = 'db.movements=c.payload.movements||[];if(Array.isArray(c.payload.materialIssues))db.materialIssues=c.payload.materialIssues}'
if old in s:
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit("No se encontró el bloque de descarga de inventario; se detuvo sin modificar.")

# Keep the CSV download alive long enough for Android WebView to start it.
old = 'a.click();URL.revokeObjectURL(a.href)}'
new = 'a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)}'
if old in s:
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit("No se encontró el cierre de exportación CSV; se detuvo sin modificar.")

# The overview GPS button only captured coordinates into a draft. Give it an
# explicit next action to create a saved point, while retaining the form flow.
old = 'if(out)out.innerHTML=`<span class="tag green">Ubicación capturada</span><p class="small">Latitud: ${lat.toFixed(6)} · Longitud: ${lon.toFixed(6)} · Precisión aproximada: ${Math.round(acc)} m</p><a class="btn" target="_blank" rel="noopener" href="${geoMapLink(lat,lon)}">Ver en OpenStreetMap ↗</a>`;'
new = 'if(out)out.innerHTML=`<span class="tag green">Ubicación capturada</span><p class="small">Latitud: ${lat.toFixed(6)} · Longitud: ${lon.toFixed(6)} · Precisión aproximada: ${Math.round(acc)} m</p><a class="btn" target="_blank" rel="noopener" href="${geoMapLink(lat,lon)}">Ver en OpenStreetMap ↗</a>${(!document.getElementById("geoLat")||!document.getElementById("geoLon"))?\'<button type="button" class="btn primary" style="margin-left:8px" onclick="geoRecordFormWithCapturedLocation()">Guardar este punto</button>\':""}`;'
if old in s:
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit("No se encontró el resultado GPS esperado; se detuvo sin modificar.")

anchor = 'function geoRecordForm(){'
helper = 'function geoRecordFormWithCapturedLocation(){let d=window.roglexGeoDraft;if(!d)return toast("Primero captura la ubicación GPS");geoRecordForm();let lat=document.getElementById("geoLat"),lon=document.getElementById("geoLon");if(lat)lat.value=Number(d.lat).toFixed(6);if(lon)lon.value=Number(d.lon).toFixed(6);toast("Coordenadas cargadas. Completa la obra y guarda el punto");}\n'
if helper not in s:
    if anchor not in s:
        raise SystemExit("No se encontró geoRecordForm; se detuvo sin modificar.")
    s = s.replace(anchor, helper + anchor, 1)

p.write_text(s)
print("ROGLEX module controls patched: inventory cloud records, CSV download, GPS save action.")
