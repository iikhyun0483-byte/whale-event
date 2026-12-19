-- 정리 사진 주소 반영 (2026-12-19, 공식 출처 37장)
create table if not exists qa_bak_20261219c.event_items_img as select id, campaign_id, name, img, now() saved_at from event_items where false;
with v(name, url, w, h, src, note) as (values
('로얄살루트 21년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/1.jpg',1200,1200,'http://images.salsify.com/image/upload/8d69f92a6bec429967715877ed637b46b675dbc8.png','사진 1: salsify 1200px bg=transparent'),
('로얄살루트21년 그레인','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/2.jpg',1200,1200,'https://ik.imagekit.io/cvygf2xse/royalsalute//wp-content/uploads/2020/12/RS_Grain_BOTTLE_SOLO_02.png','사진 2: brand 1200px bg=transparent'),
('로얄살루트21년 몰트','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/3.jpg',862,862,'https://ik.imagekit.io/cvygf2xse/royalsalute/wp-content/uploads/2022/04/the_malt_blend_21_yearsold.png','사진 3: brand 862px bg=transparent'),
('발렌타인 21년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/4.jpg',1200,1200,'https://ik.imagekit.io/cvygf2xse/ballantines-v2/wp-content/uploads/assets-v2/2025/10/ballantines_21_year_old_70cl.png','사진 4: brand 1200px bg=transparent'),
('발렌타인 17년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/5.jpg',1200,1200,'https://ik.imagekit.io/cvygf2xse/ballantines-v2/wp-content/uploads/assets-v2/2025/10/ballantines_17_year_old_70cl.png','사진 5: brand 1200px bg=transparent'),
('시바스리갈 18년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/7.jpg',1200,1200,'http://images.salsify.com/image/upload/5bcdc93382248e6acdf9fbda4887773155e90d98.png','사진 7: salsify 1200px bg=transparent'),
('발렌타인 글렌버기 12년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/8.jpg',1200,1200,'https://ik.imagekit.io/cvygf2xse/ballantines-v2/wp-content/uploads/assets-v2/2025/10/Glenburgie-12YO-Bottle.png','사진 8: brand 1200px bg=transparent'),
('발렌타인 글렌버기 15년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/9.jpg',1200,1200,'https://ik.imagekit.io/cvygf2xse/ballantines-v2/wp-content/uploads/assets-v2/2025/10/ballantines_glenburgie_15yo_70cl.png','사진 9: brand 1200px bg=transparent'),
('발렌타인 글렌버기 18년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/10.jpg',1200,1200,'https://ik.imagekit.io/cvygf2xse/ballantines-v2/wp-content/uploads/assets-v2/2025/10/ballantines_glenburgie_18yo_70cl.png','사진 10: brand 1200px bg=transparent'),
('더글렌리벳 12년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/11.jpg',1200,1200,'http://images.salsify.com/image/upload/36d872602d06cecf4d08963c3ec43e3a5e334b0a.jpg','사진 11: salsify 1200px bg=white'),
('더글렌리벳 15년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/12.jpg',1200,1200,'http://images.salsify.com/image/upload/2a8ef8795a2b13f8bb7a9a55973557775e679670.png','사진 12: salsify 1200px bg=transparent'),
('더글렌리벳 18년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/13.jpg',1200,1200,'http://images.salsify.com/image/upload/ceb682bcc70f929c5bdd4513466146d7f32e7189.png','사진 13: salsify 1200px bg=transparent'),
('아벨라워 16년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/16.jpg',1200,1200,'http://images.salsify.com/image/upload/fed71e7293a411966ac22a56e73ce3bd6eedf6b7.png','사진 16: salsify 1200px bg=transparent'),
('아벨라워 18년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/17.jpg',1200,1200,'https://images.salsify.com/image/upload/fl_attachment/s9afkmamntws0tevhw11.png','사진 17: salsify 1200px bg=transparent'),
('발렌타인 10년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/19.jpg',1200,1200,'https://ik.imagekit.io/cvygf2xse/ballantines-v2/wp-content/uploads/assets-v2/2025/10/ballantines_10_year_old_70cl.png','사진 19: brand 1200px bg=transparent'),
('시바스리갈 12년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/20.jpg',1200,1200,'http://images.salsify.com/image/upload/333c4c398f626b823106ae0d9f7bd09b022a9ebd.jpg','사진 20: salsify 1200px bg=white'),
('발렌타인 파이니스트','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/21.jpg',1200,1200,'https://ik.imagekit.io/cvygf2xse/ballantines-v2/wp-content/uploads/assets-v2/2025/10/ballantines_finest_70cl.png','사진 21: brand 1200px bg=transparent'),
('앱솔루트 보드카','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/22.jpg',1200,1200,'http://images.salsify.com/image/upload/9cca974fc06203637da5b9d5f510cdfdeae349b5.jpg','사진 22: salsify 1200px bg=white'),
('앱솔루트 어피치','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/23.jpg',1200,1200,'http://images.salsify.com/image/upload/dd7cee193ffad4e5f04553ab8ffcfa712dd223ca.jpg','사진 23: salsify 1200px bg=white'),
('앱솔루트 라임','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/24.jpg',1200,1200,'http://images.salsify.com/image/upload/b7a2d21336b1498ab8fe1e05588fba7072310a99.jpg','사진 24: salsify 1200px bg=white'),
('말리부','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/25.jpg',1200,1200,'http://images.salsify.com/image/upload/64c21f6d1f0a86450da00c52aa9b17e1d1fd5c45.jpg','사진 25: salsify 1200px bg=white'),
('하바나클럽 아녜호 3 아뇨스','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/26.jpg',800,800,'https://ik.imagekit.io/cvygf2xse/havana-club-2025-prod/wp-content/uploads/2026/01/HC3-Packshot.webp','사진 26: brand 800px bg=transparent'),
('비피터','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/27.jpg',1200,1200,'http://images.salsify.com/image/upload/edc54404467a24d0748e225e71fc4270d92b688e.png','사진 27: salsify 1200px bg=transparent'),
('몽키 47','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/28.jpg',1200,1200,'http://images.salsify.com/image/upload/237e0ac12bd94b02c897c48a6a9789b837bd4840.png','사진 28: salsify 1200px bg=transparent'),
('깔루아','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/30.jpg',1200,1200,'https://assets.kahlua.com/wp-content/uploads/2020/12/Kahlua-Original-ROW-70cl-New.png','사진 30: brand 1200px bg=transparent'),
('롱몬 18년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/31.jpg',1200,1200,'http://images.salsify.com/image/upload/20b2d3b8220d4439aaa6e7841b466521731bbd49.png','사진 31: salsify 1200px bg=transparent'),
('롱몬 22년','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/32.jpg',1200,1200,'http://images.salsify.com/image/upload/b3bb4ca5ee7373341035bd05fb4f5fd5b493d965.png','사진 32: salsify 1200px bg=transparent'),
('멈 꼬르동 루즈','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/33.jpg',1200,1200,'https://www.mumm.com/wp-content/uploads/2025/09/Mumm_Cordon_Rouge_Cream_Label_75cl_front2-scaled.png','사진 33: brand 1200px bg=transparent'),
('페리에주에 그랑브뤼','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/34.jpg',1200,1200,'http://images.salsify.com/image/upload/3d61e779e6f638b29bc979d1e3b6f5c96f9b052c.png','사진 34: salsify 1200px bg=transparent'),
('페리에주에 벨레포크 2014','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/35.jpg',1200,1200,'http://images.salsify.com/image/upload/a80d17eca381fa5e7d48b91ba4fd25cf0d6592e9.png','사진 35: salsify 1200px bg=transparent'),
('더글렌리벳 12년 프로방스 에디션','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/36.jpg',819,819,'https://ik.imagekit.io/cvygf2xse/theglenlivet-v2/wp-content/uploads/2026/08/Product_card_12-YO-Provence.png','사진 36: brand 819px bg=white'),
('달모어 시가몰트','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/42.jpg',1200,1200,'https://www.thedalmore.com/media/yfehqr4f/large-dcmr_2023_gm_700_front-bottle_no-shadow.png','사진 42: brand 1200px bg=transparent'),
('탐나불린 쉐리','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/45.jpg',1200,1200,'https://www.tamnavulinwhisky.com/media/ky1h0n1c/large-tamnavulin_sc_cutout_bottlefront.png','사진 45: brand 1200px bg=transparent'),
('탐나불린 저먼피노누아','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/46.jpg',1200,1200,'https://www.tamnavulinwhisky.com/media/vs1fi3iy/large-tamnavulin_rwce_no3_cutout_bottlefront_70cl.png','사진 46: brand 1200px bg=transparent'),
('탐나불린 더블캐스크','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/47.jpg',1200,1200,'https://www.tamnavulinwhisky.com/media/nebpq0pj/large-tamnavulin_doublecask_front_bottle_us_2022.png','사진 47: brand 1200px bg=transparent'),
('탐나불린 쇼비뇽블랑','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/48.jpg',1200,1200,'https://www.tamnavulinwhisky.com/media/dy3ivxmc/large-tamnavulin_sauvignon_blanc_cask_edition_bottle.png','사진 48: brand 1200px bg=transparent'),
('북극곰의 눈물 도자기잔 세트','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219/57.jpg',626,626,'https://godomall.speedycdn.net/0aecb35d97566a7153dd46c4ee5a1641/goods/1000020990/image/detail/1000020990_detail_057.png','사진 57: kihya 626px bg=transparent')
), keyed as (
  select v.*, 'n:'||gw_prod_norm(v.name) key from v
), up1 as (
  update gw_prod_assets a set img_url=k.url, img_w=k.w, img_h=k.h, img_src=k.src, img_note=concat_ws(' | ', a.img_note, k.note), updated_at=now(), updated_by='claude 2026-12-19 photo'
  from keyed k where a.key=k.key returning a.key
), up2 as (
  update gw_prod_assets a set img_url=k.url, img_w=k.w, img_h=k.h, img_src=k.src, img_note=concat_ws(' | ', a.img_note, k.note), updated_at=now(), updated_by='claude 2026-12-19 photo'
  from keyed k where a.key not like 'n:%' and a.img_note like '설명 출처 기준 상품: '||k.name||'%' returning a.key
), tgt as (
  select i.id, i.campaign_id, i.name, i.img, k.url from event_items i join keyed k on 'n:'||gw_prod_norm(i.name)=k.key where i.img is null
), bak as (
  insert into qa_bak_20261219c.event_items_img select id, campaign_id, name, img, now() from tgt returning id
), up3 as (
  update event_items i set img=t.url from tgt t where t.id=i.id returning i.id
)
select (select count(*) from up1) n_rows, (select count(*) from up2) code_rows, (select count(*) from bak) backed_up, (select count(*) from up3) event_rows;
