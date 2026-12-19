"""upload.jsonl → SQL. 공식 출처(salsify/brand/kihya)이고 flags 없는 줄만 반영.
 - gw_prod_assets 'n:' 행 + 코드 행(img_note '설명 출처 기준 상품: <name>')에 img_url/img_w/img_h/img_src
 - event_items.img 는 현재 비어 있는 줄만(달모어 행사 사진은 유지). 전 값 백업 qa_bak_20261219c.event_items_img
사용: python3 harness/tools/photo_upload_to_sql.py upload.jsonl > harness/migrations/gw_39c_prod_assets_img_20261219.sql (12-19 운영 적용본)"""
import sys, json
def q(s): return "'" + str(s).replace("'", "''") + "'"
rows = [json.loads(l) for l in open(sys.argv[1], encoding='utf-8') if l.strip()]
vals = []
for r in rows:
    if r['src_kind'] not in ('salsify','brand','kihya') or r.get('flags'): continue
    note = '사진 %d: %s %dpx bg=%s' % (r['no'], r['src_kind'], r['w'], r.get('bg'))
    vals.append("(%s,%s,%d,%d,%s,%s)" % (q(r['name']), q(r['url']), int(r['w']), int(r['h']), q(r['src_url']), q(note)))
print("""-- 정리 사진 주소 반영 (2026-12-19, 공식 출처 %d장)
create table if not exists qa_bak_20261219c.event_items_img as select id, campaign_id, name, img, now() saved_at from event_items where false;
with v(name, url, w, h, src, note) as (values
%s
), keyed as (
  select v.*, 'n:'||gw_prod_norm(v.name) key from v
), up1 as (
  update gw_prod_assets a set img_url=k.url, img_w=k.w, img_h=k.h, img_src=k.src, img_note=concat_ws(' | ', a.img_note, k.note), updated_at=now(), updated_by='claude 2026-12-19 photo'
  from keyed k where a.key=k.key returning a.key
), up2 as (
  update gw_prod_assets a set img_url=k.url, img_w=k.w, img_h=k.h, img_src=k.src, img_note=concat_ws(' | ', a.img_note, k.note), updated_at=now(), updated_by='claude 2026-12-19 photo'
  from keyed k where a.key not like 'n:%%' and a.img_note like '설명 출처 기준 상품: '||k.name||'%%' returning a.key
), tgt as (
  select i.id, i.campaign_id, i.name, i.img, k.url from event_items i join keyed k on 'n:'||gw_prod_norm(i.name)=k.key where i.img is null
), bak as (
  insert into qa_bak_20261219c.event_items_img select id, campaign_id, name, img, now() from tgt returning id
), up3 as (
  update event_items i set img=t.url from tgt t where t.id=i.id returning i.id
)
select (select count(*) from up1) n_rows, (select count(*) from up2) code_rows, (select count(*) from bak) backed_up, (select count(*) from up3) event_rows;""" % (len(vals), ",\n".join(vals)))
