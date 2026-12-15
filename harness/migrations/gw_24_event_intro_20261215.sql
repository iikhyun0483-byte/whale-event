-- 주문 모으기: 점주 화면 안내문·참고 링크·수량 설명·칸 이름, 품목 정상가, 마감 뒤 자동 잠금 (2026-12-15)
-- 달모어·탐나불린 1월 행사 요청서(본사 xlsx·docx) 반영. 기존 칸·함수 동작은 그대로 두고, 값이 있을 때만 새 기능이 켜진다.
alter table public.event_campaigns add column if not exists intro jsonb;                       -- {lines:[], links:[{t,u}], labels:{init,est}, explain:[{h,t,ex}]}
alter table public.event_campaigns add column if not exists deadline_lock boolean not null default false; -- 마감일(한국 날짜) 다음 날부터 보내기 막음
alter table public.event_items add column if not exists list_price int;                       -- 정상가(VAT 포함), 비면 안 보임

-- 마감 지났는지(한국 날짜 기준)
create or replace function public.event_locked(c public.event_campaigns) returns boolean
language sql stable set search_path to '' as $$
  select coalesce(c.deadline_lock, false) and c.deadline is not null and c.deadline < (now() at time zone 'Asia/Seoul')::date
$$;

create or replace function public.event_get(p_slug text) returns jsonb
language sql stable security definer set search_path to '' as $function$
  select jsonb_build_object(
    'title', c.title, 'period', c.period, 'deadline', c.deadline, 'open', c.is_open and not public.event_locked(c), 'stores', c.stores,
    'qty_mode', c.qty_mode, 'mall_order', c.mall_order, 'intro', c.intro, 'lock', c.deadline_lock, 'locked', public.event_locked(c),
    'items', coalesce((select jsonb_agg(jsonb_build_object('id', i.id, 'name', i.name, 'ml', i.volume_ml, 'pack', i.pack_qty, 'price', i.unit_price, 'list', i.list_price, 'ad', i.ad_fee, 'img', i.img,
                                                           'mall', i.mall_product_no is not null and i.mall_variant is not null and coalesce(m.live_state,'ok') = 'ok',
                                                           'mall_min', case when m.min_qty > 1 then m.min_qty end) order by i.sort)
                       from public.event_items i left join public.gw_mall_products m on m.product_no = i.mall_product_no where i.campaign_id = c.id), '[]'::jsonb))
  from public.event_campaigns c where c.slug = p_slug;
$function$;

-- 보내기: 마감 잠금이 켜진 행사는 마감일 다음 날부터 'closed'
do $do$
declare src text;
begin
  select pg_get_functiondef('public.event_submit_v2(text,text,text,text,jsonb,jsonb,text)'::regprocedure) into src;
  if position('event_locked' in src) = 0 then
    src := replace(src, 'if not c.is_open then return jsonb_build_object(''r'',''closed''); end if;',
                        'if not c.is_open or public.event_locked(c) then return jsonb_build_object(''r'',''closed''); end if;');
    if position('event_locked' in src) = 0 then raise exception 'event_submit_v2: 바꿀 줄을 못 찾음'; end if;
    execute src;
  end if;
end $do$;

-- 고래몰 스크립트 안내에 행사 칸 이름(예: 초기 발주수량)을 쓰도록 'label' 을 더 돌려준다
do $do$ declare src text; begin
  select pg_get_functiondef('public.event_mall_cart(text)'::regprocedure) into src;
  if position('''label''' in src)=0 then
    src := replace(src, 'return jsonb_build_object(''ok'', true, ''title'', c.title,', 'return jsonb_build_object(''ok'', true, ''title'', c.title, ''label'', c.intro->''labels''->>''init'',');
    if position('''label''' in src)=0 then raise exception 'no match'; end if; execute src; end if; end $do$;
