-- gw_39 (2026-12-19) 상품 사진·설명 "정리본" 표 gw_prod_assets
--  이유: 김익현 이사 지시 "모든 상품 사진을 달모어처럼 선명하게(흰 배경·병만) + 상세설명". 지금 사진은 상품 목록(catalog-photos, 최대 500px, 병이 20~30%만 차지)·
--        고래몰 대표 사진(200~500px)뿐이라 창에 키우면 뿌옇다. 제조사·수입사 공식 원본을 받아 정리한 사진(gw-photos/h/prod/…)과 설명을 이 표에 두고,
--        사진·설명을 찾는 함수 3개가 이 표를 먼저 본다. 사진마다 출처(img_src)·설명 출처(desc_src)를 남긴다.
--  key: 상품 코드(catalog_items.code, 대문자) 또는 'n:'||gw_prod_norm(이름) (상품 목록에 없는 행사 상품용)
--  읽기는 함수(security definer)로만. 표 직접 접근 권한 없음.
-- 되돌리기: gw_38의 event_item_info, gw_37의 gw_prod_info, gw_35 이전 gw_prod_photos 정의 재실행 후 drop table gw_prod_assets (사람 확인)
create table if not exists public.gw_prod_assets (
  key text primary key,
  name text not null,
  img_url text, img_w int, img_h int, img_src text, img_note text,
  summary text, "desc" text, spec jsonb, desc_src text,
  updated_at timestamptz not null default now(), updated_by text
);
create index if not exists gw_prod_assets_name_idx on public.gw_prod_assets (name);
alter table public.gw_prod_assets enable row level security;
revoke all on public.gw_prod_assets from anon, authenticated, public;

-- 상품 코드 → 또는 이름 → 정리본 1건
create or replace function public.gw_prod_asset(p_code text default null, p_name text default null) returns public.gw_prod_assets
language sql stable security definer set search_path to 'public', 'extensions' as $f$
  select a.* from public.gw_prod_assets a
  where (coalesce(p_code,'')<>'' and a.key = upper(p_code))
     or (coalesce(p_name,'')<>'' and (a.key = 'n:'||gw_prod_norm(p_name) or a.name = p_name))
  order by (a.key = upper(coalesce(p_code,''))) desc, (a.name = p_name) desc, a.updated_at desc limit 1
$f$;
revoke execute on function public.gw_prod_asset(text,text) from anon, public;

-- 상품 코드별 정리본 사진 주소(본사 화면 상품 목록 썸네일용)
create or replace function public.gw_prod_asset_map() returns jsonb
language sql stable security definer set search_path to 'public' as $f$
  select coalesce(jsonb_object_agg(key, img_url), '{}'::jsonb) from public.gw_prod_assets where img_url is not null and key not like 'n:%'
$f$;
revoke execute on function public.gw_prod_asset_map() from anon, public;
grant execute on function public.gw_prod_asset_map() to authenticated;

-- gw_prod_photos: 정리본이 있으면 url 로 준다(없으면 전처럼 file)
create or replace function public.gw_prod_photos(p_names text[]) returns jsonb
language sql stable security definer set search_path to 'public', 'storage', 'extensions' as $function$
  with q as (select distinct n, gw_prod_norm(n) k, regexp_replace(gw_prod_norm(n),'\D','','g') d from unnest(coalesce(p_names,'{}'::text[])) n where coalesce(trim(n),'')<>'' limit 200),
  ph as (select regexp_replace(regexp_replace(o.name,'\.[A-Za-z]+$',''),'_back$','') code, min(o.name) f
         from storage.objects o where o.bucket_id='catalog-photos' group by 1),
  it as (select i.code, i.name_ko, gw_prod_norm(i.name_ko) k, regexp_replace(gw_prod_norm(i.name_ko),'\D','','g') d, ph.f, gw_is_fake_item(i.source) fake
         from catalog_items i join ph on ph.code=i.code
         where coalesce(i.status,'active')<>'hidden'),
  best as (
    select q.n, x.code, x.name_ko, x.f, x.sc from q
    cross join lateral (
      select it.code, it.name_ko, it.f,
        case when upper(q.n)=it.code then 2 when it.k=q.k then 1.5 when q.k<>'' and (it.k like q.k||'%' or q.k like it.k||'%') then 1.2 else similarity(it.k,q.k) end sc
      from it where (upper(q.n)=it.code) or (q.k<>'' and ((it.d=q.d and (it.k=q.k or it.k like q.k||'%' or q.k like it.k||'%' or it.k % q.k)) or (q.d='' and it.k like q.k||'%')))
      order by 4 desc, it.fake, length(it.k), it.code limit 1) x
    where x.sc>=0.5),
  asset as (select q.n, a.img_url, a.name an, a.key from q cross join lateral (select * from public.gw_prod_asset(null, q.n)) a where a.img_url is not null),
  asset_code as (select b.n, a.img_url from best b join public.gw_prod_assets a on a.key=b.code and a.img_url is not null)
  select coalesce(jsonb_agg(jsonb_build_object('n',n,'code',code,'name',name,'file',f,'url',url)),'[]'::jsonb) from (
    select q.n, b.code, coalesce(a.an, b.name_ko) name, b.f, coalesce(a.img_url, ac.img_url) url
    from q left join best b on b.n=q.n left join asset a on a.n=q.n left join asset_code ac on ac.n=q.n
    where b.n is not null or a.n is not null) z
$function$;

-- gw_prod_info: 결과 위에 정리본(사진·설명)을 덧씌운다. 정리본만 있어도 답한다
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
  mm as (select m.*, gw_prod_norm(m.name) k, regexp_replace(gw_prod_norm(m.name),'\D','','g') d from gw_mall_products m
         where not exists (select 1 from cat) and (m.m_summary is not null or m.m_desc is not null
            or (m.m_spec is not null and m.m_spec<>'{}'::jsonb) or (m.m_imgs is not null and jsonb_array_length(m.m_imgs)>0))),
  mbest as (
    select mm.*, case when mm.k=q.k then 1.5 when q.k<>'' and (mm.k like q.k||'%' or q.k like mm.k||'%') then 1.2 else similarity(mm.k,q.k) end sc
    from mm, q
    where q.k<>'' and ((mm.d=q.d and (mm.k=q.k or mm.k like q.k||'%' or q.k like mm.k||'%' or mm.k % q.k)) or (q.d='' and mm.k like q.k||'%'))
    order by sc desc, (mm.live_state='ok') desc, length(mm.k), mm.product_no desc limit 1),
  base as (select coalesce((select j from cat),
    (select jsonb_build_object('code',null,'name',name,'summary',m_summary,'desc',m_desc,'spec',m_spec,'imgs',m_imgs,'dimgs',null,'pno',product_no,'at',m_at,'src','mall','state',live_state)
       from mbest where sc>=0.5)) j),
  a as (select * from public.gw_prod_asset(p_code, p_name))
  select case
    when (select key from a) is null then coalesce((select j from base), 'null'::jsonb)
    else coalesce((select j from base), '{}'::jsonb) || jsonb_strip_nulls(jsonb_build_object(
           'asset', true, 'name', coalesce((select j->>'name' from base), (select name from a)),
           'img', (select img_url from a), 'img_src', (select img_src from a),
           'summary', (select summary from a), 'desc', (select "desc" from a), 'spec', (select spec from a), 'desc_src', (select desc_src from a)))
  end
$f$;
revoke execute on function public.gw_prod_info(text,text) from anon, public;
grant execute on function public.gw_prod_info(text,text) to authenticated;

-- event_item_info: 정리본 사진을 맨 먼저 쓴다
create or replace function public.event_item_info(p_slug text, p_item uuid) returns jsonb
language plpgsql stable security definer set search_path to 'public', 'extensions' as $f$
declare
  r record; m record; a public.gw_prod_assets; pi jsonb; ph jsonb; img text; img_src text;
begin
  select ei.id, ei.name, ei.img, ei.mall_product_no into r
    from event_items ei join event_campaigns c on c.id = ei.campaign_id
   where c.slug = p_slug and c.hidden_at is null and ei.id = p_item;
  if not found then return null; end if;
  a := gw_prod_asset(null, r.name);
  if a.img_url is not null then img := a.img_url; img_src := a.img_src;
  elsif coalesce(r.img, '') ~ '^https://' then img := r.img;
  else
    ph := gw_prod_photos(array[r.name]);
    if jsonb_typeof(ph) = 'array' and jsonb_array_length(ph) > 0 then
      if coalesce(ph->0->>'url','') <> '' then img := ph->0->>'url';
      elsif coalesce(ph->0->>'file', '') <> '' then
        img := 'https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/catalog-photos/' || replace(ph->0->>'file', ' ', '%20');
      end if;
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
  if a.key is not null then
    pi := coalesce(pi, '{}'::jsonb) || jsonb_strip_nulls(jsonb_build_object('summary', a.summary, 'desc', a."desc", 'spec', a.spec, 'desc_src', a.desc_src, 'asset', true,
            'name', coalesce(pi->>'name', a.name)));
  end if;
  if img is null and pi is not null and jsonb_typeof(pi->'imgs') = 'array' then
    select x into img from jsonb_array_elements_text(pi->'imgs') x
     where x ~ '^https://(www\.)?whalebeermall\.com/(web|file)/' limit 1;
  end if;
  return jsonb_build_object('name', r.name, 'img', img, 'img_src', img_src,
    'info', case when pi is null then null else jsonb_build_object('name', pi->>'name', 'summary', pi->'summary', 'desc', pi->'desc',
             'spec', (select jsonb_object_agg(k, v) from jsonb_each(case when jsonb_typeof(pi->'spec') = 'object' then pi->'spec' else '{}'::jsonb end) e(k, v)
                      where k !~ '판매가|할인가|적립|배송|수량|구매|가격|쿠폰|상품명|소비자가|공급가'),
             'pno', pi->'pno', 'src', coalesce(pi->>'src', 'catalog'), 'desc_src', pi->'desc_src', 'abv', pi->'abv', 'ml', pi->'ml',
             'origin', pi->'origin', 'maker', pi->'maker') end);
end $f$;
revoke execute on function public.event_item_info(text, uuid) from public;
grant execute on function public.event_item_info(text, uuid) to anon, authenticated;
notify pgrst, 'reload schema';
