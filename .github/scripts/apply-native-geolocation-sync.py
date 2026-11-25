from pathlib import Path
import re

p = Path("www/index.html")
s = p.read_text()

def replace_function(name, replacement):
    global s
    pattern = rf"function {re.escape(name)}\\([^\\n]*?\\n(?=function |async function |$)"
    m = re.search(pattern, s)
    if not m:
        # Functions in this app are usually one-line declarations.
        pattern = rf"(?:async )?function {re.escape(name)}\\([^\\n]*\\n?"
        m = re.search(pattern, s)
        if not m:
            raise SystemExit(f"No se encontró la función {name}; no se continuará.")
        end = s.find("\\nfunction ", m.end())
        end_async = s.find("\\nasync function ", m.end())
        ends = [x for x in (end, end_async) if x >= 0]
        end = min(ends) if ends else len(s)
        s = s[:m.start()] + replacement + s[end:]
        return
    s = s[:m.start()] + replacement + s[m.end():]

# Capacitor Android must request native location permission. Browser geolocation
# remains as a fallback for the web/PWA build.
geo = """async function requestGeoPosition(){
 const Geo=window.Capacitor?.Plugins?.Geolocation;
 if(window.Capacitor?.isNativePlatform?.()&&Geo){
   let permission=await Geo.checkPermissions();
   if(permission.location!=="granted"&&permission.coarseLocation!=="granted") permission=await Geo.requestPermissions();
   if(permission.location!=="granted"&&permission.coarseLocation!=="granted") throw Object.assign(Error("Permiso GPS denegado. Activa Ubicación para ROGLEX en Ajustes de Android > Aplicaciones > ROGLEX > Permisos."),{code:1});
   const pos=await Geo.getCurrentPosition({enableHighAccuracy:true,timeout:25000,maximumAge:0});
   return {coords:pos.coords,timestamp:pos.timestamp};
 }
 return new Promise((resolve,reject)=>{
   if(!navigator.geolocation)return reject(Error("Este dispositivo no ofrece geolocalización."));
   navigator.geolocation.getCurrentPosition(resolve,reject,{enableHighAccuracy:true,timeout:25000,maximumAge:0});
 });
}
"""
# Replace only the original one-line requestGeoPosition declaration.
m=re.search(r"function requestGeoPosition\\(\\)\\{.*?\\n(?=async function geoCapture)",s,re.S)
if not m:
    raise SystemExit("No se encontró requestGeoPosition antes de geoCapture; no se modificó.")
s=s[:m.start()]+geo+s[m.end():]

# Preserve the captured coordinates, show native permission/GPS errors clearly,
# and keep the point-saving action available in the geofield screen.
new_capture = """async function geoCapture(){
 let btn=document.getElementById("geoCaptureBtn");
 if(btn){btn.disabled=true;btn.textContent="Solicitando permiso GPS…"}
 try{
   let pos=await requestGeoPosition(),lat=Number(pos.coords.latitude),lon=Number(pos.coords.longitude),acc=Number(pos.coords.accuracy||0);
   if(!Number.isFinite(lat)||!Number.isFinite(lon)||lat < -90||lat > 90||lon < -180||lon > 180)throw Error("El GPS devolvió coordenadas inválidas.");
   window.roglexGeoDraft={lat,lon,accuracy:acc,capturedAt:new Date().toISOString()};
   let out=document.getElementById("geoCaptureResult");
   if(out)out.innerHTML='<span class="tag green">Ubicación capturada</span><p class="small">Latitud: '+lat.toFixed(6)+' · Longitud: '+lon.toFixed(6)+' · Precisión aproximada: '+Math.round(acc)+' m</p><a class="btn" target="_blank" rel="noopener" href="'+geoMapLink(lat,lon)+'">Ver en OpenStreetMap ↗</a>'+((!document.getElementById("geoLat")||!document.getElementById("geoLon"))?'<button type="button" class="btn primary" style="margin-left:8px" onclick="geoRecordFormWithCapturedLocation()">Guardar este punto</button>':"");
   let latInput=document.getElementById("geoLat"),lonInput=document.getElementById("geoLon");
   if(latInput)latInput.value=lat.toFixed(6);if(lonInput)lonInput.value=lon.toFixed(6);
   if(btn)btn.textContent="GPS capturado";
   toast("GPS capturado. Pulsa Guardar este punto para registrarlo en la obra.");
 }catch(e){
   let msg=e.code===1?"Permiso GPS denegado. Activa Ubicación para ROGLEX en Ajustes de Android > Aplicaciones > ROGLEX > Permisos.":e.code===2?"Android no pudo obtener coordenadas. Activa GPS/Ubicación y prueba al aire libre.":e.code===3?"El GPS tardó demasiado. Activa Ubicación precisa e inténtalo otra vez.":(e.message||"No se pudo capturar el GPS.");
   toast(msg);
   let out=document.getElementById("geoCaptureResult");if(out)out.innerHTML='<span class="tag orange">GPS no disponible</span><p class="small">'+esc(msg)+'</p>';
 }finally{if(btn){btn.disabled=false;if(btn.textContent!=="GPS capturado")btn.textContent="⌖ Capturar mi ubicación"}}
}
"""
m=re.search(r"async function geoCapture\\(\\)\\{.*?\\n(?=function geoRecordForm)",s,re.S)
if not m: raise SystemExit("No se encontró geoCapture; no se modificó.")
s=s[:m.start()]+new_capture+s[m.end():]

# Save geofield records locally and enqueue the full operations snapshot for cloud sync.
old='window.roglexGeoDraft=null;save();closeModal();render();toast("Registro de campo guardado")'
new='window.roglexGeoDraft=null;try{queueOperationsSync()}catch(err){toast("El punto quedó guardado localmente; sincronización pendiente: "+err.message)}save();closeModal();render();toast("Registro de campo guardado y añadido a sincronización")'
if old not in s: raise SystemExit("No se encontró el cierre de saveGeoRecord; no se modificó.")
s=s.replace(old,new,1)

old='function operationsSnapshot(){return {movements:db.movements||[],progress:db.progress||[],staff:db.staff||[],attendance:db.attendance||[],valuations:db.valuations||[],payments:db.payments||[],quantityRecords:db.quantityRecords||[],qualityIssues:db.qualityIssues||[],qualityInspections:db.qualityInspections||[],machinery:db.machinery||[],machineryLogs:db.machineryLogs||[]}}'
new='function operationsSnapshot(){return {movements:db.movements||[],progress:db.progress||[],staff:db.staff||[],attendance:db.attendance||[],valuations:db.valuations||[],payments:db.payments||[],quantityRecords:db.quantityRecords||[],geoRecords:db.geoRecords||[],qualityIssues:db.qualityIssues||[],qualityInspections:db.qualityInspections||[],machinery:db.machinery||[],machineryLogs:db.machineryLogs||[]}}'
if old not in s: raise SystemExit("No se encontró operationsSnapshot esperado; no se modificó.")
s=s.replace(old,new,1)

old='["movements","progress","staff","attendance","valuations","payments","quantityRecords","qualityIssues","qualityInspections","machinery","machineryLogs"]'
new='["movements","progress","staff","attendance","valuations","payments","quantityRecords","geoRecords","qualityIssues","qualityInspections","machinery","machineryLogs"]'
if old not in s: raise SystemExit("No se encontró la lista de descarga de operaciones; no se modificó.")
s=s.replace(old,new,1)

# Delay Blob URL revocation so Android WebView can start downloads reliably.
s=s.replace('a.click();URL.revokeObjectURL(a.href)}','a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500)}')
s=s.replace('a.click();URL.revokeObjectURL(url)}','a.click();setTimeout(()=>URL.revokeObjectURL(url),1500)}')

p.write_text(s)
print("GPS nativo Capacitor, permisos, guardado de puntos y sincronización geográfica integrados.")
