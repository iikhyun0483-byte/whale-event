-- 고래웨어 대화 기록을 서버에 보관 (2026-12-13) — 운영 DB에 적용함(승인 2026-12-13). 적용 이름: gw_chats_20261213, gw_chats_by_person_20261213
-- 이 파일은 1부(처음 적용)와 2부(같은 날 고침: 한 로그인을 여러 사람이 같이 써도 이름별로 대화가 섞이지 않게)를 적용한 순서대로 담는다.
-- 하는 일: 표 1개(gw_chats)와 기능 5개를 "새로" 만든다. 기존 표·기능·자료는 건드리지 않는다.
-- 보안: 표에는 직접 접근하지 못한다(RLS 켜고 정책 없음). 아래 기능만 쓸 수 있고,
--       기능은 본사 로그인(gw_hq_ok)인지 확인한 뒤 "자기 이메일의 대화"만 읽고 쓴다.
-- 한도: 대화 1개 1MB, 1명 200개(넘으면 고정 안 한 오래된 대화부터 숨김), 지운 대화는 30일 뒤 완전히 삭제.
-- 되돌리기: 맨 아래 주석의 drop 문.
create table if not exists public.gw_chats(
  id bigint generated always as identity primary key,
  email text not null,
  owner text not null default '',
  title text not null default '',
  msgs jsonb not null default '[]'::jsonb,
  pinned boolean not null default false,
  hidden boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);
alter table public.gw_chats enable row level security;
create index if not exists gw_chats_mine on public.gw_chats(email, hidden, pinned desc, updated_at desc);

create or replace function public.gw_chat_email() returns text
language sql stable security definer set search_path to 'public' as $$
  select lower(coalesce(nullif(current_setting('request.jwt.claims',true),'')::jsonb->>'email',''))
$$;

-- 저장: p = {id:'' 또는 '123', title, msgs:[...]} → {id}
create or replace function public.gw_chat_save(p jsonb) returns jsonb
language plpgsql security definer set search_path to 'public' as $$
declare v_email text := gw_chat_email(); v_id bigint := nullif(p->>'id','')::bigint; v_msgs jsonb := coalesce(p->'msgs','[]'::jsonb);
        v_title text := left(coalesce(p->>'title',''),80); v_owner text;
begin
  if not gw_hq_ok() or v_email = '' then raise exception '본사 로그인이 필요해요' using errcode = '42501'; end if;
  if jsonb_typeof(v_msgs) <> 'array' then raise exception '대화 형식이 맞지 않아요' using errcode = '22023'; end if;
  if octet_length(v_msgs::text) > 1000000 then raise exception '대화가 너무 길어요(1MB 초과)' using errcode = '22001'; end if;
  select coalesce(l.member,'') into v_owner from gw_hq_logins l where lower(l.email) = v_email limit 1;
  if v_id is not null then
    update gw_chats set msgs = v_msgs, title = case when title = '' then v_title else title end, updated_at = now()
     where id = v_id and email = v_email and not hidden returning id into v_id;
  end if;
  if v_id is null then
    insert into gw_chats(email, owner, title, msgs) values (v_email, coalesce(v_owner,''), v_title, v_msgs) returning id into v_id;
    update gw_chats set hidden = true, updated_at = now() where id in (
      select id from gw_chats where email = v_email and not hidden and not pinned order by updated_at desc offset 200);
    delete from gw_chats where email = v_email and hidden and updated_at < now() - interval '30 days';
  end if;
  return jsonb_build_object('id', v_id);
end $$;

-- 목록: 고정 먼저, 최근 순. p_q가 있으면 제목·내용에서 찾는다 → [{id,title,pinned,updated_at,n}]
create or replace function public.gw_chat_list(p_q text default '') returns jsonb
language sql stable security definer set search_path to 'public' as $$
  select case when not gw_hq_ok() or gw_chat_email() = '' then '[]'::jsonb else coalesce((
    select jsonb_agg(jsonb_build_object('id', c.id, 'title', c.title, 'pinned', c.pinned, 'updated_at', c.updated_at, 'n', jsonb_array_length(c.msgs))
                     order by c.pinned desc, c.updated_at desc)
      from (select * from gw_chats where email = gw_chat_email() and not hidden
              and (coalesce(p_q,'') = '' or title ilike '%'||p_q||'%' or msgs::text ilike '%'||p_q||'%')
             order by pinned desc, updated_at desc limit 100) c), '[]'::jsonb) end
$$;

-- 한 개 열기 → {id,title,pinned,msgs,updated_at} 또는 null
create or replace function public.gw_chat_get(p_id bigint) returns jsonb
language sql stable security definer set search_path to 'public' as $$
  select case when not gw_hq_ok() then null else (
    select jsonb_build_object('id', id, 'title', title, 'pinned', pinned, 'msgs', msgs, 'updated_at', updated_at)
      from gw_chats where id = p_id and email = gw_chat_email() and not hidden) end
$$;

-- 이름 바꾸기·고정·지우기(숨김)·되살리기: p = {title?, pinned?, hidden?}
create or replace function public.gw_chat_set(p_id bigint, p jsonb) returns jsonb
language plpgsql security definer set search_path to 'public' as $$
declare v_n int;
begin
  if not gw_hq_ok() or gw_chat_email() = '' then raise exception '본사 로그인이 필요해요' using errcode = '42501'; end if;
  update gw_chats set
     title  = case when p ? 'title'  then left(coalesce(p->>'title',''),80) else title end,
     pinned = case when p ? 'pinned' then coalesce((p->>'pinned')::boolean,false) else pinned end,
     hidden = case when p ? 'hidden' then coalesce((p->>'hidden')::boolean,false) else hidden end,
     updated_at = case when p ? 'hidden' then now() else updated_at end
   where id = p_id and email = gw_chat_email();
  get diagnostics v_n = row_count;
  return jsonb_build_object('ok', v_n = 1);
end $$;

revoke all on table public.gw_chats from anon, authenticated;
revoke all on function public.gw_chat_email(), public.gw_chat_save(jsonb), public.gw_chat_list(text), public.gw_chat_get(bigint), public.gw_chat_set(bigint, jsonb) from public, anon;
grant execute on function public.gw_chat_email(), public.gw_chat_save(jsonb), public.gw_chat_list(text), public.gw_chat_get(bigint), public.gw_chat_set(bigint, jsonb) to authenticated, service_role;

-- ───────── 2부 (gw_chats_by_person_20261213) ─────────
-- 본사 로그인이 1개이고 직원은 이름을 골라 쓰므로, 고른 이름(who)까지 맞는 대화만 읽고 쓴다.
drop function if exists public.gw_chat_list(text);
drop function if exists public.gw_chat_get(bigint);

create or replace function public.gw_chat_save(p jsonb) returns jsonb
language plpgsql security definer set search_path to 'public' as $$
declare v_email text := gw_chat_email(); v_id bigint := nullif(p->>'id','')::bigint; v_msgs jsonb := coalesce(p->'msgs','[]'::jsonb);
        v_title text := left(coalesce(p->>'title',''),80); v_owner text := left(coalesce(p->>'who',''),80);
begin
  if not gw_hq_ok() or v_email = '' then raise exception '본사 로그인이 필요해요' using errcode = '42501'; end if;
  if jsonb_typeof(v_msgs) <> 'array' then raise exception '대화 형식이 맞지 않아요' using errcode = '22023'; end if;
  if octet_length(v_msgs::text) > 1000000 then raise exception '대화가 너무 길어요(1MB 초과)' using errcode = '22001'; end if;
  if v_owner = '' then select coalesce(l.member,'') into v_owner from gw_hq_logins l where lower(l.email) = v_email limit 1; end if;
  v_owner := coalesce(v_owner,'');
  if v_id is not null then
    update gw_chats set msgs = v_msgs, title = case when title = '' then v_title else title end, updated_at = now()
     where id = v_id and email = v_email and owner = v_owner and not hidden returning id into v_id;
  end if;
  if v_id is null then
    insert into gw_chats(email, owner, title, msgs) values (v_email, v_owner, v_title, v_msgs) returning id into v_id;
    update gw_chats set hidden = true, updated_at = now() where id in (
      select id from gw_chats where email = v_email and owner = v_owner and not hidden and not pinned order by updated_at desc offset 200);
    delete from gw_chats where email = v_email and owner = v_owner and hidden and updated_at < now() - interval '30 days';
  end if;
  return jsonb_build_object('id', v_id);
end $$;

create function public.gw_chat_list(p_q text default '', p_who text default '') returns jsonb
language sql stable security definer set search_path to 'public' as $$
  select case when not gw_hq_ok() or gw_chat_email() = '' then '[]'::jsonb else coalesce((
    select jsonb_agg(jsonb_build_object('id', c.id, 'title', c.title, 'pinned', c.pinned, 'updated_at', c.updated_at, 'n', jsonb_array_length(c.msgs))
                     order by c.pinned desc, c.updated_at desc)
      from (select * from gw_chats where email = gw_chat_email() and owner = coalesce(p_who,'') and not hidden
              and (coalesce(p_q,'') = '' or title ilike '%'||p_q||'%' or msgs::text ilike '%'||p_q||'%')
             order by pinned desc, updated_at desc limit 100) c), '[]'::jsonb) end
$$;

create function public.gw_chat_get(p_id bigint, p_who text default '') returns jsonb
language sql stable security definer set search_path to 'public' as $$
  select case when not gw_hq_ok() then null else (
    select jsonb_build_object('id', id, 'title', title, 'pinned', pinned, 'msgs', msgs, 'updated_at', updated_at)
      from gw_chats where id = p_id and email = gw_chat_email() and owner = coalesce(p_who,'') and not hidden) end
$$;

create or replace function public.gw_chat_set(p_id bigint, p jsonb) returns jsonb
language plpgsql security definer set search_path to 'public' as $$
declare v_n int;
begin
  if not gw_hq_ok() or gw_chat_email() = '' then raise exception '본사 로그인이 필요해요' using errcode = '42501'; end if;
  update gw_chats set
     title  = case when p ? 'title'  then left(coalesce(p->>'title',''),80) else title end,
     pinned = case when p ? 'pinned' then coalesce((p->>'pinned')::boolean,false) else pinned end,
     hidden = case when p ? 'hidden' then coalesce((p->>'hidden')::boolean,false) else hidden end,
     updated_at = case when p ? 'hidden' then now() else updated_at end
   where id = p_id and email = gw_chat_email() and owner = coalesce(p->>'who','');
  get diagnostics v_n = row_count;
  return jsonb_build_object('ok', v_n = 1);
end $$;

revoke all on function public.gw_chat_list(text, text), public.gw_chat_get(bigint, text) from public, anon;
grant execute on function public.gw_chat_list(text, text), public.gw_chat_get(bigint, text) to authenticated, service_role;

-- 적용 뒤 확인(2026-12-13, 되돌려지는 시험으로 운영 DB에서 실행, 남긴 자료 0건):
--   같은 이름: 저장·다시 저장(같은 번호, 제목 유지)·목록·열기·이름 바꾸기·고정 됨
--   같은 로그인의 다른 이름: 목록 0건, 열기 null, 바꾸기 실패 / 로그인 안 함·본사 로그인이 아님: 거절

-- 되돌리기(전부 없애기):
-- drop function if exists public.gw_chat_list(text, text), public.gw_chat_get(bigint, text);

-- drop function if exists public.gw_chat_set(bigint, jsonb), public.gw_chat_get(bigint), public.gw_chat_list(text), public.gw_chat_save(jsonb), public.gw_chat_email();
-- drop table if exists public.gw_chats;
