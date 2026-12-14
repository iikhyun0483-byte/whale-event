-- 주문 모으기 → 고래몰(카페24) 장바구니 자동 담기 (2026-12-14)
-- 점주는 링크에서 초도(바로 발주)·예상 수량을 넣고, 보내면 "고래몰에서 바로 주문하기" 버튼이 생긴다.
-- 버튼을 누르면 고래몰이 열리고(고래몰에 넣은 작은 스크립트 mall/gw-cart.js) 초도 수량이 장바구니에 담긴다. 점주는 주문하기만 누른다.
-- 본사는 고래웨어(주문 모으기 본사 화면)에서 매장별 초도·예상 수량, 장바구니로 넘어갔는지, 고래몰 주문까지 마쳤는지 본다.
-- 기존 칸·함수는 그대로 두고 칸과 함수만 더한다.

alter table public.event_campaigns add column if not exists qty_mode text not null default 'one';   -- one: 수량 한 칸, two: 초도·예상 두 칸
alter table public.event_campaigns add column if not exists mall_order boolean not null default false; -- 보낸 뒤 고래몰 장바구니 담기 버튼
alter table public.event_items add column if not exists mall_product_no int;
alter table public.event_items add column if not exists mall_variant text;
alter table public.event_orders add column if not exists lines_est jsonb;
alter table public.event_orders add column if not exists mall_token text;
alter table public.event_orders add column if not exists mall_cart_at timestamptz;
alter table public.event_orders add column if not exists mall_order_at timestamptz;
alter table public.event_orders add column if not exists mall_order_id text;
create unique index if not exists event_orders_mall_token on public.event_orders(mall_token) where mall_token is not null;
do $$ begin
  if not exists (select 1 from pg_constraint where conname = 'event_campaigns_qty_mode_chk') then
    alter table public.event_campaigns add constraint event_campaigns_qty_mode_chk check (qty_mode in ('one','two'));
  end if;
  if not exists (select 1 from pg_constraint where conname = 'event_items_mall_variant_chk') then
    alter table public.event_items add constraint event_items_mall_variant_chk check (mall_variant is null or mall_variant ~ '^P[0-9A-Z]{11}$');
  end if;
end $$;

-- 점주 화면이 읽는 행사 정보: 칸 두 개인지, 고래몰 담기인지, 품목마다 고래몰에 연결됐는지
create or replace function public.event_get(p_slug text) returns jsonb
language sql stable security definer set search_path to '' as $function$
  select jsonb_build_object(
    'title', c.title, 'period', c.period, 'deadline', c.deadline, 'open', c.is_open, 'stores', c.stores,
    'qty_mode', c.qty_mode, 'mall_order', c.mall_order,
    'items', coalesce((select jsonb_agg(jsonb_build_object('id', i.id, 'name', i.name, 'ml', i.volume_ml, 'pack', i.pack_qty, 'price', i.unit_price, 'ad', i.ad_fee,
                                                           'mall', i.mall_product_no is not null and i.mall_variant is not null) order by i.sort)
                       from public.event_items i where i.campaign_id = c.id), '[]'::jsonb))
  from public.event_campaigns c where c.slug = p_slug;
$function$;

-- 보내기(새 판): 초도 수량(lines, 금액·합계는 이것으로)과 예상 수량(lines_est)을 함께 받고, 고래몰 담기용 열쇠를 돌려준다
create or replace function public.event_submit_v2(p_slug text, p_store text, p_name text, p_tail text, p_lines jsonb, p_est jsonb, p_opinion text)
returns jsonb language plpgsql security definer set search_path to 'public' as $function$
declare c event_campaigns; v_lines jsonb := '{}'::jsonb; v_est jsonb := '{}'::jsonb; v_qty int := 0; v_eq int := 0; v_amt bigint := 0; r record; n int; recent int; v_tok text; v_mall int := 0;
begin
  if p_slug is null or not (p_slug like 'gw-%' or p_slug in ('dec-2026','hwayo-preorder','polar-tears-2026','talbot-2026')) then return jsonb_build_object('r','not_found'); end if;
  if p_opinion is not null and char_length(p_opinion) > 500 then return jsonb_build_object('r','opinion_too_long'); end if;
  select * into c from event_campaigns where slug = p_slug; if c.id is null then return jsonb_build_object('r','not_found'); end if;
  if not c.is_open then return jsonb_build_object('r','closed'); end if;
  if p_store is null or char_length(trim(p_store)) not between 2 and 60 then return jsonb_build_object('r','invalid'); end if;
  if p_name is null or char_length(trim(p_name)) not between 1 and 20 then return jsonb_build_object('r','invalid'); end if;
  if p_tail is not null and p_tail <> '' and p_tail !~ '^[0-9]{4}$' then return jsonb_build_object('r','invalid'); end if;
  if jsonb_typeof(coalesce(p_lines,'{}'::jsonb)) <> 'object' or jsonb_typeof(coalesce(p_est,'{}'::jsonb)) <> 'object' then return jsonb_build_object('r','invalid'); end if;
  select count(*) into recent from event_orders where campaign_id = c.id and created_at > now() - interval '10 minutes'; if recent > 300 then return jsonb_build_object('r','busy'); end if;
  for r in select i.id, i.unit_price, (i.mall_product_no is not null and i.mall_variant is not null) mall from event_items i where i.campaign_id = c.id loop
    if coalesce(p_lines,'{}'::jsonb) ? r.id::text then
      begin n := (p_lines ->> r.id::text)::int; exception when others then return jsonb_build_object('r','invalid'); end;
      if n < 0 or n > 999 then return jsonb_build_object('r','invalid'); end if;
      if n > 0 then v_lines := v_lines || jsonb_build_object(r.id::text, n); v_qty := v_qty + n; v_amt := v_amt + n::bigint * r.unit_price; if r.mall then v_mall := v_mall + 1; end if; end if;
    end if;
    if c.qty_mode = 'two' and coalesce(p_est,'{}'::jsonb) ? r.id::text then
      begin n := (p_est ->> r.id::text)::int; exception when others then return jsonb_build_object('r','invalid'); end;
      if n < 0 or n > 9999 then return jsonb_build_object('r','invalid'); end if;
      if n > 0 then v_est := v_est || jsonb_build_object(r.id::text, n); v_eq := v_eq + n; end if;
    end if;
  end loop;
  if v_qty = 0 and v_eq = 0 then return jsonb_build_object('r','empty'); end if;
  v_tok := replace(gen_random_uuid()::text,'-','') || substr(replace(gen_random_uuid()::text,'-',''),1,4);
  insert into event_orders(campaign_id, store_name, contact_name, phone_tail, lines, lines_est, total_qty, total_amount, owner_opinion, mall_token)
  values (c.id, trim(p_store), trim(p_name), nullif(p_tail,''), v_lines, case when c.qty_mode = 'two' then v_est end, v_qty, v_amt, nullif(btrim(p_opinion),''), v_tok);
  return jsonb_build_object('r','ok', 'token', case when c.mall_order and v_mall > 0 then v_tok end, 'mall_items', v_mall);
end $function$;

-- 점주가 전에 보낸 수량(초도·예상)
create or replace function public.event_last_v2(p_slug text, p_store text) returns jsonb
language sql stable security definer set search_path to '' as $function$
  select jsonb_build_object('lines', o.lines, 'est', coalesce(o.lines_est,'{}'::jsonb)) from public.event_orders o join public.event_campaigns c on c.id = o.campaign_id
  where c.slug = p_slug and o.store_name = p_store and o.contact_name not like '테스트%' order by o.created_at desc limit 1
$function$;

-- 고래몰 스크립트가 읽는 장바구니 목록(열쇠 하나에 그 매장의 그 주문만)
create or replace function public.event_mall_cart(p_token text) returns jsonb
language plpgsql stable security definer set search_path to 'public' as $function$
declare o event_orders; c event_campaigns;
begin
  if p_token is null or p_token !~ '^[a-f0-9]{36}$' then return jsonb_build_object('ok', false); end if;
  select * into o from event_orders where mall_token = p_token; if o.id is null then return jsonb_build_object('ok', false); end if;
  select * into c from event_campaigns where id = o.campaign_id;
  return jsonb_build_object('ok', true, 'title', c.title, 'store', o.store_name, 'cart_at', o.mall_cart_at, 'order_at', o.mall_order_at,
    'items', coalesce((select jsonb_agg(jsonb_build_object('product_no', i.mall_product_no, 'variants_code', i.mall_variant, 'quantity', (o.lines ->> i.id::text)::int, 'name', i.name) order by i.sort)
             from event_items i where i.campaign_id = c.id and o.lines ? i.id::text and i.mall_product_no is not null and i.mall_variant is not null), '[]'::jsonb),
    'missing', coalesce((select jsonb_agg(jsonb_build_object('name', i.name, 'quantity', (o.lines ->> i.id::text)::int) order by i.sort)
             from event_items i where i.campaign_id = c.id and o.lines ? i.id::text and (i.mall_product_no is null or i.mall_variant is null)), '[]'::jsonb));
end $function$;

-- 고래몰 스크립트가 남기는 신호: 장바구니에 담음 / 주문까지 마침(주문번호)
create or replace function public.event_mall_mark(p_token text, p_step text, p_ref text) returns text
language plpgsql security definer set search_path to 'public' as $function$
begin
  if p_token is null or p_token !~ '^[a-f0-9]{36}$' then return 'invalid'; end if;
  if p_step = 'cart' then update event_orders set mall_cart_at = now() where mall_token = p_token;
  elsif p_step = 'order' then
    if p_ref is not null and p_ref !~ '^[0-9]{8}-[0-9]{7}$' then return 'invalid'; end if;
    update event_orders set mall_order_at = now(), mall_order_id = coalesce(p_ref, mall_order_id), mall_cart_at = coalesce(mall_cart_at, now()) where mall_token = p_token;
  else return 'invalid'; end if;
  return case when found then 'ok' else 'not_found' end;
end $function$;

-- 본사 화면: 매장별 초도·예상, 고래몰 담기·주문 상태, 품목별 고래몰 연결
create or replace function public.event_hq_v2(p_slug text, p_token text) returns jsonb
language sql stable security definer set search_path to '' as $function$
  select case when c.hq_token = p_token then jsonb_build_object('ok', true, 'qty_mode', c.qty_mode, 'mall_order', c.mall_order,
    'items', coalesce((select jsonb_agg(jsonb_build_object('id', i.id, 'name', i.name, 'mall_product_no', i.mall_product_no, 'mall_variant', i.mall_variant,
                 'mall_name', (select m.name from public.gw_mall_products m where m.product_no = i.mall_product_no limit 1)) order by i.sort) from public.event_items i where i.campaign_id = c.id), '[]'::jsonb),
    'orders', coalesce((select jsonb_agg(x order by x->>'store') from (
       select distinct on (o.store_name) jsonb_build_object('store', o.store_name, 'name', o.contact_name, 'tail', o.phone_tail, 'lines', o.lines, 'est', coalesce(o.lines_est,'{}'::jsonb),
              'qty', o.total_qty, 'amt', o.total_amount, 'at', o.created_at, 'opinion', o.owner_opinion,
              'cart_at', o.mall_cart_at, 'order_at', o.mall_order_at, 'order_id', o.mall_order_id,
              'sends', count(*) over (partition by o.store_name), 'first_at', min(o.created_at) over (partition by o.store_name)) as x
       from public.event_orders o where o.campaign_id = c.id and o.contact_name not like '테스트%' order by o.store_name, o.created_at desc, o.id desc) s), '[]'::jsonb))
  else jsonb_build_object('ok', false) end
  from public.event_campaigns c where c.slug = p_slug;
$function$;

-- 본사: 행사 설정(칸 두 개·고래몰 담기)과 품목별 고래몰 상품 연결
create or replace function public.event_mall_setup(p_slug text, p_token text, p jsonb) returns jsonb
language plpgsql security definer set search_path to 'public' as $function$
declare c event_campaigns; it jsonb; v_no int; v_var text; n int := 0;
begin
  select * into c from event_campaigns where slug = p_slug; if c.id is null or c.hq_token is distinct from p_token then return jsonb_build_object('ok', false); end if;
  update event_campaigns set qty_mode = case when p->>'qty_mode' in ('one','two') then p->>'qty_mode' else qty_mode end,
                             mall_order = coalesce((p->>'mall_order')::boolean, mall_order) where id = c.id;
  for it in select * from jsonb_array_elements(coalesce(p->'items','[]'::jsonb)) loop
    v_no := nullif(it->>'product_no','')::int;
    v_var := nullif(it->>'variant','');
    if v_no is not null and v_var is null then select m.code || '000A' into v_var from gw_mall_products m where m.product_no = v_no limit 1; end if;
    if v_var is not null and v_var !~ '^P[0-9A-Z]{11}$' then continue; end if;
    update event_items set mall_product_no = v_no, mall_variant = case when v_no is null then null else v_var end where id = (it->>'id')::uuid and campaign_id = c.id;
    n := n + 1;
  end loop;
  return jsonb_build_object('ok', true, 'items', n);
end $function$;

create or replace function public.event_mall_search(p_slug text, p_token text, p_q text) returns jsonb
language sql stable security definer set search_path to '' as $function$
  select case when exists (select 1 from public.event_campaigns c where c.slug = p_slug and c.hq_token = p_token) and char_length(coalesce(trim(p_q),'')) >= 1
  then coalesce((select jsonb_agg(jsonb_build_object('product_no', m.product_no, 'code', m.code, 'name', m.name, 'supplier', m.supplier)) from (
         select * from public.gw_mall_products m where m.name ilike '%' || replace(replace(trim(p_q),'%',''),'_','') || '%' order by length(m.name), m.product_no desc limit 20) m), '[]'::jsonb)
  else '[]'::jsonb end
$function$;

grant execute on function public.event_submit_v2(text,text,text,text,jsonb,jsonb,text), public.event_last_v2(text,text), public.event_mall_cart(text), public.event_mall_mark(text,text,text),
  public.event_hq_v2(text,text), public.event_mall_setup(text,text,jsonb), public.event_mall_search(text,text,text) to anon, authenticated;

-- ── 같은 날 뒤이어 바꾼 것(운영 DB에 적용됨) ──
-- 1) event_mall_verify: gw_mall_products 에 item_code, has_option, min_qty, soldout, live_name, live_state(ok/option/soldout/gone), checked_at
--    event_orders.mall_fail(jsonb). event_mall_mark 에 'fail' 단계(실패 이유 목록) 추가, 'cart' 때 mall_fail 비움.
-- 2) 고래몰 실제 화면 2,352개 전수 확인 결과를 gw_mall_products 에 반영(2026-12-14): ok 1016 / soldout 279 / option 32 / gone 1025,
--    품목코드가 000A 가 아닌 7개는 실제 코드로, 이름 바뀐 46개는 live_name 에.
-- 3) event_get: 품목의 mall 은 고래몰에서 지금 담을 수 있을 때만 true, mall_min(최소 수량) 추가.
--    event_mall_cart: 품절·판매중지·옵션 상품은 items 에서 빼고 missing 에 이유와 함께.
--    event_hq_v2: 품목별 mall_state/mall_min/live 이름, 주문별 fail.
--    event_mall_setup/automatch/search: live 품목코드 사용, 자동 연결은 live_state ok 만, 검색에 상태·최소 수량.
--    gw_campaign_list: mall_order, qty_mode, mall_cart, mall_done.
-- 최종 정의는 운영 DB 함수가 기준(pg_get_functiondef).
