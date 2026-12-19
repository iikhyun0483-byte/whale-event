-- gw_36 (2026-12-19) 행사 기간이 끝나면 주문을 막는다 (본사 요청)
--  · event_campaigns.period_end(행사 끝나는 날, 한국 날짜) 칸 추가. 기간 글(예: 2026.12.07~12.31)에서 끝나는 날을 채움
--  · 주문 마감일 = period_end·deadline 중 빠른 날. 그날(한국 날짜)이 지나면 잠김. 예전 deadline_lock(끄면 마감 뒤에도 받음)은 더 쓰지 않음
--  · 잠기면: 점주 보내기 4개 함수 모두 'closed', 고래몰 장바구니 담기(event_mall_cart)도 거절
--  · event_get 에 end(주문 마감일)·ended 추가 → 점주 화면에 D-n·행사 종료 표시
--  · event_mall_setup 으로 본사가 period_end·deadline 을 바꿀 수 있음(연장 포함)
-- 되돌리기: event_locked 를 gw_24 정의로 되돌리고, 아래 함수들의 'or public.event_locked(c)' 를 빼면 됨. period_end 칸은 남겨도 무해.

alter table public.event_campaigns add column if not exists period_end date;
comment on column public.event_campaigns.period_end is '행사 끝나는 날(한국 날짜, 이날까지 주문 가능). 주문 마감일 = least(period_end, deadline)';

-- 기간 글에서 끝나는 날 채우기: "2026.12.07~12.31", "2027.01.01~01.31", "2026.12.07~2027.01.05"
update public.event_campaigns c set period_end = x.e
from (
  select id, case when m[4] is not null then make_date(m[4]::int, m[5]::int, m[6]::int)
                  else make_date(m[1]::int + case when m[5]::int < m[2]::int then 1 else 0 end, m[5]::int, m[6]::int) end e
  from (select id, regexp_match(period, '(20\d\d)\.(\d{1,2})\.(\d{1,2})\s*[~\-]\s*(?:(20\d\d)\.)?(\d{1,2})\.(\d{1,2})') m from public.event_campaigns) s
  where m is not null
) x where x.id = c.id and c.period_end is null;

create or replace function public.event_end(c public.event_campaigns) returns date
language sql stable set search_path to '' as $f$ select least(c.period_end, c.deadline) $f$;

create or replace function public.event_locked(c public.event_campaigns) returns boolean
language sql stable set search_path to '' as $f$
  select least(c.period_end, c.deadline) is not null and least(c.period_end, c.deadline) < (now() at time zone 'Asia/Seoul')::date
$f$;

create or replace function public.event_get(p_slug text) returns jsonb
language sql stable security definer set search_path to '' as $function$
  select jsonb_build_object(
    'title', c.title, 'period', c.period, 'deadline', c.deadline, 'period_end', c.period_end, 'end', public.event_end(c),
    'today', (now() at time zone 'Asia/Seoul')::date,
    'open', c.is_open and not public.event_locked(c), 'stores', c.stores,
    'qty_mode', c.qty_mode, 'mall_order', c.mall_order, 'intro', c.intro, 'lock', c.deadline_lock, 'locked', public.event_locked(c), 'ended', public.event_locked(c),
    'items', coalesce((select jsonb_agg(jsonb_build_object('id', i.id, 'name', i.name, 'ml', i.volume_ml, 'pack', i.pack_qty, 'price', i.unit_price, 'list', i.list_price, 'ad', i.ad_fee, 'img', i.img,
                                                           'mall', i.mall_product_no is not null and i.mall_variant is not null and coalesce(m.live_state,'ok') = 'ok',
                                                           'mall_min', case when m.min_qty > 1 then m.min_qty end) order by i.sort)
                       from public.event_items i left join public.gw_mall_products m on m.product_no = i.mall_product_no where i.campaign_id = c.id), '[]'::jsonb))
  from public.event_campaigns c where c.slug = p_slug;
$function$;

-- 예전 보내기 함수 3개(event_submit, event_submit_with_opinion, gw_event_submit)도 기간이 지나면 'closed'
do $do$
declare f text; src text;
begin
  foreach f in array array['public.event_submit(text,text,text,text,jsonb)','public.event_submit_with_opinion(text,text,text,text,jsonb,text)','public.gw_event_submit(text,text,text,text,jsonb,text)'] loop
    src := pg_get_functiondef(f::regprocedure);
    if position('event_locked' in src) = 0 then
      src := replace(src, 'if not c.is_open then return ''closed''; end if;', 'if not c.is_open or public.event_locked(c) then return ''closed''; end if;');
      if position('event_locked' in src) = 0 then raise exception '%: 바꿀 줄을 못 찾음', f; end if;
      execute src;
    end if;
  end loop;
end $do$;

-- 고래몰 장바구니 담기: 기간이 지난 행사는 담지 않는다(closed, end 를 돌려줌)
do $do$ declare src text; begin
  src := pg_get_functiondef('public.event_mall_cart(text)'::regprocedure);
  if position('event_locked' in src) = 0 then
    src := replace(src, 'select * into c from event_campaigns where id = o.campaign_id;',
      'select * into c from event_campaigns where id = o.campaign_id;
  if not c.is_open or public.event_locked(c) then return jsonb_build_object(''ok'', false, ''closed'', true, ''title'', c.title, ''end'', public.event_end(c)); end if;');
    if position('event_locked' in src) = 0 then raise exception 'event_mall_cart: 바꿀 줄을 못 찾음'; end if;
    execute src;
  end if;
end $do$;

-- 본사 설정: period_end·deadline 바꾸기(빈 값이면 지움). 기존 qty_mode·mall_order·품목 연결은 그대로
do $do$ declare src text; begin
  src := pg_get_functiondef('public.event_mall_setup(text,text,jsonb)'::regprocedure);
  if position('period_end' in src) = 0 then
    src := replace(src, 'mall_order = coalesce((p->>''mall_order'')::boolean, mall_order) where id = c.id;',
      'mall_order = coalesce((p->>''mall_order'')::boolean, mall_order),
                             period_end = case when p ? ''period_end'' then nullif(p->>''period_end'','''')::date else period_end end,
                             deadline = case when p ? ''deadline'' and nullif(p->>''deadline'','''') is not null then (p->>''deadline'')::date else deadline end where id = c.id;');
    if position('period_end' in src) = 0 then raise exception 'event_mall_setup: 바꿀 줄을 못 찾음'; end if;
    execute src;
  end if;
end $do$;

revoke execute on function public.event_end(public.event_campaigns) from public;
grant execute on function public.event_end(public.event_campaigns) to anon, authenticated;
notify pgrst, 'reload schema';
