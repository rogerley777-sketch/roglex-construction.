-- ROGLEX V177.3 security hardening proposal
-- Review-only migration. Do NOT apply to production until a verified backup
-- and staging regression tests are complete.
--
-- TRUNCATE is not governed by row-level security. Revoke only privileges
-- confirmed by the live effective-privilege inspection (2026-11-27).

REVOKE TRUNCATE ON TABLE
  public.roglex_members,
  public.roglex_organizations,
  public.roglex_production_records,
  public.roglex_records,
  public.roglex_role_permissions,
  public.roglex_sync_conflicts,
  public.roglex_sync_events
FROM anon, authenticated;

-- payment_requests is exposed only for authenticated, not anon.
REVOKE TRUNCATE ON TABLE public.roglex_payment_requests
FROM authenticated;

-- Post-migration verification (run with a privileged SQL session):
-- SELECT r.rolname, c.relname,
--        has_table_privilege(r.rolname, c.oid, 'TRUNCATE') AS can_truncate
-- FROM pg_class c
-- JOIN pg_namespace n ON n.oid = c.relnamespace
-- CROSS JOIN pg_roles r
-- WHERE n.nspname = 'public'
--   AND c.relname IN (
--     'roglex_members','roglex_organizations','roglex_payment_requests',
--     'roglex_production_records','roglex_records','roglex_role_permissions',
--     'roglex_sync_conflicts','roglex_sync_events'
--   )
--   AND r.rolname IN ('anon','authenticated')
-- ORDER BY c.relname, r.rolname;
