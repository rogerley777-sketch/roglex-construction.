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

## Segunda pasada: permisos y políticas (solo lectura)

Fecha de consulta: 2026-11-26.

- `roglex_platform_admins`: RLS habilitado, sin políticas y ACL de tabla limitada a `postgres` y `service_role`. No aparece privilegio directo para `anon` ni `authenticated`. La alerta de RLS sin política es consistente con una tabla cerrada al cliente; no crear una política pública para silenciarla.
- Todas las tablas `roglex_*` consultadas tienen RLS habilitado. Ninguna tiene `FORCE ROW LEVEL SECURITY`; los roles de cliente no son propietarios de las tablas, pero la restauración y los roles efectivos deben probarse antes de cambiar políticas.
- Se observaron privilegios SQL amplios de tabla para `anon` en algunas tablas (`roglex_members`, `roglex_organizations`, `roglex_production_records`, `roglex_role_permissions`, `roglex_sync_conflicts`). Las políticas actuales están dirigidas a `authenticated`, no a `anon`; RLS debe impedir que esos grants por sí solos permitan leer o escribir. Aun así, conviene retirar privilegios innecesarios de `anon` después de pruebas de regresión y respaldo, no ahora.
- `roglex_members` y `roglex_organizations` solo muestran política de lectura para `authenticated`; no se observan políticas de inserción/actualización/borrado para clientes. La creación de empresa está mediada por `roglex_create_workspace`.
- `roglex_records` solo expone lectura directa mediante `roglex_can_view_module`; las escrituras pasan por `roglex_upsert_record` y `roglex_save_app_state`.
- `roglex_payment_requests` permite lectura a miembros e inserción de solicitudes propias en estado pendiente; las decisiones administrativas pasan por RPC que valida administrador de plataforma.
- `roglex_production_records` permite lectura/actualización a miembros, inserción con `created_by = auth.uid()` y borrado solo al propietario. Debe verificarse si todos los roles miembros deben poder editar registros de producción; no se cambia sin confirmar la matriz funcional.
- `roglex_role_permissions` permite gestión `ALL` solo a owner/admin de la misma organización; la lectura está limitada a miembros.
- Los eventos de sincronización, conflictos, licencias y eventos de licencia tienen políticas de lectura para miembros; no se observaron políticas de escritura para el cliente en esas tablas.
- Los triggers observados: límite de usuarios en inserción de miembros, inicialización de permisos al crear organización/miembro, inicialización de licencia al crear organización y exigencia de licencia activa al insertar/actualizar `roglex_records`.

## Hallazgo crítico adicional: privilegio TRUNCATE

Consulta de privilegios efectivos realizada el 2026-11-26:

- La consulta efectiva más reciente (2026-11-27) confirma `TRUNCATE` para ambos roles (`anon` y `authenticated`) en siete tablas: `roglex_members`, `roglex_organizations`, `roglex_production_records`, `roglex_records`, `roglex_role_permissions`, `roglex_sync_conflicts` y `roglex_sync_events`.
- `authenticated` también tiene `TRUNCATE` en `roglex_payment_requests`; `anon` no lo tiene.
- No se encontró `TRUNCATE` para ninguno de esos roles en `roglex_licenses` ni `roglex_license_events`; no deben presentarse como exposición vigente.
- `TRUNCATE` no está protegido por políticas RLS. Por tanto, las políticas de fila no neutralizan este privilegio si una vía SQL lo ejecuta con esos roles.
- Esto es un hallazgo de privilegio excesivo de severidad alta que debe corregirse. No se ejecutó ninguna operación `TRUNCATE` ni se alteró la base.
- La migración aislada se ajustó para revocar únicamente los privilegios confirmados, separando las siete tablas compartidas de `roglex_payment_requests` para `authenticated`. Debe probarse primero en staging y aplicarse a producción solo después de respaldo restaurable y regresión.
- No se revocan otros privilegios ni se alteran políticas, RPC, datos o funciones en esta etapa.

## Riesgos pendientes de prueba

1. Privilegios SQL sobrantes de `anon`: aunque las políticas RLS actuales no incluyen ese rol, el mínimo privilegio debe quedar explícito y probado.
2. Permisos de escritura en `roglex_production_records`: confirmar que el rol genérico `member` puede actualizar y que solo `owner` puede borrar, según el diseño esperado.
3. Las nueve funciones `SECURITY DEFINER` ejecutables por `authenticated` requieren pruebas negativas con sesión anónima, usuario sin membresía, miembro de otra empresa y rol no autorizado. No revocar permisos en bloque.
4. La definición completa y los controles de revisión optimista de `roglex_upsert_record` deben verificarse en pruebas concurrentes con dos dispositivos.
5. La protección de contraseñas filtradas sigue desactivada según el asesor; activarla requiere pruebas de login/registro y comunicación de impacto a usuarios.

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

La rama contiene esta revisión documental ampliada. No se ha declarado corregida ninguna alerta ni completada una copia de seguridad. La versión productiva y los datos permanecen sin cambios.
