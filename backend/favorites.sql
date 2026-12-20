-- Apply once to a new Supabase project. Already installed on DA4.
begin;
create table public.da4_favorites (
 user_id uuid not null references auth.users(id) on delete cascade,
 movie_id integer not null check (movie_id > 0),
 created_at timestamptz not null default clock_timestamp(),
 primary key(user_id,movie_id)
);
alter table public.da4_favorites enable row level security;
revoke all on public.da4_favorites from public, anon, authenticated;
grant select, insert, delete on public.da4_favorites to authenticated;
create policy own_favorites on public.da4_favorites for all to authenticated
 using ((select auth.uid()) = user_id) with check ((select auth.uid()) = user_id);
commit;
