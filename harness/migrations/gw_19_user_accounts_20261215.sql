-- 2026-12-15 사용자 계정 관리 (docs/user-admin-spec.md)
-- gw_hq_logins 표 → gw_hq_accounts 로 이름 바꾸고, 같은 이름의 보기(사용 중인 계정만)를 만든다.
-- 되돌리기: drop view public.gw_hq_logins; alter table public.gw_hq_accounts rename to gw_hq_logins;
alter table public.gw_hq_logins rename to gw_hq_accounts;
alter table public.gw_hq_accounts
  add column if not exists role text not null default 'staff',
  add column if not exists active boolean not null default true,
  add column if not exists invited_by text,
  add column if not exists invited_at timestamptz,
  add column if not exists off_at timestamptz,
  add column if not exists off_by text,
  add column if not exists first_login_at timestamptz,
  add column if not exists last_seen_at timestamptz;
alter table public.gw_hq_accounts drop constraint if exists gw_hq_accounts_role_chk;
alter table public.gw_hq_accounts add constraint gw_hq_accounts_role_chk check (role in ('admin','staff'));
update public.gw_hq_accounts set role='admin' where lower(email)='iikhyun0483@gmail.com';
create view public.gw_hq_logins as select email, created_at, member from public.gw_hq_accounts where active;
revoke all on public.gw_hq_logins from public, anon, authenticated;
revoke all on public.gw_hq_accounts from public, anon, authenticated;
grant select, insert, update, delete on public.gw_hq_logins to service_role;
grant select, insert, update, delete on public.gw_hq_accounts to service_role;

create or replace function public.gw_me_email() returns text language sql stable set search_path to 'public' as $f$
  select lower(coalesce(nullif(current_setting('request.jwt.claims',true),'')::jsonb->>'email',''))
$f$;

create or replace function public.gw_is_admin() returns boolean language sql stable security definer set search_path to 'public' as $f$
  select exists(select 1 from gw_hq_accounts a where lower(a.email)=gw_me_email() and a.active and a.role='admin')
$f$;

-- 누구인지: 멈춘 계정도 "멈춤"이라고 알려 줘야 화면이 안내하고 내보낸다 (gw_guard 에서 이 함수만 통과)
create or replace function public.gw_whoami() returns jsonb language sql stable security definer set search_path to 'public' as $f$
  select coalesce((select jsonb_build_object('email',a.email,'member',coalesce(a.member,''),'role',a.role,'active',a.active,
            'title',(select m.role from gw_members m where m.name=a.member limit 1))
          from gw_hq_accounts a where lower(a.email)=gw_me_email() and gw_me_email()<>''),
         jsonb_build_object('email','','member','','role','','active',false))
$f$;

-- 이름 정하기: 이름이 아직 없는 계정은 본인이 한 번, 그 뒤로는 관리자만 (사용자 계정 관리 화면)
create or replace function public.gw_whoami_set(p_name text) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare e text := gw_me_email(); n text := left(trim(coalesce(p_name,'')),20); cur text;
begin
  if not gw_hq_ok() or e = '' then raise exception '고래웨어에 로그인해야 해요'; end if;
  if n = '' then raise exception '이름을 골라 주세요'; end if;
  if not exists(select 1 from gw_members where name = n and active) then raise exception '직원 명단에 없는 이름이에요'; end if;
  select coalesce(member,'') into cur from gw_hq_accounts where lower(email)=e;
  if cur <> '' and cur <> n and not gw_is_admin() then raise exception '이름은 관리자가 사용자 계정 관리에서 바꿔요'; end if;
  update gw_hq_accounts set member = n where lower(email) = e;
  insert into gw_log(who,action,detail) values(n,'로그인 이름 정함', n);
  return jsonb_build_object('email', e, 'member', n);
end $f$;

-- 로그인 표시: 처음 로그인·마지막 접속을 남긴다
create or replace function public.gw_login_mark(p_kind text default 'login') returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare a gw_hq_accounts;
begin
  select * into a from gw_hq_accounts where lower(email)=gw_me_email() and active;
  if a.email is null then raise exception '고래웨어에 로그인해야 해요'; end if;
  update gw_hq_accounts set last_seen_at=now(), first_login_at=coalesce(first_login_at,now()) where email=a.email;
  if p_kind in ('login','join','reset') then
    insert into gw_log(who,action,detail) values(coalesce(nullif(a.member,''),a.email),
      case p_kind when 'join' then '처음 로그인(비밀번호 정함)' when 'reset' then '비밀번호 다시 정함' else '로그인' end, '');
  end if;
  return jsonb_build_object('ok',true);
end $f$;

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
      'last_sign_in_at',u.last_sign_in_at,'has_password',coalesce(u.encrypted_password,'')<>'',
      'sortkey',(case when a.active then '0' else '1' end)||(case a.role when 'admin' then '0' else '1' end)||coalesce(a.member,a.email)) x
    from gw_hq_accounts a left join auth.users u on lower(u.email)=lower(a.email)) s),'[]'::jsonb);
end $f$;

create or replace function public.gw_user_activity(p_member text, p_days int default 30) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare d int := greatest(1,least(coalesce(p_days,30),365));
begin
  if not gw_is_admin() then raise exception '관리자만 볼 수 있어요'; end if;
  return coalesce((select jsonb_agg(x order by x->>'at' desc) from (
    select jsonb_build_object('at',l.at,'kind','기록','what',l.action,'detail',left(coalesce(l.detail,''),160)) x
      from gw_log l where l.who=p_member and l.at>now()-make_interval(days=>d)
    union all
    select jsonb_build_object('at',q.at,'kind','고래에게 물음','what',left(coalesce(q.q,''),120),'detail','')
      from gw_ai_log q where q.who=p_member and q.at>now()-make_interval(days=>d)
    order by 1 desc limit 300) s),'[]'::jsonb);
end $f$;

create or replace function public.gw_user_set(p_email text, p_title text default null, p_role text default null) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare a gw_hq_accounts; me text := gw_me_email(); who text;
begin
  if not gw_is_admin() then raise exception '관리자만 바꿀 수 있어요'; end if;
  select * into a from gw_hq_accounts where lower(email)=lower(p_email);
  if a.email is null then raise exception '그런 계정이 없어요'; end if;
  select member into who from gw_hq_accounts where lower(email)=me;
  if p_role is not null then
    if p_role not in ('admin','staff') then raise exception '권한은 관리자 또는 일반이에요'; end if;
    if lower(a.email)=me and p_role<>'admin' then raise exception '내 계정은 관리자에서 내릴 수 없어요'; end if;
    update gw_hq_accounts set role=p_role where email=a.email;
    insert into gw_log(who,action,detail) values(coalesce(who,me),'사용자 권한 바꿈',coalesce(a.member,a.email)||' → '||case p_role when 'admin' then '관리자' else '일반' end);
  end if;
  if p_title is not null and coalesce(a.member,'')<>'' then
    update gw_members set role=left(trim(p_title),30) where name=a.member;
    insert into gw_log(who,action,detail) values(coalesce(who,me),'사용자 직책 바꿈',a.member||' → '||left(trim(p_title),30));
  end if;
  return jsonb_build_object('ok',true);
end $f$;

-- 서버 앞단 확인: gw_whoami 는 멈춘 계정도 부를 수 있어야 "멈춤" 안내를 한다
create or replace function public.gw_guard() returns void language plpgsql stable set search_path to 'public', 'pg_temp' as $f$
declare p text := coalesce(current_setting('request.path',true),''); n text;
begin
  n := regexp_replace(p,'^.*/','');
  if n !~ '^(gw_|hqr_|hqs_|hqi_)' then return; end if;
  if n ~ '^gw_portal' or n in ('gw_pickup_step','gw_pickup_add','gw_lead_public','gw_public_stores','gw_event_submit','gw_photos','gw_hq_ok','gw_whoami') then return; end if;
  if public.gw_hq_ok() then return; end if;
  raise exception '고래웨어에 로그인해야 해요' using errcode='42501', hint='gw_login';
end $f$;

revoke execute on function public.gw_users_list(), public.gw_user_activity(text,int), public.gw_user_set(text,text,text), public.gw_login_mark(text), public.gw_is_admin(), public.gw_whoami() from anon;
notify pgrst, 'reload schema';
