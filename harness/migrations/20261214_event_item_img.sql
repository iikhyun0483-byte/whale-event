-- 행사 상품 사진(img)·광선비(ad) 받기, 안내(period) 60자 넘으면 잘라서 저장(제약 60자와 맞춤)
alter table public.event_items add column if not exists img text;

CREATE OR REPLACE FUNCTION public.gw_create_campaign(p jsonb)
 RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path TO 'public'
AS $function$
declare v_id uuid; v_slug text; v_tok text; it jsonb; n int:=0; v_stores jsonb; v_img text;
begin
  if not gw_hq_ok() then raise exception '본사 로그인이 필요해요'; end if;
  if coalesce(trim(p->>'title'),'')='' then raise exception '제목을 입력하세요'; end if;
  if jsonb_array_length(coalesce(p->'items','[]'::jsonb))<1 or jsonb_array_length(p->'items')>80 then raise exception '상품은 1~80개로 입력하세요'; end if;
  v_stores := coalesce(nullif(p->'stores','[]'::jsonb),(select stores from event_campaigns where slug='dec-2026'));
  v_slug := 'gw-'||to_char(now(),'YYMMDD')||'-'||substr(md5(random()::text),1,5);
  v_tok := substr(md5(random()::text||clock_timestamp()::text),1,24);
  insert into event_campaigns(slug,title,period,deadline,hq_token,is_open,stores) values(v_slug,left(trim(p->>'title'),60),coalesce(left(trim(p->>'period'),60),''),gw_date(p->>'deadline'),v_tok,true,v_stores) returning id into v_id;
  for it in select * from jsonb_array_elements(p->'items') loop
    if coalesce(trim(it->>'name'),'')='' then raise exception '상품명이 빈 줄이 있습니다'; end if;
    n:=n+1;
    v_img := it->>'img';
    if v_img is not null and v_img !~ '^https://jvzegpgnuolevutfgirt\.supabase\.co/storage/v1/object/public/gw-photos/h/ev/[A-Za-z0-9_./-]+$' then v_img := null; end if;
    insert into event_items(campaign_id,sort,name,volume_ml,pack_qty,unit_price,ad_fee,img)
    values(v_id,n,left(it->>'name',80),nullif(it->>'ml','')::int,nullif(it->>'pack','')::int,coalesce(nullif(it->>'price','')::int,0),coalesce(nullif(regexp_replace(coalesce(it->>'ad',''),'[^0-9]','','g'),'')::int,0),v_img);
  end loop;
  insert into gw_log(who,action,detail) values(left(p->>'who',30),'취합 만들기',(p->>'title')||' · 상품 '||n||'개');
  return jsonb_build_object('slug',v_slug,'token',v_tok);
end $function$;

CREATE OR REPLACE FUNCTION public.event_get(p_slug text)
 RETURNS jsonb LANGUAGE sql STABLE SECURITY DEFINER SET search_path TO ''
AS $function$
  select jsonb_build_object(
    'title', c.title, 'period', c.period, 'deadline', c.deadline, 'open', c.is_open, 'stores', c.stores,
    'qty_mode', c.qty_mode, 'mall_order', c.mall_order,
    'items', coalesce((select jsonb_agg(jsonb_build_object('id', i.id, 'name', i.name, 'ml', i.volume_ml, 'pack', i.pack_qty, 'price', i.unit_price, 'ad', i.ad_fee, 'img', i.img,
                                                           'mall', i.mall_product_no is not null and i.mall_variant is not null and coalesce(m.live_state,'ok') = 'ok',
                                                           'mall_min', case when m.min_qty > 1 then m.min_qty end) order by i.sort)
                       from public.event_items i left join public.gw_mall_products m on m.product_no = i.mall_product_no where i.campaign_id = c.id), '[]'::jsonb))
  from public.event_campaigns c where c.slug = p_slug;
$function$;
