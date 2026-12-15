-- 2026-12-15 고래 전자계약 (사용자 지시: "법적으로 문제없게", "어떤 형식의 계약서든 드래그해서 넣으면 인식", "모두싸인과 똑같이 간단하게", "카톡 유료와 연동")
-- 근거: 전자서명법 제3조(전자적 형태라는 이유만으로 효력 부인 안 됨, 약정으로 선택한 전자서명은 서명 효력)
--       전자문서법 보관 요건(열람 가능, 원형 보존, 작성자·수신자·일시 보존)
-- 설계: 원본 파일 + 쪽 그림(서버가 해시 계산) → 문서 지문(doc_hash) → 서명자별 링크 → 휴대폰 확인 → 서명 → 사건 기록(해시 사슬) → 완료 지문(final_hash)

create table if not exists public.gw_sign_docs(
  id bigserial primary key,
  title text not null,
  kind text not null default '계약서',
  msg text not null default '',
  dir text not null,                       -- gw-docs/sign/<dir>/ (원본·쪽 그림)
  src_name text not null default '',
  src_path text not null default '',
  src_hash text not null default '',
  pages jsonb not null default '[]'::jsonb,  -- [{path,hash,w,h}]
  doc_hash text not null default '',
  status text not null default '작성중' check (status in ('작성중','진행','완료','취소')),
  created_by text not null default '',
  created_at timestamptz not null default now(),
  sealed_at timestamptz, done_at timestamptz, canceled_at timestamptz,
  final_hash text not null default ''
);
create table if not exists public.gw_sign_parties(
  id bigserial primary key,
  doc_id bigint not null references public.gw_sign_docs(id) on delete cascade,
  ord int not null default 1,
  name text not null,
  phone text not null,
  role text not null default '서명자',
  token text not null unique,
  status text not null default '대기' check (status in ('대기','열람','확인','서명')),
  opened_at timestamptz, verified_at timestamptz, verify_method text not null default '',
  signed_at timestamptz, sign_img text not null default '', sign_hash text not null default '',
  sign_ip text not null default '', sign_ua text not null default '',
  fails int not null default 0, locked_until timestamptz,
  sent_at timestamptz, sent_via text not null default ''
);
create index if not exists gw_sign_parties_doc on public.gw_sign_parties(doc_id);
create table if not exists public.gw_sign_events(
  id bigserial primary key,
  doc_id bigint not null references public.gw_sign_docs(id) on delete cascade,
  party_id bigint,
  at timestamptz not null default clock_timestamp(),
  action text not null,
  who text not null default '',
  ip text not null default '',
  ua text not null default '',
  detail jsonb not null default '{}'::jsonb,
  prev_hash text not null default '',
  hash text not null default ''
);
create index if not exists gw_sign_events_doc on public.gw_sign_events(doc_id,id);
alter table public.gw_sign_docs enable row level security;
alter table public.gw_sign_parties enable row level security;
alter table public.gw_sign_events enable row level security;
-- 정책 없음: 함수로만 읽고 쓴다. 사건 기록은 고치거나 지우는 함수가 없다.

create or replace function public.gw_sign_sha(t text) returns text language sql immutable set search_path to 'public','extensions' as $f$
  select encode(extensions.digest(convert_to(coalesce(t,''),'UTF8'),'sha256'),'hex')
$f$;

create or replace function public.gw_sign_req() returns jsonb language sql stable as $f$
  select coalesce(nullif(current_setting('request.headers',true),'')::jsonb,'{}'::jsonb)
$f$;

-- 사건 기록 (앞 기록의 해시를 이어 붙인다: 중간 기록을 고치면 뒤가 전부 어긋난다)
create or replace function public.gw_sign_log(p_doc bigint, p_party bigint, p_action text, p_who text, p_detail jsonb default '{}'::jsonb)
returns void language plpgsql security definer set search_path to 'public' as $f$
declare h jsonb := gw_sign_req(); prev text; ip text; ua text; t timestamptz := clock_timestamp(); x text;
begin
  perform pg_advisory_xact_lock(9917, p_doc::int);
  select hash into prev from gw_sign_events where doc_id=p_doc order by id desc limit 1;
  ip := left(trim(split_part(coalesce(h->>'cf-connecting-ip',h->>'x-real-ip',h->>'x-forwarded-for',''),',',1)),60);
  ua := left(coalesce(h->>'user-agent',''),300);
  x := coalesce(prev,'')||'|'||p_doc||'|'||coalesce(p_party::text,'')||'|'||p_action||'|'||coalesce(p_who,'')||'|'||to_char(t at time zone 'UTC','YYYY-MM-DD"T"HH24:MI:SS.US"Z"')||'|'||ip||'|'||ua||'|'||coalesce(p_detail,'{}'::jsonb)::text;
  insert into gw_sign_events(doc_id,party_id,at,action,who,ip,ua,detail,prev_hash,hash)
    values(p_doc,p_party,t,p_action,coalesce(p_who,''),ip,ua,coalesce(p_detail,'{}'::jsonb),coalesce(prev,''),gw_sign_sha(x));
end $f$;

create or replace function public.gw_sign_digits(t text) returns text language sql immutable as $f$ select regexp_replace(coalesce(t,''),'\D','','g') $f$;
create or replace function public.gw_sign_mask(t text) returns text language sql immutable set search_path to 'public' as $f$
  select case when length(gw_sign_digits(t))>=10 then left(gw_sign_digits(t),3)||'-****-'||right(gw_sign_digits(t),4) else '***' end $f$;

-- ── 본사: 만들기 ──
create or replace function public.gw_sign_new(p jsonb) returns jsonb language plpgsql security definer set search_path to 'public','extensions' as $f$
declare d gw_sign_docs; who text := gw_actor(); it jsonb; n int := 0; ph text; tk text;
begin
  if not gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요'; end if;
  if coalesce(trim(p->>'title'),'')='' then raise exception '계약서 이름을 적어 주세요'; end if;
  if jsonb_typeof(p->'parties')<>'array' or jsonb_array_length(p->'parties')=0 then raise exception '서명할 사람을 한 명 이상 넣어 주세요'; end if;
  if jsonb_array_length(p->'parties')>10 then raise exception '서명할 사람은 10명까지예요'; end if;
  insert into gw_sign_docs(title,kind,msg,dir,src_name,created_by)
    values(left(trim(p->>'title'),120),left(coalesce(nullif(trim(p->>'kind'),''),'계약서'),30),left(coalesce(p->>'msg',''),300),
           encode(gen_random_bytes(12),'hex'),left(coalesce(p->>'src_name',''),200),coalesce(who,'')) returning * into d;
  for it in select * from jsonb_array_elements(p->'parties') loop
    n := n+1; ph := gw_sign_digits(it->>'phone');
    if coalesce(trim(it->>'name'),'')='' then raise exception '%번째 서명자 이름이 비었어요', n; end if;
    if ph !~ '^01[016789]\d{7,8}$' then raise exception '%번째 서명자(%) 휴대폰 번호를 확인해 주세요', n, it->>'name'; end if;
    tk := encode(gen_random_bytes(18),'hex');
    insert into gw_sign_parties(doc_id,ord,name,phone,role,token) values(d.id,n,left(trim(it->>'name'),40),ph,left(coalesce(nullif(trim(it->>'role'),''),'서명자'),30),tk);
  end loop;
  perform gw_sign_log(d.id,null,'만듦',who,jsonb_build_object('title',d.title,'parties',n,'src',d.src_name));
  return jsonb_build_object('id',d.id,'dir',d.dir);
end $f$;

-- 쪽 그림을 올린 뒤 서버(gw-sign 함수)가 계산한 해시로 봉인한다. 봉인한 뒤로는 문서를 바꿀 수 없다.
create or replace function public.gw_sign_seal(p_id bigint, p jsonb) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare d gw_sign_docs; who text := gw_actor(); ph text; pg jsonb;
begin
  if not gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요'; end if;
  select * into d from gw_sign_docs where id=p_id for update;
  if d.id is null then raise exception '없는 계약서예요'; end if;
  if d.status<>'작성중' then raise exception '이미 보낸 계약서는 바꿀 수 없어요'; end if;
  pg := p->'pages';
  if jsonb_typeof(pg)<>'array' or jsonb_array_length(pg)=0 or jsonb_array_length(pg)>60 then raise exception '쪽 그림이 없어요'; end if;
  if exists(select 1 from jsonb_array_elements(pg) x where (x->>'path') not like 'sign/'||d.dir||'/%' or coalesce(x->>'hash','') !~ '^[0-9a-f]{64}$') then raise exception '쪽 그림 정보가 맞지 않아요'; end if;
  if coalesce(p->>'src_path','') not like 'sign/'||d.dir||'/%' or coalesce(p->>'src_hash','') !~ '^[0-9a-f]{64}$' then raise exception '원본 파일 정보가 맞지 않아요'; end if;
  ph := gw_sign_sha(d.title||'|'||(p->>'src_hash')||'|'||(select string_agg(x->>'hash','|' order by o) from jsonb_array_elements(pg) with ordinality t(x,o)));
  update gw_sign_docs set pages=pg, src_path=p->>'src_path', src_hash=p->>'src_hash', doc_hash=ph, status='진행', sealed_at=now() where id=p_id;
  perform gw_sign_log(p_id,null,'봉인',who,jsonb_build_object('doc_hash',ph,'src_hash',p->>'src_hash','pages',jsonb_array_length(pg)));
  return jsonb_build_object('ok',true,'doc_hash',ph);
end $f$;

create or replace function public.gw_sign_party_json(x gw_sign_parties, p_full boolean) returns jsonb language sql stable set search_path to 'public' as $f$
  select jsonb_build_object('id',x.id,'ord',x.ord,'name',x.name,'role',x.role,'phone',case when p_full then x.phone else gw_sign_mask(x.phone) end,
    'status',x.status,'opened_at',x.opened_at,'verified_at',x.verified_at,'verify_method',x.verify_method,'signed_at',x.signed_at,
    'sign_img',x.sign_img,'sign_hash',x.sign_hash,'sign_ip',x.sign_ip,'sent_at',x.sent_at,'sent_via',x.sent_via)
    || case when p_full then jsonb_build_object('token',x.token) else '{}'::jsonb end
$f$;

create or replace function public.gw_sign_doc_json(d gw_sign_docs, p_full boolean) returns jsonb language sql stable set search_path to 'public' as $f$
  select jsonb_build_object('id',d.id,'title',d.title,'kind',d.kind,'msg',d.msg,'src_name',d.src_name,'src_hash',d.src_hash,
    'n_pages',jsonb_array_length(d.pages),'doc_hash',d.doc_hash,'status',d.status,'created_by',d.created_by,'created_at',d.created_at,
    'sealed_at',d.sealed_at,'done_at',d.done_at,'canceled_at',d.canceled_at,'final_hash',d.final_hash,
    'parties',coalesce((select jsonb_agg(gw_sign_party_json(x,p_full) order by x.ord) from gw_sign_parties x where x.doc_id=d.id),'[]'::jsonb))
$f$;

create or replace function public.gw_sign_list(p_limit int default 200) returns jsonb language plpgsql stable security definer set search_path to 'public' as $f$
begin
  if not gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요'; end if;
  return coalesce((select jsonb_agg(gw_sign_doc_json(d,true) order by d.id desc) from (select * from gw_sign_docs order by id desc limit least(greatest(p_limit,1),500)) d),'[]'::jsonb);
end $f$;

create or replace function public.gw_sign_events_json(p_doc bigint) returns jsonb language sql stable set search_path to 'public' as $f$
  select coalesce(jsonb_agg(jsonb_build_object('id',e.id,'at',e.at,'action',e.action,'who',e.who,'party',(select name from gw_sign_parties where id=e.party_id),
    'ip',e.ip,'ua',e.ua,'detail',e.detail,'prev_hash',e.prev_hash,'hash',e.hash) order by e.id),'[]'::jsonb) from gw_sign_events e where e.doc_id=p_doc
$f$;

-- 사건 기록 사슬 검사: 저장된 해시를 처음부터 다시 계산해 맞는지 본다
create or replace function public.gw_sign_chain_ok(p_doc bigint) returns boolean language plpgsql stable set search_path to 'public' as $f$
declare e record; prev text := ''; x text;
begin
  for e in select * from gw_sign_events where doc_id=p_doc order by id loop
    if e.prev_hash<>prev then return false; end if;
    x := prev||'|'||e.doc_id||'|'||coalesce(e.party_id::text,'')||'|'||e.action||'|'||e.who||'|'||to_char(e.at at time zone 'UTC','YYYY-MM-DD"T"HH24:MI:SS.US"Z"')||'|'||e.ip||'|'||e.ua||'|'||e.detail::text;
    if gw_sign_sha(x)<>e.hash then return false; end if;
    prev := e.hash;
  end loop;
  return true;
end $f$;

create or replace function public.gw_sign_detail(p_id bigint) returns jsonb language plpgsql stable security definer set search_path to 'public' as $f$
declare d gw_sign_docs;
begin
  if not gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요'; end if;
  select * into d from gw_sign_docs where id=p_id;
  if d.id is null then raise exception '없는 계약서예요'; end if;
  return gw_sign_doc_json(d,true) || jsonb_build_object('dir',d.dir,'pages',d.pages,'src_path',d.src_path,'events',gw_sign_events_json(d.id),'chain_ok',gw_sign_chain_ok(d.id));
end $f$;

create or replace function public.gw_sign_cancel(p_id bigint, p_why text default '') returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare d gw_sign_docs; who text := gw_actor();
begin
  if not gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요'; end if;
  select * into d from gw_sign_docs where id=p_id for update;
  if d.id is null then raise exception '없는 계약서예요'; end if;
  if d.status='완료' then raise exception '서명이 끝난 계약서는 취소할 수 없어요'; end if;
  if d.status='취소' then return jsonb_build_object('ok',true); end if;
  update gw_sign_docs set status='취소', canceled_at=now() where id=p_id;
  perform gw_sign_log(p_id,null,'취소',who,jsonb_build_object('why',left(coalesce(p_why,''),200)));
  return jsonb_build_object('ok',true);
end $f$;

-- 보낸 기록 (카톡·문자 직접 보내기 / 알림톡 자동)
create or replace function public.gw_sign_sent(p_party bigint, p_via text) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare x gw_sign_parties; who text := gw_actor();
begin
  if not gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요'; end if;
  select * into x from gw_sign_parties where id=p_party;
  if x.id is null then raise exception '없는 서명자예요'; end if;
  update gw_sign_parties set sent_at=now(), sent_via=left(coalesce(p_via,''),20) where id=p_party;
  perform gw_sign_log(x.doc_id,x.id,'서명 요청 보냄',who,jsonb_build_object('via',left(coalesce(p_via,''),20),'to',gw_sign_mask(x.phone)));
  return jsonb_build_object('ok',true);
end $f$;

-- ── 서명자(로그인 없음, 링크 토큰) ──
create or replace function public.gw_portal_sign_get(p_token text) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare x gw_sign_parties; d gw_sign_docs; r jsonb;
begin
  if coalesce(p_token,'') !~ '^[0-9a-f]{36}$' then raise exception '링크가 맞지 않아요'; end if;
  select * into x from gw_sign_parties where token=p_token;
  if x.id is null then raise exception '링크가 맞지 않아요'; end if;
  select * into d from gw_sign_docs where id=x.doc_id;
  if d.status='작성중' then raise exception '아직 준비 중인 문서예요'; end if;
  if x.status='대기' and d.status='진행' then
    update gw_sign_parties set status='열람', opened_at=now() where id=x.id returning * into x;
    perform gw_sign_log(d.id,x.id,'열람',x.name);
  end if;
  r := jsonb_build_object('doc',gw_sign_doc_json(d,false),'me',jsonb_build_object('id',x.id,'name',x.name,'role',x.role,'phone',gw_sign_mask(x.phone),'status',x.status,
        'verified',x.verified_at is not null and x.verified_at>now()-interval '30 minutes','locked',x.locked_until is not null and x.locked_until>now()));
  if d.status='완료' then r := r || jsonb_build_object('events',gw_sign_events_json(d.id),'chain_ok',gw_sign_chain_ok(d.id)); end if;
  return r;
end $f$;

-- 본인 확인: 지금은 등록된 휴대폰 번호 전체 입력(링크가 그 번호로 간다). 알림톡 연결 뒤 인증번호로 바꾼다.
create or replace function public.gw_portal_sign_verify(p_token text, p_phone text) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare x gw_sign_parties; d gw_sign_docs;
begin
  select * into x from gw_sign_parties where token=coalesce(p_token,'') for update;
  if x.id is null then raise exception '링크가 맞지 않아요'; end if;
  select * into d from gw_sign_docs where id=x.doc_id;
  if d.status<>'진행' then raise exception '지금은 서명할 수 없는 문서예요(%)', d.status; end if;
  if x.status='서명' then raise exception '이미 서명했어요'; end if;
  if x.locked_until is not null and x.locked_until>now() then raise exception '여러 번 틀려서 10분 동안 막혔어요. 잠시 뒤 다시 해 주세요'; end if;
  if gw_sign_digits(p_phone)<>x.phone then
    update gw_sign_parties set fails=fails+1, locked_until=case when fails+1>=5 then now()+interval '10 minutes' else null end where id=x.id;
    perform gw_sign_log(d.id,x.id,'본인 확인 실패',x.name,jsonb_build_object('fails',x.fails+1));
    return jsonb_build_object('ok',false,'left',greatest(0,4-x.fails));
  end if;
  update gw_sign_parties set status='확인', verified_at=now(), verify_method='휴대폰 번호 확인', fails=0, locked_until=null where id=x.id;
  perform gw_sign_log(d.id,x.id,'본인 확인',x.name,jsonb_build_object('method','휴대폰 번호 확인','phone',gw_sign_mask(x.phone)));
  return jsonb_build_object('ok',true);
end $f$;

create or replace function public.gw_portal_sign_submit(p_token text, p_img text, p_doc_hash text, p_agree boolean) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare x gw_sign_parties; d gw_sign_docs; sh text; h jsonb := gw_sign_req(); left_n int; fh text;
begin
  select * into x from gw_sign_parties where token=coalesce(p_token,'') for update;
  if x.id is null then raise exception '링크가 맞지 않아요'; end if;
  select * into d from gw_sign_docs where id=x.doc_id for update;
  if d.status<>'진행' then raise exception '지금은 서명할 수 없는 문서예요(%)', d.status; end if;
  if x.status='서명' then raise exception '이미 서명했어요'; end if;
  if x.verified_at is null or x.verified_at<now()-interval '30 minutes' then raise exception '본인 확인을 다시 해 주세요'; end if;
  if p_agree is not true then raise exception '내용에 동의해야 서명할 수 있어요'; end if;
  if coalesce(p_doc_hash,'')<>d.doc_hash then raise exception '문서가 바뀌었어요. 화면을 새로 열어 주세요'; end if;
  if coalesce(p_img,'') !~ '^data:image/png;base64,[A-Za-z0-9+/=]+$' or length(p_img)>400000 or length(p_img)<800 then raise exception '서명을 다시 그려 주세요'; end if;
  sh := gw_sign_sha(p_img);
  update gw_sign_parties set status='서명', signed_at=now(), sign_img=p_img, sign_hash=sh,
    sign_ip=left(trim(split_part(coalesce(h->>'cf-connecting-ip',h->>'x-real-ip',h->>'x-forwarded-for',''),',',1)),60), sign_ua=left(coalesce(h->>'user-agent',''),300)
    where id=x.id;
  perform gw_sign_log(d.id,x.id,'서명',x.name,jsonb_build_object('doc_hash',d.doc_hash,'sign_hash',sh,'agree','위 문서의 내용을 확인했고, 전자서명으로 체결하는 것에 동의합니다'));
  select count(*) into left_n from gw_sign_parties where doc_id=d.id and status<>'서명';
  if left_n=0 then
    fh := gw_sign_sha(d.doc_hash||'|'||(select string_agg(sign_hash,'|' order by ord) from gw_sign_parties where doc_id=d.id));
    update gw_sign_docs set status='완료', done_at=now(), final_hash=fh where id=d.id;
    perform gw_sign_log(d.id,null,'모두 서명 완료','',jsonb_build_object('final_hash',fh));
  end if;
  return jsonb_build_object('ok',true,'done',left_n=0);
end $f$;

revoke all on function public.gw_sign_log(bigint,bigint,text,text,jsonb) from public, anon, authenticated;
revoke all on function public.gw_sign_new(jsonb), public.gw_sign_seal(bigint,jsonb), public.gw_sign_list(int), public.gw_sign_detail(bigint), public.gw_sign_cancel(bigint,text), public.gw_sign_sent(bigint,text) from anon;
grant execute on function public.gw_portal_sign_get(text), public.gw_portal_sign_verify(text,text), public.gw_portal_sign_submit(text,text,text,boolean) to anon, authenticated;
notify pgrst, 'reload schema';
