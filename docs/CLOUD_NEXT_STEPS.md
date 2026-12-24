# NOVA Brain cloud deployment status

## Confirmed by user
- Vercel Preview on `audit-complet` renders the frontend and `/compte-securise`.
- Supabase authentication succeeded; `Nova Distribution` organization and owner membership created.
- Render FastAPI cloud gateway `/health` returned `business_data_ready: false`.

## Pending deployment
- Apply `supabase/migrations/20261224180000_nova_commercial_core.sql` in Supabase SQL Editor after review. A GitHub connection alone does not prove migrations ran.
- Test RLS with two real test users in separate organizations; ensure cross-tenant reads and writes fail, including attempts to change `organization_id`.
- Create tenant-scoped document metadata and private storage policies before uploads.
- Implement authenticated API routes for commercial records with token verification, tenant membership and source traceability. Never expose the local FastAPI router directly.
- Add tenant-aware imports and analysis; report missing data rather than generate fictitious sales, commissions or opportunities.
- Configure a stable authentication callback domain, then test email confirmation and refresh.
- Ensure Render gateway identity verification is compatible with Supabase JWTs before enabling business routes.

## Security
No `service_role` key in the frontend or any `VITE_` variable. Do not mark cloud business data ready until end-to-end tests pass.
