-- 주문 모으기: 본사가 점주 화면 수량 칸(1칸/2칸, 칸 이름, 칸 설명)을 직접 바꾼다 (2026-12-16)
-- 박아름 대리님 요청(달모어·탐나불린 1월 행사에서 예상 발주수량 빼고 발주수량만). 본사 현황 링크(hq_token)로만 바뀜.
-- 이미 받은 응답(event_orders.lines / lines_est)은 건드리지 않는다.
create or replace function public.event_columns_set(p_slug text, p_token text, p jsonb) returns jsonb
language plpgsql security definer set search_path to 'public' as $function$
declare c event_campaigns; v_mode text; v_init text; v_est text; v_x jsonb := '[]'::jsonb; e jsonb; k int := 0;
begin
  select * into c from event_campaigns where slug = p_slug;
  if c.id is null or c.hq_token is distinct from p_token then return jsonb_build_object('ok', false, 'r', 'auth'); end if;
  if jsonb_typeof(p) <> 'object' then return jsonb_build_object('ok', false, 'r', 'invalid'); end if;
  v_mode := p->>'mode'; if v_mode not in ('one','two') then return jsonb_build_object('ok', false, 'r', 'invalid'); end if;
  v_init := btrim(coalesce(p->>'init','')); v_est := btrim(coalesce(p->>'est',''));
  if char_length(v_init) not between 1 and 20 then return jsonb_build_object('ok', false, 'r', 'init'); end if;
  if v_mode = 'two' and char_length(v_est) not between 1 and 20 then return jsonb_build_object('ok', false, 'r', 'est'); end if;
  if char_length(v_est) > 20 then return jsonb_build_object('ok', false, 'r', 'est'); end if;
  if v_est = '' then v_est := coalesce(c.intro->'labels'->>'est', '추가 예정'); end if; -- 1칸이어도 예전 응답의 둘째 칸 이름은 본사 현황에 남긴다
  for e in select * from jsonb_array_elements(case when jsonb_typeof(p->'explain') = 'array' then p->'explain' else '[]'::jsonb end) loop
    k := k + 1; if k > 2 then exit; end if;
    if char_length(coalesce(e->>'t','')) > 150 or char_length(coalesce(e->>'ex','')) > 150 then return jsonb_build_object('ok', false, 'r', 'explain'); end if;
    if btrim(coalesce(e->>'t','')) = '' then continue; end if;
    v_x := v_x || jsonb_build_array(jsonb_build_object('h', case when k = 1 then v_init else v_est end, 't', btrim(e->>'t'), 'ex', btrim(coalesce(e->>'ex',''))));
  end loop;
  if v_mode = 'one' then v_x := (select coalesce(jsonb_agg(x), '[]'::jsonb) from jsonb_array_elements(v_x) x where x->>'h' = v_init); end if;
  update event_campaigns set qty_mode = v_mode,
    intro = coalesce(intro, '{}'::jsonb) || jsonb_build_object('labels', jsonb_build_object('init', v_init, 'est', v_est), 'explain', v_x)
  where id = c.id;
  return jsonb_build_object('ok', true, 'mode', v_mode);
end $function$;
grant execute on function public.event_columns_set(text,text,jsonb) to anon, authenticated;
