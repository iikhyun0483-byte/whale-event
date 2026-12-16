-- 2026-12-16 주문 모으기 → 고래몰 장바구니: 다시 보내면 수량이 더해지던 문제 → 마지막에 보낸 수량으로 맞춘다
-- 1) 주문마다 "이 행사로 장바구니에 넣은 수량"을 기억(mall_carted: {"상품번호:옵션4자리": 수량})
-- 2) event_mall_cart 가 같은 행사·같은 매장의 직전 담기 수량(prev)을 돌려준다(주문까지 마친 건은 이미 장바구니에서 빠졌으므로 0)
-- 3) event_mall_mark('cart') 가 p_ref 로 받은 JSON 객체를 mall_carted 로 저장(예전 스크립트처럼 p_ref 가 비어 있으면 그대로)
alter table public.event_orders add column if not exists mall_carted jsonb;

create or replace function public.event_mall_cart(p_token text) returns jsonb
language plpgsql stable security definer set search_path to 'public' as $function$
declare o event_orders; c event_campaigns; po event_orders; v_prev jsonb := '{}'::jsonb;
begin
  if p_token is null or p_token !~ '^[a-f0-9]{36}$' then return jsonb_build_object('ok', false); end if;
  select * into o from event_orders where mall_token = p_token; if o.id is null then return jsonb_build_object('ok', false); end if;
  select * into c from event_campaigns where id = o.campaign_id;
  -- 같은 행사·같은 매장에서 가장 최근에 장바구니에 담은 주문(이번 주문 포함)
  select * into po from event_orders where campaign_id = o.campaign_id and store_name = o.store_name and mall_cart_at is not null
   order by mall_cart_at desc limit 1;
  if po.id is not null and po.mall_order_at is null then
    v_prev := coalesce(po.mall_carted,
      (select jsonb_object_agg(i.mall_product_no::text || ':' || right(i.mall_variant, 4), (po.lines ->> i.id::text)::int)
         from event_items i where i.campaign_id = c.id and po.lines ? i.id::text and i.mall_product_no is not null and i.mall_variant is not null),
      '{}'::jsonb);
  end if;
  return jsonb_build_object('ok', true, 'title', c.title, 'label', c.intro->'labels'->>'init', 'store', o.store_name, 'cart_at', o.mall_cart_at, 'order_at', o.mall_order_at,
    'prev', v_prev,
    -- 이번에 0개로 뺀 품목(전에 담았던 것) → 스크립트가 장바구니의 행사 몫을 뺀다
    'zero', coalesce((select jsonb_agg(jsonb_build_object('product_no', i.mall_product_no, 'variants_code', i.mall_variant, 'quantity', 0, 'name', i.name) order by i.sort)
             from event_items i where i.campaign_id = c.id and i.mall_product_no is not null and i.mall_variant is not null
               and coalesce((o.lines ->> i.id::text)::int, 0) = 0 and v_prev ? (i.mall_product_no::text || ':' || right(i.mall_variant, 4))), '[]'::jsonb),
    'items', coalesce((select jsonb_agg(jsonb_build_object('product_no', i.mall_product_no, 'variants_code', i.mall_variant, 'quantity', (o.lines ->> i.id::text)::int, 'name', i.name) order by i.sort)
             from event_items i left join gw_mall_products m on m.product_no = i.mall_product_no
             where i.campaign_id = c.id and o.lines ? i.id::text and i.mall_product_no is not null and i.mall_variant is not null and coalesce(m.live_state,'ok') = 'ok'), '[]'::jsonb),
    'missing', coalesce((select jsonb_agg(jsonb_build_object('name', i.name || case m.live_state when 'soldout' then ' (고래몰 품절)' when 'gone' then ' (고래몰 판매 중지)' when 'option' then ' (옵션 선택 필요)' else '' end, 'quantity', (o.lines ->> i.id::text)::int) order by i.sort)
             from event_items i left join gw_mall_products m on m.product_no = i.mall_product_no
             where i.campaign_id = c.id and o.lines ? i.id::text and (i.mall_product_no is null or i.mall_variant is null or coalesce(m.live_state,'ok') <> 'ok')), '[]'::jsonb));
end $function$;

create or replace function public.event_mall_mark(p_token text, p_step text, p_ref text) returns text
language plpgsql security definer set search_path to 'public' as $function$
declare v jsonb;
begin
  if p_token is null or p_token !~ '^[a-f0-9]{36}$' then return 'invalid'; end if;
  if p_step = 'cart' then
    if p_ref is not null and char_length(p_ref) <= 4000 then
      begin v := p_ref::jsonb; exception when others then v := null; end;
      if v is not null and jsonb_typeof(v) <> 'object' then v := null; end if;
    end if;
    update event_orders set mall_cart_at = now(), mall_fail = null, mall_carted = coalesce(v, mall_carted) where mall_token = p_token;
  elsif p_step = 'fail' then
    if p_ref is null or char_length(p_ref) > 2000 then return 'invalid'; end if;
    update event_orders set mall_fail = to_jsonb(string_to_array(left(p_ref,2000), '|')) where mall_token = p_token;
  elsif p_step = 'order' then
    if p_ref is not null and p_ref !~ '^[0-9]{8}-[0-9]{7}$' then return 'invalid'; end if;
    update event_orders set mall_order_at = now(), mall_order_id = coalesce(p_ref, mall_order_id), mall_cart_at = coalesce(mall_cart_at, now()) where mall_token = p_token;
  else return 'invalid'; end if;
  return case when found then 'ok' else 'not_found' end;
end $function$;
