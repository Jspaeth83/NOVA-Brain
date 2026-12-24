-- NOVA Brain: membership management, after earlier migrations.
-- Serialize changes within each organization and retain at least one owner.
create or replace function public.nova_manage_member(p_org uuid, p_user uuid, p_action text, p_role text default null)
returns boolean language plpgsql security definer set search_path = '' as $$
declare v_actor_role text; v_target_role text; v_owners integer;
begin
 if auth.uid() is null or p_org is null or p_user is null or p_action not in ('set_role','remove') then
   raise exception 'Invalid request' using errcode='22023';
 end if;
 perform 1 from public.nova_organizations where id=p_org for update;
 if not found then raise exception 'Organization unavailable' using errcode='42501'; end if;
 select role into v_actor_role from public.nova_memberships
   where organization_id=p_org and user_id=auth.uid();
 select role into v_target_role from public.nova_memberships
   where organization_id=p_org and user_id=p_user;
 if v_actor_role not in ('owner','admin') or v_target_role is null then
   raise exception 'Permission denied' using errcode='42501';
 end if;
 -- Only owners may change an owner or assign ownership.
 if (v_target_role='owner' or p_role='owner') and v_actor_role<>'owner' then
   raise exception 'Owner permission required' using errcode='42501';
 end if;
 if p_action='set_role' and (p_role is null or p_role not in ('owner','admin','member','viewer')) then
   raise exception 'Invalid role' using errcode='22023';
 end if;
 if v_target_role='owner' and (p_action='remove' or p_role<>'owner') then
   select count(*) into v_owners from public.nova_memberships
     where organization_id=p_org and role='owner';
   if v_owners<=1 then raise exception 'Last owner cannot be removed' using errcode='42501'; end if;
 end if;
 if p_action='remove' then
   delete from public.nova_memberships where organization_id=p_org and user_id=p_user;
 else
   update public.nova_memberships set role=p_role
     where organization_id=p_org and user_id=p_user;
 end if;
 return true;
end; $$;
revoke all on function public.nova_manage_member(uuid,uuid,text,text) from public,anon;
grant execute on function public.nova_manage_member(uuid,uuid,text,text) to authenticated;
