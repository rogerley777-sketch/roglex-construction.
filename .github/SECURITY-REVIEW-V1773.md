# ROGLEX V177.3 — revisión de seguridad previa a cambios

## Alcance y protección

- Base de referencia: commit `24da5b301c71570c951d182a2054d5b9c71f1140`.
- Rama aislada: `security-hardening-v1773`.
- Proyecto Supabase: `roglex-construction` (región `sa-east-1`).
- Estado observado: `ACTIVE_HEALTHY`.
- Esta revisión no modifica tablas, registros, políticas, funciones, usuarios, licencias ni secretos.
- No sustituye un respaldo físico/restaurable de Postgres ni una prueba de restauración.

## Hallazgos comprobados

1. Las tablas públicas revisadas tienen RLS habilitado.
2. El asesor de Supabase informa 9 funciones `SECURITY DEFINER` ejecutables por `authenticated`. La alerta es una revisión necesaria, no prueba por sí sola de vulnerabilidad.
3. Las funciones consultadas fijan `search_path TO ''`.
4. `roglex_issue_license` no concede `EXECUTE` a `anon` ni a `authenticated`.
5. `roglex_enforce_license_user_limit` es una función trigger y no concede `EXECUTE` a esos roles.
6. `roglex_create_workspace` exige `auth.uid()`, valida el nombre y evita crear otra empresa si el usuario ya tiene membresía.
7. `roglex_admin_list_payment_requests` valida `roglex_platform_is_admin()` antes de devolver solicitudes.
8. `roglex_admin_review_payment` exige sesión y administrador, valida la decisión, estado pendiente e importe antes de aprobar.
9. `roglex_upsert_record` exige sesión, limita módulos y delega la autorización de escritura en `roglex_can_write_module`.
10. La función Edge `roglex-activate-license` está activa y tiene `verify_jwt=true`.
11. Supabase reporta desactivada la protección de contraseñas filtradas.
12. Supabase reporta RLS sin políticas directas en `roglex_platform_admins`. La tabla se consulta mediante una función `SECURITY DEFINER`; se debe validar que el acceso directo esté denegado y que la función administradora solo devuelva booleano para el usuario autenticado.

## Cambios que NO deben aplicarse a ciegas

- No revocar en bloque `EXECUTE` de funciones `SECURITY DEFINER`: la aplicación usa RPC autenticadas y podría dejar de sincronizar o administrar licencias.
- No crear una política amplia para `roglex_platform_admins`.
- No modificar `roglex_upsert_record`, `roglex_save_app_state`, miembros, licencias o políticas antes de contar con respaldo restaurable.
- No cambiar el paquete Android, la clave de firma, el certificado, el logo ni la versión congelada V177.3 en esta rama.

## Puertas obligatorias antes de endurecer producción

- [ ] Obtener respaldo independiente de Postgres (esquema y datos) y confirmar tamaño/checksum.
- [ ] Restaurar ese respaldo en un proyecto de prueba y verificar tablas, relaciones, funciones y conteos.
- [ ] Probar acceso cruzado entre dos organizaciones con dos cuentas de prueba.
- [ ] Probar cada RPC con usuario anónimo, usuario autenticado sin rol, miembro y administrador de plataforma.
- [ ] Probar sincronización offline/online, conflictos de revisión y recuperación local.
- [ ] Activar protección de contraseñas filtradas desde Auth y verificar login/registro.
- [ ] Revisar las nueve funciones alertadas una por una y documentar los grants mínimos compatibles.
- [ ] Ejecutar pruebas de regresión de licencias, pagos, GPS, documentos y módulos.
- [ ] Solo después, desplegar cambios aprobados y producir APK nueva firmada con el certificado original.

## Resultado

La rama contiene esta revisión documental. No se ha declarado corregida ninguna alerta ni completada una copia de seguridad. La versión productiva y los datos permanecen sin cambios.
