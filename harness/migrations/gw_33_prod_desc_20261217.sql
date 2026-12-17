-- gw_33 (2026-12-17) 김익현 이사 지시: "고주에에 있는 모든 상품에는 사진과 설명이 전부 붙어야 한다"
--  설명 출처 = 고래몰(whalebeermall.com) 상품 상세 페이지(이사님 로그인으로 읽음, 12-17). 지어낸 글 없음.
--  catalog_items 에 고래몰 설명 칸을 더하고, 이름이나 코드로 설명을 찾는 gw_prod_info 를 만든다.
--  채우기는 gw_prod_desc_put 으로 넣는다(관리자만). 고래몰은 회원 전용이라 수집 원본은 공개 저장소에 올리지 않는다.
--
-- 되돌리기:
--   drop function if exists public.gw_prod_info(text,text); drop function if exists public.gw_prod_desc_put(jsonb);
--   alter table public.catalog_items drop column if exists mall_product_no, drop column if exists mall_summary,
--     drop column if exists mall_desc, drop column if exists mall_spec, drop column if exists mall_imgs,
--     drop column if exists mall_desc_imgs, drop column if exists mall_desc_at;

alter table public.catalog_items
  add column if not exists mall_product_no text,
  add column if not exists mall_summary text,
  add column if not exists mall_desc text,
  add column if not exists mall_spec jsonb,
  add column if not exists mall_imgs jsonb,
  add column if not exists mall_desc_imgs jsonb,
  add column if not exists mall_desc_at timestamptz;

-- 코드가 있으면 그 상품, 없으면 이름으로 찾는다(gw_prod_photos 와 같은 규칙: 숫자 같아야 함, 닮은 정도 0.5 이상).
-- 실제 상품·설명 있는 상품을 먼저 고른다.
create or replace function public.gw_prod_info(p_code text default null, p_name text default null) returns jsonb
language sql stable security definer set search_path to 'public', 'extensions' as $f$
  with q as (select upper(coalesce(p_code,'')) c, gw_prod_norm(p_name) k, regexp_replace(gw_prod_norm(p_name),'\D','','g') d),
  it as (select i.*, gw_prod_norm(i.name_ko) k, regexp_replace(gw_prod_norm(i.name_ko),'\D','','g') d, gw_is_fake_item(i.source) fake
         from catalog_items i where coalesce(i.status,'active')<>'hidden' or i.code=(select c from q)),
  best as (
    select it.*, case when it.code=q.c then 3 when it.k=q.k then 1.5 when q.k<>'' and (it.k like q.k||'%' or q.k like it.k||'%') then 1.2 else similarity(it.k,q.k) end sc
    from it, q
    where it.code=q.c or (q.c='' and q.k<>'' and ((it.d=q.d and (it.k=q.k or it.k like q.k||'%' or q.k like it.k||'%' or it.k % q.k)) or (q.d='' and it.k like q.k||'%')))
    order by sc desc, (it.mall_desc is null and it.mall_summary is null), it.fake, length(it.k), it.code limit 1)
  select coalesce((select jsonb_build_object('code',code,'name',name_ko,'summary',mall_summary,'desc',mall_desc,'spec',mall_spec,
    'imgs',mall_imgs,'dimgs',mall_desc_imgs,'pno',mall_product_no,'at',mall_desc_at,'abv',abv,'ml',volume_ml,'origin',origin,'maker',maker,'style',style)
    from best where sc>=0.5 and (mall_desc is not null or mall_summary is not null or mall_desc_imgs is not null)),'null'::jsonb)
$f$;

-- 관리자만: [{code, pno, summary, desc, spec, imgs, dimgs}] 를 받아 catalog_items 에 넣는다. 빈 값은 덮어쓰지 않는다.
create or replace function public.gw_prod_desc_put(p_rows jsonb) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare r jsonb; n int := 0;
begin
  if not gw_is_admin() and current_user not in ('postgres','supabase_admin') then raise exception '관리자만 할 수 있어요'; end if;
  for r in select * from jsonb_array_elements(coalesce(p_rows,'[]'::jsonb)) loop
    update catalog_items set
      mall_product_no=coalesce(nullif(r->>'pno',''),mall_product_no),
      mall_summary=coalesce(nullif(r->>'summary',''),mall_summary),
      mall_desc=coalesce(nullif(r->>'desc',''),mall_desc),
      mall_spec=coalesce(case when jsonb_typeof(r->'spec')='object' and r->'spec'<>'{}'::jsonb then r->'spec' end,mall_spec),
      mall_imgs=coalesce(case when jsonb_typeof(r->'imgs')='array' and jsonb_array_length(r->'imgs')>0 then r->'imgs' end,mall_imgs),
      mall_desc_imgs=coalesce(case when jsonb_typeof(r->'dimgs')='array' and jsonb_array_length(r->'dimgs')>0 then r->'dimgs' end,mall_desc_imgs),
      mall_desc_at=now()
    where code=r->>'code';
    if found then n:=n+1; end if;
  end loop;
  insert into gw_log(who,action,detail) values(coalesce(gw_me_email(),current_user),'상품 설명 채움',n||'개 (고래몰 상세 페이지)');
  return jsonb_build_object('ok',true,'n',n);
end $f$;

revoke execute on function public.gw_prod_info(text,text), public.gw_prod_desc_put(jsonb) from anon, public;
grant execute on function public.gw_prod_info(text,text), public.gw_prod_desc_put(jsonb) to authenticated;
notify pgrst, 'reload schema';
