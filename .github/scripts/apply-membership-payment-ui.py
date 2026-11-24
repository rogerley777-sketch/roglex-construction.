from pathlib import Path

p = Path("www/index.html")
s = p.read_text()

# Add explicit actions to the three published plans shown by the login/access gate.
buttons = {
    "S/ 490 / año</div></div>": "S/ 490 / año</div><button type=\"button\" data-rx-pay-plan=\"pyme\" style=\"width:100%;margin-top:12px;background:#10243b;color:#fff;padding:11px;border:0;border-radius:9px;font-weight:800\">Elegir PYME</button></div>",
    "S/ 990 / año</div></div>": "S/ 990 / año</div><button type=\"button\" data-rx-pay-plan=\"empresa\" style=\"width:100%;margin-top:12px;background:#10243b;color:#fff;padding:11px;border:0;border-radius:9px;font-weight:800\">Elegir EMPRESA</button></div>",
    "S/ 1,790 / año</div></div>": "S/ 1,790 / año</div><button type=\"button\" data-rx-pay-plan=\"corporativo\" style=\"width:100%;margin-top:12px;background:#10243b;color:#fff;padding:11px;border:0;border-radius:9px;font-weight:800\">Elegir CORPORATIVO</button></div>",
}
for old, new in buttons.items():
    if old not in s:
        raise SystemExit(f"No se encontró el bloque de tarifa esperado: {old}")
    s = s.replace(old, new, 1)

payment_ui = r"""
<style id="roglex-membership-payment-ui">
#rx-pay-modal{position:fixed;inset:0;z-index:2147483000;background:#071426d9;display:none;align-items:center;justify-content:center;padding:14px;overflow:auto}
#rx-pay-modal .rx-pay-box{width:min(100%,520px);max-height:94vh;overflow:auto;background:#fff;color:#17283b;border-radius:16px;padding:20px;box-shadow:0 20px 70px #0008}
#rx-pay-modal h2{margin:0 0 6px;color:#10243b}#rx-pay-modal p{color:#526174}
#rx-pay-modal label{display:block;font-weight:700;margin:12px 0 6px;color:#26394d}
#rx-pay-modal input,#rx-pay-modal select{width:100%;box-sizing:border-box;min-height:46px;padding:10px 12px;border:1px solid #b9c6d3;border-radius:9px;background:#fff;color:#17283b;font-size:16px}
#rx-pay-modal .rx-pay-actions{display:flex;gap:10px;margin-top:16px}
#rx-pay-modal button{min-height:46px;border:0;border-radius:9px;padding:10px 14px;font-weight:800}
#rx-pay-modal .rx-pay-submit{flex:1;background:#10243b;color:#fff}
#rx-pay-modal .rx-pay-cancel{background:#e8edf2;color:#10243b}
#rx-pay-modal .rx-pay-status{padding:10px;border-radius:8px;background:#f1f5f9;color:#26394d;margin-top:12px;white-space:pre-wrap}
/* No se crea un acceso flotante de membresías dentro de los módulos de trabajo. */
</style>
<script id="roglex-membership-payment-ui">
(function(){
  const PRICES={pyme:{monthly:49,annual:490},empresa:{monthly:99,annual:990},corporativo:{monthly:179,annual:1790}};
  const LABELS={pyme:'PYME · hasta 3 usuarios',empresa:'EMPRESA · hasta 10 usuarios',corporativo:'CORPORATIVO · hasta 25 usuarios'};
  const $=id=>document.getElementById(id);
  let selectedPlan='pyme';
  function money(){const period=$('rx-pay-period')?.value||'monthly';const amount=PRICES[selectedPlan][period];if($('rx-pay-amount'))$('rx-pay-amount').textContent='Total a registrar: S/ '+amount.toLocaleString('es-PE')+(period==='annual'?' al año':' al mes');}
  function ensureModal(){
    if($('rx-pay-modal'))return;
    const el=document.createElement('div');el.id='rx-pay-modal';
    el.innerHTML='<div class="rx-pay-box" role="dialog" aria-modal="true" aria-labelledby="rx-pay-title"><h2 id="rx-pay-title">Solicitar membresía ROGLEX</h2><p id="rx-pay-plan-label"></p><label for="rx-pay-period">Periodo</label><select id="rx-pay-period"><option value="monthly">Mensual</option><option value="annual">Anual</option></select><p id="rx-pay-amount" style="font-weight:800;color:#10243b"></p><label for="rx-pay-method">Método de pago</label><select id="rx-pay-method"><option value="yape">Yape</option><option value="bcp_transfer">Transferencia BCP</option></select><label for="rx-pay-payer">Nombre del titular del pago</label><input id="rx-pay-payer" maxlength="160" autocomplete="name" placeholder="Nombre que figura en el pago" required><label for="rx-pay-reference">Número de operación</label><input id="rx-pay-reference" maxlength="120" placeholder="Constancia o código de operación" required><label for="rx-pay-proof">Comprobante (imagen o PDF)</label><input id="rx-pay-proof" type="file" accept="image/jpeg,image/png,image/webp,application/pdf" required><p style="font-size:12px;margin:6px 0">Adjunta el comprobante del pago. No compartas claves ni códigos de seguridad.</p><div class="rx-pay-status" id="rx-pay-status" role="status">Tu solicitud llegará al panel privado para revisión.</div><div class="rx-pay-actions"><button class="rx-pay-cancel" type="button" id="rx-pay-cancel">Cancelar</button><button class="rx-pay-submit" type="button" id="rx-pay-submit">Enviar solicitud</button></div></div>';
    document.body.appendChild(el);
    $('rx-pay-period').addEventListener('change',money);
    $('rx-pay-cancel').addEventListener('click',()=>el.style.display='none');
    el.addEventListener('click',e=>{if(e.target===el)el.style.display='none'});
    $('rx-pay-submit').addEventListener('click',submit);
  }
  function open(plan){
    selectedPlan=plan;ensureModal();
    $('rx-pay-plan-label').textContent=LABELS[plan]||plan.toUpperCase();
    $('rx-pay-period').value='monthly';$('rx-pay-payer').value='';$('rx-pay-reference').value='';$('rx-pay-proof').value='';
    $('rx-pay-status').textContent='Después de enviar, el administrador recibirá la solicitud y revisará el pago.';
    $('rx-pay-submit').disabled=false;$('rx-pay-submit').textContent='Enviar solicitud';
    money();$('rx-pay-modal').style.display='flex';
  }
  async function submit(){
    const button=$('rx-pay-submit'),status=$('rx-pay-status');
    const payer=$('rx-pay-payer').value.trim(),reference=$('rx-pay-reference').value.trim(),file=$('rx-pay-proof').files[0];
    if(!payer||!reference||!file){status.textContent='Completa el titular, número de operación y adjunta el comprobante.';return;}
    if(file.size>5*1024*1024){status.textContent='El comprobante no puede superar 5 MB.';return;}
    if(!/^(image\/(jpeg|png|webp)|application\/pdf)$/i.test(file.type)){status.textContent='Adjunta una imagen JPG, PNG, WEBP o un PDF.';return;}
    button.disabled=true;button.textContent='Enviando…';status.textContent='Validando tu cuenta y enviando el comprobante…';
    try{
      if(typeof sbSession!=='function'||typeof sbCfg!=='function')throw Error('No se encontró la conexión segura de ROGLEX. Cierra sesión e inicia nuevamente.');
      const session=sbSession(),cfg=sbCfg();
      if(!session?.access_token)throw Error('Inicia sesión con tu cuenta ROGLEX antes de enviar la solicitud.');
      const orgId=localStorage.getItem('roglex_sb_org_id');
      if(!orgId)throw Error('Tu cuenta todavía no está vinculada a una empresa. Solicita al administrador que la vincule primero.');
      const me=await fetch(cfg.url+'/auth/v1/user',{headers:{apikey:cfg.key,Authorization:'Bearer '+session.access_token}});
      const user=await me.json();if(!me.ok||!user?.id)throw Error('No se pudo verificar tu sesión. Vuelve a iniciar sesión.');
      const safe=file.name.replace(/[^a-zA-Z0-9._-]/g,'_').slice(-90)||'comprobante';
      const path=orgId+'/'+user.id+'/'+Date.now()+'-'+safe;
      const encoded=path.split('/').map(encodeURIComponent).join('/');
      const upload=await fetch(cfg.url+'/storage/v1/object/roglex-payment-proofs/'+encoded,{method:'POST',headers:{apikey:cfg.key,Authorization:'Bearer '+session.access_token,'Content-Type':file.type||'application/octet-stream','x-upsert':'false'},body:file});
      if(!upload.ok){const detail=await upload.text();throw Error('No se pudo subir el comprobante: '+detail.slice(0,240));}
      const period=$('rx-pay-period').value,method=$('rx-pay-method').value;
      const response=await fetch(cfg.url+'/rest/v1/rpc/roglex_submit_payment_request',{method:'POST',headers:{apikey:cfg.key,Authorization:'Bearer '+session.access_token,'Content-Type':'application/json'},body:JSON.stringify({p_organization_id:orgId,p_plan:selectedPlan,p_billing_period:period,p_payment_method:method,p_payer_name:payer,p_operation_reference:reference,p_proof_url:path})});
      const result=await response.json();if(!response.ok)throw Error(result.message||result.details||result.hint||'No se pudo registrar la solicitud.');
      status.textContent='Solicitud enviada correctamente. El panel privado ya puede recibirla para revisión. Código: '+result.id;
      button.textContent='Solicitud enviada';
      setTimeout(()=>$('rx-pay-modal').style.display='none',2600);
    }catch(e){status.textContent=e.message||'Error al enviar la solicitud.';button.disabled=false;button.textContent='Reintentar envío';}
  }
  document.addEventListener('click',e=>{
    const btn=e.target.closest('[data-rx-pay-plan]');if(!btn)return;
    e.preventDefault();e.stopPropagation();open(btn.getAttribute('data-rx-pay-plan'));
  },true);
  // Los planes y pagos se solicitan desde la pantalla de acceso, nunca desde un botón flotante global.
})();
</script>
"""
if 'roglex-membership-payment-ui' not in s:
    if '</body>' not in s:
        raise SystemExit("No se encontró </body> para integrar el formulario de membresía")
    # Insert only at the document's final closing body tag. The printable-order HTML
    # also contains a literal </body> inside a JavaScript string; replacing the first
    # occurrence corrupts the script and exposes the remaining code as page text.
    body_end = s.rfind('</body>')
    if body_end < 0:
        raise SystemExit("No se encontró el cierre final </body>")
    s = s[:body_end] + payment_ui + '\n' + s[body_end:]


# Conciliación segura del catálogo: recupera recursos remotos faltantes sin borrar
# los locales. Si un mismo ID tiene contenidos distintos, detiene la sincronización.
sync_anchor = "        if(module==='finance'){"
sync_patch = r"""        if(module==='resources'){
          const localItems=Array.isArray(local?.items)?local.items:[];
          const remoteItems=Array.isArray(remote.data?.items)?remote.data.items:[];
          const merged=localItems.map(x=>JSON.parse(JSON.stringify(x)));
          for(const item of remoteItems){
            const id=item&&item.id!=null?String(item.id):'';
            const hit=id?merged.find(x=>x&&x.id!=null&&String(x.id)===id):merged.find(x=>sbCanonicalJSON(x)===sbCanonicalJSON(item));
            if(hit){
              if(sbCanonicalJSON(hit)!==sbCanonicalJSON(item))throw Error('Conflicto de catálogo: el recurso '+id+' tiene cambios distintos en el dispositivo y la nube. Se conservaron ambas copias; no se sobrescribió.');
              continue;
            }
            merged.push(JSON.parse(JSON.stringify(item)));
          }
          const mergedData={items:merged};
          const result=await sbFetch('/rest/v1/rpc/roglex_upsert_record',{method:'POST',body:JSON.stringify({p_org_id:org,p_module:module,p_record_id:recordId,p_data:mergedData,p_expected_revision:remoteRev})});
          const rev=Number(result?.revision||result?.roglex_upsert_record?.revision||0);
          if(result?.success===false||!Number.isInteger(rev)||rev<=remoteRev)throw Error('Supabase no confirmó la conciliación del catálogo. Ambas copias permanecen intactas.');
          sbApplyModule(module,mergedData);localStorage.setItem(revKey,String(rev));localStorage.setItem(hashKey,await sbModuleHash(mergedData));pushed++;continue;
        }
"""
if sync_anchor not in s:
    raise SystemExit("No se encontró el punto de sincronización de recursos; no se modificó index.html.")
s=s.replace(sync_anchor,sync_patch+sync_anchor,1)

p.write_text(s)
print("ROGLEX membership plan selection and payment submission integrated.")
