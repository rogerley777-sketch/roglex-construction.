from pathlib import Path

p = Path("www/index.html")
s = p.read_text(encoding="utf-8")

old = 'function renderSecurityCenter(v){const api=!!(db.integrationConfig?.apiBaseUrl||localStorage.getItem("roglex_api_url")),token=!!localStorage.getItem("roglex_cloud_token"),secure=!!window.isSecureContext,events=(db.securityEvents||[]).slice(0,20);'
new = 'function renderSecurityCenter(v){const api=!!(db.integrationConfig?.apiBaseUrl||localStorage.getItem("roglex_api_url")),legacyToken=!!localStorage.getItem("roglex_cloud_token"),supabaseSessionStored=!!(typeof sbSession==="function"&&sbSession()?.access_token),token=legacyToken||supabaseSessionStored,secure=!!window.isSecureContext,events=(db.securityEvents||[]).slice(0,20);'
if s.count(old) != 1:
    raise SystemExit(f"security panel function anchor expected once, found {s.count(old)}")
s = s.replace(old, new, 1)

old = 'stat("Sesión cloud",token?"Token presente":"Sin sesión","No muestra ni exporta el token")'
new = 'stat("Sesión cloud",supabaseSessionStored?"Sesión Supabase guardada":legacyToken?"Token API guardado":"Sin sesión","Detecta credenciales locales; no confirma validación remota")'
if s.count(old) != 1:
    raise SystemExit("cloud session indicator anchor not found exactly once")
s = s.replace(old, new, 1)

old = '<span class="tag ${token?"green":"orange"}">${token?"Token presente":"No iniciada"}</span></td><td>La API V51 revoca sesiones en base de datos; migrar token frontend a cookie HttpOnly antes de producción.</td>'
new = '<span class="tag orange">${supabaseSessionStored?"Sesión Supabase guardada":legacyToken?"Token API guardado":"No iniciada"}</span></td><td>La sesión Supabase se almacena en el cliente; validar autorización en servidor y completar protección HttpOnly antes de producción.</td>'
if s.count(old) != 1:
    raise SystemExit("server authentication status anchor not found exactly once")
s = s.replace(old, new, 1)

old = 'cloudSession:!!localStorage.getItem("roglex_cloud_token"),localUserDirectory:'
new = 'legacyApiToken:!!localStorage.getItem("roglex_cloud_token"),supabaseSessionStored:!!(typeof sbSession==="function"&&sbSession()?.access_token),localUserDirectory:'
if s.count(old) != 1:
    raise SystemExit("security report session anchor not found exactly once")
s = s.replace(old, new, 1)

p.write_text(s, encoding="utf-8")
print("Security panel now detects Supabase sessions without falsely certifying server security.")
