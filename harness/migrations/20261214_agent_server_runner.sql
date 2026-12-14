-- 고래 에이전트 서버 실행기 (2026-12-14)
-- 창을 닫아도 서버가 맡은 일을 이어서 끝내고, 정해 둔 시각에 스스로 시작한다.
-- 표 두 개(일·예약)는 서버 함수(gw-gorae2)만 만진다: 화면에서 직접 읽거나 쓰지 못하게 RLS를 켜고 정책을 두지 않는다.
-- 1분마다 pg_cron 이 gw-gorae2 에 {mode:"tick"} 을 보낸다. 문지기는 gw_server_keys 의 AGENT_TICK_KEY(값은 어디에도 출력하지 않는다).

create table if not exists public.gw_agent_runs (
  id bigserial primary key,
  who text not null,
  goal text not null,
  title text default '',
  ctx text default '',
  history jsonb default '[]'::jsonb,
  plan jsonb,
  state jsonb default '{}'::jsonb,          -- 화면의 "최근 맡긴 일" 모양 그대로(steps·team·log·acts·final …)
  status text not null default 'client' check (status in ('client','queued','server','done','stopped','error')),
  owner text not null default 'client' check (owner in ('client','server')),
  job_id bigint,
  beat timestamptz default now(),           -- 화면이 살아 있다는 신호(30초마다)
  lease_until timestamptz,                  -- 서버가 잡고 있는 동안(겹쳐 돌지 않게)
  seen boolean not null default false,      -- 맡긴 사람이 결과를 화면에서 받아 갔는지
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists gw_agent_runs_who on public.gw_agent_runs(who, created_at desc);
create index if not exists gw_agent_runs_status on public.gw_agent_runs(status, updated_at);

create table if not exists public.gw_agent_jobs (
  id bigserial primary key,
  who text not null,
  goal text not null,
  kind text not null default 'task' check (kind in ('task','patrol')),
  cadence text not null default '매일' check (cadence in ('매일','평일','매주')),
  day int not null default 1 check (day between 1 and 7),      -- 매주일 때 요일(1=월 … 7=일)
  hhmm text not null default '09:00' check (hhmm ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$'),
  active boolean not null default true,
  last_run date,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
create index if not exists gw_agent_jobs_who on public.gw_agent_jobs(who);

alter table public.gw_agent_runs enable row level security;
alter table public.gw_agent_jobs enable row level security;
revoke all on public.gw_agent_runs, public.gw_agent_jobs from anon, authenticated;

-- 화면이 맡긴 일을 서버에 알린다(진행은 화면이 한다)
create or replace function public.gw_agent_run_reg(p jsonb) returns bigint
language plpgsql security definer set search_path = public as $$
declare v_id bigint;
begin
  insert into gw_agent_runs(who, goal, title, ctx, history, plan, state, status, owner, beat)
  values (left(coalesce(p->>'who',''),30), left(coalesce(p->>'goal',''),1500), left(coalesce(p->>'title',''),60), left(coalesce(p->>'ctx',''),40),
          coalesce(p->'history','[]'::jsonb), p->'plan', coalesce(p->'state','{}'::jsonb), 'client', 'client', now())
  returning id into v_id;
  return v_id;
end $$;

-- 화면이 진행 상태를 남긴다. 서버가 이미 넘겨받았으면 takeover 를 돌려준다(화면은 손을 뗀다)
-- p_leave=true 면 창을 닫는 중이라 바로 서버가 이어받게 한다
create or replace function public.gw_agent_run_save(p jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare r gw_agent_runs; v_st text := coalesce(p->>'status','client');
begin
  select * into r from gw_agent_runs where id = (p->>'id')::bigint and who = left(coalesce(p->>'who',''),30) for update;
  if not found then return jsonb_build_object('ok', false, 'missing', true); end if;
  if r.owner = 'server' then return jsonb_build_object('ok', true, 'takeover', true, 'status', r.status); end if;
  if v_st not in ('client','done','stopped','error','leave') then v_st := 'client'; end if;
  update gw_agent_runs set
    state = coalesce(p->'state', state), plan = coalesce(p->'plan', plan), title = coalesce(nullif(left(p->>'title',60),''), title),
    status = case v_st when 'leave' then 'queued' else v_st end,
    owner = case v_st when 'leave' then 'server' else owner end,
    seen = case when v_st in ('done','stopped','error') then true else seen end,
    beat = now(), updated_at = now()
  where id = r.id;
  return jsonb_build_object('ok', true, 'takeover', false);
end $$;

-- 내 최근 일(7일, 12건)
create or replace function public.gw_agent_run_list(p_who text) returns jsonb
language sql security definer set search_path = public as $$
  select coalesce(jsonb_agg(x order by x->>'created_at' desc), '[]'::jsonb) from (
    select jsonb_build_object('id', id, 'goal', goal, 'title', title, 'status', status, 'owner', owner, 'seen', seen, 'job_id', job_id,
      'state', state, 'created_at', created_at, 'updated_at', updated_at) x
    from gw_agent_runs where who = left(p_who,30) and created_at > now() - interval '7 days' order by created_at desc limit 12) t
$$;

create or replace function public.gw_agent_run_seen(p_id bigint, p_who text) returns void
language sql security definer set search_path = public as $$
  update gw_agent_runs set seen = true where id = p_id and who = left(p_who,30)
$$;

-- 예약
create or replace function public.gw_agent_job_list(p_who text) returns jsonb
language sql security definer set search_path = public as $$
  select coalesce(jsonb_agg(to_jsonb(j) order by j.id), '[]'::jsonb) from (
    select id, goal, kind, cadence, day, hhmm, active, last_run from gw_agent_jobs where who = left(p_who,30) and (active or updated_at > now() - interval '1 day')) j
$$;

create or replace function public.gw_agent_job_save(p jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare v_id bigint := nullif(p->>'id','')::bigint; v_who text := left(coalesce(p->>'who',''),30); v_kind text := coalesce(nullif(p->>'kind',''),'task'); r gw_agent_jobs;
begin
  if v_who = '' then raise exception '이름이 없어요'; end if;
  if v_id is null and v_kind = 'patrol' then select id into v_id from gw_agent_jobs where who = v_who and kind = 'patrol' order by id limit 1; end if;
  if v_id is null then
    if (select count(*) from gw_agent_jobs where who = v_who and active) >= 20 then raise exception '예약은 한 사람에 20개까지예요'; end if;
    insert into gw_agent_jobs(who, goal, kind, cadence, day, hhmm, active)
    values (v_who, left(coalesce(p->>'goal',''),500), v_kind, coalesce(nullif(p->>'cadence',''),'매일'), coalesce(nullif(p->>'day','')::int,1), coalesce(nullif(p->>'hhmm',''),'09:00'), coalesce((p->>'active')::boolean, true))
    returning * into r;
  else
    update gw_agent_jobs set
      goal = coalesce(nullif(left(p->>'goal',500),''), goal), cadence = coalesce(nullif(p->>'cadence',''), cadence), day = coalesce(nullif(p->>'day','')::int, day),
      hhmm = coalesce(nullif(p->>'hhmm',''), hhmm), active = coalesce((p->>'active')::boolean, active), updated_at = now()
    where id = v_id and who = v_who returning * into r;
    if not found then raise exception '그 예약을 찾지 못했어요'; end if;
  end if;
  return to_jsonb(r);
end $$;

-- 1분마다: 시각이 된 예약을 일로 만들고, 소식이 끊긴 화면의 일을 넘겨받고, 서버가 할 일 하나를 잡는다
create or replace function public.gw_agent_tick_claim(p_stale_sec int default 150, p_lease_sec int default 170) returns jsonb
language plpgsql security definer set search_path = public as $$
declare j record; r gw_agent_runs; v_now timestamp := now() at time zone 'Asia/Seoul'; v_dow int := extract(isodow from (now() at time zone 'Asia/Seoul'))::int; v_made int := 0; v_taken int := 0;
begin
  for j in select * from gw_agent_jobs where active and (last_run is null or last_run < v_now::date) and hhmm <= to_char(v_now,'HH24:MI')
           and (cadence = '매일' or (cadence = '평일' and v_dow <= 5) or (cadence = '매주' and day = v_dow)) for update skip locked loop
    insert into gw_agent_runs(who, goal, title, status, owner, job_id, state)
    values (j.who, j.goal, case when j.kind = 'patrol' then '둘러보고 알아서 챙기기' else left(j.goal,40) end, 'queued', 'server', j.id,
            jsonb_build_object('patrol', j.kind = 'patrol', 'scheduled', j.cadence || case when j.cadence = '매주' then ' ' || substr('월화수목금토일', j.day, 1) || '요일' else '' end || ' ' || j.hhmm));
    update gw_agent_jobs set last_run = v_now::date, updated_at = now() where id = j.id;
    v_made := v_made + 1;
  end loop;
  update gw_agent_runs set status = 'queued', owner = 'server', updated_at = now()
   where status = 'client' and beat < now() - make_interval(secs => p_stale_sec);
  get diagnostics v_taken = row_count;
  update gw_agent_runs set status = 'stopped', state = state || jsonb_build_object('err','너무 오래 걸려서 멈췄어요') , updated_at = now()
   where status in ('queued','server') and created_at < now() - interval '6 hours';
  select * into r from gw_agent_runs where status in ('queued','server') and (lease_until is null or lease_until < now())
   order by updated_at limit 1 for update skip locked;
  if found then
    update gw_agent_runs set status = 'server', owner = 'server', lease_until = now() + make_interval(secs => p_lease_sec), updated_at = now() where id = r.id returning * into r;
    return jsonb_build_object('made', v_made, 'taken', v_taken, 'run', to_jsonb(r));
  end if;
  return jsonb_build_object('made', v_made, 'taken', v_taken, 'run', null);
end $$;

-- 서버가 진행을 남기고 손을 놓는다(끝났으면 status done 등)
create or replace function public.gw_agent_run_put(p_id bigint, p jsonb) returns void
language plpgsql security definer set search_path = public as $$
begin
  update gw_agent_runs set
    state = coalesce(p->'state', state), plan = coalesce(p->'plan', plan), title = coalesce(nullif(left(p->>'title',60),''), title),
    status = coalesce(nullif(p->>'status',''), status), lease_until = case when (p->>'release')::boolean then null else lease_until end, updated_at = now()
  where id = p_id;
end $$;

do $$ declare f text; begin
  foreach f in array array['gw_agent_run_reg(jsonb)','gw_agent_run_save(jsonb)','gw_agent_run_list(text)','gw_agent_run_seen(bigint,text)','gw_agent_job_list(text)','gw_agent_job_save(jsonb)','gw_agent_tick_claim(int,int)','gw_agent_run_put(bigint,jsonb)'] loop
    execute format('revoke all on function public.%s from public, anon, authenticated', f);
    execute format('grant execute on function public.%s to service_role', f);
  end loop;
end $$;

-- 문지기 열쇠(없을 때만 만든다. 값은 출력하지 않는다)
insert into public.gw_server_keys(name, value)
select 'AGENT_TICK_KEY', encode(extensions.gen_random_bytes(24), 'hex') where not exists (select 1 from public.gw_server_keys where name = 'AGENT_TICK_KEY');

create or replace function public.gw_agent_tick_call() returns void
language plpgsql security definer set search_path = public, extensions as $$
declare k text;
begin
  select value into k from gw_server_keys where name = 'AGENT_TICK_KEY';
  if k is null then return; end if;
  if not exists (select 1 from gw_agent_runs where status in ('queued','server','client') and updated_at > now() - interval '6 hours')
     and not exists (select 1 from gw_agent_jobs where active and (last_run is null or last_run < (now() at time zone 'Asia/Seoul')::date)) then return; end if;   -- 할 일이 없으면 부르지 않는다(비용 0)
  perform net.http_post(url := 'https://jvzegpgnuolevutfgirt.supabase.co/functions/v1/gw-gorae2',
    headers := jsonb_build_object('content-type','application/json','x-tick-key',k), body := jsonb_build_object('mode','tick'), timeout_milliseconds := 3000);
end $$;
revoke all on function public.gw_agent_tick_call() from public, anon, authenticated;

select cron.unschedule(jobid) from cron.job where jobname = 'gw_agent_tick';
select cron.schedule('gw_agent_tick', '* * * * *', 'select public.gw_agent_tick_call()');
