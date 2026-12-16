-- gw_31 보안 경고 정리 (2026-12-17)
-- 1) 로그인 없이(anon) 실행되던 SECURITY DEFINER 함수 중, 서버 문지기 gw_guard 가 이미
--    로그인 없는 호출을 막고 있던 gw_·hqr_·hqs_·hqi_ 함수의 anon·PUBLIC 실행 권한을 거둔다.
--    · gw_guard 통과 목록(gw_portal*, gw_pickup_step, gw_pickup_add, gw_lead_public,
--      gw_public_stores, gw_event_submit, gw_photos, gw_hq_ok, gw_whoami)은 그대로 둔다.
--    · 점주·거래처 화면이 토큰으로 부르는 event_*·whale_helper_*·pickup_*·customer_owner_note·
--      record_proof_event 는 건드리지 않는다.
--    · authenticated·service_role 의 실행 권한은 그대로다(PUBLIC 으로만 받던 것은 명시 권한으로 옮김).
--    · 트리거 함수는 실행 권한과 관계없이 계속 동작한다.
--    → 로그인 없는 API 호출 결과는 바뀌지 않는다(이전에도 gw_guard 가 42501 로 막음).
-- 2) search_path 가 고정되지 않은 함수 7개를 고정한다(본문 변경 없음).
-- 적용: 2026-12-17 07:4x KST 운영 서버(jvzegpgnuolevutfgirt)에 apply_migration 으로 적용함.
-- 회수 대상 196개 목록: gw_31_revoked_functions.txt (적용 직전 DB 목록과 md5 7ffd196a… 일치)
-- 되돌리기: 이 파일 아래 '되돌리기' 블록 참고.

do $$
declare r record; n int := 0;
begin
  for r in
    select p.oid::regprocedure as f
    from pg_proc p join pg_namespace s on s.oid = p.pronamespace
    where s.nspname = 'public' and p.prosecdef and p.prokind = 'f'
      and has_function_privilege('anon', p.oid, 'EXECUTE')
      and p.proname ~ '^(gw_|hqr_|hqs_|hqi_)'
      and not (p.proname ~ '^gw_portal'
               or p.proname in ('gw_pickup_step','gw_pickup_add','gw_lead_public','gw_public_stores',
                                'gw_event_submit','gw_photos','gw_hq_ok','gw_whoami'))
  loop
    -- PUBLIC 으로만 받던 로그인 사용자·서버 권한은 명시 권한으로 옮겨 그대로 유지한다(gw_mall_import 1개 해당)
    execute format('grant execute on function %s to authenticated, service_role', r.f);
    execute format('revoke execute on function %s from public, anon', r.f);
    n := n + 1;
  end loop;
  if n <> 196 then raise exception 'gw_31: 예상 196개와 다름 (%)', n; end if;
end $$;

alter function public.gw_audit_cut(jsonb, text)            set search_path = public, pg_temp;
alter function public.gw_audit_title(jsonb)                set search_path = public, pg_temp;
alter function public.gw_sign_digits(text)                 set search_path = public, pg_temp;
alter function public.gw_sign_expired(public.gw_sign_docs) set search_path = public, pg_temp;
alter function public.gw_sign_fields_ok(text, integer, integer) set search_path = public, pg_temp;
alter function public.gw_sign_req()                        set search_path = public, pg_temp;
alter function qa_bak.rm(text, text)                       set search_path = public, pg_temp;

-- 되돌리기 (필요할 때만 수동 실행)
-- 1) anon 권한: harness/migrations/gw_31_revoked_functions.txt 의 각 줄에
--    grant execute on function public.<서명> to anon;
-- 2) search_path: alter function ... reset search_path;
