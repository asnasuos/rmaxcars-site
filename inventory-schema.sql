-- Proposed migration only; not executed. Confirm no name collision before running.
begin;
create table public.rmax_inventory (
  id uuid primary key default gen_random_uuid(),
  created_at timestamptz not null default now(),
  year integer not null check (year between 1900 and 2100),
  make text not null check (length(trim(make)) between 1 and 60),
  model text not null check (length(trim(model)) between 1 and 80),
  trim text not null default '' check(length(trim) <= 60),
  price numeric(10,2) not null check(price >= 0 and price <= 999999),
  mileage integer not null check(mileage between 0 and 999999),
  vin text unique check(vin ~ '^[A-HJ-NPR-Z0-9]{17}$'),
  title_type text not null check(title_type in ('Clean','Rebuilt','Other')),
  status text not null default 'draft' check(status in ('draft','available','sold')),
  photos text[] not null default '{}' check(cardinality(photos) <= 8),
  description text not null default '' check(length(description) <= 2000)
);
alter table public.rmax_inventory enable row level security;
revoke all on public.rmax_inventory from anon, authenticated;
grant select on public.rmax_inventory to anon, authenticated;
grant insert,update on public.rmax_inventory to authenticated;
create policy rmax_public_available on public.rmax_inventory for select to anon, authenticated using(status='available');
create policy rmax_admin_read on public.rmax_inventory for select to authenticated using((select auth.jwt()->'app_metadata'->>'rmax_admin')='true');
create policy rmax_admin_insert on public.rmax_inventory for insert to authenticated with check((select auth.jwt()->'app_metadata'->>'rmax_admin')='true');
create policy rmax_admin_update on public.rmax_inventory for update to authenticated using((select auth.jwt()->'app_metadata'->>'rmax_admin')='true') with check((select auth.jwt()->'app_metadata'->>'rmax_admin')='true');
commit;
-- Assign rmax_admin only via trusted admin API / dashboard to verified owner.
-- Test anonymous SELECT (available only), anonymous INSERT rejected, ordinary
-- authenticated INSERT/UPDATE rejected, admin CRUD and logout, then enable live.
-- Do not store private purchase costs, lender details, or customer data here.
