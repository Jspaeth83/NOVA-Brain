-- NOVA Brain: tenant-isolated commercial data foundation.
-- Requires nova_organizations, nova_memberships and nova_is_member/nova_has_role.
-- Empty tables only: no fictional business records.
create table if not exists public.nova_customers (
 id uuid primary key default gen_random_uuid(), organization_id uuid not null references public.nova_organizations(id) on delete cascade,
 name text not null check(length(btrim(name))>0), channel text, external_ref text,
 created_at timestamptz not null default now(), unique(organization_id,id)
);
create table if not exists public.nova_suppliers (
 id uuid primary key default gen_random_uuid(), organization_id uuid not null references public.nova_organizations(id) on delete cascade,
 name text not null check(length(btrim(name))>0), channel text, external_ref text,
 created_at timestamptz not null default now(), unique(organization_id,id)
);
create table if not exists public.nova_products (
 id uuid primary key default gen_random_uuid(), organization_id uuid not null references public.nova_organizations(id) on delete cascade,
 supplier_id uuid, name text not null check(length(btrim(name))>0), sku text, category text,
 created_at timestamptz not null default now(), unique(organization_id,id),
 foreign key (organization_id,supplier_id) references public.nova_suppliers(organization_id,id)
);
create table if not exists public.nova_sales (
 id uuid primary key default gen_random_uuid(), organization_id uuid not null references public.nova_organizations(id) on delete cascade,
 customer_id uuid, supplier_id uuid, product_id uuid, sold_on date not null,
 amount numeric(16,2) not null, currency text not null default 'EUR', commission_amount numeric(16,2),
 source_document_id uuid, created_at timestamptz not null default now(),
 foreign key (organization_id,customer_id) references public.nova_customers(organization_id,id),
 foreign key (organization_id,supplier_id) references public.nova_suppliers(organization_id,id),
 foreign key (organization_id,product_id) references public.nova_products(organization_id,id),
 check(currency ~ '^[A-Z]{3}$')
);
create index if not exists nova_sales_org_date_idx on public.nova_sales(organization_id,sold_on);
create index if not exists nova_customers_org_idx on public.nova_customers(organization_id);
create index if not exists nova_suppliers_org_idx on public.nova_suppliers(organization_id);
create index if not exists nova_products_org_idx on public.nova_products(organization_id);

-- RLS: every read/write requires verified membership, and writes require commercial role.
do $$ declare t text; begin
 foreach t in array array['nova_customers','nova_suppliers','nova_products','nova_sales'] loop
  execute format('alter table public.%I enable row level security',t);
  execute format('drop policy if exists tenant_read on public.%I',t);
  execute format('create policy tenant_read on public.%I for select to authenticated using (public.nova_is_member(organization_id))',t);
  execute format('drop policy if exists tenant_insert on public.%I',t);
  execute format('create policy tenant_insert on public.%I for insert to authenticated with check (public.nova_has_role(organization_id,array[''owner'',''admin'',''member'']::text[]))',t);
  execute format('drop policy if exists tenant_update on public.%I',t);
  execute format('create policy tenant_update on public.%I for update to authenticated using (public.nova_has_role(organization_id,array[''owner'',''admin'',''member'']::text[])) with check (public.nova_has_role(organization_id,array[''owner'',''admin'',''member'']::text[]))',t);
  execute format('drop policy if exists tenant_delete on public.%I',t);
  execute format('create policy tenant_delete on public.%I for delete to authenticated using (public.nova_has_role(organization_id,array[''owner'',''admin'']::text[]))',t);
  execute format('revoke all on public.%I from anon',t);
  execute format('grant select,insert,update,delete on public.%I to authenticated',t);
 end loop;
end $$;
-- Data import and analysis routes must be separately authorized; this migration does not publish local APIs.
