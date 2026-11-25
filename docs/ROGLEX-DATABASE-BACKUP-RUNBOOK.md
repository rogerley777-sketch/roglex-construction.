# Ejecutar el respaldo independiente de ROGLEX

## Requisito único para el primer respaldo

El workflow `.github/workflows/roglex-database-backup.yml` necesita un secreto de repositorio llamado:

`ROGLEX_DATABASE_URL`

No es una clave pública de Supabase. Es la cadena de conexión PostgreSQL completa y debe mantenerse privada.

## Configuración segura

1. Abre el repositorio GitHub `rogerley777-sketch/roglex-construction.`.
2. Entra a **Settings → Secrets and variables → Actions**.
3. Pulsa **New repository secret**.
4. Nombre exacto: `ROGLEX_DATABASE_URL`.
5. Valor: pega la cadena PostgreSQL del proyecto Supabase `roglex-construction`, obtenida desde **Project → Connect** o **Database → Connection string**. Usa Session Pooler si la red/dispositivo no permite conexión IPv6 directa.
6. Guarda el secreto. No lo publiques en Issues, Pull Requests, archivos, capturas ni chats.

## Ejecutar y verificar

1. Abre **Actions → ROGLEX - Respaldo independiente de Supabase**.
2. Pulsa **Run workflow** sobre la rama `security-hardening-v1773`.
3. Espera que termine en verde.
4. Descarga el artefacto `ROGLEX-SUPABASE-DATABASE-BACKUP`.
5. Verifica `SHA256SUMS` y que `restore-list.txt` enumere objetos del archivo.
6. Antes de considerar el respaldo recuperable, restaura el dump en un proyecto de prueba aislado. No restaures sobre producción.

## Límites

- Este workflow exporta la base PostgreSQL, no los archivos binarios de Supabase Storage.
- La prueba `pg_restore --list` verifica que el archivo sea legible/listable; no demuestra por sí sola que una restauración completa funcione.
- El workflow no guarda la cadena de conexión ni imprime el secreto en logs.
- Mantener la solicitud #1 como borrador hasta probar restauración y regresión.
- Nunca cambiar ni reemplazar la clave de firma Android para esta tarea.
