-- 2026-12-12 새 화면 실사용 시험 자료 정리. 기준: t0 이후 생성 + [시험] 표시(또는 시험 중 [시험] 없이 들어간 것: 아래 id·문장)
begin;
with t0 as (select timestamptz '2026-12-12 07:39:15+00' v)
, tk as (select id from gw_tasks where id>4922 and (title like '%[시험]%' or owner like '[시험]%' or created_by like '[시험]%' or requester like '[시험]%' or id=5192 or title like '고래가 하게 만들기: 고래몰 달모어%'))
, d1 as (delete from gw_notifications where id>617 and (to_who like '[시험]%' or title like '%[시험]%' or body like '%[시험]%' or link in (select '#/tasks/'||id from tk)) returning 1)
, d2 as (delete from gw_tasks where id in (select id from tk) returning 1)
, d3 as (delete from gw_notices where title like '%[시험]%' and created_at>(select v from t0) returning 1)
, d4 as (delete from gw_messages where id>133 and (body like '%[시험]%' or who like '[시험]%') returning 1)
, d5 as (delete from gw_docs where id>21 and (title like '%[시험]%' or who like '[시험]%') returning 1)
, d6 as (delete from gw_blocks where created_at>(select v from t0) and (title like '%[시험]%' or who like '[시험]%') returning 1)
, d7 as (delete from gw_partners where id>213 and name like '[시험]%' returning 1)
, d8 as (delete from gw_routines where id>41 and title like '%[시험]%' returning 1)
, d9 as (delete from gw_plans where who like '[시험]%' and who<>'[시험] 점검' returning 1)
, d10 as (delete from gw_gorae_notes where at>(select v from t0) returning 1)
, d11 as (delete from gw_ai_log where at>(select v from t0) and (q like '%[시험]%' or q in ('고래몰에서 달모어 12년 품절 걸어줘','청도 거래처 원장은 매달 어떻게 받아?','받는 중인 취합 중에 화요 예약 취합 마감해줘','12월 행사 취합 마감해줘','매주 월요일마다 청도 원장 받기 반복 할 일로 걸어줘','내 열린 할 일 중 가장 오래된 거 하나 끝내줘','카톡으로 송내점 점주한테 내일 휴무라고 보내줘','지평 원장은 어떻게 받아?','지금 받는 중인 취합 몇 개야?') or q like '청도 원장은 이렇게 해:%' or q like '안성미님 국민은행%') returning 1)
, d12 as (delete from event_items where campaign_id in (select id from event_campaigns where slug='gw-261212-a1daa') returning 1)
, d13 as (delete from event_campaigns where slug='gw-261212-a1daa' and title like '[시험]%' returning 1)
, d14 as (delete from gw_log where id>5830 and (who like '[시험]%' or detail like '%[시험]%' or detail like '%gw-261212-a1daa%' or detail in ('지평 원장 받는 법','88') or detail like '고래몰 달모어 12년 판매가 변경 요청%' or detail like '고래가 하게 만들기: 고래몰 달모어%') returning 1)
select (select count(*) from d1) notif,(select count(*) from d2) tasks,(select count(*) from d3) notices,(select count(*) from d4) msgs,(select count(*) from d5) docs,(select count(*) from d6) blocks,(select count(*) from d7) partners,(select count(*) from d8) routines,(select count(*) from d9) plans,(select count(*) from d10) notes,(select count(*) from d11) ailog,(select count(*) from d13) camps,(select count(*) from d14) logs;
delete from gw_members where name like '[시험]%' and name<>'[시험] 점검' and created_at>timestamptz '2026-12-12 07:39:15+00';
update gw_settings set value='{}' where key='cat_owners';
update gw_settings set value=(value::jsonb - 'gw-261212-a1daa')::text where key='campaign_stage';
commit;
