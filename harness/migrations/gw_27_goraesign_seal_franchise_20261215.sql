-- 2026-12-15 고래싸인: 회사 인감 · 가맹사업법 숙려기간 · 150쪽
-- 김익현 이사: 법인 인감 이미지, 가맹계약서·정보공개서(2026.12.02 등록본) 전달 → 고래싸인에 반영
-- 1) 회사 인감: 관리자가 등록(gw_sign_seal_set) → 본사가 보낼 때 "요청자 입력란(party 0)"에 회사 인감을 미리 찍는다.
--    입력란 값은 'seal:<인감 지문>' 이고 입력란 지문(fields_hash)에 들어가므로 보낸 뒤에는 바꿀 수 없다. 관리자만 찍을 수 있고, 찍으면 감사 기록에 남는다.
-- 2) 가맹사업법 제7조 제3항·제11조 제1항: 정보공개서·가맹계약서를 준 날부터 14일(변호사·가맹거래사 자문 시 7일)이 지나야 가맹계약 체결 가능.
--    종류 '정보공개서 제공' 문서의 수령 확인(서명) 날짜, 또는 고래싸인 밖에서 준 날짜를 근거로, 종류 '가맹계약서'는 기간이 지나기 전에는 만들 수 없다.
-- 3) 쪽 수 한도 60 → 150 (정보공개서는 60쪽을 넘는다)

create table if not exists public.gw_sign_seals(hash text primary key, img text not null, created_by text, created_at timestamptz not null default now());
alter table public.gw_sign_seals enable row level security;
alter table public.gw_sign_docs add column if not exists meta jsonb not null default '{}'::jsonb;

create or replace function public.gw_sign_fields_ok(t text, n_pages integer, n_parties integer) returns boolean language plpgsql immutable as $f$
declare j jsonb; e jsonb;
begin
  if coalesce(t,'')='' then return true; end if;
  begin j := t::jsonb; exception when others then return false; end;
  if jsonb_typeof(j)<>'array' or jsonb_array_length(j)>300 then return false; end if;
  for e in select * from jsonb_array_elements(j) loop
    if coalesce(e->>'id','') !~ '^[a-z0-9]{1,16}$' then return false; end if;
    if coalesce(e->>'type','') not in ('sign','stamp','date','text','check') then return false; end if;
    if (e->>'page')::int<0 or (e->>'page')::int>=n_pages then return false; end if;
    if (e->>'party')::int<0 or (e->>'party')::int>n_parties then return false; end if;
    if (e->>'party')::int=0 and (e->>'type' not in ('text','check','stamp') or coalesce(e->>'val','')='') then return false; end if;
    if (e->>'party')::int=0 and e->>'type'='stamp' and e->>'val' !~ '^seal:[0-9a-f]{64}$' then return false; end if;
    if (e->>'x')::numeric<0 or (e->>'y')::numeric<0 or (e->>'w')::numeric<=0 or (e->>'h')::numeric<=0 or (e->>'x')::numeric+(e->>'w')::numeric>1.001 or (e->>'y')::numeric+(e->>'h')::numeric>1.001 then return false; end if;
  end loop;
  if (select count(distinct x->>'id') from jsonb_array_elements(j) x)<>jsonb_array_length(j) then return false; end if;
  return true;
end $f$;

-- 회사 인감 등록 (관리자만). 그림은 투명 배경 PNG data URL
create or replace function public.gw_sign_seal_set(p_img text) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare who text := gw_actor(); h text;
begin
  if not gw_is_admin() then raise exception '관리자만 회사 인감을 바꿀 수 있어요'; end if;
  if coalesce(p_img,'') !~ '^data:image/png;base64,[A-Za-z0-9+/=]+$' then raise exception 'PNG 그림만 돼요'; end if;
  if length(p_img)>300000 then raise exception '인감 그림이 너무 커요'; end if;
  h := gw_sign_sha(p_img);
  insert into gw_sign_seals(hash,img,created_by) values(h,p_img,who) on conflict (hash) do nothing;
  insert into gw_sign_cfg(k,v,updated_by) values('seal_hash',h,who) on conflict (k) do update set v=excluded.v, updated_at=now(), updated_by=excluded.updated_by;
  insert into gw_log(who,action,detail) values(who,'고래싸인 회사 인감 등록',h);
  return jsonb_build_object('ok',true,'hash',h);
end $f$;

create or replace function public.gw_sign_seal_get() returns jsonb language plpgsql stable security definer set search_path to 'public' as $f$
declare h text;
begin
  if not gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요'; end if;
  select v into h from gw_sign_cfg where k='seal_hash';
  if h is null then return null; end if;
  return (select jsonb_build_object('hash',s.hash,'img',s.img,'by',s.created_by,'at',s.created_at,'can_use',gw_is_admin()) from gw_sign_seals s where s.hash=h);
end $f$;

create or replace function public.gw_sign_cfg_state() returns jsonb language plpgsql stable security definer set search_path to 'public' as $f$
begin
  if not gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요'; end if;
  return jsonb_build_object('on',gw_sign_kakao_on(),'has',coalesce((select jsonb_object_agg(k,true) from gw_sign_cfg where v<>'' and k<>'seal_hash'),'{}'::jsonb),'admin',gw_is_admin(),
    'seal',(select v from gw_sign_cfg where k='seal_hash'));
end $f$;

-- 정보공개서 제공 일자 (수령 확인 서명일, 한국 날짜). 종류 '정보공개서 제공' + 완료 + 그 번호로 서명한 사람
create or replace function public.gw_sign_fr_given(p_doc bigint, p_phones text[]) returns jsonb language sql stable set search_path to 'public' as $f$
  select jsonb_build_object('doc',d.id,'title',d.title,'date',to_char((x.signed_at at time zone 'Asia/Seoul')::date,'YYYY-MM-DD'),'with_contract',coalesce((d.meta->>'with_contract')::boolean,false),'name',x.name,'phone',x.phone)
  from gw_sign_docs d join gw_sign_parties x on x.doc_id=d.id
  where d.id=p_doc and d.kind='정보공개서 제공' and d.status='완료' and x.status='서명' and x.phone = any(p_phones)
  order by x.signed_at desc limit 1
$f$;

-- 휴대폰 번호로 정보공개서 수령 기록 찾기 (본사 화면)
create or replace function public.gw_sign_fr_lookup(p_phone text) returns jsonb language plpgsql stable security definer set search_path to 'public' as $f$
declare ph text := gw_sign_digits(p_phone);
begin
  if not gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요'; end if;
  return coalesce((select jsonb_agg(r order by r->>'date' desc) from (
    select jsonb_build_object('doc',d.id,'title',d.title,'date',to_char((x.signed_at at time zone 'Asia/Seoul')::date,'YYYY-MM-DD'),'name',x.name,
      'with_contract',coalesce((d.meta->>'with_contract')::boolean,false),
      'ok14',to_char((x.signed_at at time zone 'Asia/Seoul')::date+15,'YYYY-MM-DD'),'ok7',to_char((x.signed_at at time zone 'Asia/Seoul')::date+8,'YYYY-MM-DD')) r
    from gw_sign_docs d join gw_sign_parties x on x.doc_id=d.id
    where d.kind='정보공개서 제공' and d.status='완료' and x.status='서명' and x.phone=ph) t),'[]'::jsonb);
end $f$;

-- 가맹계약서 숙려기간 검사 → 통과하면 meta 에 근거를 남긴다
create or replace function public.gw_sign_fr_check(p jsonb, p_phones text[]) returns jsonb language plpgsql stable set search_path to 'public' as $f$
declare m jsonb := coalesce(p->'meta','{}'::jsonb); g jsonb; di date; dc date; adv boolean := coalesce((m->>'advised')::boolean,false); n int; pd date; td date := (now() at time zone 'Asia/Seoul')::date; ok date;
begin
  if nullif(m->>'fr_doc','') is not null then
    g := gw_sign_fr_given((m->>'fr_doc')::bigint, p_phones);
    if g is null then raise exception '고른 정보공개서 수령 기록을 찾을 수 없어요. 같은 휴대폰 번호로 수령 확인을 마친 문서여야 해요'; end if;
    di := (g->>'date')::date; if (g->>'with_contract')::boolean then dc := di; end if;
  end if;
  if coalesce(m->>'ext_info','')<>'' then if m->>'ext_info' !~ '^\d{4}-\d{2}-\d{2}$' then raise exception '정보공개서를 준 날짜를 확인해 주세요'; end if; di := coalesce(di,(m->>'ext_info')::date); end if;
  if coalesce(m->>'ext_contract','')<>'' then if m->>'ext_contract' !~ '^\d{4}-\d{2}-\d{2}$' then raise exception '가맹계약서를 준 날짜를 확인해 주세요'; end if; dc := coalesce(dc,(m->>'ext_contract')::date); end if;
  if di is null then raise exception '가맹사업법 제7조: 정보공개서를 준 기록이 있어야 가맹계약서를 보낼 수 있어요. "정보공개서 제공"으로 먼저 수령 확인을 받거나, 고래싸인 밖에서 준 날짜를 적어 주세요'; end if;
  if dc is null then raise exception '가맹사업법 제11조: 가맹계약서(안)를 미리 준 기록이 있어야 해요. 정보공개서와 함께 줬다면 그 문서에 "가맹계약서(안)도 함께 넣음"을 켜고 보내야 하고, 따로 줬다면 준 날짜를 적어 주세요'; end if;
  if di>td or dc>td then raise exception '준 날짜가 오늘보다 뒤예요'; end if;
  n := case when adv then 7 else 14 end; pd := greatest(di,dc); ok := pd+n+1;
  if td < ok then raise exception '가맹사업법 제7조·제11조: 정보공개서·가맹계약서를 준 날(%)부터 %일이 지나야 계약할 수 있어요. %부터 보낼 수 있어요', to_char(pd,'YYYY-MM-DD'), n, to_char(ok,'YYYY-MM-DD'); end if;
  return jsonb_build_object('fr_doc',nullif(m->>'fr_doc',''),'info_given',to_char(di,'YYYY-MM-DD'),'contract_given',to_char(dc,'YYYY-MM-DD'),'ext_how',left(coalesce(m->>'ext_how',''),40),
    'advised',adv,'advised_by',left(coalesce(m->>'advised_by',''),60),'days',n,'ok_from',to_char(ok,'YYYY-MM-DD'));
end $f$;

create or replace function public.gw_sign_new(p jsonb) returns jsonb language plpgsql security definer set search_path to 'public', 'extensions' as $f$
declare d gw_sign_docs; who text := gw_actor(); it jsonb; n int := 0; ph text; tk text; pv bigint := nullif(p->>'prev_id','')::bigint; ex timestamptz; cc jsonb := '[]'::jsonb; ar jsonb := '[]'::jsonb; e jsonb;
  kd text := left(coalesce(nullif(trim(p->>'kind'),''),'계약서'),30); mt jsonb := '{}'::jsonb; phs text[];
begin
  if not gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요'; end if;
  if coalesce(trim(p->>'title'),'')='' then raise exception '계약서 이름을 적어 주세요'; end if;
  if jsonb_typeof(p->'parties')<>'array' or jsonb_array_length(p->'parties')=0 then raise exception '서명할 사람을 한 명 이상 넣어 주세요'; end if;
  if jsonb_array_length(p->'parties')>10 then raise exception '서명할 사람은 10명까지예요'; end if;
  if pv is not null and not exists(select 1 from gw_sign_docs where id=pv) then raise exception '이전 버전을 찾을 수 없어요'; end if;
  if coalesce(p->>'expires','')<>'' then
    if p->>'expires' !~ '^\d{4}-\d{2}-\d{2}$' or (p->>'expires')::date < (now() at time zone 'Asia/Seoul')::date then raise exception '서명 기한은 오늘이나 그 뒤 날짜로 정해 주세요'; end if;
    ex := ((p->>'expires')||' 23:59:59')::timestamp at time zone 'Asia/Seoul';
  end if;
  select array_agg(gw_sign_digits(x->>'phone')) into phs from jsonb_array_elements(p->'parties') x where coalesce(x->>'role','')<>'본사';
  if kd='가맹계약서' then mt := gw_sign_fr_check(p, coalesce(phs,'{}'::text[]));
  elsif kd='정보공개서 제공' then mt := jsonb_build_object('with_contract',coalesce((p->'meta'->>'with_contract')::boolean,false));
  end if;
  for e in select * from jsonb_array_elements(coalesce(p->'cc','[]'::jsonb)) loop
    if coalesce(trim(e->>'name'),'')='' and gw_sign_digits(e->>'phone')='' then continue; end if;
    if gw_sign_digits(e->>'phone') !~ '^01[016789]\d{7,8}$' then raise exception '참조자(%) 휴대폰 번호를 확인해 주세요', e->>'name'; end if;
    cc := cc || jsonb_build_array(jsonb_build_object('name',left(coalesce(trim(e->>'name'),'참조자'),40),'phone',gw_sign_digits(e->>'phone')));
  end loop;
  if jsonb_array_length(cc)>5 then raise exception '참조자는 5명까지예요'; end if;
  for e in select * from jsonb_array_elements(coalesce(p->'attach_req','[]'::jsonb)) loop
    if coalesce(trim(e->>'label'),'')='' then continue; end if;
    if (e->>'party')::int<1 or (e->>'party')::int>jsonb_array_length(p->'parties') then raise exception '첨부 요청 대상이 맞지 않아요'; end if;
    ar := ar || jsonb_build_array(jsonb_build_object('id','a'||(jsonb_array_length(ar)+1),'party',(e->>'party')::int,'label',left(trim(e->>'label'),60),'req',coalesce((e->>'req')::boolean,true)));
  end loop;
  if jsonb_array_length(ar)>10 then raise exception '첨부 요청은 10개까지예요'; end if;
  insert into gw_sign_docs(title,kind,msg,dir,src_name,created_by,ordered,terms,prev_id,expires_at,cc,attach_req,meta)
    values(left(trim(p->>'title'),120),kd,left(coalesce(p->>'msg',''),300),
           encode(gen_random_bytes(12),'hex'),left(coalesce(p->>'src_name',''),200),coalesce(who,''),coalesce((p->>'ordered')::boolean,false),left(coalesce(p->>'terms',''),5000),pv,ex,cc,ar,mt) returning * into d;
  for it in select * from jsonb_array_elements(p->'parties') loop
    n := n+1; ph := gw_sign_digits(it->>'phone');
    if coalesce(trim(it->>'name'),'')='' then raise exception '%번째 서명자 이름이 비었어요', n; end if;
    if ph !~ '^01[016789]\d{7,8}$' then raise exception '%번째 서명자(%) 휴대폰 번호를 확인해 주세요', n, it->>'name'; end if;
    tk := encode(gen_random_bytes(18),'hex');
    insert into gw_sign_parties(doc_id,ord,name,phone,role,token) values(d.id,n,left(trim(it->>'name'),40),ph,left(coalesce(nullif(trim(it->>'role'),''),'서명자'),30),tk);
  end loop;
  perform gw_sign_log(d.id,null,'만듦',who,jsonb_build_object('title',d.title,'parties',n,'src',d.src_name,'ordered',d.ordered,'prev_id',pv,'expires',p->>'expires','cc',jsonb_array_length(cc),'attach_req',jsonb_array_length(ar))||case when mt<>'{}'::jsonb then jsonb_build_object('meta',mt) else '{}'::jsonb end);
  if pv is not null then perform gw_sign_log(pv,null,'새 버전 만듦',who,jsonb_build_object('next_id',d.id)); end if;
  return jsonb_build_object('id',d.id,'dir',d.dir,'meta',mt);
end $f$;

create or replace function public.gw_sign_seal(p_id bigint, p jsonb) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare d gw_sign_docs; who text := gw_actor(); ph text; pg jsonb; ft text := coalesce(p->>'fields_txt',''); fh text := ''; np int; sh text[]; cur text;
begin
  if not gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요'; end if;
  select * into d from gw_sign_docs where id=p_id for update;
  if d.id is null then raise exception '없는 계약서예요'; end if;
  if d.status<>'작성중' then raise exception '이미 보낸 계약서는 바꿀 수 없어요'; end if;
  pg := p->'pages';
  if jsonb_typeof(pg)<>'array' or jsonb_array_length(pg)=0 or jsonb_array_length(pg)>150 then raise exception '쪽 그림이 없거나 150쪽이 넘어요'; end if;
  if exists(select 1 from jsonb_array_elements(pg) x where (x->>'path') not like 'sign/'||d.dir||'/%' or coalesce(x->>'hash','') !~ '^[0-9a-f]{64}$') then raise exception '쪽 그림 정보가 맞지 않아요'; end if;
  if coalesce(p->>'src_path','') not like 'sign/'||d.dir||'/%' or coalesce(p->>'src_hash','') !~ '^[0-9a-f]{64}$' then raise exception '원본 파일 정보가 맞지 않아요'; end if;
  select count(*) into np from gw_sign_parties where doc_id=p_id;
  if ft in ('[]') then ft := ''; end if;
  if length(ft)>200000 or not gw_sign_fields_ok(ft, jsonb_array_length(pg), np) then raise exception '서명 칸 정보가 맞지 않아요'; end if;
  if ft<>'' then
    select array_agg(distinct substr(x->>'val',6)) into sh from jsonb_array_elements(ft::jsonb) x where (x->>'party')::int=0 and x->>'type'='stamp';
    if sh is not null then
      if not gw_is_admin() then raise exception '회사 인감은 관리자만 찍을 수 있어요'; end if;
      select v into cur from gw_sign_cfg where k='seal_hash';
      if cur is null or exists(select 1 from unnest(sh) s where s<>cur) then raise exception '회사 인감이 바뀌었어요. 인감 칸을 지우고 다시 놓아 주세요'; end if;
    end if;
    fh := gw_sign_sha(ft);
  end if;
  ph := gw_sign_sha(d.title||'|'||(p->>'src_hash')||'|'||(select string_agg(x->>'hash','|' order by o) from jsonb_array_elements(pg) with ordinality t(x,o))||case when fh<>'' then '|'||fh else '' end);
  update gw_sign_docs set pages=pg, src_path=p->>'src_path', src_hash=p->>'src_hash', fields_txt=ft, fields_hash=fh, doc_hash=ph, status='진행', sealed_at=now() where id=p_id;
  perform gw_sign_log(p_id,null,'봉인',who,jsonb_build_object('doc_hash',ph,'src_hash',p->>'src_hash','pages',jsonb_array_length(pg),'fields_hash',fh));
  if sh is not null then perform gw_sign_log(p_id,null,'회사 인감 날인',who,jsonb_build_object('seal',cur)); end if;
  return jsonb_build_object('ok',true,'doc_hash',ph);
end $f$;

create or replace function public.gw_sign_doc_json(d gw_sign_docs, p_full boolean) returns jsonb language sql stable set search_path to 'public' as $f$
  select jsonb_build_object('id',d.id,'title',d.title,'kind',d.kind,'msg',d.msg,'src_name',d.src_name,'src_hash',d.src_hash,
    'n_pages',jsonb_array_length(d.pages),'doc_hash',d.doc_hash,'status',case when gw_sign_expired(d) then '기한 지남' else d.status end,'created_by',d.created_by,'created_at',d.created_at,
    'sealed_at',d.sealed_at,'done_at',d.done_at,'canceled_at',d.canceled_at,'final_hash',d.final_hash,'expires_at',d.expires_at,
    'ordered',d.ordered,'fields_txt',d.fields_txt,'fields_hash',d.fields_hash,'terms',d.terms,'prev_id',d.prev_id,'reject_reason',d.reject_reason,'rejected_at',d.rejected_at,
    'attach_req',d.attach_req,'cc',case when p_full then d.cc else (select coalesce(jsonb_agg(jsonb_build_object('name',c->>'name')),'[]'::jsonb) from jsonb_array_elements(d.cc) c) end,
    'meta',d.meta,
    'seals',(select jsonb_object_agg(s.hash,s.img) from gw_sign_seals s where coalesce(d.fields_txt,'') like '%seal:'||s.hash||'%'),
    'next_id',(select max(n.id) from gw_sign_docs n where n.prev_id=d.id),
    'parties',coalesce((select jsonb_agg(gw_sign_party_json(x,p_full) order by x.ord) from gw_sign_parties x where x.doc_id=d.id),'[]'::jsonb))
$f$;

revoke all on function public.gw_sign_fr_given(bigint,text[]) from public, anon, authenticated;
revoke all on function public.gw_sign_fr_check(jsonb,text[]) from public, anon, authenticated;
revoke all on function public.gw_sign_seal_set(text), public.gw_sign_seal_get(), public.gw_sign_fr_lookup(text) from public, anon;
grant execute on function public.gw_sign_seal_set(text), public.gw_sign_seal_get(), public.gw_sign_fr_lookup(text) to authenticated;
