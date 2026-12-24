-- NOVA Brain: private documents per organization.
-- Object key format: <organization_uuid>/<document_uuid>/<filename>.
-- Apply only after tenant membership and commercial core migrations.
insert into storage.buckets (id, name, public, file_size_limit)
values ('nova-documents', 'nova-documents', false, 26214400)
on conflict (id) do update set public = false, file_size_limit = excluded.file_size_limit;

create table if not exists public.nova_documents (
 id uuid primary key default gen_random_uuid(),
 organization_id uuid not null references public.nova_organizations(id) on delete cascade,
 object_path text not null,
 original_name text not null,
 mime_type text,
 byte_size bigint check(byte_size is null or byte_size >= 0),
 supplier_id uuid,
 uploaded_by uuid not null references auth.users(id),
 created_at timestamptz not null default now(),
 unique (organization_id, object_path),
 foreign key (organization_id, supplier_id) references public.nova_suppliers(organization_id,id),
 constraint nova_doc_path_check check (
   object_path like organization_id::text || '/' || id::text || '/%'
   and length(object_path) <= 1024
 )
);
create index if not exists nova_documents_org_idx on public.nova_documents(organization_id,created_at);
alter table public.nova_documents enable row level security;
revoke all on public.nova_documents from anon;
grant select, insert, update, delete on public.nova_documents to authenticated;

drop policy if exists nova_doc_read on public.nova_documents;
create policy nova_doc_read on public.nova_documents for select to authenticated
 using (public.nova_is_member(organization_id));
drop policy if exists nova_doc_insert on public.nova_documents;
create policy nova_doc_insert on public.nova_documents for insert to authenticated
 with check (uploaded_by = auth.uid() and public.nova_has_role(organization_id,array['owner','admin','member']::text[]));
drop policy if exists nova_doc_update on public.nova_documents;
create policy nova_doc_update on public.nova_documents for update to authenticated
 using (public.nova_has_role(organization_id,array['owner','admin','member']::text[]))
 with check (public.nova_has_role(organization_id,array['owner','admin','member']::text[]) and uploaded_by = auth.uid());
drop policy if exists nova_doc_delete on public.nova_documents;
create policy nova_doc_delete on public.nova_documents for delete to authenticated
 using (public.nova_has_role(organization_id,array['owner','admin']::text[]));

-- Storage objects are always private. The first path component is the tenant UUID.
-- No public URLs; use authenticated downloads or short-lived signed URLs after authorization.
drop policy if exists nova_storage_read on storage.objects;
create policy nova_storage_read on storage.objects for select to authenticated
 using (bucket_id = 'nova-documents' and public.nova_is_member((storage.foldername(name))[1]::uuid));
drop policy if exists nova_storage_insert on storage.objects;
create policy nova_storage_insert on storage.objects for insert to authenticated
 with check (bucket_id = 'nova-documents' and public.nova_has_role((storage.foldername(name))[1]::uuid,array['owner','admin','member']::text[]));
drop policy if exists nova_storage_update on storage.objects;
create policy nova_storage_update on storage.objects for update to authenticated
 using (bucket_id = 'nova-documents' and public.nova_has_role((storage.foldername(name))[1]::uuid,array['owner','admin','member']::text[]))
 with check (bucket_id = 'nova-documents' and public.nova_has_role((storage.foldername(name))[1]::uuid,array['owner','admin','member']::text[]));
drop policy if exists nova_storage_delete on storage.objects;
create policy nova_storage_delete on storage.objects for delete to authenticated
 using (bucket_id = 'nova-documents' and public.nova_has_role((storage.foldername(name))[1]::uuid,array['owner','admin']::text[]));
-- Integration must upload object and metadata together logically, with cleanup on failure.
-- Validate filenames, MIME signatures and scan documents before parsing. No documents inserted here.
