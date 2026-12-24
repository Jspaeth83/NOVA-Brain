-- NOVA Brain: tenant access foundation, applied after initial locked tables.
-- Membership administration is intentionally server-side only until invitations
-- and identity verification are implemented. Never expose service_role to clients.

create or replace function public.nova_is_member(org uuid)
returns boolean
language sql stable security definer
set search_path = ''
as $$
  select auth.uid() is not null and exists (
    select 1 from public.nova_memberships m
    where m.organization_id = org and m.user_id = auth.uid()
  );
$$;

create or replace function public.nova_has_role(org uuid, allowed text[])
returns boolean
language sql stable security definer
set search_path = ''
as $$
  select auth.uid() is not null and exists (
    select 1 from public.nova_memberships m
    where m.organization_id = org and m.user_id = auth.uid()
      and m.role = any(allowed)
  );
$$;

revoke all on function public.nova_is_member(uuid) from public, anon;
revoke all on function public.nova_has_role(uuid, text[]) from public, anon;
grant execute on function public.nova_is_member(uuid) to authenticated;
grant execute on function public.nova_has_role(uuid, text[]) to authenticated;

-- Read-only policies: no client-side organization, membership or invitation writes.
drop policy if exists nova_org_read on public.nova_organizations;
create policy nova_org_read on public.nova_organizations
for select to authenticated using (public.nova_is_member(id));

drop policy if exists nova_members_read on public.nova_memberships;
create policy nova_members_read on public.nova_memberships
for select to authenticated using (public.nova_is_member(organization_id));

drop policy if exists nova_invites_admin_read on public.nova_invitations;
create policy nova_invites_admin_read on public.nova_invitations
for select to authenticated using (public.nova_has_role(organization_id, array['owner','admin']::text[]));

-- The initial bootstrap revoked all table grants; enable SELECT only.
grant select on public.nova_organizations to authenticated;
grant select on public.nova_memberships to authenticated;
grant select on public.nova_invitations to authenticated;
revoke insert, update, delete, truncate, references, trigger
on public.nova_organizations, public.nova_memberships, public.nova_invitations
from authenticated, anon;

-- No user-supplied tenant or role claims grant access to these tables.
-- Tenant creation, invitations and acceptance require a separately reviewed
-- privileged server workflow with authenticated identity and membership checks.
