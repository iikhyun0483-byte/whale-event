-- gw_35 (2026-12-19) gw_prod_info: 고래몰에서 가져온 사양(mall_spec)이나 대표 사진(mall_imgs)만 있는 상품도 돌려준다.
--  이유: 12-17 수집 결과, 고래몰 상세의 글 설명은 대부분 쇼카드 저장 안내 같은 공통 문구여서 빼고 넣었음(진짜 글 설명 33개).
--        사양(제품구분·특이사항 등) 354개, 대표 사진 304개는 있는데 예전 조건(글·요약·설명 사진 중 하나)이면 30개만 화면에 보였음.
-- 되돌리기: gw_33 의 gw_prod_info 정의를 다시 실행.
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
    order by sc desc, not it.has_info, it.fake, length(it.k), it.code limit 1)
  select coalesce((select jsonb_build_object('code',code,'name',name_ko,'summary',mall_summary,'desc',mall_desc,'spec',mall_spec,
    'imgs',mall_imgs,'dimgs',mall_desc_imgs,'pno',mall_product_no,'at',mall_desc_at,'abv',abv,'ml',volume_ml,'origin',origin,'maker',maker,'style',style)
    from best where sc>=0.5 and has_info),'null'::jsonb)
$f$;
revoke execute on function public.gw_prod_info(text,text) from anon, public;
grant execute on function public.gw_prod_info(text,text) to authenticated;
notify pgrst, 'reload schema';
