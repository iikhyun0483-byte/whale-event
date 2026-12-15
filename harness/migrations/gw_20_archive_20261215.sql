-- 2026-12-15 보관·틀린 내용·영구 삭제 (docs/user-admin-spec.md 2장)
-- 대상: 할 일(gw_tasks status '숨김'), 공지(gw_notices status '숨김'), 자료(gw_docs), 고래 노트(gw_gorae_notes), 도움 요청(gw_blocks) — hidden=true
-- 원칙: 보관해도 AI 학습에는 남는다. "틀린 내용"만 학습에서 뺀다. 영구 삭제는 관리자만, 무엇을 왜 지웠는지 기록.
-- 권한: 보관·되살리기 = 쓴 사람·담당자·관리자 / 틀린 내용 = 쓴 사람·관리자 / 영구 삭제 = 관리자
--       사람(로그인)이 바꿀 때만 확인한다. 서버 작업(자동 정리, AI 함수: service_role)은 통과.
alter table public.gw_tasks add column if not exists wrong boolean not null default false, add column if not exists archived_at timestamptz, add column if not exists archived_by text, add column if not exists prev_status text;
alter table public.gw_notices add column if not exists wrong boolean not null default false, add column if not exists archived_at timestamptz, add column if not exists archived_by text;
alter table public.gw_docs add column if not exists wrong boolean not null default false, add column if not exists archived_at timestamptz, add column if not exists archived_by text;
alter table public.gw_gorae_notes add column if not exists wrong boolean not null default false, add column if not exists archived_at timestamptz, add column if not exists archived_by text;
alter table public.gw_blocks add column if not exists wrong boolean not null default false, add column if not exists archived_at timestamptz, add column if not exists archived_by text;

-- 사람이 바꾸는지(로그인 표 있음) 서버가 바꾸는지
create or replace function public.gw_actor() returns text language sql stable security definer set search_path to 'public' as $f$
  select case
    when coalesce(nullif(current_setting('request.jwt.claims',true),'')::jsonb->>'role','')='service_role' then ''
    when gw_me_email()='' then ''
    else coalesce((select nullif(member,'') from gw_hq_accounts where lower(email)=gw_me_email()), gw_me_email()) end
$f$;

create or replace function public.gw_archive_guard() returns trigger language plpgsql security definer set search_path to 'public' as $f$
declare was boolean; now_ boolean; me text := gw_actor(); owners text[];
begin
  if TG_TABLE_NAME='gw_tasks' then was := old.status='숨김'; now_ := new.status='숨김'; owners := array[old.created_by, old.owner, old.requester];
  elsif TG_TABLE_NAME='gw_notices' then was := old.status in ('숨김','보관'); now_ := new.status in ('숨김','보관'); owners := array[old.author];
  elsif TG_TABLE_NAME='gw_blocks' then was := coalesce(old.hidden,false); now_ := coalesce(new.hidden,false); owners := array[old.who, old.owner];
  else was := coalesce(old.hidden,false); now_ := coalesce(new.hidden,false); owners := array[old.who]; end if;
  if was = now_ then return new; end if;
  if me <> '' and not gw_is_admin() and not coalesce(me = any(array_remove(owners, null)), false) then  -- 빈 칸(null)이 섞이면 비교가 '모름'이 되어 통과하던 것을 막음
    raise exception '쓴 사람·담당자·관리자만 % 수 있어요', case when now_ then '보관할' else '되살릴' end using errcode='42501';
  end if;
  if now_ then
    new.archived_at := now(); new.archived_by := coalesce(nullif(me,''),'서버 작업');
    if TG_TABLE_NAME='gw_tasks' then new.prev_status := old.status; end if;
  else
    new.archived_at := null; new.archived_by := null; new.wrong := false;
  end if;
  return new;
end $f$;
drop trigger if exists gw_archive_guard on public.gw_tasks;      create trigger gw_archive_guard before update on public.gw_tasks      for each row execute function public.gw_archive_guard();
drop trigger if exists gw_archive_guard on public.gw_notices;    create trigger gw_archive_guard before update on public.gw_notices    for each row execute function public.gw_archive_guard();
drop trigger if exists gw_archive_guard on public.gw_docs;       create trigger gw_archive_guard before update on public.gw_docs       for each row execute function public.gw_archive_guard();
drop trigger if exists gw_archive_guard on public.gw_gorae_notes; create trigger gw_archive_guard before update on public.gw_gorae_notes for each row execute function public.gw_archive_guard();
drop trigger if exists gw_archive_guard on public.gw_blocks;     create trigger gw_archive_guard before update on public.gw_blocks     for each row execute function public.gw_archive_guard();

-- 보관함 목록 (본사 누구나 봄)
create or replace function public.gw_archived(p_kind text default null, p_limit int default 200) returns jsonb language sql stable security definer set search_path to 'public' as $f$
  select coalesce(jsonb_agg(x order by x->>'at' desc),'[]'::jsonb) from (
    select jsonb_build_object('kind','task','id',id,'title',title,'who',coalesce(created_by,''),'owner',coalesce(owner,''),'at',coalesce(archived_at,updated_at),'by',coalesce(archived_by,''),'wrong',wrong,'prev',coalesce(prev_status,'')) x from gw_tasks where status='숨김' and (p_kind is null or p_kind='task')
    union all select jsonb_build_object('kind','notice','id',id,'title',title,'who',coalesce(author,''),'owner','','at',coalesce(archived_at,updated_at),'by',coalesce(archived_by,''),'wrong',wrong,'prev','') from gw_notices where status in ('숨김','보관') and (p_kind is null or p_kind='notice')
    union all select jsonb_build_object('kind','doc','id',id,'title',title,'who',coalesce(who,''),'owner','','at',coalesce(archived_at,created_at),'by',coalesce(archived_by,''),'wrong',wrong,'prev','') from gw_docs where hidden and (p_kind is null or p_kind='doc')
    union all select jsonb_build_object('kind','note','id',id,'title',topic,'who',coalesce(who,''),'owner','','at',coalesce(archived_at,at),'by',coalesce(archived_by,''),'wrong',wrong,'prev','') from gw_gorae_notes where hidden and (p_kind is null or p_kind='note')
    union all select jsonb_build_object('kind','block','id',id,'title',title,'who',coalesce(who,''),'owner',coalesce(owner,''),'at',coalesce(archived_at,updated_at),'by',coalesce(archived_by,''),'wrong',wrong,'prev','') from gw_blocks where hidden and (p_kind is null or p_kind='block')
    order by 1 desc limit greatest(1,least(coalesce(p_limit,200),500))) s
$f$;

-- 한 곳에서: 보관 / 되살리기 / 틀린 내용 / 영구 삭제
create or replace function public.gw_item_state(p_kind text, p_id bigint, p_to text, p_reason text default '') returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare me text := gw_actor(); adm boolean := gw_is_admin(); t text; author text; n int := 0; v_src text;
begin
  if not gw_hq_ok() or me = '' then raise exception '고래웨어에 로그인해야 해요'; end if;
  if p_kind not in ('task','notice','doc','note','block') then raise exception '모르는 종류예요'; end if;
  if p_to not in ('archive','restore','wrong','purge') then raise exception '모르는 요청이에요'; end if;
  if p_kind='task' then select title, created_by into t, author from gw_tasks where id=p_id;
  elsif p_kind='notice' then select title, author into t, author from gw_notices where id=p_id;
  elsif p_kind='doc' then select title, who into t, author from gw_docs where id=p_id;
  elsif p_kind='note' then select topic, who into t, author from gw_gorae_notes where id=p_id;
  else select title, who into t, author from gw_blocks where id=p_id; end if;
  if t is null then raise exception '찾지 못했어요(이미 지워졌을 수 있어요)'; end if;
  if p_to='purge' then
    if not adm then raise exception '영구 삭제는 관리자만 할 수 있어요' using errcode='42501'; end if;
    if length(trim(coalesce(p_reason,''))) < 2 then raise exception '왜 지우는지 적어 주세요'; end if;
    if p_kind='task' then delete from gw_tasks where id=p_id; elsif p_kind='notice' then delete from gw_notices where id=p_id;
    elsif p_kind='doc' then delete from gw_docs where id=p_id; elsif p_kind='note' then delete from gw_gorae_notes where id=p_id; else delete from gw_blocks where id=p_id; end if;
    get diagnostics n = row_count;
    v_src := case p_kind when 'doc' then 'doc' when 'note' then 'note' when 'block' then 'block' when 'notice' then 'notice' else 'task' end;
    delete from gw_know_vec where gw_know_vec.src=v_src and gw_know_vec.ref=p_id;
    insert into gw_log(who,action,detail) values(me,'영구 삭제', case p_kind when 'task' then '할 일' when 'notice' then '공지' when 'doc' then '자료' when 'note' then '고래 노트' else '도움 요청' end||' #'||p_id||' "'||left(t,40)||'" · 이유: '||left(trim(p_reason),120));
    return jsonb_build_object('ok',true,'n',n);
  end if;
  if p_to='wrong' and not adm and me is distinct from author then raise exception '틀린 내용 표시는 쓴 사람·관리자만 할 수 있어요' using errcode='42501'; end if;
  -- 보관·되살리기 권한은 표의 확인 장치(gw_archive_guard)가 본다
  if p_kind='task' then
    if p_to in ('archive','wrong') then update gw_tasks set status='숨김', wrong=(p_to='wrong') where id=p_id;
    else update gw_tasks set status=coalesce(nullif(prev_status,''),'할 일') where id=p_id; end if;
  elsif p_kind='notice' then
    if p_to in ('archive','wrong') then update gw_notices set status='숨김', wrong=(p_to='wrong') where id=p_id;
    else update gw_notices set status='게시' where id=p_id; end if;
  elsif p_kind='doc' then
    if p_to in ('archive','wrong') then update gw_docs set hidden=true, wrong=(p_to='wrong') where id=p_id; else update gw_docs set hidden=false where id=p_id; end if;
  elsif p_kind='note' then
    if p_to in ('archive','wrong') then update gw_gorae_notes set hidden=true, wrong=(p_to='wrong') where id=p_id; else update gw_gorae_notes set hidden=false where id=p_id; end if;
  else
    if p_to in ('archive','wrong') then update gw_blocks set hidden=true, wrong=(p_to='wrong') where id=p_id; else update gw_blocks set hidden=false where id=p_id; end if;
  end if;
  insert into gw_log(who,action,detail) values(me, case p_to when 'archive' then '보관' when 'wrong' then '틀린 내용으로 표시(학습에서 뺌)' else '되살림' end,
    case p_kind when 'task' then '할 일' when 'notice' then '공지' when 'doc' then '자료' when 'note' then '고래 노트' else '도움 요청' end||' "'||left(t,60)||'"');
  return jsonb_build_object('ok',true);
end $f$;

-- AI 학습 자료: 보관한 것도 넣고(지난 자료라고 표시), 틀린 내용과 [시험]만 뺀다. 지난 할 일도 넣는다.
create or replace function public.gw_know_items() returns table(src text, ref bigint, label text, title text, body text) language sql stable security definer set search_path to 'public' as $f$
  select 'note'::text, id, case when hidden then '고래 노트(보관)' else '고래 노트' end, left(topic,200), left(concat_ws(E'\n',topic,steps),1500) from gw_gorae_notes where not wrong and topic not like '[시험]%' and coalesce(steps,'')<>''
  union all select 'notice', id, case when status='게시' then '공지' else '지난 공지' end, left(title,200), left(concat_ws(E'\n',title,body),1500) from gw_notices where not wrong and status in ('게시','숨김','보관') and title not like '[시험]%'
  union all select 'block', id, case when hidden then '도움 요청(보관)' else '도움 요청' end, left(title,200), left(concat_ws(E'\n',title,detail,cause,fix,prevent),1500) from gw_blocks where not wrong and title not like '[시험]%'
  union all select 'doc', id, case when hidden then '자료보관함(보관)' else '자료보관함' end, left(title,200), left(concat_ws(E'\n',title,body),1500) from (
      select distinct on (md5(coalesce(title,'')||coalesce(body,''))) * from gw_docs where not wrong and title not like '[시험]%' order by md5(coalesce(title,'')||coalesce(body,'')), hidden, id desc) d
  union all select 'task', id, case when status='숨김' then '지난 할 일' else '끝낸 할 일' end, left(title,200), left(concat_ws(E'\n',title, '담당: '||coalesce(owner,''), nullif(memo,''), nullif(goal,''), nullif(evidence,'')),1500) from gw_tasks where not wrong and status in ('완료','숨김') and title not like '[시험]%'
$f$;

-- 자동 정리: 끝낸 할 일 30일, 게시 공지 90일(고정 공지 제외) → 보관. 매일 밤
create or replace function public.gw_archive_tick() returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare a int := 0; b int := 0;
begin
  update gw_tasks set status='숨김' where status='완료' and coalesce(updated_at,created_at) < now()-interval '30 days' and title not like '[시험]%'; get diagnostics a = row_count;
  update gw_notices set status='숨김' where status='게시' and not coalesce(pinned,false) and coalesce(updated_at,created_at) < now()-interval '90 days'; get diagnostics b = row_count;
  if a+b > 0 then insert into gw_log(who,action,detail) values('자동 정리','보관함으로 옮김', '끝낸 할 일 '||a||'건(30일 지남) · 지난 공지 '||b||'건(90일 지남) · AI 학습에는 그대로 남음'); end if;
  return jsonb_build_object('tasks',a,'notices',b);
end $f$;
revoke execute on function public.gw_archive_tick() from public, anon, authenticated;
select cron.unschedule('gw_archive_tick') where exists(select 1 from cron.job where jobname='gw_archive_tick');
select cron.schedule('gw_archive_tick', '20 18 * * *', 'select public.gw_archive_tick()');  -- 한국 시간 새벽 3시 20분
notify pgrst, 'reload schema';
