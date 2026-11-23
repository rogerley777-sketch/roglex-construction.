from pathlib import Path

p = Path("www/index.html")
s = p.read_text()

gate = r"""
window.ROGLEX_AUTH_GATE_OPEN=false;
window.ROGLEX_AUTH_GATE_MESSAGE='Inicia sesión con tu cuenta autorizada para acceder a ROGLEX.';
function roglexRenderAuthGate(v){
 const ss=sbSession();
 v.innerHTML=`<section style="max-width:520px;margin:clamp(24px,8vh,90px) auto;padding:24px;border:1px solid #1b6a58;border-radius:18px;background:linear-gradient(145deg,#071b16,#08111d);box-shadow:0 18px 60px #0009">
 <div style="text-align:center;margin-bottom:22px"><div style="font-size:12px;letter-spacing:.28em;color:#63e6c5">ROGLEX CONSTRUCTION</div><h1 style="font-size:27px;margin:10px 0 5px;color:#effff9">Acceso empresarial</h1><p style="color:#8db7aa;margin:0">Ingresa con tu cuenta autorizada para continuar</p></div>
 <div role="status" aria-live="polite" style="padding:12px;border:1px solid #245c50;border-radius:10px;background:#061510;color:#8fe7ce;margin-bottom:15px">${esc(window.ROGLEX_AUTH_GATE_MESSAGE)}</div>
 ${ss?`<p style="color:#c9eee2;text-align:center">Sesión detectada: <b>${esc(ss.user?.email||'Cuenta')}</b></p><div class="actions" style="justify-content:center"><button class="btn primary" onclick="roglexGateRecheck()">Verificar acceso</button><button class="btn" onclick="sbLogout()">Cerrar sesión</button></div>`:`<div class="field"><label for="sbEmail">Correo electrónico</label><input id="sbEmail" type="email" autocomplete="username" placeholder="tu@empresa.com" required></div><div class="field"><label for="sbPassword">Contraseña</label><input id="sbPassword" type="password" autocomplete="current-password" placeholder="Tu contraseña" required onkeydown="if(event.key==='Enter')sbLogin()"></div><div class="field"><label>Empresa (solo para registro)</label><input id="sbCompany" placeholder="ROGLEX Construction"></div><button class="btn primary" style="width:100%;margin-top:12px" onclick="sbLogin()">Iniciar sesión</button><button class="btn" style="width:100%;margin-top:9px" onclick="sbRegister()">Crear cuenta / solicitar acceso</button><p class="small muted" style="margin-top:12px">Crear una cuenta no concede acceso automáticamente. El propietario debe autorizarla y añadirla a la empresa.</p><button class="btn" style="width:100%" onclick="sbResendConfirmation()">Reenviar correo de confirmación</button>`}
 <p class="small muted" style="text-align:center;margin:18px 0 0">Tus datos locales permanecen guardados. El panel y los módulos no se muestran hasta verificar tu membresía.</p></section>`;
}
async function roglexGateRecheck(){
 window.ROGLEX_AUTH_GATE_MESSAGE='Verificando tu cuenta y membresía en el servidor…';render();
 try{await roglexVerifyMembership();window.ROGLEX_AUTH_GATE_OPEN=true;render();}
 catch(e){window.ROGLEX_AUTH_GATE_OPEN=false;window.ROGLEX_AUTH_GATE_MESSAGE=e.message||'No se pudo verificar el acceso.';render();}
}
async function roglexVerifyMembership(){
 const ss=sbSession();if(!ss?.access_token)throw Error('Inicia sesión con tu correo y contraseña.');
 const me=await sbFetch('/auth/v1/user');if(!me?.id)throw Error('Supabase no pudo validar tu sesión. Inicia sesión nuevamente.');
 localStorage.setItem('roglex_sb_user',JSON.stringify(me));
 const rows=await sbFetch('/rest/v1/roglex_members?user_id=eq.'+encodeURIComponent(me.id)+'&select=organization_id,role&order=created_at.asc');
 if(!Array.isArray(rows)||!rows.length){localStorage.removeItem('roglex_sb_org_id');localStorage.removeItem('roglex_sb_org_name');throw Error('Tu cuenta existe, pero todavía no está autorizada en una empresa ROGLEX. Solicita al propietario que te agregue como miembro.');}
 const membership=rows[0];if(!membership.organization_id)throw Error('La membresía no tiene una empresa vinculada. Contacta al propietario.');
 const orgRows=await sbFetch('/rest/v1/roglex_organizations?id=eq.'+encodeURIComponent(membership.organization_id)+'&select=name');
 if(!orgRows?.length)throw Error('No se pudo verificar la empresa asociada a tu cuenta.');
 localStorage.setItem('roglex_sb_org_id',membership.organization_id);localStorage.setItem('roglex_sb_org_name',orgRows[0].name||'ROGLEX Construction');
 window.ROGLEX_AUTH_GATE_OPEN=true;window.ROGLEX_AUTH_GATE_MESSAGE='Acceso autorizado · '+(orgRows[0].name||'ROGLEX Construction')+' · '+membership.role;
 return membership;
}
"""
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
p.write_text(s)
sw=Path("www/sw.js")
if sw.exists(): sw.write_text(sw.read_text().replace("roglex-construction-v1773","roglex-construction-v1773-auth1"))
print("ROGLEX auth gate patched")
