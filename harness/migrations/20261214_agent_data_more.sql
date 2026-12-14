-- 2026-12-14 듀엣(같이 일하는 동료) 자료 보기 3종 추가: products(품목별 판매) · partners(거래처·가맹점 연락처) · log(실시간 기록)
-- 읽기 전용. gw_agent_work 의 data 갈래에서만 부르고(등급 work 확인은 그쪽이 함), 직접 실행 권한은 막는다.
create or replace function public.gw_agent_data_more(p_what text, p jsonb default '{}'::jsonb)
returns jsonb language plpgsql stable security definer set search_path to 'public','pg_temp' as $$
declare v_q text := left(trim(coalesce(p->>'q','')),40); v_n int; v_hours int; v_cat boolean; v_from text; v_to text;
begin
  if p_what = 'products' then
    v_n := greatest(1, least(36, coalesce(nullif(p->>'months','')::int, 12)));
    select max(month) into v_to from hqs_rows;
    select min(month) into v_from from (select distinct month from hqs_rows order by month desc limit v_n) z;
    -- 찾을 말이 분류 이름에 있으면 분류로, 아니면 상품 이름·코드로 거른다
    v_cat := v_q <> '' and exists(select 1 from hqs_rows where l ilike '%'||v_q||'%' and month >= v_from);
    return (with s as (
        select month, l, name, qty, net from hqs_rows
        where month >= v_from
          and (v_q = '' or (v_cat and l ilike '%'||v_q||'%') or (not v_cat and (name ilike '%'||v_q||'%' or code ilike '%'||v_q||'%'))))
      select jsonb_build_object(
        'note', '키움·오케이 두 POS 합산, 본사 전체(매장 구분 없음). qty=개수, net=실매출(원). 가장 최근 달은 진행 중일 수 있어요',
        'range', v_from || '~' || v_to, 'filter', case when v_q = '' then '전체' when v_cat then '분류: '||v_q else '상품: '||v_q end,
        'cats', (select jsonb_agg(jsonb_build_object('cat', coalesce(nullif(l,''),'(분류 없음)'), 'qty', q, 'net', n) order by q desc) from (select l, sum(qty)::bigint q, sum(net)::bigint n from s group by l order by 2 desc limit 15) a),
        'by_quarter', (select jsonb_object_agg(k, jsonb_build_object('qty', q, 'net', n)) from (select left(month,4)||'-Q'||((substr(month,6,2)::int+2)/3) k, sum(qty)::bigint q, sum(net)::bigint n from s group by 1) b),
        'by_month', (select jsonb_object_agg(month, jsonb_build_object('qty', q, 'net', n)) from (select month, sum(qty)::bigint q, sum(net)::bigint n from s group by 1) c),
        'top_items', (select jsonb_agg(jsonb_build_object('name', name, 'cat', l, 'qty', q, 'net', n) order by q desc) from (select name, max(l) l, sum(qty)::bigint q, sum(net)::bigint n from s group by name order by 3 desc limit 20) d)));

  elsif p_what = 'partners' then
    return jsonb_build_object(
      'note', 'kind: 가맹점·유통사 등. memo 는 사람이 적은 메모',
      'rows', coalesce((select jsonb_agg(jsonb_build_object('name', replace(name,'고래맥주창고 ',''), 'kind', kind, 'contact', contact, 'memo', left(coalesce(memo,''),300)) order by kind, name)
        from (select * from gw_partners where active and (v_q = '' or kind ilike '%'||v_q||'%' or name ilike '%'||v_q||'%' or memo ilike '%'||v_q||'%') order by kind, name limit 80) z), '[]'::jsonb),
      'count_by_kind', (select jsonb_object_agg(kind, n) from (select kind, count(*) n from gw_partners where active group by kind) k));

  elsif p_what = 'log' then
    v_hours := greatest(1, least(168, coalesce(nullif(p->>'hours','')::int, 24)));
    return jsonb_build_object(
      'note', '최근 ' || v_hours || '시간, 새 것부터 최대 100줄. 시험 기록은 뺌',
      'by_who', (select jsonb_object_agg(who, n) from (select coalesce(who,'(이름 없음)') who, count(*) n from gw_log where at > now() - make_interval(hours => v_hours) and coalesce(who,'')||coalesce(detail,'') !~ '시험|검수' group by 1) w),
      'rows', coalesce((select jsonb_agg(jsonb_build_object('at', to_char(at at time zone 'Asia/Seoul','MM-DD HH24:MI'), 'who', who, 'action', action, 'detail', left(coalesce(detail,''),120)) order by at desc)
        from (select * from gw_log where at > now() - make_interval(hours => v_hours) and coalesce(who,'')||coalesce(detail,'') !~ '시험|검수'
              and (v_q = '' or who ilike '%'||v_q||'%' or action ilike '%'||v_q||'%' or detail ilike '%'||v_q||'%') order by at desc limit 100) z), '[]'::jsonb));
  end if;
  raise exception '모르는 자료예요: %', p_what using errcode = '22023';
end $$;
revoke all on function public.gw_agent_data_more(text, jsonb) from public, anon, authenticated;

-- gw_agent_work 의 data 갈래에 세 가지를 잇고, 안내 문구를 고친다 (함수 본문의 나머지는 그대로)
do $do$
declare d text := pg_get_functiondef('public.gw_agent_work'::regproc);
begin
  if position('gw_agent_data_more' in d) = 0 then
    d := replace(d, $a$    when 'rates' then
      return public.gw_event_rates();$a$, $b$    when 'rates' then
      return public.gw_event_rates();
    when 'products', 'partners', 'log' then
      return public.gw_agent_data_more(p->>'what', p);$b$);
    d := replace(d, $a$rates(행사 단가·광선비와 바뀐 기록) 예요'$a$, $b$rates(행사 단가·광선비와 바뀐 기록), flags, morning, wx, biz, products(품목별 판매), partners(거래처·가맹점 연락처), log(실시간 기록) 예요'$b$);
    if position('gw_agent_data_more' in d) = 0 then raise exception '이음 자리를 못 찾음'; end if;
    execute d;
  end if;
end $do$;
