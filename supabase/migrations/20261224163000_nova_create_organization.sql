-- NOVA Brain: atomic organization bootstrap.
-- Run after the initial schema and tenant access migration.
-- This RPC is the only client-side organization creation path.
create or replace function public.nova_create_organization(p_name text)
returns uuid
language plpgsql
security definer
set search_path = ''
as $$
declare
  v_user uuid := auth.uid();
  v_org uuid;
  v_name text := btrim(p_name);
begin
  if v_user is null then
    raise exception 'Authentication required' using errcode = '28000';
  end if;
  if v_name is null or char_length(v_name) < 2 or char_length(v_name) > 120 then
    raise exception 'Organization name must contain 2 to 120 characters' using errcode = '22023';
  end if;
  insert into public.nova_organizations(name)
    values (v_name) returning id into v_org;
  insert into public.nova_memberships(organization_id, user_id, role)
    values (v_org, v_user, 'owner');
  return v_org;
end;
$$;

revoke all on function public.nova_create_organization(text) from public, anon;
grant execute on function public.nova_create_organization(text) to authenticated;

-- SECURITY DEFINER functions must be owned by a trusted database role.
-- Do not expose service_role credentials in browser or Vercel public variables.
