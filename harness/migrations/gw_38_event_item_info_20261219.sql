-- gw_38 (2026-12-19) 점주 주문 화면(collect.html)에서도 상품을 누르면 사진·정보가 나오게
--  이유: 본사 화면은 gw_prod_info(로그인 필요)로 사진·설명을 보여 주지만, 점주 주문 화면은 로그인 없이 열려서
--        행사 파일에 사진이 붙은 상품(caaf8 11개)만 작은 사진이 보이고 나머지는 사진·설명이 없었다(12월 행사 37개, 화요 8개 등).
--  · event_item_info(행사 주소, 상품 id): 그 행사에 실제로 있는 상품 1개만 답한다(상품 목록 전체를 훑을 수 없게).
--    사진 순서: 행사 파일 사진 → 상품 목록 사진(catalog-photos) → 고래몰 대표 사진
--    정보 순서: 그 상품에 연결된 고래몰 번호의 상세 → gw_prod_info(이름으로 찾기)
--  · 숨긴 행사는 답하지 않는다. 고래몰 상세 원문은 회원 전용이라 요약·설명·사양·사진 주소만 돌려준다(가격 칸은 화면에서 거름).
-- 되돌리기: drop function public.event_item_info(text, uuid);  (사람 확인 필요)
create or replace function public.event_item_info(p_slug text, p_item uuid) returns jsonb
language plpgsql stable security definer set search_path to 'public', 'extensions' as $f$
declare
  r record; m record; pi jsonb; ph jsonb; img text;
begin
  select ei.id, ei.name, ei.img, ei.mall_product_no into r
    from event_items ei join event_campaigns c on c.id = ei.campaign_id
   where c.slug = p_slug and c.hidden_at is null and ei.id = p_item;
  if not found then return null; end if;

  if coalesce(r.img, '') ~ '^https://' then img := r.img;
  else
    ph := gw_prod_photos(array[r.name]);
    if jsonb_typeof(ph) = 'array' and jsonb_array_length(ph) > 0 and coalesce(ph->0->>'file', '') <> '' then
      img := 'https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/catalog-photos/' || replace(ph->0->>'file', ' ', '%20');
    end if;
  end if;

  if r.mall_product_no is not null then
    select * into m from gw_mall_products where product_no = r.mall_product_no;
    if found and (m.m_summary is not null or m.m_desc is not null or (m.m_spec is not null and m.m_spec <> '{}'::jsonb)
                  or (jsonb_typeof(m.m_imgs) = 'array' and jsonb_array_length(m.m_imgs) > 0)) then
      pi := jsonb_build_object('name', m.name, 'summary', m.m_summary, 'desc', m.m_desc, 'spec', m.m_spec, 'imgs', m.m_imgs,
                               'pno', m.product_no, 'src', 'mall', 'linked', true);
    end if;
  end if;
  if pi is null then
    pi := gw_prod_info(null, r.name);
    if pi = 'null'::jsonb then pi := null; end if;
  end if;

  if img is null and pi is not null and jsonb_typeof(pi->'imgs') = 'array' then
    select x into img from jsonb_array_elements_text(pi->'imgs') x
     where x ~ '^https://(www\.)?whalebeermall\.com/(web|file)/' limit 1;
  end if;

  return jsonb_build_object('name', r.name, 'img', img,
    'info', case when pi is null then null else jsonb_build_object('name', pi->>'name', 'summary', pi->'summary', 'desc', pi->'desc',
             'spec', (select jsonb_object_agg(k, v) from jsonb_each(case when jsonb_typeof(pi->'spec') = 'object' then pi->'spec' else '{}'::jsonb end) e(k, v)
                      where k !~ '판매가|할인가|적립|배송|수량|구매|가격|쿠폰|상품명|소비자가|공급가'),
             'pno', pi->'pno', 'src', coalesce(pi->>'src', 'catalog'), 'abv', pi->'abv', 'ml', pi->'ml',
             'origin', pi->'origin', 'maker', pi->'maker') end);
end $f$;
revoke execute on function public.event_item_info(text, uuid) from public;
grant execute on function public.event_item_info(text, uuid) to anon, authenticated;
notify pgrst, 'reload schema';
