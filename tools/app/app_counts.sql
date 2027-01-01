-- Anonymous totals of the installable app (Supabase project jg-learning-english, migration app_counts).
-- One row per day and per event, a number, nothing else: no identifier, no address, no time of day.
-- The browser can only add 1 through app_count(); it can neither read nor change the table.
create table public.app_counts (
  day date not null default current_date,
  event text not null check (event in ('installed', 'back_1', 'back_7', 'back_30')),
  n integer not null default 0,
  primary key (day, event)
);
alter table public.app_counts enable row level security;
revoke all on public.app_counts from anon, authenticated;

create function public.app_count(p_event text) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if p_event is null or p_event not in ('installed', 'back_1', 'back_7', 'back_30') then return; end if;
  insert into public.app_counts as c (day, event, n) values (current_date, p_event, 1)
  on conflict (day, event) do update set n = c.n + 1 where c.n < 5000; -- a ceiling against a runaway script
end $$;
revoke all on function public.app_count(text) from public;
grant execute on function public.app_count(text) to anon, authenticated;

-- To read the results: select event, sum(n) from public.app_counts group by event;
