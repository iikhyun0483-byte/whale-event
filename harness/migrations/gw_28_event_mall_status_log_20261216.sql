-- 2026-12-16 적용: 점주가 고래몰 장바구니에 담거나 주문을 마치면 gw_log 에 한 줄 → 고주에 실시간 목록·행사 화면이 바로 갱신
create or replace function public.gw_event_mall_logged() returns trigger language plpgsql security definer set search_path to 'public' as $f$
declare t text; s text; a text;
begin
  if new.contact_name like '테스트%' then return new; end if;
  if new.mall_order_at is not null and old.mall_order_at is null then a:='고래몰 주문 완료';
  elsif new.mall_cart_at is not null and old.mall_cart_at is null then a:='고래몰 장바구니 담음';
  else return new; end if;
  select title, slug into t, s from event_campaigns where id = new.campaign_id;
  if s is null then return new; end if;
  insert into gw_log(who, action, detail) values (left(replace(new.store_name,'고래맥주창고 ',''),30), '주문 모으기 '||a, left(coalesce(t,'')||' · '||s,120));
  return new;
end $f$;
drop trigger if exists gw_event_mall_log on public.event_orders;
create trigger gw_event_mall_log after update of mall_cart_at, mall_order_at on public.event_orders for each row execute function public.gw_event_mall_logged();
