-- MABusy[ex]Students_life — photos of the call itself (screenshots of the video call),
-- added after the call, next to summary and transcript.
-- Run once in Supabase → SQL Editor. Safe to re-run.
--
-- Any member can add them once the call is unlocked; you can remove your own
-- (the admin can remove any). Files live in the same private bucket, under
-- shots/{call_id}/{user_id}/{file}.

create table if not exists public.call_shots (
  id           bigint generated always as identity primary key,
  call_id      bigint not null references public.calls on delete cascade,
  user_id      uuid not null default auth.uid(),
  author_email text not null default public.my_email(),
  path         text not null,
  thumb        text not null,
  w            int,
  h            int,
  created_at   timestamptz not null default now()
);
create index if not exists call_shots_call on public.call_shots (call_id, created_at);

alter table public.call_shots enable row level security;

drop policy if exists shots_read   on public.call_shots;
drop policy if exists shots_insert on public.call_shots;
drop policy if exists shots_delete on public.call_shots;
create policy shots_read on public.call_shots for select
  using (public.is_member() and public.call_revealed(call_id));
create policy shots_insert on public.call_shots for insert
  with check (public.is_member() and public.call_revealed(call_id)
              and user_id = auth.uid() and author_email = public.my_email());
create policy shots_delete on public.call_shots for delete
  using (public.is_member() and (user_id = auth.uid() or public.is_admin()));

grant select, insert, delete on public.call_shots to authenticated;

-- ── Storage: shots/{call_id}/{user_id}/{file} ─────────────────────────────
create or replace function public.shot_call_id(object_name text) returns bigint
language sql immutable as $$
  select case when split_part(object_name, '/', 1) = 'shots' and split_part(object_name, '/', 2) ~ '^\d+$'
              then split_part(object_name, '/', 2)::bigint end
$$;

drop policy if exists shots_media_read   on storage.objects;
drop policy if exists shots_media_insert on storage.objects;
drop policy if exists shots_media_delete on storage.objects;
create policy shots_media_read on storage.objects for select using (
  bucket_id = 'media' and public.is_member()
  and public.call_revealed(public.shot_call_id(name)));
create policy shots_media_insert on storage.objects for insert with check (
  bucket_id = 'media' and public.is_member()
  and split_part(name, '/', 3) = auth.uid()::text
  and public.call_revealed(public.shot_call_id(name)));
create policy shots_media_delete on storage.objects for delete using (
  bucket_id = 'media' and public.shot_call_id(name) is not null
  and (split_part(name, '/', 3) = auth.uid()::text or public.is_admin()));
