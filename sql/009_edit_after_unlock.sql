-- MABusy[ex]Students_life — fix the text of an answer after the call is unlocked.
-- Run once in Supabase → SQL Editor. Safe to re-run.
--
-- After the unlock, everyone can edit their own answers and the admin can edit anyone's.
-- (Before the unlock the usual rules apply: only your own, while uploads are open.)

drop policy if exists submissions_edit_unlocked on public.submissions;
create policy submissions_edit_unlocked on public.submissions for update
  using (public.is_member() and public.call_revealed(call_id)
         and (user_id = auth.uid() or public.is_admin()))
  with check (public.is_member() and public.call_revealed(call_id)
              and (user_id = auth.uid() or public.is_admin()));

-- An edit can change the answers, never whose answers they are or which call they belong to.
create or replace function public.submissions_keep_owner() returns trigger
language plpgsql as $$
begin
  if new.user_id is distinct from old.user_id
     or new.call_id is distinct from old.call_id
     or lower(new.author_email) is distinct from lower(old.author_email) then
    raise exception 'The author or the call of an answer cannot be changed';
  end if;
  return new;
end $$;
drop trigger if exists submissions_keep_owner on public.submissions;
create trigger submissions_keep_owner before update on public.submissions
  for each row execute function public.submissions_keep_owner();
