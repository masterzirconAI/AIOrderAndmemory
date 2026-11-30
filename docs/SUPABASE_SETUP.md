# Supabase V1.1 setup runbook

## Existing project visible in the connected account

- Project ref: odwcbbfbdxnxifgfwrwu
- Region: eu-west-3 (Paris)
- PostgreSQL: 17
- Status: ACTIVE_HEALTHY

This is a pre-existing project named "yassineelhif5@gmail.com's Project", not yet confirmed as the dedicated MIE DEV project. Schema/table/migration queries timed out during preparation, so no database changes were applied. Confirm its purpose before linking or deploying.

## Local tooling and secrets

1. Install Docker Desktop (Windows) or Docker Engine (Linux).
2. Install the current Supabase CLI from its official instructions.
3. Run supabase --version and supabase --help; consult current CLI help as flags evolve.
4. Copy .env.example to .env and configure SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY only after the target project is confirmed.
5. Leave both blank to run the local prototype without Supabase.
6. Never store a secret/service-role key in the frontend, source control, logs or screenshots.

## Link the intended project

    supabase login
    supabase link --project-ref <confirmed-project-ref>

Do not link the pre-existing project until it is explicitly confirmed as MIE DEV.

## Generate migration

    supabase migration new mie_v1_1_core

Copy reviewed SQL from supabase/schema/mie_core.sql into the generated migration. Never invent the migration timestamp manually.

## Local verification

    supabase start
    supabase db reset
    supabase db lint

Test with two distinct users in two tenants:
- Tenant creator becomes owner.
- User A can read their tenant/project data.
- User B cannot read or mutate User A's tenant.
- Viewer cannot write or delete projects or manage provider connections.
- Private Storage bucket rejects public/unauthenticated access and enforces tenant-folder membership.

Do not test RLS only with a service-role key; it bypasses RLS.

## Remote rollout (DEV only)

After schema inspection and local tests:

    supabase db pull
    supabase migration list
    supabase db push

Review the pulled diff before accepting it. If remote schema history is inconsistent, stop and reconcile rather than force-pushing. Run security/performance advisors and retain results as release evidence.

## Dashboard checks

- API: expose only required schemas; keep mie_private unexposed.
- Auth: set the production Site URL and exact redirect allow-list.
- Storage: confirm mie-originals is private.
- API keys: publishable key in browser; secret keys only in trusted server environments.
- Production: use a separate Supabase project from DEV.
