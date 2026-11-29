# Supabase security baseline

## Identity

- Browser obtains a Supabase Auth access token.
- FastAPI verifies the token through Supabase Auth /user using a publishable key.
- Authorization must use database memberships and trusted application roles, never user_metadata.
- Access tokens are never logged.

## Tenant authorization

- Every tenant-owned record has tenant_id.
- RLS is enabled on every mie_* table in public.
- A user can read their own membership; tenant owner/admin can manage the roster read side.
- Project/document writes are restricted to owner/admin/editor.
- Provider connection metadata is restricted to owner/admin; credential_ref is a vault reference, never a provider key.
- Usage and audit records are read-only to owners/admins; trusted event writers are not implemented yet.

## Deployment caveats

- RLS is not a substitute for backend authentication.
- Service/secret keys bypass RLS. Never expose them to frontend code.
- Invitations, member role changes and tenant deletion are not yet implemented.
- Validate policies with two real users and negative-access tests before remote rollout.
- Keep mie_private out of exposed API schemas. Only authenticated execution of the tenant-role helper is granted.
- Private bucket mie-originals expects object paths beginning with a tenant UUID.
