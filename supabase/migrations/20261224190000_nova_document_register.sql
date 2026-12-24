-- Register a previously uploaded private object. Caller must own upload permission.
create or replace function public.nova_document_register(p_id uuid,p_org uuid,p_path text,p_name text,p_mime text,p_size bigint)
returns uuid language plpgsql security invoker set search_path = '' as $$
begin
 if auth.uid() is null or not public.nova_has_role(p_org,array['owner','admin','member']::text[]) then
   raise exception 'Permission denied' using errcode='42501';
 end if;
 if p_id is null or p_org is null or p_path is null or p_path not like p_org::text || '/' || p_id::text || '/%'
 or p_name is null or length(btrim(p_name))=0 or length(p_name)>255 or p_size is null or p_size<=0 or p_size>26214400 then
   raise exception 'Invalid document metadata' using errcode='22023';
 end if;
 if not exists(select 1 from storage.objects where bucket_id='nova-documents' and name=p_path and owner_id=auth.uid()::text) then
   raise exception 'Uploaded object not found or not owned by caller' using errcode='42501';
 end if;
 insert into public.nova_documents(id,organization_id,object_path,original_name,mime_type,byte_size,uploaded_by)
 values(p_id,p_org,p_path,p_name,p_mime,p_size,auth.uid());
 return p_id;
end; $$;
revoke all on function public.nova_document_register(uuid,uuid,text,text,text,bigint) from public,anon;
grant execute on function public.nova_document_register(uuid,uuid,text,text,text,bigint) to authenticated;
