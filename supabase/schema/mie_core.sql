-- MIE V1.1 initial multi-tenant schema baseline.
-- Generate a timestamped migration with:
--   supabase migration new mie_v1_1_core
-- Review locally before applying to any remote project.

create extension if not exists vector with schema extensions;

create schema if not exists mie_private;
revoke all on schema mie_private from public, anon, authenticated;
grant usage on schema mie_private to authenticated;

create table if not exists public.mie_tenants (
    id uuid primary key default gen_random_uuid(),
    slug text not null unique check (slug ~ '^[a-z0-9][a-z0-9-]{1,61}[a-z0-9]$'),
    display_name text not null check (length(display_name) between 1 and 160),
    created_by uuid not null default auth.uid() references auth.users(id) on delete restrict,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create table if not exists public.mie_tenant_members (
    tenant_id uuid not null references public.mie_tenants(id) on delete cascade,
    user_id uuid not null references auth.users(id) on delete cascade,
    role text not null check (role in ('owner', 'admin', 'editor', 'member', 'viewer')),
    joined_at timestamptz not null default now(),
    primary key (tenant_id, user_id)
);

create table if not exists public.mie_projects (
    id uuid primary key default gen_random_uuid(),
    tenant_id uuid not null references public.mie_tenants(id) on delete cascade,
    name text not null check (length(name) between 1 and 200),
    description text,
    status text not null default 'active' check (status in ('active', 'archived', 'deleted')),
    settings jsonb not null default '{}'::jsonb,
    created_by uuid not null default auth.uid() references auth.users(id),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    unique (tenant_id, id)
);

create table if not exists public.mie_sources (
    id uuid primary key default gen_random_uuid(),
    tenant_id uuid not null,
    project_id uuid not null,
    source_type text not null,
    display_name text not null,
    external_ref text,
    locator_hash char(64),
    metadata jsonb not null default '{}'::jsonb,
    status text not null default 'active' check (status in ('active', 'disabled', 'error')),
    created_by uuid not null default auth.uid() references auth.users(id),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    unique (tenant_id, id),
    foreign key (tenant_id, project_id)
        references public.mie_projects(tenant_id, id) on delete cascade
);

create table if not exists public.mie_documents (
    id uuid primary key default gen_random_uuid(),
    tenant_id uuid not null,
    project_id uuid not null,
    source_id uuid,
    external_identifier text,
    file_name text not null,
    mime_type text,
    object_path text,
    current_sha256 char(64),
    processing_status text not null default 'pending'
        check (processing_status in ('pending', 'processing', 'ready', 'failed', 'deleted')),
    metadata jsonb not null default '{}'::jsonb,
    created_by uuid not null default auth.uid() references auth.users(id),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    unique (tenant_id, id),
    foreign key (tenant_id, project_id)
        references public.mie_projects(tenant_id, id) on delete cascade,
    foreign key (tenant_id, source_id)
        references public.mie_sources(tenant_id, id) on delete restrict
);

create table if not exists public.mie_document_versions (
    id uuid primary key default gen_random_uuid(),
    tenant_id uuid not null,
    document_id uuid not null,
    version_number integer not null check (version_number > 0),
    content_sha256 char(64) not null check (content_sha256 ~ '^[0-9a-f]{64}$'),
    byte_size bigint not null default 0 check (byte_size >= 0),
    object_path text,
    parser_version text,
    provenance jsonb not null default '{}'::jsonb,
    created_at timestamptz not null default now(),
    unique (tenant_id, document_id, version_number),
    foreign key (tenant_id, document_id)
        references public.mie_documents(tenant_id, id) on delete cascade
);

create table if not exists public.mie_document_chunks (
    id uuid primary key default gen_random_uuid(),
    tenant_id uuid not null,
    document_version_id uuid not null,
    ordinal integer not null check (ordinal >= 0),
    content text not null,
    content_sha256 char(64) not null check (content_sha256 ~ '^[0-9a-f]{64}$'),
    page_number integer,
    sheet_name text,
    section_path text,
    line_start integer,
    line_end integer,
    metadata jsonb not null default '{}'::jsonb,
    created_at timestamptz not null default now(),
    unique (tenant_id, document_version_id, ordinal),
    foreign key (tenant_id, document_version_id)
        references public.mie_document_versions(tenant_id, id) on delete cascade
);

create table if not exists public.mie_knowledge_capsules (
    id uuid primary key default gen_random_uuid(),
    tenant_id uuid not null,
    project_id uuid not null,
    capsule_key text not null,
    capsule_type text not null,
    title text not null,
    payload jsonb not null,
    provenance jsonb not null default '[]'::jsonb,
    confidence numeric(5,4) check (confidence between 0 and 1),
    status text not null default 'active' check (status in ('active', 'superseded', 'archived')),
    content_sha256 char(64),
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    unique (tenant_id, project_id, capsule_key),
    foreign key (tenant_id, project_id)
        references public.mie_projects(tenant_id, id) on delete cascade
);

create table if not exists public.mie_jobs (
    id uuid primary key default gen_random_uuid(),
    tenant_id uuid not null,
    project_id uuid not null,
    idempotency_key text not null,
    job_type text not null,
    status text not null default 'queued'
        check (status in ('queued', 'leased', 'running', 'succeeded', 'failed', 'cancelled')),
    payload jsonb not null default '{}'::jsonb,
    result jsonb,
    error_code text,
    attempts integer not null default 0 check (attempts >= 0),
    available_at timestamptz not null default now(),
    leased_until timestamptz,
    created_by uuid not null default auth.uid() references auth.users(id),
    created_at timestamptz not null default now(),
    started_at timestamptz,
    completed_at timestamptz,
    unique (tenant_id, idempotency_key),
    foreign key (tenant_id, project_id)
        references public.mie_projects(tenant_id, id) on delete cascade
);

create table if not exists public.mie_provider_connections (
    id uuid primary key default gen_random_uuid(),
    tenant_id uuid not null references public.mie_tenants(id) on delete cascade,
    provider_key text not null,
    connection_mode text not null check (connection_mode in ('byok', 'managed', 'local')),
    credential_ref text,
    policy jsonb not null default '{}'::jsonb,
    enabled boolean not null default true,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    unique (tenant_id, provider_key)
);

create table if not exists public.mie_usage_events (
    id uuid primary key default gen_random_uuid(),
    tenant_id uuid not null references public.mie_tenants(id) on delete cascade,
    project_id uuid,
    job_id uuid,
    provider_key text,
    model_key text,
    input_tokens bigint not null default 0 check (input_tokens >= 0),
    output_tokens bigint not null default 0 check (output_tokens >= 0),
    estimated_cost_eur numeric(14,8) not null default 0 check (estimated_cost_eur >= 0),
    actual_cost_eur numeric(14,8) check (actual_cost_eur >= 0),
    event_metadata jsonb not null default '{}'::jsonb,
    created_at timestamptz not null default now()
);

create table if not exists public.mie_audit_events (
    id uuid primary key default gen_random_uuid(),
    tenant_id uuid not null references public.mie_tenants(id) on delete cascade,
    actor_user_id uuid references auth.users(id) on delete set null,
    action text not null,
    resource_type text,
    resource_id uuid,
    event_metadata jsonb not null default '{}'::jsonb,
    created_at timestamptz not null default now()
);

create index if not exists mie_tenant_members_user_idx
    on public.mie_tenant_members(user_id, tenant_id);
create index if not exists mie_projects_tenant_updated_idx
    on public.mie_projects(tenant_id, updated_at desc);
create index if not exists mie_documents_project_idx
    on public.mie_documents(tenant_id, project_id, created_at desc);
create index if not exists mie_document_versions_doc_idx
    on public.mie_document_versions(tenant_id, document_id, version_number desc);
create index if not exists mie_document_chunks_version_idx
    on public.mie_document_chunks(tenant_id, document_version_id, ordinal);
create index if not exists mie_capsules_project_idx
    on public.mie_knowledge_capsules(tenant_id, project_id, updated_at desc);
create index if not exists mie_jobs_queue_idx
    on public.mie_jobs(status, available_at) where status in ('queued', 'failed');
create index if not exists mie_usage_tenant_created_idx
    on public.mie_usage_events(tenant_id, created_at desc);
create index if not exists mie_audit_tenant_created_idx
    on public.mie_audit_events(tenant_id, created_at desc);

-- Narrow SECURITY DEFINER helper in a non-exposed schema.
create or replace function mie_private.has_tenant_role(
    p_tenant_id uuid,
    p_allowed_roles text[] default null
)
returns boolean
language sql
stable
security definer
set search_path = ''
as $$
    select exists (
        select 1
        from public.mie_tenant_members tm
        where tm.tenant_id = p_tenant_id
          and tm.user_id = (select auth.uid())
          and (p_allowed_roles is null or tm.role = any(p_allowed_roles))
    );
$$;

revoke all on function mie_private.has_tenant_role(uuid, text[]) from public, anon;
grant execute on function mie_private.has_tenant_role(uuid, text[]) to authenticated;

create or replace function mie_private.bootstrap_tenant_owner()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
begin
    insert into public.mie_tenant_members (tenant_id, user_id, role)
    values (new.id, new.created_by, 'owner');
    return new;
end;
$$;

revoke all on function mie_private.bootstrap_tenant_owner() from public, anon, authenticated;

drop trigger if exists mie_tenant_owner_bootstrap on public.mie_tenants;
create trigger mie_tenant_owner_bootstrap
after insert on public.mie_tenants
for each row execute function mie_private.bootstrap_tenant_owner();

alter table public.mie_tenants enable row level security;
alter table public.mie_tenant_members enable row level security;
alter table public.mie_projects enable row level security;
alter table public.mie_sources enable row level security;
alter table public.mie_documents enable row level security;
alter table public.mie_document_versions enable row level security;
alter table public.mie_document_chunks enable row level security;
alter table public.mie_knowledge_capsules enable row level security;
alter table public.mie_jobs enable row level security;
alter table public.mie_provider_connections enable row level security;
alter table public.mie_usage_events enable row level security;
alter table public.mie_audit_events enable row level security;

revoke all on public.mie_tenants, public.mie_tenant_members, public.mie_projects,
    public.mie_sources, public.mie_documents, public.mie_document_versions,
    public.mie_document_chunks, public.mie_knowledge_capsules, public.mie_jobs,
    public.mie_provider_connections, public.mie_usage_events, public.mie_audit_events
from anon;

grant select, insert, update, delete on public.mie_tenants,
    public.mie_tenant_members, public.mie_projects, public.mie_sources,
    public.mie_documents, public.mie_document_versions, public.mie_document_chunks,
    public.mie_knowledge_capsules, public.mie_jobs, public.mie_provider_connections,
    public.mie_usage_events, public.mie_audit_events to authenticated;

-- A tenant creator is bootstrapped as the owner by a server-owned trigger.
drop policy if exists mie_tenants_insert on public.mie_tenants;
create policy mie_tenants_insert on public.mie_tenants
for insert to authenticated with check (created_by = (select auth.uid()));
drop policy if exists mie_tenants_select on public.mie_tenants;
create policy mie_tenants_select on public.mie_tenants
for select to authenticated using (mie_private.has_tenant_role(id, null));
drop policy if exists mie_tenants_update on public.mie_tenants;
create policy mie_tenants_update on public.mie_tenants
for update to authenticated
using (mie_private.has_tenant_role(id, array['owner', 'admin']))
with check (mie_private.has_tenant_role(id, array['owner', 'admin']));
drop policy if exists mie_tenants_delete on public.mie_tenants;
create policy mie_tenants_delete on public.mie_tenants
for delete to authenticated using (mie_private.has_tenant_role(id, array['owner']));

-- Membership roster: own row, or full roster for owner/admin. Membership
-- changes remain service-controlled until invitation/role APIs are shipped.
drop policy if exists mie_members_select on public.mie_tenant_members;
create policy mie_members_select on public.mie_tenant_members
for select to authenticated
using (
    user_id = (select auth.uid())
    or mie_private.has_tenant_role(tenant_id, array['owner', 'admin'])
);

-- Projects.
drop policy if exists mie_projects_select on public.mie_projects;
create policy mie_projects_select on public.mie_projects
for select to authenticated using (mie_private.has_tenant_role(tenant_id, null));
drop policy if exists mie_projects_insert on public.mie_projects;
create policy mie_projects_insert on public.mie_projects
for insert to authenticated
with check (
    created_by = (select auth.uid())
    and mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor'])
);
drop policy if exists mie_projects_update on public.mie_projects;
create policy mie_projects_update on public.mie_projects
for update to authenticated
using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']))
with check (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']));
drop policy if exists mie_projects_delete on public.mie_projects;
create policy mie_projects_delete on public.mie_projects
for delete to authenticated using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin']));

-- Sources.
drop policy if exists mie_sources_select on public.mie_sources;
create policy mie_sources_select on public.mie_sources
for select to authenticated using (mie_private.has_tenant_role(tenant_id, null));
drop policy if exists mie_sources_insert on public.mie_sources;
create policy mie_sources_insert on public.mie_sources
for insert to authenticated
with check (created_by = (select auth.uid()) and mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']));
drop policy if exists mie_sources_update on public.mie_sources;
create policy mie_sources_update on public.mie_sources
for update to authenticated
using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']))
with check (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']));
drop policy if exists mie_sources_delete on public.mie_sources;
create policy mie_sources_delete on public.mie_sources
for delete to authenticated using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin']));

-- Documents.
drop policy if exists mie_documents_select on public.mie_documents;
create policy mie_documents_select on public.mie_documents
for select to authenticated using (mie_private.has_tenant_role(tenant_id, null));
drop policy if exists mie_documents_insert on public.mie_documents;
create policy mie_documents_insert on public.mie_documents
for insert to authenticated
with check (created_by = (select auth.uid()) and mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']));
drop policy if exists mie_documents_update on public.mie_documents;
create policy mie_documents_update on public.mie_documents
for update to authenticated
using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']))
with check (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']));
drop policy if exists mie_documents_delete on public.mie_documents;
create policy mie_documents_delete on public.mie_documents
for delete to authenticated using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin']));

-- Immutable versions.
drop policy if exists mie_versions_select on public.mie_document_versions;
create policy mie_versions_select on public.mie_document_versions
for select to authenticated using (mie_private.has_tenant_role(tenant_id, null));
drop policy if exists mie_versions_insert on public.mie_document_versions;
create policy mie_versions_insert on public.mie_document_versions
for insert to authenticated with check (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']));

-- Chunks.
drop policy if exists mie_chunks_select on public.mie_document_chunks;
create policy mie_chunks_select on public.mie_document_chunks
for select to authenticated using (mie_private.has_tenant_role(tenant_id, null));
drop policy if exists mie_chunks_insert on public.mie_document_chunks;
create policy mie_chunks_insert on public.mie_document_chunks
for insert to authenticated with check (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']));
drop policy if exists mie_chunks_update on public.mie_document_chunks;
create policy mie_chunks_update on public.mie_document_chunks
for update to authenticated
using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']))
with check (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']));
drop policy if exists mie_chunks_delete on public.mie_document_chunks;
create policy mie_chunks_delete on public.mie_document_chunks
for delete to authenticated using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin']));

-- Knowledge capsules.
drop policy if exists mie_capsules_select on public.mie_knowledge_capsules;
create policy mie_capsules_select on public.mie_knowledge_capsules
for select to authenticated using (mie_private.has_tenant_role(tenant_id, null));
drop policy if exists mie_capsules_insert on public.mie_knowledge_capsules;
create policy mie_capsules_insert on public.mie_knowledge_capsules
for insert to authenticated with check (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']));
drop policy if exists mie_capsules_update on public.mie_knowledge_capsules;
create policy mie_capsules_update on public.mie_knowledge_capsules
for update to authenticated
using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']))
with check (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']));
drop policy if exists mie_capsules_delete on public.mie_knowledge_capsules;
create policy mie_capsules_delete on public.mie_knowledge_capsules
for delete to authenticated using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin']));

-- Job metadata is tenant-visible; trusted worker claiming is a later API feature.
drop policy if exists mie_jobs_select on public.mie_jobs;
create policy mie_jobs_select on public.mie_jobs
for select to authenticated using (mie_private.has_tenant_role(tenant_id, null));
drop policy if exists mie_jobs_insert on public.mie_jobs;
create policy mie_jobs_insert on public.mie_jobs
for insert to authenticated
with check (created_by = (select auth.uid()) and mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']));
drop policy if exists mie_jobs_update on public.mie_jobs;
create policy mie_jobs_update on public.mie_jobs
for update to authenticated
using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']))
with check (mie_private.has_tenant_role(tenant_id, array['owner', 'admin', 'editor']));
drop policy if exists mie_jobs_delete on public.mie_jobs;
create policy mie_jobs_delete on public.mie_jobs
for delete to authenticated using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin']));

-- Only tenant owner/admin can inspect or manage provider connection references.
drop policy if exists mie_provider_connections_select on public.mie_provider_connections;
create policy mie_provider_connections_select on public.mie_provider_connections
for select to authenticated using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin']));
drop policy if exists mie_provider_connections_insert on public.mie_provider_connections;
create policy mie_provider_connections_insert on public.mie_provider_connections
for insert to authenticated with check (mie_private.has_tenant_role(tenant_id, array['owner', 'admin']));
drop policy if exists mie_provider_connections_update on public.mie_provider_connections;
create policy mie_provider_connections_update on public.mie_provider_connections
for update to authenticated
using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin']))
with check (mie_private.has_tenant_role(tenant_id, array['owner', 'admin']));
drop policy if exists mie_provider_connections_delete on public.mie_provider_connections;
create policy mie_provider_connections_delete on public.mie_provider_connections
for delete to authenticated using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin']));

-- Usage and audit events are visible to owners/admins. Direct client writes
-- intentionally have no policy; use a trusted backend writer after auth checks.
drop policy if exists mie_usage_select on public.mie_usage_events;
create policy mie_usage_select on public.mie_usage_events
for select to authenticated using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin']));
drop policy if exists mie_audit_select on public.mie_audit_events;
create policy mie_audit_select on public.mie_audit_events
for select to authenticated using (mie_private.has_tenant_role(tenant_id, array['owner', 'admin']));

-- Private source-file bucket: <tenant-uuid>/<project>/<document>/<filename>.
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values (
    'mie-originals',
    'mie-originals',
    false,
    52428800,
    array[
        'application/pdf',
        'application/msword',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'application/vnd.ms-excel',
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'application/vnd.ms-powerpoint',
        'application/vnd.openxmlformats-officedocument.presentationml.presentation',
        'application/zip',
        'text/plain',
        'text/csv',
        'text/markdown',
        'application/json',
        'application/xml',
        'text/xml',
        'image/png',
        'image/jpeg',
        'image/tiff'
    ]
)
on conflict (id) do update
set public = false,
    file_size_limit = excluded.file_size_limit,
    allowed_mime_types = excluded.allowed_mime_types;

drop policy if exists mie_originals_select on storage.objects;
create policy mie_originals_select on storage.objects
for select to authenticated
using (
    bucket_id = 'mie-originals'
    and mie_private.has_tenant_role((storage.foldername(name))[1]::uuid, null)
);

drop policy if exists mie_originals_insert on storage.objects;
create policy mie_originals_insert on storage.objects
for insert to authenticated
with check (
    bucket_id = 'mie-originals'
    and mie_private.has_tenant_role((storage.foldername(name))[1]::uuid, array['owner', 'admin', 'editor'])
);

drop policy if exists mie_originals_update on storage.objects;
create policy mie_originals_update on storage.objects
for update to authenticated
using (
    bucket_id = 'mie-originals'
    and mie_private.has_tenant_role((storage.foldername(name))[1]::uuid, array['owner', 'admin', 'editor'])
)
with check (
    bucket_id = 'mie-originals'
    and mie_private.has_tenant_role((storage.foldername(name))[1]::uuid, array['owner', 'admin', 'editor'])
);

drop policy if exists mie_originals_delete on storage.objects;
create policy mie_originals_delete on storage.objects
for delete to authenticated
using (
    bucket_id = 'mie-originals'
    and mie_private.has_tenant_role((storage.foldername(name))[1]::uuid, array['owner', 'admin'])
);
