-- 2026-12-15 전체 기록(서버가 직접 남기는 기록) — 사용자 지시: "누가 뭘 했는지 전부 알 수 있어야 … 누가 삭제했고 누가 올렸고"
-- 본사 자료 표에서 줄이 생기고·바뀌고·지워질 때마다 서버가 남긴다. 화면이 보낸 이름이 아니라 로그인(아이디)에 묶인 이름으로 적는다.
-- 누가: 사람(로그인) / AI·서버(서버 열쇠로 들어온 고래·듀엣·함수) / 점주·바깥(로그인 없는 링크) / 자동 작업·관리 도구
-- 적지 않는 것: 비밀 값·전화번호·열쇠(바뀌었다는 사실만), 이름 숨김으로 쓴 의견·질문의 글쓴이, 20줄 넘게 한꺼번에 바뀌면 줄 수만.
create table if not exists public.gw_audit (
  id bigint generated always as identity primary key,
  at timestamptz not null default now(),
  who text not null default '',      -- 로그인에 묶인 이름(사람일 때)
  via text not null default '',      -- 사람 / AI·서버 / 점주·바깥 / 자동 작업·관리 도구
  said text,                         -- 그 줄에 적힌 이름(화면·AI가 보낸 이름). who 와 다르면 눈여겨볼 것
  fn text,                           -- 어느 기능(서버 함수 이름)으로 들어왔는지
  tbl text not null, op text not null, -- I 만듦 / U 고침 / D 지움
  row_id text, title text, n int not null default 1,
  data jsonb                         -- 고침: {칸:[전,후]} · 만듦/지움: 그 줄(줄임)
);
create index if not exists gw_audit_at on public.gw_audit (at desc);
create index if not exists gw_audit_who on public.gw_audit (who, at desc);
create index if not exists gw_audit_tbl on public.gw_audit (tbl, at desc);
alter table public.gw_audit enable row level security;
revoke all on public.gw_audit from public, anon, authenticated;

create or replace function public.gw_audit_cut(j jsonb, t text) returns jsonb language sql immutable as $f$
  select coalesce(jsonb_object_agg(k,
    case when k ~* '(key_hash|token|secret|password|p256dh|endpoint|^auth$|phone|contact|account|bank)' or (t in ('gw_server_keys','gw_private') and k='value') then to_jsonb('(가림)'::text)
         when jsonb_typeof(v)='string' and length(v#>>'{}')>160 then to_jsonb(left(v#>>'{}',160)||'…')
         when jsonb_typeof(v) in ('object','array') and length(v::text)>200 then to_jsonb(left(v::text,200)||'…')
         else v end), '{}'::jsonb)
  from jsonb_each(j) e(k,v) where k not in ('emb','sig') and v<>'null'::jsonb
$f$;
create or replace function public.gw_audit_title(j jsonb) returns text language sql immutable as $f$
  select left(coalesce(nullif(j->>'title',''),nullif(j->>'topic',''),nullif(j->>'member',''),nullif(j->>'name',''),nullif(j->>'label',''),nullif(j->>'question',''),nullif(j->>'store',''),nullif(j->>'slug',''),nullif(j->>'key',''),nullif(left(j->>'body',40),''),nullif(left(j->>'detail',40),''),''),80)
$f$;

create or replace function public.gw_audit_stmt() returns trigger language plpgsql security definer set search_path to 'public' as $f$
declare pk text := coalesce(TG_ARGV[0],''); n int; me text; via text; t text := TG_TABLE_NAME;
  role text := coalesce(nullif(current_setting('request.jwt.claims',true),'')::jsonb->>'role','');
  fn text := nullif(left(regexp_replace(coalesce(current_setting('request.path',true),''),'^.*/',''),60),'');
  skip text[] := array['updated_at','last_seen_at','first_login_at','beat','lease_until','last_run','archived_at','archived_by','prev_status','calls'];  -- calls: 바깥 에이전트 호출 횟수(부를 때마다 올라가는 숫자)는 적지 않음
begin
  me := gw_actor();
  via := case when me<>'' then '사람' when role='service_role' then 'AI·서버' when role in ('anon','authenticated') then '점주·바깥' else '자동 작업·관리 도구' end;
  if TG_OP='INSERT' then
    select count(*) into n from newt; if n=0 then return null; end if;
    if n>20 then insert into gw_audit(who,via,fn,tbl,op,n,title) values(me,via,fn,t,'I',n,n||'줄을 한꺼번에 넣음'); return null; end if;
    insert into gw_audit(who,via,said,fn,tbl,op,row_id,title,data)
      select case when coalesce((j->>'anon')::boolean,false) then '(이름 숨김)' else me end, via,
             case when coalesce((j->>'anon')::boolean,false) then null else nullif(coalesce(j->>'who',j->>'created_by',j->>'author'),'') end,
             fn,t,'I',case when pk<>'' then j->>pk end, gw_audit_title(j), gw_audit_cut(case when coalesce((j->>'anon')::boolean,false) then j-'who' else j end,t)
      from (select to_jsonb(x) j from newt x) s;
  elsif TG_OP='DELETE' then
    select count(*) into n from oldt; if n=0 then return null; end if;
    if n>20 then insert into gw_audit(who,via,fn,tbl,op,n,title) values(me,via,fn,t,'D',n,n||'줄을 한꺼번에 지움'); return null; end if;
    insert into gw_audit(who,via,said,fn,tbl,op,row_id,title,data)
      select me,via,null,fn,t,'D',case when pk<>'' then j->>pk end, gw_audit_title(j), gw_audit_cut(case when coalesce((j->>'anon')::boolean,false) then j-'who' else j end,t) from (select to_jsonb(x) j from oldt x) s;
  else
    select count(*) into n from newt; if n=0 then return null; end if;
    if n>20 or pk='' then
      if pk='' and n<=20 and not exists(select 1 from (select to_jsonb(x) j from newt x except select to_jsonb(x) from oldt x) d) then return null; end if;
      insert into gw_audit(who,via,fn,tbl,op,n,title) values(me,via,fn,t,'U',n,n||'줄을 고침'); return null; end if;
    insert into gw_audit(who,via,said,fn,tbl,op,row_id,title,data)
      select me,via,case when coalesce((nj->>'anon')::boolean,false) then null else nullif(coalesce(nj->>'who',nj->>'created_by',nj->>'author'),'') end,fn,t,'U',nj->>pk, gw_audit_title(nj), d
      from (select to_jsonb(o) oj, to_jsonb(x) nj from oldt o join newt x on (to_jsonb(o)->>pk)=(to_jsonb(x)->>pk)) s
      cross join lateral (select jsonb_object_agg(k, jsonb_build_array(gw_audit_cut(jsonb_build_object(k,oj->k),t)->k, gw_audit_cut(jsonb_build_object(k,nj->k),t)->k)) d
                          from jsonb_object_keys(nj) k where (oj->k) is distinct from (nj->k) and not (k = any(skip)) and k not in ('emb','sig')) x
      where d is not null;
  end if;
  return null;
exception when others then
  -- 기록 장치 때문에 원래 일이 막히면 안 된다: 실패하면 한 줄만 남기고 넘어간다
  begin insert into gw_audit(who,via,fn,tbl,op,title) values(coalesce(me,''),coalesce(via,''),fn,t,left(TG_OP,1),'(기록 실패: '||left(sqlerrm,120)||')'); exception when others then null; end;
  return null;
end $f$;

do $$ declare r record; pk text; skip text[] := array['gw_audit','gw_log','gw_ai_log','gw_ai_runs','gw_know_vec','gw_notifications','gw_notify_log','gw_pulse','gw_push_subs','gw_chats','gw_agent_runs','gw_kpi_snap','gw_daum_cache','gw_daum_log','gw_ad_log','gw_ad_state','gw_tts_log','gw_video_log','gw_fx_cache','gw_wx_cache','hqs_rows','hqs_rows_cache','gw_rate_log','gw_sc_log','gw_lead_log','hqr_log','hqs_log','gw_bulletin_reads','gw_code_stats','gw_mall_scan'];
begin
  for r in select c.oid, c.relname from pg_class c join pg_namespace n on n.oid=c.relnamespace where n.nspname='public' and c.relkind='r'
           and (c.relname like 'gw\_%' or c.relname like 'hq%' or c.relname like 'event\_%') and not (c.relname = any(skip)) loop
    select case when count(*)=1 then max(a.attname) else '' end into pk from pg_index i join pg_attribute a on a.attrelid=i.indrelid and a.attnum=any(i.indkey) where i.indrelid=r.oid and i.indisprimary;
    execute format('create trigger gw_audit_i after insert on public.%I referencing new table as newt for each statement execute function public.gw_audit_stmt(%L)', r.relname, coalesce(pk,''));
    execute format('create trigger gw_audit_u after update on public.%I referencing old table as oldt new table as newt for each statement execute function public.gw_audit_stmt(%L)', r.relname, coalesce(pk,''));
    execute format('create trigger gw_audit_d after delete on public.%I referencing old table as oldt for each statement execute function public.gw_audit_stmt(%L)', r.relname, coalesce(pk,''));
  end loop;
end $$;

-- 읽기: 관리자만. 사람·표·종류·며칠로 거른다
create or replace function public.gw_audit_list(p_who text default null, p_tbl text default null, p_op text default null, p_days int default 7, p_before bigint default null, p_limit int default 100) returns jsonb language plpgsql stable security definer set search_path to 'public' as $f$
begin
  if not gw_is_admin() then raise exception '관리자만 볼 수 있어요'; end if;
  return jsonb_build_object(
    'rows', coalesce((select jsonb_agg(to_jsonb(x)) from (
       select id,at,who,via,said,fn,tbl,op,row_id,title,n,data from gw_audit
       where at > now()-make_interval(days=>greatest(1,least(coalesce(p_days,7),730)))
         and (p_who is null or p_who='' or who=p_who or (p_who='@ai' and via='AI·서버') or (p_who='@out' and via='점주·바깥') or (p_who='@auto' and via like '자동%'))
         and (p_tbl is null or p_tbl='' or tbl=p_tbl) and (p_op is null or p_op='' or op=p_op) and (p_before is null or id<p_before)
       order by id desc limit greatest(1,least(coalesce(p_limit,100),300))) x),'[]'::jsonb),
    'tables', coalesce((select jsonb_agg(jsonb_build_object('tbl',tbl,'n',c) order by c desc) from (select tbl,count(*) c from gw_audit where at>now()-interval '30 days' group by tbl) s),'[]'::jsonb),
    'people', coalesce((select jsonb_agg(jsonb_build_object('who',who,'n',c) order by c desc) from (select who,count(*) c from gw_audit where at>now()-interval '30 days' and via='사람' and who not like '(%' group by who) s),'[]'::jsonb),
    'total', (select count(*) from gw_audit));
end $f$;
revoke execute on function public.gw_audit_list(text,text,text,int,bigint,int) from anon;
notify pgrst, 'reload schema';
