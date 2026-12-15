-- 2026-12-15 고래 전자계약 v2 (최인식 의장: "거래처간 계약이나 프로모션 광선비등은 전자서명 또는 그에 준한 방식으로 양측 크로스 체킹 및 승인")
-- 더한 것: 문서 위 칸(서명·도장·날짜·글·체크, 본사가 미리 채우는 글 포함) / 순서 서명 / 반려·수정 요청 / 고쳐서 다시 보내기(이전 버전 연결) / 특약
-- 칸 정보(fields_txt)는 브라우저가 만든 JSON 글자 그대로 봉인한다. 문서 지문 = 제목|원본 지문|쪽 지문들|칸 지문(있을 때만)

alter table public.gw_sign_docs add column if not exists ordered boolean not null default false;
alter table public.gw_sign_docs add column if not exists fields_txt text not null default '';
alter table public.gw_sign_docs add column if not exists fields_hash text not null default '';
alter table public.gw_sign_docs add column if not exists terms text not null default '';
alter table public.gw_sign_docs add column if not exists prev_id bigint references public.gw_sign_docs(id);
alter table public.gw_sign_docs add column if not exists reject_reason text not null default '';
alter table public.gw_sign_docs add column if not exists rejected_at timestamptz;
alter table public.gw_sign_docs drop constraint if exists gw_sign_docs_status_check;
alter table public.gw_sign_docs add constraint gw_sign_docs_status_check check (status in ('작성중','진행','완료','취소','반려'));
alter table public.gw_sign_parties add column if not exists vals jsonb not null default '{}'::jsonb;
alter table public.gw_sign_parties add column if not exists reject_reason text not null default '';
alter table public.gw_sign_parties drop constraint if exists gw_sign_parties_status_check;
alter table public.gw_sign_parties add constraint gw_sign_parties_status_check check (status in ('대기','열람','확인','서명','반려'));

create or replace function public.gw_sign_new(p jsonb) returns jsonb language plpgsql security definer set search_path to 'public','extensions' as $f$
declare d gw_sign_docs; who text := gw_actor(); it jsonb; n int := 0; ph text; tk text; pv bigint := nullif(p->>'prev_id','')::bigint;
begin
  if not gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요'; end if;
  if coalesce(trim(p->>'title'),'')='' then raise exception '계약서 이름을 적어 주세요'; end if;
  if jsonb_typeof(p->'parties')<>'array' or jsonb_array_length(p->'parties')=0 then raise exception '서명할 사람을 한 명 이상 넣어 주세요'; end if;
  if jsonb_array_length(p->'parties')>10 then raise exception '서명할 사람은 10명까지예요'; end if;
  if pv is not null and not exists(select 1 from gw_sign_docs where id=pv) then raise exception '이전 버전을 찾을 수 없어요'; end if;
  insert into gw_sign_docs(title,kind,msg,dir,src_name,created_by,ordered,terms,prev_id)
    values(left(trim(p->>'title'),120),left(coalesce(nullif(trim(p->>'kind'),''),'계약서'),30),left(coalesce(p->>'msg',''),300),
           encode(gen_random_bytes(12),'hex'),left(coalesce(p->>'src_name',''),200),coalesce(who,''),coalesce((p->>'ordered')::boolean,false),left(coalesce(p->>'terms',''),5000),pv) returning * into d;
  for it in select * from jsonb_array_elements(p->'parties') loop
    n := n+1; ph := gw_sign_digits(it->>'phone');
    if coalesce(trim(it->>'name'),'')='' then raise exception '%번째 서명자 이름이 비었어요', n; end if;
    if ph !~ '^01[016789]\d{7,8}$' then raise exception '%번째 서명자(%) 휴대폰 번호를 확인해 주세요', n, it->>'name'; end if;
    tk := encode(gen_random_bytes(18),'hex');
    insert into gw_sign_parties(doc_id,ord,name,phone,role,token) values(d.id,n,left(trim(it->>'name'),40),ph,left(coalesce(nullif(trim(it->>'role'),''),'서명자'),30),tk);
  end loop;
  perform gw_sign_log(d.id,null,'만듦',who,jsonb_build_object('title',d.title,'parties',n,'src',d.src_name,'ordered',d.ordered,'prev_id',pv));
  if pv is not null then perform gw_sign_log(pv,null,'새 버전 만듦',who,jsonb_build_object('next_id',d.id)); end if;
  return jsonb_build_object('id',d.id,'dir',d.dir);
end $f$;

-- 칸 검사: [{id,page,x,y,w,h,type,party,label,req,val}] (x,y,w,h 는 쪽 크기 대비 0~1)
create or replace function public.gw_sign_fields_ok(t text, n_pages int, n_parties int) returns boolean language plpgsql immutable as $f$
declare j jsonb; e jsonb;
begin
  if coalesce(t,'')='' then return true; end if;
  begin j := t::jsonb; exception when others then return false; end;
  if jsonb_typeof(j)<>'array' or jsonb_array_length(j)>300 then return false; end if;
  for e in select * from jsonb_array_elements(j) loop
    if coalesce(e->>'id','') !~ '^[a-z0-9]{1,16}$' then return false; end if;
    if coalesce(e->>'type','') not in ('sign','stamp','date','text','check') then return false; end if;
    if (e->>'page')::int<0 or (e->>'page')::int>=n_pages then return false; end if;
    if (e->>'party')::int<0 or (e->>'party')::int>n_parties then return false; end if;   -- 0 = 본사가 미리 채움
    if (e->>'party')::int=0 and (e->>'type' not in ('text','check') or coalesce(e->>'val','')='') then return false; end if;
    if (e->>'x')::numeric<0 or (e->>'y')::numeric<0 or (e->>'w')::numeric<=0 or (e->>'h')::numeric<=0 or (e->>'x')::numeric+(e->>'w')::numeric>1.001 or (e->>'y')::numeric+(e->>'h')::numeric>1.001 then return false; end if;
  end loop;
  if (select count(distinct x->>'id') from jsonb_array_elements(j) x)<>jsonb_array_length(j) then return false; end if;
  return true;
end $f$;

create or replace function public.gw_sign_seal(p_id bigint, p jsonb) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare d gw_sign_docs; who text := gw_actor(); ph text; pg jsonb; ft text := coalesce(p->>'fields_txt',''); fh text := ''; np int;
begin
  if not gw_hq_ok() then raise exception '고래웨어에 로그인해야 해요'; end if;
  select * into d from gw_sign_docs where id=p_id for update;
  if d.id is null then raise exception '없는 계약서예요'; end if;
  if d.status<>'작성중' then raise exception '이미 보낸 계약서는 바꿀 수 없어요'; end if;
  pg := p->'pages';
  if jsonb_typeof(pg)<>'array' or jsonb_array_length(pg)=0 or jsonb_array_length(pg)>60 then raise exception '쪽 그림이 없어요'; end if;
  if exists(select 1 from jsonb_array_elements(pg) x where (x->>'path') not like 'sign/'||d.dir||'/%' or coalesce(x->>'hash','') !~ '^[0-9a-f]{64}$') then raise exception '쪽 그림 정보가 맞지 않아요'; end if;
  if coalesce(p->>'src_path','') not like 'sign/'||d.dir||'/%' or coalesce(p->>'src_hash','') !~ '^[0-9a-f]{64}$' then raise exception '원본 파일 정보가 맞지 않아요'; end if;
  select count(*) into np from gw_sign_parties where doc_id=p_id;
  if ft in ('[]') then ft := ''; end if;
  if length(ft)>200000 or not gw_sign_fields_ok(ft, jsonb_array_length(pg), np) then raise exception '서명 칸 정보가 맞지 않아요'; end if;
  if ft<>'' then fh := gw_sign_sha(ft); end if;
  ph := gw_sign_sha(d.title||'|'||(p->>'src_hash')||'|'||(select string_agg(x->>'hash','|' order by o) from jsonb_array_elements(pg) with ordinality t(x,o))||case when fh<>'' then '|'||fh else '' end);
  update gw_sign_docs set pages=pg, src_path=p->>'src_path', src_hash=p->>'src_hash', fields_txt=ft, fields_hash=fh, doc_hash=ph, status='진행', sealed_at=now() where id=p_id;
  perform gw_sign_log(p_id,null,'봉인',who,jsonb_build_object('doc_hash',ph,'src_hash',p->>'src_hash','pages',jsonb_array_length(pg),'fields_hash',fh));
  return jsonb_build_object('ok',true,'doc_hash',ph);
end $f$;

create or replace function public.gw_sign_party_json(x gw_sign_parties, p_full boolean) returns jsonb language sql stable set search_path to 'public' as $f$
  select jsonb_build_object('id',x.id,'ord',x.ord,'name',x.name,'role',x.role,'phone',case when p_full then x.phone else gw_sign_mask(x.phone) end,
    'status',x.status,'opened_at',x.opened_at,'verified_at',x.verified_at,'verify_method',x.verify_method,'signed_at',x.signed_at,
    'sign_img',x.sign_img,'sign_hash',x.sign_hash,'sign_ip',x.sign_ip,'sent_at',x.sent_at,'sent_via',x.sent_via,'vals',x.vals,'reject_reason',x.reject_reason)
    || case when p_full then jsonb_build_object('token',x.token) else '{}'::jsonb end
$f$;

create or replace function public.gw_sign_doc_json(d gw_sign_docs, p_full boolean) returns jsonb language sql stable set search_path to 'public' as $f$
  select jsonb_build_object('id',d.id,'title',d.title,'kind',d.kind,'msg',d.msg,'src_name',d.src_name,'src_hash',d.src_hash,
    'n_pages',jsonb_array_length(d.pages),'doc_hash',d.doc_hash,'status',d.status,'created_by',d.created_by,'created_at',d.created_at,
    'sealed_at',d.sealed_at,'done_at',d.done_at,'canceled_at',d.canceled_at,'final_hash',d.final_hash,
    'ordered',d.ordered,'fields_txt',d.fields_txt,'fields_hash',d.fields_hash,'terms',d.terms,'prev_id',d.prev_id,'reject_reason',d.reject_reason,'rejected_at',d.rejected_at,
    'next_id',(select max(n.id) from gw_sign_docs n where n.prev_id=d.id),
    'parties',coalesce((select jsonb_agg(gw_sign_party_json(x,p_full) order by x.ord) from gw_sign_parties x where x.doc_id=d.id),'[]'::jsonb))
$f$;

create or replace function public.gw_sign_turn_ok(x gw_sign_parties) returns boolean language sql stable set search_path to 'public' as $f$
  select not d.ordered or not exists(select 1 from gw_sign_parties q where q.doc_id=x.doc_id and q.ord<x.ord and q.status<>'서명') from gw_sign_docs d where d.id=x.doc_id
$f$;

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
  r := jsonb_build_object('doc',gw_sign_doc_json(d,false),'me',jsonb_build_object('id',x.id,'ord',x.ord,'name',x.name,'role',x.role,'phone',gw_sign_mask(x.phone),'status',x.status,
        'verified',x.verified_at is not null and x.verified_at>now()-interval '30 minutes','locked',x.locked_until is not null and x.locked_until>now(),'turn',gw_sign_turn_ok(x)));
  if d.status in ('완료','반려') then r := r || jsonb_build_object('events',gw_sign_events_json(d.id),'chain_ok',gw_sign_chain_ok(d.id)); end if;
  return r;
end $f$;

create or replace function public.gw_portal_sign_verify(p_token text, p_phone text) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare x gw_sign_parties; d gw_sign_docs;
begin
  select * into x from gw_sign_parties where token=coalesce(p_token,'') for update;
  if x.id is null then raise exception '링크가 맞지 않아요'; end if;
  select * into d from gw_sign_docs where id=x.doc_id;
  if d.status<>'진행' then raise exception '지금은 서명할 수 없는 문서예요(%)', d.status; end if;
  if x.status='서명' then raise exception '이미 서명했어요'; end if;
  if not gw_sign_turn_ok(x) then raise exception '앞 순서 사람이 서명한 뒤에 할 수 있어요'; end if;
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

drop function if exists public.gw_portal_sign_submit(text,text,text,boolean);
create or replace function public.gw_portal_sign_submit(p_token text, p_img text, p_doc_hash text, p_agree boolean, p_vals jsonb default '{}'::jsonb) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare x gw_sign_parties; d gw_sign_docs; sh text; h jsonb := gw_sign_req(); left_n int; fh text; F jsonb := '[]'::jsonb; e jsonb; v jsonb := '{}'::jsonb; today text := to_char(now() at time zone 'Asia/Seoul','YYYY-MM-DD');
begin
  select * into x from gw_sign_parties where token=coalesce(p_token,'') for update;
  if x.id is null then raise exception '링크가 맞지 않아요'; end if;
  select * into d from gw_sign_docs where id=x.doc_id for update;
  if d.status<>'진행' then raise exception '지금은 서명할 수 없는 문서예요(%)', d.status; end if;
  if x.status='서명' then raise exception '이미 서명했어요'; end if;
  if not gw_sign_turn_ok(x) then raise exception '앞 순서 사람이 서명한 뒤에 할 수 있어요'; end if;
  if x.verified_at is null or x.verified_at<now()-interval '30 minutes' then raise exception '본인 확인을 다시 해 주세요'; end if;
  if p_agree is not true then raise exception '내용에 동의해야 서명할 수 있어요'; end if;
  if coalesce(p_doc_hash,'')<>d.doc_hash then raise exception '문서가 바뀌었어요. 화면을 새로 열어 주세요'; end if;
  if coalesce(p_img,'') !~ '^data:image/png;base64,[A-Za-z0-9+/=]+$' or length(p_img)>400000 or length(p_img)<800 then raise exception '서명을 다시 그려 주세요'; end if;
  -- 내 칸: 글·체크는 입력값, 날짜는 서버가 오늘(한국)로 채움, 서명·도장은 그린 서명
  if d.fields_txt<>'' then F := d.fields_txt::jsonb; end if;
  for e in select * from jsonb_array_elements(F) loop
    if (e->>'party')::int=x.ord then
      if e->>'type'='date' then v := v || jsonb_build_object(e->>'id',today);
      elsif e->>'type'='text' then
        if coalesce(trim(p_vals->>(e->>'id')),'')='' and coalesce((e->>'req')::boolean,true) then raise exception '"%" 칸을 채워 주세요', coalesce(nullif(e->>'label',''),'글'); end if;
        v := v || jsonb_build_object(e->>'id',left(coalesce(p_vals->>(e->>'id'),''),500));
      elsif e->>'type'='check' then
        if coalesce((p_vals->>(e->>'id'))::boolean,false) is not true and coalesce((e->>'req')::boolean,false) then raise exception '"%" 칸에 체크해 주세요', coalesce(nullif(e->>'label',''),'체크'); end if;
        v := v || jsonb_build_object(e->>'id',coalesce((p_vals->>(e->>'id'))::boolean,false));
      end if;
    end if;
  end loop;
  sh := gw_sign_sha(p_img||'|'||v::text);
  update gw_sign_parties set status='서명', signed_at=now(), sign_img=p_img, sign_hash=sh, vals=v,
    sign_ip=left(trim(split_part(coalesce(h->>'cf-connecting-ip',h->>'x-real-ip',h->>'x-forwarded-for',''),',',1)),60), sign_ua=left(coalesce(h->>'user-agent',''),300)
    where id=x.id;
  perform gw_sign_log(d.id,x.id,'서명',x.name,jsonb_build_object('doc_hash',d.doc_hash,'sign_hash',sh,'vals',v,'agree','위 문서의 내용을 확인했고, 전자서명으로 체결하는 것에 동의합니다'));
  select count(*) into left_n from gw_sign_parties where doc_id=d.id and status<>'서명';
  if left_n=0 then
    fh := gw_sign_sha(d.doc_hash||'|'||(select string_agg(sign_hash,'|' order by ord) from gw_sign_parties where doc_id=d.id));
    update gw_sign_docs set status='완료', done_at=now(), final_hash=fh where id=d.id;
    perform gw_sign_log(d.id,null,'모두 서명 완료','',jsonb_build_object('final_hash',fh));
  end if;
  return jsonb_build_object('ok',true,'done',left_n=0);
end $f$;

-- 반려(수정 요청): 서명자가 사유를 적어 돌려보낸다. 본사는 고쳐서 새 버전으로 다시 보낸다.
create or replace function public.gw_portal_sign_reject(p_token text, p_reason text) returns jsonb language plpgsql security definer set search_path to 'public' as $f$
declare x gw_sign_parties; d gw_sign_docs; r text := left(trim(coalesce(p_reason,'')),1000);
begin
  select * into x from gw_sign_parties where token=coalesce(p_token,'') for update;
  if x.id is null then raise exception '링크가 맞지 않아요'; end if;
  select * into d from gw_sign_docs where id=x.doc_id for update;
  if d.status<>'진행' then raise exception '지금은 돌려보낼 수 없는 문서예요(%)', d.status; end if;
  if x.status='서명' then raise exception '이미 서명했어요'; end if;
  if length(r)<2 then raise exception '고칠 내용이나 사유를 적어 주세요'; end if;
  update gw_sign_parties set status='반려', reject_reason=r where id=x.id;
  update gw_sign_docs set status='반려', reject_reason=x.name||': '||r, rejected_at=now() where id=d.id;
  perform gw_sign_log(d.id,x.id,'반려(수정 요청)',x.name,jsonb_build_object('reason',r));
  return jsonb_build_object('ok',true);
end $f$;

grant execute on function public.gw_portal_sign_get(text), public.gw_portal_sign_verify(text,text), public.gw_portal_sign_submit(text,text,text,boolean,jsonb), public.gw_portal_sign_reject(text,text) to anon, authenticated;
notify pgrst, 'reload schema';
