-- 고래 AI 비서: 고래 노트(사람이 한 번 처리한 일을 순서로 저장) + 못 한 일 기록
-- 되돌리기: drop function gw_gorae_note_save(jsonb); drop function gw_gorae_gaps(int); drop function gw_gorae_gap_done(bigint,text);
--          alter table gw_ai_log drop column gap, drop column gap_done; drop table gw_gorae_notes;
create table if not exists public.gw_gorae_notes(
  id bigint generated always as identity primary key,
  topic text not null, steps text not null, who text, at timestamptz default now(), hidden boolean default false);
alter table public.gw_gorae_notes enable row level security;
create policy gw_gorae_notes_r on public.gw_gorae_notes for select using (public.gw_hq_ok());
alter publication supabase_realtime add table public.gw_gorae_notes;
alter table public.gw_ai_log add column if not exists gap text, add column if not exists gap_done text;

create or replace function public.gw_gorae_note_save(p jsonb) returns jsonb language plpgsql security definer set search_path to 'public' as $$
declare v bigint;
begin
  if not public.gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요' using errcode='42501'; end if;
  if coalesce(trim(p->>'topic'),'')='' then raise exception '어떤 일인지 적어 주세요'; end if;
  if coalesce(trim(p->>'steps'),'')='' and coalesce((p->>'hidden')::boolean,false)=false then raise exception '처리 순서를 적어 주세요'; end if;
  if nullif(p->>'id','') is null then
    insert into gw_gorae_notes(topic,steps,who) values(left(trim(p->>'topic'),120),left(p->>'steps',4000),left(p->>'who',30)) returning id into v;
  else v:=(p->>'id')::bigint;
    update gw_gorae_notes set topic=left(trim(p->>'topic'),120),steps=coalesce(nullif(left(p->>'steps',4000),''),steps),hidden=coalesce((p->>'hidden')::boolean,false),who=left(p->>'who',30),at=now() where id=v;
  end if;
  insert into gw_log(who,action,detail) values(left(p->>'who',30),case when coalesce((p->>'hidden')::boolean,false) then '고래 노트 지움' else '고래 노트' end,left(p->>'topic',120));
  return jsonb_build_object('id',v);
end $$;

create or replace function public.gw_gorae_gaps(p_days int default 30) returns jsonb language sql stable security definer set search_path to 'public' as $$
  select case when not public.gw_hq_ok() then '[]'::jsonb else coalesce(jsonb_agg(jsonb_build_object('id',id,'at',at,'who',who,'q',left(q,300),'gap',gap,'done',gap_done) order by at desc),'[]'::jsonb) end
  from gw_ai_log where gap is not null and at > now()-make_interval(days=>greatest(1,least(365,coalesce(p_days,30))))
$$;

create or replace function public.gw_gorae_gap_done(p_id bigint, p_who text) returns jsonb language plpgsql security definer set search_path to 'public' as $$
begin
  if not public.gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요' using errcode='42501'; end if;
  update gw_ai_log set gap_done=left(coalesce(p_who,''),30)||' '||to_char(now() at time zone 'Asia/Seoul','MM.DD HH24:MI') where id=p_id and gap is not null;
  insert into gw_log(who,action,detail) values(left(p_who,30),'고래가 못 한 일 처리',p_id::text);
  return jsonb_build_object('id',p_id);
end $$;
revoke all on function public.gw_gorae_note_save(jsonb), public.gw_gorae_gaps(int), public.gw_gorae_gap_done(bigint,text) from public, anon;
grant execute on function public.gw_gorae_note_save(jsonb), public.gw_gorae_gaps(int), public.gw_gorae_gap_done(bigint,text) to authenticated;
