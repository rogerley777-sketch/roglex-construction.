from pathlib import Path
import re

p = Path("www/index.html")
s = p.read_text()
if "roglex-google-oauth-v1" in s:
    raise SystemExit("Google OAuth ya está aplicado; no se duplicará.")

button = '<button class="btn" style="width:100%;margin-top:10px;background:#fff!important;color:#17283b!important" onclick="roglexGoogleLogin()">Continuar con Google</button>'
needle = '<button class="btn primary" style="width:100%;margin-top:12px" onclick="sbLogin()">Iniciar sesión</button>'
if needle not in s:
    raise SystemExit("No se encontró el formulario de acceso esperado; se cancela sin modificar.")
s = s.replace(needle, needle + button, 1)

oauth = r"""
<script id="roglex-google-oauth-v1">
(function(){
 const REDIRECT='com.roglexconstruction.app.test5.preview://login-callback';
 let listenerReady=false;
 async function onCallback(url){
   if(!url || !url.startsWith(REDIRECT)) return;
   try{
     const u=new URL(url), params=new URLSearchParams(u.hash.replace(/^#/,''));
     const err=params.get('error_description')||params.get('error');
     if(err) throw Error(decodeURIComponent(err));
     const access=params.get('access_token'),refresh=params.get('refresh_token');
     if(!access||!refresh) throw Error('Google no devolvió una sesión completa de Supabase.');
     const cfg=sbCfg();
     const response=await fetch(cfg.url+'/auth/v1/user',{headers:{apikey:cfg.key,Authorization:'Bearer '+access}});
     const user=await response.json();
     if(!response.ok||!user?.id) throw Error(user.message||'No se pudo validar la cuenta de Google.');
     const expires=Number(params.get('expires_in')||3600);
     sbStoreSession({access_token:access,refresh_token:refresh,token_type:params.get('token_type')||'bearer',expires_in:expires,expires_at:Math.floor(Date.now()/1000)+expires,user});
     if(window.Capacitor?.Plugins?.Browser?.close) await window.Capacitor.Plugins.Browser.close();
     window.ROGLEX_AUTH_GATE_MESSAGE='Google conectado. Verificando autorización de empresa…';
     await roglexVerifyMembership();
     render();
   }catch(e){
     window.ROGLEX_AUTH_GATE_OPEN=false;
     window.ROGLEX_AUTH_GATE_MESSAGE=e.message||'No se pudo completar el acceso con Google.';
     try{if(window.Capacitor?.Plugins?.Browser?.close)await window.Capacitor.Plugins.Browser.close()}catch(_){}
     render();
   }
 }
 async function setup(){
   if(listenerReady)return; listenerReady=true;
   const App=window.Capacitor?.Plugins?.App;
   if(App?.addListener){
     await App.addListener('appUrlOpen', event=>onCallback(event.url));
     try{const launch=await App.getLaunchUrl();if(launch?.url)await onCallback(launch.url)}catch(_){}
   }
 }
 window.roglexGoogleLogin=async function(){
   try{
     sbSaveConfig();
     if(!window.Capacitor?.Plugins?.Browser?.open) throw Error('El acceso con Google requiere la versión Android con el módulo Browser instalado.');
     await setup();
     const cfg=sbCfg();
     const url=cfg.url+'/auth/v1/authorize?provider=google&redirect_to='+encodeURIComponent(REDIRECT)+'&response_type=token';
     await window.Capacitor.Plugins.Browser.open({url,presentationStyle:'fullscreen'});
   }catch(e){window.ROGLEX_AUTH_GATE_MESSAGE=e.message;render();toast(e.message)}
 };
 document.addEventListener('DOMContentLoaded',setup);
 setup();
})();
</script>
"""
# IMPORTANT: insert before the final document closing tag, not the first
# occurrence. The HTML source contains the text '</body>' inside print/export
# JavaScript strings; replacing the first occurrence corrupts the script.
if s.lower().count("</body>") < 1:
    raise SystemExit("No se encontró el cierre final del documento; se cancela sin modificar.")
head, tail = s.rsplit("</body>", 1)
s = head + oauth + "\n</body>" + tail
p.write_text(s)

# Register the exact custom-scheme callback in the generated Android manifest.
manifest=Path('android/app/src/main/AndroidManifest.xml')
if manifest.exists():
    m=manifest.read_text()
    if 'roglex-google-login-callback' not in m:
        activity=re.search(r'<activity[^>]*>',m)
        if not activity: raise SystemExit('No se encontró una actividad Android; manifest no modificado.')
        end=m.find('</activity>',activity.end())
        if end<0: raise SystemExit('Cierre de activity no encontrado.')
        filt='''<intent-filter android:label="roglex-google-login-callback">
            <action android:name="android.intent.action.VIEW" />
            <category android:name="android.intent.category.DEFAULT" />
            <category android:name="android.intent.category.BROWSABLE" />
            <data android:scheme="com.roglexconstruction.app.test5.preview" android:host="login-callback" />
        </intent-filter>'''
        m=m[:end]+filt+m[end:]
        manifest.write_text(m)
else:
    raise SystemExit('AndroidManifest.xml no existe; falta generar el proyecto Android.')
print('Google OAuth Android configurado')
