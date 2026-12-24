-- NOVA Brain: invitation lifecycle. Requires earlier nova_* migrations.
-- Invitations are not sent by this SQL. Delivery must be handled by a trusted server.
create unique index if not exists nova_invites_pending_unique
on public.nova_invitations(organization_id, lower(btrim(email)))
where accepted_at is null;

create or replace function public.nova_invite_member(p_org uuid, p_email text, p_role text)
returns uuid language plpgsql security definer set search_path = '' as $$
declare v_id uuid; v_email text := lower(btrim(p_email));
begin
 if auth.uid() is null or not public.nova_has_role(p_org, array['owner','admin']::text[]) then
   raise exception 'Permission denied' using errcode='42501';
 end if;
 if p_role not in ('admin','member','viewer') or v_email is null
    or length(v_email)>254 or v_email !~ '^[^[:space:]@]+@[^[:space:]@]+\.[^[:space:]@]+$' then
   raise exception 'Invalid invitation' using errcode='22023';
 end if;
 if exists (select 1 from public.nova_invitations where organization_id=p_org and lower(btrim(email))=v_email and accepted_at is null) then
   raise exception 'Pending invitation exists' using errcode='23505';
 end if;
 insert into public.nova_invitations(organization_id,email,role)
 values (p_org,v_email,p_role) returning id into v_id;
 return v_id;
end; $$;

create or replace function public.nova_accept_invitation(p_invitation uuid)
returns uuid language plpgsql security definer set search_path = '' as $$
declare v_inv public.nova_invitations%rowtype; v_email text;
begin
 if auth.uid() is null then raise exception 'Authentication required' using errcode='28000'; end if;
 select lower(btrim(email)) into v_email from auth.users where id=auth.uid() and email_confirmed_at is not null;
 if v_email is null then raise exception 'Verified email required' using errcode='42501'; end if;
 select * into v_inv from public.nova_invitations where id=p_invitation for update;
 if not found or v_inv.accepted_at is not null or v_inv.expires_at<=now()
    or lower(btrim(v_inv.email))<>v_email then
   raise exception 'Invitation unavailable' using errcode='42501';
 end if;
 if exists(select 1 from public.nova_memberships where organization_id=v_inv.organization_id and user_id=auth.uid()) then
   raise exception 'Already a member' using errcode='23505';
 end if;
 insert into public.nova_memberships(organization_id,user_id,role)
 values(v_inv.organization_id,auth.uid(),v_inv.role);
 update public.nova_invitations set accepted_at=now() where id=p_invitation;
 return v_inv.organization_id;
end; $$;

create or replace function public.nova_revoke_invitation(p_invitation uuid)
returns boolean language plpgsql security definer set search_path = '' as $$
declare v_org uuid;
begin
 select organization_id into v_org from public.nova_invitations where id=p_invitation and accepted_at is null;
 if v_org is null or not public.nova_has_role(v_org,array['owner','admin']::text[]) then
   raise exception 'Permission denied' using errcode='42501';
 end if;
 delete from public.nova_invitations where id=p_invitation and accepted_at is null;
 return found;
end; $$;

revoke all on function public.nova_invite_member(uuid,text,text) from public,anon;
revoke all on function public.nova_accept_invitation(uuid) from public,anon;
revoke all on function public.nova_revoke_invitation(uuid) from public,anon;
grant execute on function public.nova_invite_member(uuid,text,text) to authenticated;
grant execute on function public.nova_accept_invitation(uuid) to authenticated;
grant execute on function public.nova_revoke_invitation(uuid) to authenticated;
-- Never grant client write access to nova_memberships or nova_invitations.
