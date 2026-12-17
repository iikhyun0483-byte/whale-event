-- gw_32 (2026-12-17) 김익현 이사 지시
--  1) "나간 사람 삭제하기 버튼이 왜 없는지" → 계정을 완전히 지우지 않고 목록에서 숨기는 '지우기'(되살리기 가능)
--     완전 삭제(auth.users DELETE)를 하지 않는 이유:
--       - 할 일·기록·게시판·전체 기록(gw_audit) 등은 사람을 이름 글자(who/owner/created_by)로 남긴다. 외래키가 없어서
--         계정을 지워도 기록은 남지만, "그 이름이 누구 계정이었는지" 대조할 곳(gw_hq_accounts·auth.users)이 사라진다.
--       - 같은 아이디로 다른 사람이 다시 가입하면 예전 기록과 새 사람이 섞인다(아이디 재사용 막기).
--       - HARNESS.md 4장: DELETE 금지(사람 확인 필요). 숨김은 되돌릴 수 있다.
--     규칙: 관리자만 · 먼저 '사용 멈추기'가 된 계정만 · 관리자 계정은 못 숨김 · 숨기면 직원 명단(gw_members)에서도 빠져
--           담당자 고르기 등에 안 나온다 · 되살리면 '사용 멈춤' 상태로 목록에 돌아오고 직원 명단에도 돌아온다.
--  2) 상품 사진 공통: 상품 이름(또는 상품 코드)으로 상품 사진(catalog-photos)을 찾는 gw_prod_photos.
--
-- 되돌리기:
--   drop function if exists public.gw_user_hide(text,boolean); drop function if exists public.gw_prod_photos(text[]);
--   drop function if exists public.gw_prod_norm(text);
--   alter table public.gw_hq_accounts drop column if exists hidden_at, drop column if exists hidden_by;
--   gw_users_list 는 gw_19_user_accounts_20261215.sql 의 정의로 다시 만든다.

alter table public.gw_hq_accounts add column if not exists hidden_at timestamptz, add column if not exists hidden_by text;

create or replace function public.gw_users_list() returns jsonb language plpgsql security definer set search_path to 'public', 'auth' as $f$
begin
  if not gw_is_admin() then raise exception '관리자만 볼 수 있어요'; end if;
  return coalesce((select jsonb_agg(x order by x->>'sortkey') from (
    select jsonb_build_object(
      'email',a.email,
      'id',case when a.email like '%@goraeware.kr' then split_part(a.email,'@',1) else a.email end,
      'member',coalesce(a.member,''),'title',coalesce((select m.role from gw_members m where m.name=a.member limit 1),''),
      'role',a.role,'active',a.active,'invited_by',a.invited_by,'invited_at',a.invited_at,'created_at',a.created_at,
      'off_at',a.off_at,'off_by',a.off_by,'first_login_at',a.first_login_at,'last_seen_at',a.last_seen_at,
      'hidden',a.hidden_at is not null,'hidden_at',a.hidden_at,'hidden_by',a.hidden_by,
      'last_sign_in_at',u.last_sign_in_at,'has_password',coalesce(u.encrypted_password,'')<>'',
      'sortkey',(case when a.hidden_at is not null then '2' when a.active then '0' else '1' end)||(case a.role when 'admin' then '0' else '1' end)||coalesce(a.member,a.email)) x
    from gw_hq_accounts a left join auth.users u on lower(u.email)=lower(a.email)) s),'[]'::jsonb);
end $f$;

create or replace function public.gw_user_hide(p_email text, p_hide boolean default true) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare a gw_hq_accounts; me text := gw_me_email(); who text;
begin
  if not gw_is_admin() then raise exception '관리자만 할 수 있어요'; end if;
  select * into a from gw_hq_accounts where lower(email)=lower(p_email);
  if a.email is null then raise exception '그런 계정이 없어요'; end if;
  select member into who from gw_hq_accounts where lower(email)=me;
  if coalesce(p_hide,true) then
    if a.role='admin' or lower(a.email)=me then raise exception '관리자 계정은 지울 수 없어요'; end if;
    if a.active then raise exception '먼저 사용을 멈춰 주세요'; end if;
    if a.hidden_at is not null then return jsonb_build_object('ok',true,'already',true); end if;
    update gw_hq_accounts set hidden_at=now(), hidden_by=coalesce(who,me) where email=a.email;
    if a.member is not null and a.member<>'' and not exists(select 1 from gw_hq_accounts x where x.member=a.member and x.email<>a.email and x.hidden_at is null) then
      update gw_members set active=false where name=a.member;
    end if;
    insert into gw_log(who,action,detail) values(coalesce(who,me),'사용자 목록에서 지움',coalesce(nullif(a.member,''),a.email)||' (기록은 그대로, 되살릴 수 있음)');
  else
    if a.hidden_at is null then return jsonb_build_object('ok',true,'already',true); end if;
    update gw_hq_accounts set hidden_at=null, hidden_by=null where email=a.email;
    if a.member is not null and a.member<>'' then update gw_members set active=true where name=a.member; end if;
    insert into gw_log(who,action,detail) values(coalesce(who,me),'사용자 되살림',coalesce(nullif(a.member,''),a.email)||' (사용 멈춤 상태로 돌아옴)');
  end if;
  return jsonb_build_object('ok',true);
end $f$;

-- 상품 이름 비교용: 소문자, 쉐→셰·쇼→소(수입사마다 표기가 달라서), 괄호 안·용량(700ml)·케이스/캐스크/병/캔·묶음 표시(*24EA)·기호 빼기
create or replace function public.gw_prod_norm(s text) returns text language sql immutable set search_path to 'public' as $f$
  select regexp_replace(regexp_replace(regexp_replace(regexp_replace(regexp_replace(regexp_replace(translate(lower(coalesce(s,'')),'쉐쇼','셰소'),
    '\([^)]*\)|\[[^\]]*\]','','g'),
    '^\s*(\d{2}|cf)\s*-\s*','','g'),
    '\*\s*\d+\s*(ea|개입|개|병|캔)?','','g'),
    '\d+(\.\d+)?\s*(ml|l|cl|리터)','','g'),
    '메탈케이스|케이스|캐스크|cask|(^|\s)\(w\)|병|캔','','g'),
    '[^0-9a-z가-힣]','','g')
$f$;

-- 이름(또는 상품 코드) 여러 개 → 상품 사진 파일. 숫자(12년·15년)가 다르면 다른 상품으로 본다(찾는 이름에 숫자가 없고 앞부분이 같을 때만 예외). 닮은 정도 0.5 미만이면 사진 없음
create or replace function public.gw_prod_photos(p_names text[]) returns jsonb language sql stable security definer set search_path to 'public', 'storage', 'extensions' as $f$
  with q as (select distinct n, gw_prod_norm(n) k, regexp_replace(gw_prod_norm(n),'\D','','g') d from unnest(coalesce(p_names,'{}'::text[])) n where coalesce(trim(n),'')<>'' limit 200),
  ph as (select regexp_replace(regexp_replace(o.name,'\.[A-Za-z]+$',''),'_back$','') code, min(o.name) f
         from storage.objects o where o.bucket_id='catalog-photos' group by 1),
  -- 상품 목록의 '가상(시험용)' 상품도 사진은 실제 병 사진이라 쓴다. 같은 점수면 실제 상품을 먼저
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
    where x.sc>=0.5)
  select coalesce(jsonb_agg(jsonb_build_object('n',n,'code',code,'name',name_ko,'file',f)),'[]'::jsonb) from best
$f$;

revoke execute on function public.gw_user_hide(text,boolean), public.gw_prod_photos(text[]), public.gw_users_list() from anon, public;
grant execute on function public.gw_user_hide(text,boolean), public.gw_prod_photos(text[]), public.gw_users_list() to authenticated;
notify pgrst, 'reload schema';
