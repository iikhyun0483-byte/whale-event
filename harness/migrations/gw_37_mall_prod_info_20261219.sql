-- gw_37 (2026-12-19) 상품을 누르면 고래몰 상품 정보(사진·사양·설명)도 나오게
--  이유: gw_prod_info 는 상품 목록(catalog_items)만 찾았다. 주문 모으기·행사 상품 중 상품 목록에 없는 것(예: 화요 3종 선물세트 = 고래몰 9914)은
--        고래몰 연결은 보이는데 사진·설명은 "못 찾았어요"로 나왔다(김익현 이사 화면, 12-19).
--  · gw_mall_products 에 고래몰 상세에서 가져온 m_summary·m_desc·m_spec·m_imgs 칸 추가(12-17 수집분 1,329개를 채움, 데이터는 SQL 밖에서 넣음)
--  · gw_prod_info: 상품 목록에서 정보가 있는 상품을 못 찾으면 고래몰 상품에서 같은 방식(이름 정규화·숫자 일치)으로 찾는다. 판매중(ok) 우선
-- 되돌리기: gw_35 의 gw_prod_info 정의를 다시 실행. 칸은 남겨도 무해.
alter table public.gw_mall_products add column if not exists m_summary text, add column if not exists m_desc text,
  add column if not exists m_spec jsonb, add column if not exists m_imgs jsonb, add column if not exists m_at timestamptz;

create or replace function public.gw_prod_info(p_code text default null, p_name text default null) returns jsonb
language sql stable security definer set search_path to 'public', 'extensions' as $f$
  with q as (select upper(coalesce(p_code,'')) c, gw_prod_norm(p_name) k, regexp_replace(gw_prod_norm(p_name),'\D','','g') d),
  it as (select i.*, gw_prod_norm(i.name_ko) k, regexp_replace(gw_prod_norm(i.name_ko),'\D','','g') d, gw_is_fake_item(i.source) fake,
           (i.mall_desc is not null or i.mall_summary is not null or i.mall_desc_imgs is not null
            or (i.mall_spec is not null and i.mall_spec<>'{}'::jsonb) or (i.mall_imgs is not null and jsonb_array_length(i.mall_imgs)>0)) has_info
         from catalog_items i where coalesce(i.status,'active')<>'hidden' or i.code=(select c from q)),
  best as (
    select it.*, case when it.code=q.c then 3 when it.k=q.k then 1.5 when q.k<>'' and (it.k like q.k||'%' or q.k like it.k||'%') then 1.2 else similarity(it.k,q.k) end sc
    from it, q
    where it.code=q.c or (q.c='' and q.k<>'' and ((it.d=q.d and (it.k=q.k or it.k like q.k||'%' or q.k like it.k||'%' or it.k % q.k)) or (q.d='' and it.k like q.k||'%')))
    order by sc desc, not it.has_info, it.fake, length(it.k), it.code limit 1),
  cat as (select jsonb_build_object('code',code,'name',name_ko,'summary',mall_summary,'desc',mall_desc,'spec',mall_spec,
    'imgs',mall_imgs,'dimgs',mall_desc_imgs,'pno',mall_product_no,'at',mall_desc_at,'abv',abv,'ml',volume_ml,'origin',origin,'maker',maker,'style',style) j
    from best where sc>=0.5 and has_info),
  -- 상품 목록에 정보가 없으면 고래몰 상품에서 찾는다(이름만으로)
  mm as (select m.*, gw_prod_norm(m.name) k, regexp_replace(gw_prod_norm(m.name),'\D','','g') d from gw_mall_products m
         where not exists (select 1 from cat) and (m.m_summary is not null or m.m_desc is not null
            or (m.m_spec is not null and m.m_spec<>'{}'::jsonb) or (m.m_imgs is not null and jsonb_array_length(m.m_imgs)>0))),
  mbest as (
    select mm.*, case when mm.k=q.k then 1.5 when q.k<>'' and (mm.k like q.k||'%' or q.k like mm.k||'%') then 1.2 else similarity(mm.k,q.k) end sc
    from mm, q
    where q.k<>'' and ((mm.d=q.d and (mm.k=q.k or mm.k like q.k||'%' or q.k like mm.k||'%' or mm.k % q.k)) or (q.d='' and mm.k like q.k||'%'))
    order by sc desc, (mm.live_state='ok') desc, length(mm.k), mm.product_no desc limit 1)
  select coalesce((select j from cat),
    (select jsonb_build_object('code',null,'name',name,'summary',m_summary,'desc',m_desc,'spec',m_spec,'imgs',m_imgs,'dimgs',null,'pno',product_no,'at',m_at,'src','mall','state',live_state)
       from mbest where sc>=0.5),
    'null'::jsonb)
$f$;
revoke execute on function public.gw_prod_info(text,text) from anon, public;
grant execute on function public.gw_prod_info(text,text) to authenticated;
notify pgrst, 'reload schema';
