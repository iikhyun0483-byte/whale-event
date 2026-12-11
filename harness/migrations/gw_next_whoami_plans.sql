-- 고래웨어 새 화면(gorae-ware-next.html)용 서버 추가분. 적용됨(2026-12-12, 김익현 이사 승인).
-- 기존 표·함수는 바꾸지 않는다: 새 칸 1개, 새 표 1개, 새 함수 3개.
-- 되돌리기: drop function gw_whoami(), gw_whoami_set(text), gw_plan_save(jsonb); drop table gw_plans; alter table gw_hq_logins drop column member;
alter table public.gw_hq_logins add column if not exists member text;

create or replace function public.gw_whoami() returns jsonb
language sql stable security definer set search_path to 'public' as $$
  select case when not gw_hq_ok() then jsonb_build_object('email','', 'member','')
  else (select jsonb_build_object('email', l.email, 'member', coalesce(l.member,''))
        from gw_hq_logins l where l.email = lower(coalesce(auth.jwt()->>'email',''))) end
$$;

create or replace function public.gw_whoami_set(p_name text) returns jsonb
language plpgsql security definer set search_path to 'public' as $$
declare e text := lower(coalesce(auth.jwt()->>'email','')); n text := left(trim(coalesce(p_name,'')),20);
begin
  if not gw_hq_ok() or e = '' then raise exception '고래웨어에 로그인해야 해요'; end if;
  if n = '' then raise exception '이름을 골라 주세요'; end if;
  if not exists(select 1 from gw_members where name = n and active) then raise exception '직원 명단에 없는 이름이에요'; end if;
  update gw_hq_logins set member = n where email = e;
  insert into gw_log(who,action,detail) values(n,'로그인 이름 정함', n);
  return jsonb_build_object('email', e, 'member', n);
end $$;

create table if not exists public.gw_plans(
  who text primary key,
  plan jsonb not null default '{}'::jsonb,
  updated_at timestamptz not null default now()
);
alter table public.gw_plans enable row level security;
drop policy if exists gw_plans_r on public.gw_plans;
create policy gw_plans_r on public.gw_plans for select to authenticated using (gw_hq_ok());

create or replace function public.gw_plan_save(p_plan jsonb) returns jsonb
language plpgsql security definer set search_path to 'public' as $$
declare e text := lower(coalesce(auth.jwt()->>'email','')); n text;
begin
  if not gw_hq_ok() or e = '' then raise exception '고래웨어에 로그인해야 해요'; end if;
  select nullif(member,'') into n from gw_hq_logins where email = e;
  if n is null then raise exception '이름을 먼저 정해 주세요'; end if;
  if p_plan is null or jsonb_typeof(p_plan) <> 'object' then raise exception '내용 형식이 맞지 않아요'; end if;
  if length(p_plan::text) > 40000 then raise exception '내용이 너무 길어요'; end if;
  insert into gw_plans(who,plan) values(n,p_plan)
  on conflict(who) do update set plan = excluded.plan, updated_at = now();
  insert into gw_log(who,action,detail) values(n,'만다라트 고침', left(coalesce(p_plan->>'center',''),80));
  return jsonb_build_object('who', n);
end $$;

revoke all on function public.gw_whoami(), public.gw_whoami_set(text), public.gw_plan_save(jsonb) from public, anon;
grant execute on function public.gw_whoami(), public.gw_whoami_set(text), public.gw_plan_save(jsonb) to authenticated;
alter publication supabase_realtime add table public.gw_plans;
