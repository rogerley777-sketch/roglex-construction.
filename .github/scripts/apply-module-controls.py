from pathlib import Path
import re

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


# The manual sync-center action previously called only the legacy API queues.
# Prefer the current Supabase revision/hash-protected module sync when a Supabase
# session and organization are active. This includes geofield and preserves the
# conflict checks in sbSyncBusinessModules. Keep the legacy route as fallback.
if 'async function runRoglexSync(){' not in s:
    raise SystemExit("No se encontró runRoglexSync; no se modificó.")
if 'sbSyncBusinessModules({silent:true})' not in s[s.find('async function runRoglexSync(){'):s.find('function clearResolvedSyncConflicts')]:
    import re
    pattern = r"async function runRoglexSync\(\)\{.*?\n\}"
    replacement = """async function runRoglexSync(){
 if(!navigator.onLine){toast("Sin internet: los datos permanecen guardados localmente");renderSyncCenter(document.getElementById("view"));return}
 const supabaseReady=!!(sbSession()?.access_token&&sbOrg());
 if(supabaseReady){
  try{
   const result=await sbSyncBusinessModules({silent:true});
   if(!result?.ok)throw Error(result?.error||"Supabase no confirmó todos los módulos");
   toast("Supabase confirmado: ↑ "+result.pushed+" · ↓ "+result.pulled+" · sin cambios "+result.unchanged+". El GPS y los demás módulos quedaron incluidos.");
  }catch(e){toast("Sincronización Supabase detenida sin sobrescribir datos: "+e.message)}
  renderSyncCenter(document.getElementById("view"));
  return;
 }
 const legacyToken=!!localStorage.getItem("roglex_cloud_token");
 if(!legacyToken){toast("Inicia sesión en Supabase y vincula tu empresa para sincronizar los módulos");return}
 if(!db.integrationConfig?.apiBaseUrl){toast("Configura la URL de la API empresarial");return}
 const jobs=[ ["Proyectos",()=>syncProjects()], ["Presupuestos",()=>syncBudgets()], ["Operaciones",()=>syncOperations()], ["Inventario",()=>syncInventory()], ["Compras",()=>syncProcurement()] ];
 let done=0,failed=[];
 for(const [name,fn] of jobs){try{const result=await fn();if(result&&result.ok===false){failed.push({date:new Date().toISOString(),module:name,detail:String(result.error||"La sincronización no terminó").slice(0,240)});}else{done++}}catch(e){failed.push({date:new Date().toISOString(),module:name,detail:String(e.message||e).slice(0,240)});}}
 if(failed.length){let old=syncConflictList();localStorage.setItem("roglex_sync_conflicts_v47",JSON.stringify([...old,...failed].slice(-100)));toast(`${done} procesos intentados; ${failed.length} requieren revisión`)}else toast("Procesos de sincronización ejecutados; revisa las colas restantes")
 renderSyncCenter(document.getElementById("view"));
}"""
    match = re.search(pattern, s, re.S)
    if not match:
        raise SystemExit("No se pudo aislar runRoglexSync; no se modificó.")
    s = s[:match.start()] + replacement + s[match.end():]

p.write_text(s)
print("ROGLEX manual sync now uses authenticated Supabase module sync first; legacy API remains fallback.")
