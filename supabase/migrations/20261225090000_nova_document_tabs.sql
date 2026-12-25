-- A single private document can appear in multiple business tabs.
create table if not exists public.nova_document_tabs (
 organization_id uuid not null references public.nova_organizations(id) on delete cascade,
 document_id uuid not null references public.nova_documents(id) on delete cascade,
 tab text not null check(tab in ('tarifs','fournisseurs','commandes','centre-de-decision')),
 validated_by uuid not null references auth.users(id),
 validated_at timestamptz not null default now(),
 primary key(document_id,tab),
 foreign key(organization_id,document_id) references public.nova_documents(organization_id,id)
);
-- Required for tenant-safe composite reference.
create unique index if not exists nova_documents_org_id_unique on public.nova_documents(organization_id,id);
alter table public.nova_document_tabs enable row level security;
revoke all on public.nova_document_tabs from anon;
grant select,insert,delete on public.nova_document_tabs to authenticated;
drop policy if exists nova_tab_read on public.nova_document_tabs;
create policy nova_tab_read on public.nova_document_tabs for select to authenticated using (public.nova_is_member(organization_id));
drop policy if exists nova_tab_insert on public.nova_document_tabs;
create policy nova_tab_insert on public.nova_document_tabs for insert to authenticated with check (validated_by=auth.uid() and public.nova_has_role(organization_id,array['owner','admin','member']::text[]));
drop policy if exists nova_tab_delete on public.nova_document_tabs;
create policy nova_tab_delete on public.nova_document_tabs for delete to authenticated using (public.nova_has_role(organization_id,array['owner','admin']::text[]));
