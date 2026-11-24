from pathlib import Path

p = Path("www/index.html")
s = p.read_text()

brand_css = "<style id=\"roglex-corporate-brand\">\n:root{--rx-navy:#10243b;--rx-deep:#0a1728;--rx-blue:#1d4268;--rx-yellow:#e8ad27;--rx-ink:#182536;--rx-muted:#68778a;--rx-line:#d9e1e9;--rx-bg:#f3f6f9;--rx-card:#fff}\nhtml,body{background:var(--rx-bg)!important;color:var(--rx-ink)!important;font-family:Inter,Roboto,Arial,sans-serif!important}\nheader,.topbar,.app-header,.sidebar,.side-nav{background:var(--rx-navy)!important;color:#fff!important}\nbutton,.btn{border-radius:9px!important;font-weight:700!important;letter-spacing:.01em}\nbutton.primary,.btn.primary,.btn-primary{background:var(--rx-navy)!important;color:#fff!important;border:1px solid var(--rx-navy)!important;box-shadow:none!important}\n.card,.panel,.modal,.module-card,.stat-card,.workspace-card{background:#fff!important;border:1px solid var(--rx-line)!important;border-radius:12px!important;box-shadow:0 3px 14px #10243b0a!important}\ninput,select,textarea{border:1px solid #cbd5df!important;border-radius:8px!important;background:#fff!important;color:var(--rx-ink)!important}\ninput:focus,select:focus,textarea:focus{outline:2px solid #e8ad2755!important;border-color:var(--rx-yellow)!important}\nh1,h2,h3,h4{color:var(--rx-navy)!important;letter-spacing:-.02em}\nnav a,.nav-item{border-radius:8px!important}\n.active,.nav-item.active{background:#e8ad2722!important;border-left:3px solid var(--rx-yellow)!important}\n#roglex-welcome{background:var(--rx-deep)!important}\n#roglex-welcome button{background:var(--rx-yellow)!important;border:1px solid #f5ca65!important;color:#172235!important;border-radius:8px!important}\n</style>"
if 'roglex-corporate-brand' not in s:
    s=s.replace('</head>',brand_css+'\n</head>',1)

gate = r"""
window.ROGLEX_AUTH_GATE_OPEN=false;
window.ROGLEX_AUTH_GATE_MESSAGE='Inicia sesión con tu cuenta autorizada para acceder a ROGLEX.';
function roglexRenderAuthGate(v){
 const ss=sbSession();
 v.innerHTML=`<section style="max-width:520px;margin:clamp(24px,8vh,90px) auto;padding:24px;border:1px solid #344b65;border-radius:18px;background:linear-gradient(145deg,#10243b,#0a1728);box-shadow:0 18px 60px #0009">
 <div style="text-align:center;margin-bottom:22px"><div style="font-size:12px;letter-spacing:.28em;color:#e8ad27">ROGLEX CONSTRUCTION</div><h1 style="font-size:27px;margin:10px 0 5px;color:#ffffff">Acceso empresarial</h1><p style="color:#b8c5d3;margin:0">Ingresa con tu cuenta autorizada para continuar</p></div>
 <div role="status" aria-live="polite" style="padding:12px;border:1px solid #425a75;border-radius:10px;background:#0b1b2d;color:#f0c65f;margin-bottom:15px">${esc(window.ROGLEX_AUTH_GATE_MESSAGE)}</div>
 ${ss?`<p style="color:#e4ebf2;text-align:center">Sesión detectada: <b>${esc(ss.user?.email||'Cuenta')}</b></p><div class="actions" style="justify-content:center"><button class="btn primary" onclick="roglexGateRecheck()">Verificar acceso</button><button class="btn" onclick="sbLogout()">Cerrar sesión</button></div>`:`<div class="field"><label for="sbEmail">Correo electrónico</label><input id="sbEmail" type="email" autocomplete="username" placeholder="tu@empresa.com" required></div><div class="field"><label for="sbPassword">Contraseña</label><input id="sbPassword" type="password" autocomplete="current-password" placeholder="Tu contraseña" required onkeydown="if(event.key==='Enter')sbLogin()"></div><div class="field"><label>Empresa (solo para registro)</label><input id="sbCompany" placeholder="ROGLEX Construction"></div><button class="btn primary" style="width:100%;margin-top:12px" onclick="sbLogin()">Iniciar sesión</button><button class="btn" style="width:100%;margin-top:10px" onclick="roglexGoogleLogin()">Continuar con Google</button><button class="btn" style="width:100%;margin-top:9px" onclick="sbRegister()">Crear cuenta / solicitar acceso</button><p class="small muted" style="margin-top:12px">Crear una cuenta no concede acceso automáticamente. El propietario debe autorizarla y añadirla a la empresa.</p><button class="btn" style="width:100%" onclick="sbResendConfirmation()">Reenviar correo de confirmación</button>`}
 <p class="small muted" style="text-align:center;margin:18px 0 0">Tus datos locales permanecen guardados. El panel y los módulos no se muestran hasta verificar tu membresía.</p></section>`;
}
async function roglexGateRecheck(){
 window.ROGLEX_AUTH_GATE_MESSAGE='Verificando cuenta, empresa y membresía…';render();
 try{await roglexVerifyMembership();render();}
 catch(e){window.ROGLEX_AUTH_GATE_OPEN=false;window.ROGLEX_AUTH_GATE_MESSAGE=e.message||'No se pudo verificar el acceso.';render();}
}
async function roglexVerifyMembership(){
 window.ROGLEX_AUTH_GATE_OPEN=false;window.ROGLEX_MEMBERSHIP_HTML='';
 const ss=sbSession();if(!ss?.access_token)throw Error('Inicia sesión con tu correo y contraseña.');
 const me=await sbFetch('/auth/v1/user');if(!me?.id)throw Error('Supabase no pudo validar tu sesión. Inicia sesión nuevamente.');
 localStorage.setItem('roglex_sb_user',JSON.stringify(me));
 const rows=await sbFetch('/rest/v1/roglex_members?user_id=eq.'+encodeURIComponent(me.id)+'&select=organization_id,role&order=created_at.asc');
 if(!Array.isArray(rows)||!rows.length){localStorage.removeItem('roglex_sb_org_id');localStorage.removeItem('roglex_sb_org_name');window.ROGLEX_AUTH_GATE_MESSAGE='Cuenta creada · autorización de empresa pendiente';window.ROGLEX_MEMBERSHIP_HTML='<section style="padding:16px;margin:12px 0;border:1px solid #c7cbd1;border-radius:14px;background:#fff;color:#202328"><h2 style="margin:0 0 8px;color:#202328">Membresía ROGLEX</h2><b style="color:#a90f18">Pendiente de autorización</b><p>Tu cuenta ya existe. El propietario debe vincularla a una empresa y asignar una membresía. Tus datos locales se conservan.</p></section>';return false;}
 const membership=rows[0];if(!membership.organization_id)throw Error('La membresía no tiene una empresa vinculada. Contacta al propietario.');
 const orgRows=await sbFetch('/rest/v1/roglex_organizations?id=eq.'+encodeURIComponent(membership.organization_id)+'&select=name');
 if(!orgRows?.length)throw Error('No se pudo verificar la empresa asociada a tu cuenta.');
 const licenses=await sbFetch('/rest/v1/roglex_licenses?organization_id=eq.'+encodeURIComponent(membership.organization_id)+'&select=plan,status,max_users,starts_at,expires_at,activated_at');
 const lic=Array.isArray(licenses)&&licenses.length?licenses[0]:null;
 localStorage.setItem('roglex_sb_org_id',membership.organization_id);localStorage.setItem('roglex_sb_org_name',orgRows[0].name||'ROGLEX Construction');
 const fmt=v=>v?new Date(v).toLocaleDateString('es-PE'):'Sin límite';
 const planNames={interno:'Interno',demo:'Demostración',pyme:'Pyme',empresa:'Empresa',corporativo:'Corporativo'};
 if(!lic){window.ROGLEX_AUTH_GATE_MESSAGE='Empresa vinculada · falta asignar una membresía';window.ROGLEX_MEMBERSHIP_HTML='<section style="padding:16px;margin:12px 0;border:1px solid #c7cbd1;border-radius:14px;background:#fff;color:#202328"><h2 style="margin:0 0 8px;color:#202328">Membresía ROGLEX</h2><b style="color:#a90f18">Sin plan asignado</b><p>La empresa está vinculada, pero el propietario todavía debe asignar un plan.</p></section>';return false;}
 const now=Date.now(),starts=lic.starts_at?new Date(lic.starts_at).getTime():0,expires=lic.expires_at?new Date(lic.expires_at).getTime():Infinity;
 const dateValid=(!starts||starts<=now)&&expires>now;
 const active=['active','trial'].includes(lic.status)&&dateValid;
 const statusNames={pending:'Pendiente de activación',trial:'Prueba activa',active:'Activa',suspended:'Suspendida',expired:'Vencida',cancelled:'Cancelada'};
 const statusColor=active?'#16845b':'#b42332';
 window.ROGLEX_MEMBERSHIP_HTML='<section style="padding:16px;margin:12px 0;border:1px solid #c7cbd1;border-radius:14px;background:#fff;color:#202328"><h2 style="margin:0 0 10px;color:#202328">Tu membresía ROGLEX</h2><div style="display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap"><div><small style="color:#68778a">Empresa</small><p style="margin:3px 0 10px;font-weight:700">'+esc(orgRows[0].name||'ROGLEX Construction')+'</p></div><div><small style="color:#68778a">Plan</small><p style="margin:3px 0 10px;font-weight:700">'+esc(planNames[lic.plan]||lic.plan)+'</p></div></div><p style="margin:5px 0;color:'+statusColor+';font-weight:800">● '+esc(statusNames[lic.status]||lic.status)+'</p><div style="display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:12px"><div style="padding:10px;background:#f1f2f4;border-radius:9px"><small>Usuarios permitidos</small><strong style="display:block">'+Number(lic.max_users||0)+'</strong></div><div style="padding:10px;background:#f1f2f4;border-radius:9px"><small>Vigencia hasta</small><strong style="display:block">'+fmt(lic.expires_at)+'</strong></div></div></section>';
 if(!active){window.ROGLEX_AUTH_GATE_MESSAGE='Membresía '+(statusNames[lic.status]||lic.status).toLowerCase()+' · el acceso a módulos está pausado; tus datos locales se conservan.';return false;}
 window.ROGLEX_AUTH_GATE_OPEN=true;window.ROGLEX_AUTH_GATE_MESSAGE='Acceso autorizado · '+(orgRows[0].name||'ROGLEX Construction')+' · '+membership.role;return true;
}
"""

# Mostrar tarifas y canales de pago en la pantalla de acceso, sin inventar datos bancarios.
gate = gate.replace(
    "window.ROGLEX_AUTH_GATE_OPEN=false;",
    """window.ROGLEX_AUTH_GATE_OPEN=false;
window.ROGLEX_PRICING_HTML = `<section style="margin:16px 0;padding:16px;border:1px solid #d6b65f;border-radius:14px;background:#fff;color:#172235;text-align:left">
<h2 style="margin:0 0 6px;color:#10243b">Planes y membresías</h2>
<p style="margin:0 0 12px;color:#526174;font-size:13px">Precios en soles peruanos · elige según el tamaño de tu empresa</p>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(135px,1fr));gap:9px">
<div style="padding:12px;border:1px solid #dce3ea;border-radius:10px"><b>PYME</b><small style="display:block;color:#68778a">Hasta 3 usuarios</small><strong style="display:block;font-size:21px;color:#10243b">S/ 49</strong><small>mensual</small><div style="font-weight:700;margin-top:5px">S/ 490 / año</div></div>
<div style="padding:12px;border:1px solid #d6b65f;border-radius:10px;background:#fffaf0"><b>EMPRESA</b><small style="display:block;color:#68778a">Hasta 10 usuarios</small><strong style="display:block;font-size:21px;color:#10243b">S/ 99</strong><small>mensual</small><div style="font-weight:700;margin-top:5px">S/ 990 / año</div></div>
<div style="padding:12px;border:1px solid #dce3ea;border-radius:10px"><b>CORPORATIVO</b><small style="display:block;color:#68778a">Hasta 25 usuarios</small><strong style="display:block;font-size:21px;color:#10243b">S/ 179</strong><small>mensual</small><div style="font-weight:700;margin-top:5px">S/ 1,790 / año</div></div>
</div>
<div style="margin-top:13px;padding:12px;background:#f3f6f9;border-radius:10px"><b style="color:#10243b">¿Dónde pagar?</b><p style="margin:5px 0;color:#344256">ROGLEX contempla pago por <b>Yape</b> o <b>transferencia BCP</b>. Solicita al administrador los datos oficiales del titular y número de cuenta antes de transferir. No realices pagos a números no verificados.</p><p style="margin:0;color:#68778a;font-size:12px">Después del pago, conserva el comprobante y la constancia de operación para registrar tu solicitud de activación. La membresía se habilita tras la revisión del administrador.</p></div>
</section>` ;""",
    1
)
gate = gate.replace(
    "${esc(window.ROGLEX_AUTH_GATE_MESSAGE)}</div>",
    "${esc(window.ROGLEX_AUTH_GATE_MESSAGE)}</div>${window.ROGLEX_PRICING_HTML}",
    1
)

needle='function render(){let v=document.getElementById("view");if(page==="integrations")'
if needle not in s: raise SystemExit("render insertion point missing")
s=s.replace(needle,gate+'\nfunction render(){let v=document.getElementById("view");if(!window.ROGLEX_AUTH_GATE_OPEN){roglexRenderAuthGate(v);return;}if(page==="integrations")',1)
s=s.replace("    await sbFindWorkspace(true);render();","    window.ROGLEX_AUTH_GATE_OPEN=false;\n    await roglexVerifyMembership();render();",1)
s=s.replace("function sbLogout(){\n  localStorage.removeItem('roglex_sb_session');","function sbLogout(){\n  window.ROGLEX_AUTH_GATE_OPEN=false;\n  localStorage.removeItem('roglex_sb_session');",1)
s=s.replace("    toast('Solicitud de registro enviada');render();","    window.ROGLEX_AUTH_GATE_OPEN=false;\n    window.ROGLEX_AUTH_GATE_MESSAGE=data.access_token?'Cuenta creada. Todavía falta autorización del propietario para entrar a ROGLEX.':'Registro enviado. Confirma tu correo y solicita al propietario que te agregue a la empresa.';\n    toast('Solicitud de registro enviada');render();",1)
s=s.replace("  }catch(e){\n    const msg=String(e.message||e);\n    if(/rate limit|too many requests|email rate/i.test(msg)){","  }catch(e){\n    const msg=String(e.message||e);\n    window.ROGLEX_AUTH_GATE_OPEN=false;window.ROGLEX_AUTH_GATE_MESSAGE=msg;render();\n    if(/rate limit|too many requests|email rate/i.test(msg)){",1)
s=s.replace("    sbStatus('Solicitud de confirmación enviada. Revisa Recibidos y Spam.');toast('Solicitud enviada');","    window.ROGLEX_AUTH_GATE_MESSAGE='Solicitud de confirmación enviada. Revisa Recibidos y Spam.';render();sbStatus(window.ROGLEX_AUTH_GATE_MESSAGE);toast('Solicitud enviada');",1)
s=s.replace("  }catch(e){\n    const msg=String(e.message||e);\n    if(/rate limit|too many requests|email rate/i.test(msg))sbStatus('Supabase todavía limita los correos.","  }catch(e){\n    const msg=String(e.message||e);window.ROGLEX_AUTH_GATE_MESSAGE=msg;render();\n    if(/rate limit|too many requests|email rate/i.test(msg))sbStatus('Supabase todavía limita los correos.",1)
s=s.replace("  }catch(e){sbStatus(e.message,true);toast(e.message);}\n}\nfunction sbLogout(){","  }catch(e){window.ROGLEX_AUTH_GATE_OPEN=false;window.ROGLEX_AUTH_GATE_MESSAGE=e.message||'No se pudo iniciar sesión.';sbStatus(e.message,true);render();toast(e.message);}\n}\nfunction sbLogout(){",1)
old="""  try{render();}catch(e){console.error('ROGLEX: no se pudo renderizar tras recuperar datos',e);}
  if(navigator.onLine){setTimeout(()=>{try{sbScheduleAutoSync()}catch(e){console.warn('ROGLEX: sincronización inicial pendiente',e)}},2500)}"""
new="""  window.ROGLEX_AUTH_GATE_OPEN=false;
  if(sbSession()?.access_token){try{await roglexVerifyMembership();}catch(e){window.ROGLEX_AUTH_GATE_MESSAGE=e.message||'Inicia sesión para continuar.';}}
  try{render();}catch(e){console.error('ROGLEX: no se pudo renderizar tras recuperar datos',e);}
  if(navigator.onLine&&window.ROGLEX_AUTH_GATE_OPEN){setTimeout(()=>{try{sbScheduleAutoSync()}catch(e){console.warn('ROGLEX: sincronización inicial pendiente',e)}},2500)}"""
if old not in s: raise SystemExit("startup insertion point missing")
s=s.replace(old,new,1)
# Alinear el retorno OAuth con el identificador oficial de esta app Android.
s=s.replace('com.roglexconstruction.app.test5://login-callback','com.roglexconstruction.app.official://login-callback')

# OAuth nativo: botón, Browser y retorno profundo a la app oficial.
if 'roglex-google-oauth-v2' not in s:
    s=s.replace('</head>',"<script id=\"roglex-google-oauth-v2\">\n(function(){\n const REDIRECT='com.roglexconstruction.app.official://login-callback';\n let listenerReady=false;\n async function onCallback(url){\n   if(!url || !url.startsWith(REDIRECT)) return;\n   try{\n     const u=new URL(url), params=new URLSearchParams(u.hash.replace(/^#/,''));\n     const err=params.get('error_description')||params.get('error');\n     if(err) throw Error(err);\n     const access=params.get('access_token'),refresh=params.get('refresh_token');\n     if(!access||!refresh) throw Error('Google no devolvió una sesión completa de Supabase.');\n     const cfg=sbCfg();\n     const response=await fetch(cfg.url+'/auth/v1/user',{headers:{apikey:cfg.key,Authorization:'Bearer '+access}});\n     const user=await response.json();\n     if(!response.ok||!user?.id) throw Error(user.message||'No se pudo validar la cuenta de Google.');\n     const expires=Number(params.get('expires_in')||3600);\n     sbStoreSession({access_token:access,refresh_token:refresh,token_type:params.get('token_type')||'bearer',expires_in:expires,expires_at:Math.floor(Date.now()/1000)+expires,user});\n     if(window.Capacitor?.Plugins?.Browser?.close) await window.Capacitor.Plugins.Browser.close();\n     window.ROGLEX_AUTH_GATE_MESSAGE='Google conectado. Verificando autorización de empresa…';\n     await roglexVerifyMembership();\n     render();\n   }catch(e){\n     window.ROGLEX_AUTH_GATE_OPEN=false;\n     window.ROGLEX_AUTH_GATE_MESSAGE=e.message||'No se pudo completar el acceso con Google.';\n     try{if(window.Capacitor?.Plugins?.Browser?.close)await window.Capacitor.Plugins.Browser.close()}catch(_){}\n     render();\n   }\n }\n async function setup(){\n   if(listenerReady)return; listenerReady=true;\n   const App=window.Capacitor?.Plugins?.App;\n   if(App?.addListener){\n     await App.addListener('appUrlOpen', event=>onCallback(event.url));\n     try{const launch=await App.getLaunchUrl();if(launch?.url)await onCallback(launch.url)}catch(_){}\n   }\n }\n window.roglexGoogleLogin=async function(){\n   try{\n     sbSaveConfig();\n     if(!window.Capacitor?.Plugins?.Browser?.open) throw Error('No está instalado el módulo Android Browser.');\n     await setup();\n     const cfg=sbCfg();\n     const url=cfg.url+'/auth/v1/authorize?provider=google&redirect_to='+encodeURIComponent(REDIRECT)+'&response_type=token';\n     await window.Capacitor.Plugins.Browser.open({url,presentationStyle:'fullscreen'});\n   }catch(e){window.ROGLEX_AUTH_GATE_MESSAGE=e.message;render();toast(e.message)}\n };\n document.addEventListener('DOMContentLoaded',setup);\n setup();\n})();\n</script>"+'\n</head>',1)


# V160 — sincronización bidireccional visible del parte diario.
# La acción manual también consulta la nube cuando la cola local está vacía.
sync_old = "if(!q.length){if(manual)toast('No hay partes pendientes de sincronizar.');cloudProductionQueueStatus();return}"
sync_new = "if(!q.length){if(!navigator.onLine){if(manual)toast('Sin internet. Se conserva la copia local.');cloudProductionQueueStatus();return}if(!sbSession()?.access_token||!sbOrg()){if(manual)toast('Inicia sesión y vincula la empresa para consultar la nube.');return}try{const cloudCount=await cloudProductionLoadRows();cloudProductionQueueStatus();if(manual)toast('Nube consultada correctamente · '+Number(cloudCount||0)+' partes compartidos · 0 pendientes locales.')}catch(e){if(manual)toast('No se pudo consultar la nube: '+e.message)}return}"
if sync_old not in s:
    raise SystemExit("No coincide la condición de cola vacía; no se modificó el módulo.")
s=s.replace(sync_old,sync_new,1)

# Guardar caché local de lectura de la nube y utilizarla sin conexión.
load_old = "try{const org=encodeURIComponent(sbOrg()),project=encodeURIComponent(sel.value);const rows=await sbFetch(\`/rest/v1/roglex_production_records?select=id,payload,created_at&organization_id=eq.\${org}&project_id=eq.\${project}&order=created_at.desc\`);"
load_new = "const orgId=sbOrg(),projectId=String(sel.value),cacheKey='roglex_cloud_prod_cache_v1_'+orgId+'_'+projectId;let rows=[];try{const org=encodeURIComponent(orgId),project=encodeURIComponent(projectId);rows=await sbFetch(\`/rest/v1/roglex_production_records?select=id,payload,created_at&organization_id=eq.\${org}&project_id=eq.\${project}&order=created_at.desc\`);localStorage.setItem(cacheKey,JSON.stringify(rows));}catch(fetchError){try{rows=JSON.parse(localStorage.getItem(cacheKey)||'[]');if(!Array.isArray(rows)||!rows.length)throw fetchError;}catch(_){throw fetchError;}}"
if load_old not in s:
    raise SystemExit("No coincide la consulta actual de partes; no se modificó el módulo.")
s=s.replace(load_old,load_new,1)
# Return the number of rows so the sync button can report what it actually refreshed.
return_old = "}).join('')||'<tr><td colspan=\"7\">Todavía no hay partes diarios para esta obra.</td></tr>'}</tbody></table></div>\`;"
return_new = "}).join('')||'<tr><td colspan=\"7\">Todavía no hay partes diarios para esta obra.</td></tr>'}</tbody></table></div>\`;return rows.length;"
if return_old not in s:
    raise SystemExit("No se encontró el cierre de tabla esperado; no se modificó.")
s=s.replace(return_old,return_new,1)

p.write_text(s)
sw=Path("www/sw.js")
if sw.exists(): sw.write_text(sw.read_text().replace("roglex-construction-v1773","roglex-construction-v1773-auth1"))
print("ROGLEX auth gate patched")
