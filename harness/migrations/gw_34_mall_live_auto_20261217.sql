-- gw_34 (2026-12-17) 김익현 이사 지시: 고래몰 장바구니 — 고주에의 고래몰 상품 정보를 지금 고래몰 기준으로 맞추고, 앞으로 자동으로 다시 확인
--  배경: gw_mall_products.live_state 는 사람이 전수 확인할 때만 바뀌었다(12-16). 본사가 상품을 다시 진열하거나 새 번호로 등록해도 고주에는 몰랐다.
--  고래몰 상품 페이지는 회원 전용이라 서버(엣지함수)가 직접 볼 수 없다. 그래서 고래몰에 이미 들어 있는 gw-cart.js 가
--  로그인한 사람이 고래몰을 열었을 때 6시간에 한 번, 행사에 쓰는 상품 몇십 개만 조용히 읽어 상태를 알려 준다(읽기만, 담기 없음).
--  1) event_mall_watch(): 확인할 상품 번호(열린 행사에 연결된 것 + 판매 중지로 아는 것)와 다시 찾을 상품 이름(번호가 없거나 판매 중지인 행사 상품)
--  2) event_mall_live_report(rows, found): 읽은 결과를 gw_mall_products 에 넣고(새 번호면 추가),
--     번호가 없거나 판매 중지인 행사 상품은 이름이 똑같이 맞는 판매 중 상품이 딱 하나일 때만 새 번호로 다시 연결한다.
--     애매하면(후보 0개·2개 이상·옵션 여러 개) 건드리지 않고 gw_mall_relink_todo 에 남겨 본사 화면이 보여 준다.
--  같은 함수를 12-17 수동 수집(이사님 로그인, 1,315개+) 결과를 넣을 때도 쓴다.
--
-- 되돌리기: drop function if exists public.event_mall_watch(); drop function if exists public.event_mall_live_report(jsonb,jsonb);
--   drop table if exists public.gw_mall_relink_todo;  (gw_mall_products·event_items 에 바뀐 값은 gw_log '고래몰 상태 갱신'·'고래몰 다시 연결' 기록에 전·후가 있다)

create table if not exists public.gw_mall_relink_todo (
  item_id uuid primary key,
  campaign_id uuid,
  item_name text not null,
  old_product_no int,
  candidates jsonb not null default '[]'::jsonb,
  why text,
  at timestamptz not null default now()
);
alter table public.gw_mall_relink_todo enable row level security;
revoke all on public.gw_mall_relink_todo from anon, public;
grant select on public.gw_mall_relink_todo to authenticated;
drop policy if exists gw_mall_relink_todo_read on public.gw_mall_relink_todo;
create policy gw_mall_relink_todo_read on public.gw_mall_relink_todo for select to authenticated using (true);

-- 열린(숨기지 않은) 행사 기준. 점주 화면 스크립트가 부르므로 anon 실행 허용(돌려주는 것은 고래몰 상품 번호와 행사 상품 이름뿐)
create or replace function public.event_mall_watch() returns jsonb language sql stable security definer set search_path to 'public' as $f$
  with open_items as (
    select i.* from event_items i join event_campaigns c on c.id=i.campaign_id
    where c.hidden_at is null and i.name !~ '^\[(시험|안내서 예시|검수)\]'),
  chk as (
    select distinct i.mall_product_no pno from open_items i where i.mall_product_no is not null
    union select m.product_no from gw_mall_products m where m.live_state in ('soldout','option') and m.product_no is not null
      and exists(select 1 from open_items i where i.mall_product_no=m.product_no)),
  srch as (
    select distinct i.name from open_items i left join gw_mall_products m on m.product_no=i.mall_product_no
    where i.mall_product_no is null or m.live_state='gone' or m.product_no is null)
  select jsonb_build_object(
    'check', coalesce((select jsonb_agg(pno order by pno) from (select pno from chk limit 80) x),'[]'::jsonb),
    'search', coalesce((select jsonb_agg(name order by name) from (select name from srch limit 40) y),'[]'::jsonb),
    'every_hours', 6)
$f$;

-- rows : [{pno, code(P+7), name, state(ok|soldout|option|gone), items:[품목코드], has_option, min_qty}]
-- found: [{q(찾은 검색어), pno, code, name, state, items:[...]}]  (검색 결과, 상세까지 읽은 것만)
create or replace function public.event_mall_live_report(p_rows jsonb, p_found jsonb default '[]'::jsonb) returns jsonb
language plpgsql security definer set search_path to 'public', 'extensions' as $f$
declare r jsonb; w jsonb; n_up int:=0; n_new int:=0; n_link int:=0; n_todo int:=0; it record; cands jsonb; old text; last_at timestamptz; big boolean;
begin
  big := current_user in ('postgres','supabase_admin') or coalesce(gw_is_admin(),false);
  -- 점주 화면에서 오는 보고는 10분에 한 번, 한 번에 120개까지만 받는다(장난·실수로 상태가 마구 바뀌는 것 막기)
  if not big then
    select max(at) into last_at from gw_log where action='고래몰 상태 갱신';
    if last_at > now() - interval '10 minutes' then return jsonb_build_object('ok',true,'skipped','recent'); end if;
    if jsonb_array_length(coalesce(p_rows,'[]'))>120 or jsonb_array_length(coalesce(p_found,'[]'))>120 then raise exception 'too many'; end if;
  end if;
  w := event_mall_watch()->'check';
  for r in select * from jsonb_array_elements(coalesce(p_rows,'[]'::jsonb) || coalesce(p_found,'[]'::jsonb)) loop
    continue when coalesce(r->>'pno','') !~ '^\d{1,7}$' or coalesce(r->>'state','') not in ('ok','soldout','option','gone');
    -- 점주 화면 보고는 확인 목록에 있는 번호만 상태를 바꾼다(목록 밖 번호는 새 번호 추가만)
    continue when not big and not (w @> to_jsonb((r->>'pno')::int)) and exists(select 1 from gw_mall_products where product_no=(r->>'pno')::int);
    select live_state into old from gw_mall_products where product_no=(r->>'pno')::int limit 1;
    if found then
      update gw_mall_products set live_state=r->>'state', checked_at=now(),
        live_name=coalesce(nullif(left(r->>'name',200),''),live_name),
        item_code=coalesce(case when jsonb_typeof(r->'items')='array' and jsonb_array_length(r->'items')>0 then r->'items'->>0 end,item_code),
        has_option=coalesce((r->>'has_option')::boolean,has_option),
        min_qty=coalesce(nullif(r->>'min_qty','')::int,min_qty),
        soldout=(r->>'state')='soldout'
      where product_no=(r->>'pno')::int;
      if old is distinct from r->>'state' then n_up:=n_up+1; end if;
    elsif coalesce(r->>'code','') ~ '^P[0-9A-Z]{7}$' and r->>'state'<>'gone' then
      insert into gw_mall_products(code,product_no,name,live_name,live_state,checked_at,item_code,has_option,min_qty,soldout)
      values(r->>'code',(r->>'pno')::int,left(coalesce(r->>'name',''),200),left(r->>'name',200),r->>'state',now(),
        case when jsonb_typeof(r->'items')='array' then r->'items'->>0 end,(r->>'has_option')::boolean,nullif(r->>'min_qty','')::int,(r->>'state')='soldout')
      on conflict (code) do update set product_no=excluded.product_no, live_name=excluded.live_name, live_state=excluded.live_state, checked_at=now(), item_code=coalesce(excluded.item_code,gw_mall_products.item_code);
      n_new:=n_new+1;
    end if;
  end loop;
  if n_up+n_new>0 then insert into gw_log(who,action,detail) values(case when big then coalesce(gw_me_email(),'Claude') else '고래몰 자동 확인' end,'고래몰 상태 갱신',
    '바뀜 '||n_up||' · 새 번호 '||n_new||' · 확인 '||jsonb_array_length(coalesce(p_rows,'[]'::jsonb))); end if;

  -- 다시 연결: 열린 행사 상품 중 번호 없음/판매 중지 → 이름이 같은 판매 중 상품(품목 코드 하나)이 딱 하나면 연결
  for it in select i.id, i.campaign_id, i.name, i.mall_product_no, gw_prod_norm(i.name) k, regexp_replace(gw_prod_norm(i.name),'\D','','g') d
            from event_items i join event_campaigns c on c.id=i.campaign_id left join gw_mall_products m on m.product_no=i.mall_product_no
            where c.hidden_at is null and i.name !~ '^\[(시험|안내서 예시|검수)\]' and (i.mall_product_no is null or m.live_state='gone') loop
    select coalesce(jsonb_agg(jsonb_build_object('pno',m.product_no,'name',coalesce(m.live_name,m.name),'item',m.item_code,'opt',m.has_option)),'[]'::jsonb) into cands
    from gw_mall_products m
    where m.live_state='ok' and m.product_no is not null and m.checked_at > now() - interval '2 days'
      and it.k<>'' and regexp_replace(gw_prod_norm(coalesce(m.live_name,m.name)),'\D','','g')=it.d
      and (gw_prod_norm(coalesce(m.live_name,m.name))=it.k or gw_prod_norm(coalesce(m.live_name,m.name)) like it.k||'%' or it.k like gw_prod_norm(coalesce(m.live_name,m.name))||'%');
    if jsonb_array_length(cands)=1 and coalesce((cands->0->>'opt')::boolean,false)=false and coalesce(cands->0->>'item','') ~ '^P[0-9A-Z]{11}$' then
      insert into gw_log(who,action,detail) values('고래몰 자동 확인','고래몰 다시 연결',it.name||': '||coalesce(it.mall_product_no::text,'없음')||' → '||(cands->0->>'pno')||' '||(cands->0->>'item'));
      update event_items set mall_product_no=(cands->0->>'pno')::int, mall_variant=cands->0->>'item' where id=it.id;
      delete from gw_mall_relink_todo where item_id=it.id;
      n_link:=n_link+1;
    else
      insert into gw_mall_relink_todo(item_id,campaign_id,item_name,old_product_no,candidates,why,at)
      values(it.id,it.campaign_id,it.name,it.mall_product_no,cands,case when jsonb_array_length(cands)=0 then '고래몰에서 같은 이름의 판매 중 상품을 못 찾음' when jsonb_array_length(cands)>1 then '후보가 여러 개' else '옵션 상품이라 품목을 골라야 함' end,now())
      on conflict (item_id) do update set candidates=excluded.candidates, why=excluded.why, at=now(), old_product_no=excluded.old_product_no;
      n_todo:=n_todo+1;
    end if;
  end loop;
  return jsonb_build_object('ok',true,'changed',n_up,'new',n_new,'relinked',n_link,'todo',n_todo);
end $f$;

revoke execute on function public.event_mall_watch(), public.event_mall_live_report(jsonb,jsonb) from public;
grant execute on function public.event_mall_watch(), public.event_mall_live_report(jsonb,jsonb) to anon, authenticated;
notify pgrst, 'reload schema';
