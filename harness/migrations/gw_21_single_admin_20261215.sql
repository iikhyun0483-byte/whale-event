-- 2026-12-15 관리자는 김익현 한 명뿐 (사용자 지시: "관리자 권한은 나만 가지도록", "개발자 일도 본사 일도 같이")
-- 관리자 = 개발 일(접속자·활동 기록·영구 삭제·개발 현황) + 본사 일. 다른 사람은 모두 일반.
create unique index if not exists gw_hq_accounts_one_admin on public.gw_hq_accounts ((true)) where role='admin';

-- 직책만 바꾼다. 권한(관리자) 바꾸기는 없앤다
create or replace function public.gw_user_set(p_email text, p_title text default null, p_role text default null) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare a gw_hq_accounts; who text := gw_actor();
begin
  if not gw_is_admin() then raise exception '관리자만 바꿀 수 있어요'; end if;
  if p_role is not null then raise exception '관리자는 한 명만 둬요. 권한은 바꿀 수 없어요'; end if;
  select * into a from gw_hq_accounts where lower(email)=lower(p_email);
  if a.email is null then raise exception '그런 계정이 없어요'; end if;
  if p_title is not null and coalesce(a.member,'')<>'' then
    update gw_members set role=left(trim(p_title),30) where name=a.member;
    insert into gw_log(who,action,detail) values(who,'사용자 직책 바꿈',a.member||' → '||left(trim(p_title),30));
  end if;
  return jsonb_build_object('ok',true);
end $f$;

-- 지금 접속 중: 각 화면이 1분마다 보내는 신호(gw_login_mark 'seen')로 서버가 판단. 관리자만 읽음
create or replace function public.gw_online() returns jsonb language plpgsql stable security definer set search_path to 'public' as $f$
begin
  if not gw_is_admin() then raise exception '관리자만 볼 수 있어요'; end if;
  return coalesce((select jsonb_agg(jsonb_build_object('member',coalesce(nullif(member,''),email),'at',last_seen_at) order by last_seen_at desc)
    from gw_hq_accounts where active and last_seen_at > now()-interval '150 seconds'),'[]'::jsonb);
end $f$;

-- 개발 현황 한 장 (관리자만): AI 모델 실제 사용, 자동 오류 보고, 자동 작업 결과, 바깥 에이전트, 학습 자료
create or replace function public.gw_dev_status() returns jsonb language plpgsql stable security definer set search_path to 'public', 'cron' as $f$
begin
  if not gw_is_admin() then raise exception '관리자만 볼 수 있어요'; end if;
  return jsonb_build_object(
    'ai', coalesce((select jsonb_agg(x) from (select model, ok, count(*) n, max(at) last from gw_ai_log where at>now()-interval '24 hours' group by 1,2 order by 3 desc) x),'[]'::jsonb),
    'ai_setting', (select value from gw_server_keys where name='AI_CLAUDE_MODEL'),
    'errors', coalesce((select jsonb_agg(x) from (select created_at at, left(body,240) body from gw_feedback where area='새 화면 오류(자동)' and created_at>now()-interval '7 days' order by created_at desc limit 10) x),'[]'::jsonb),
    'jobs', coalesce((select jsonb_agg(x) from (
        select j.jobname name, j.schedule, j.active, r.status, r.start_time at, left(coalesce(r.return_message,''),120) msg
        from cron.job j left join lateral (select status, start_time, return_message from cron.job_run_details d where d.jobid=j.jobid order by start_time desc limit 1) r on true order by j.jobname) x),'[]'::jsonb),
    'agents', coalesce((select jsonb_agg(x) from (select name, active, level, last_seen_at, calls from gw_agents order by id) x),'[]'::jsonb),
    'know', jsonb_build_object('total',(select count(*) from gw_know_items()),'ready',(select count(*) from gw_know_vec where emb is not null)),
    'users', jsonb_build_object('active',(select count(*) from gw_hq_accounts where active),'off',(select count(*) from gw_hq_accounts where not active))
  );
end $f$;
notify pgrst, 'reload schema';
