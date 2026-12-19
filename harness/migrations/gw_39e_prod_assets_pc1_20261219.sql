-- gw_39e: PC 1묶음(WI00471~590, WH00365~385, BA00041~052) 수집 결과 → gw_prod_assets 코드 열쇠 반영 (2026-12-19)
-- 출처: 키햐(m.kihya.com)·나라셀라(naracellar.com)·신세계L&B(shinsegae-lnb.com) 상품 페이지. 사진은 PC가 gw-photos/h/prod/20261219b/<코드>.jpg 로 올린 것(원본 크기 그대로, 안 키움).
-- 규칙: 새 행만 insert(있으면 건너뜀). 이미 정리본 설명(gw_39d)이 있는 코드는 사진 칸(img_*)만 채움(img_url이 비어 있을 때만).
-- 일치 '정확'(exact) + '비슷'(close: 용량만 다른 같은 상품, spec '기준 상품'에 표기)만 반영. weak/none 100개는 검토 목록(pc1_review.md).
insert into public.gw_prod_assets (key, name, summary, "desc", spec, desc_src, img_url, img_w, img_h, img_src, img_note, updated_by)
select v.code, v.name, v.summary, v.d, v.spec::jsonb, v.src, v.url, v.w, v.h, v.isrc, v.inote, 'claude 2026-12-19 pc1'
from (values
('WI00475','(화이트) 나헤 리슬링(스마일 와인)','새롭게 급부상 하고 있는 독일 나헤 지역의 리슬링 와인','나헤 리슬링은 보기만 해도 기분이 좋아지는 와인 입니다. 양념치킨과의 페어링도 좋습니다. 복숭아, 망고, 청사과, 그리고 달콤한 꿀 아로마까지 담고 있습니다.
스마일이 그려진 귀여운 외관 때문에 당도가 높을 거라 예상되지만 드라이 와인에 가깝습니다. 미디엄 바디에 산도가 높지 않고, 타닌이 거의 없어 목넘김이 상쾌한 편 입니다.

향: 복숭아, 시트러스, 살구
맛: 트로피칼 과일, 잘 익은 사과
여운: 상큼하여 긴 여운','{"제품구분": "와인", "종류": "화이트 와인", "도수": "11.5%", "용량": "750ml", "원산지": "독일"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000000386','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00475.jpg',625,625,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000386','키햐 상품 사진 625px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/23/03/10/1000000386/pm-Nahe%20Riesling.png 640x640'),
('WI00484','(레드) 브레드 앤 버터 피노누아_ND','미국 레드 와인 · 13.5% · 750ml','''브래드 앤 버터 피노누아''는 옅은 루비색이 특징인 와인으로 잘인은 붉은 베리류의 감칠맛과 오크의 풍미가 절묘하게 어우러져 부드러운 탄닌과 은은한 산도로 길고 매끄러운 피니시를 선사합니다. 적당한 산도와 달콤한 과일의 풍미는 식욕을 돋구기도 합니다.

향: 체리, 오크, 라즈베리
맛: 스모키, 체리, 라즈베리, 산딸기
여운: 토스티한 풍미, 은은한 타닌, 긴 여운','{"제품구분": "와인", "종류": "레드 와인", "도수": "13.5%", "용량": "750ml", "원산지": "미국"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000000179','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00484.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000179','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/22/11/45/1000000179/1000000179_detail_029.png 640x640'),
('WI00485','(화이트) 브레드 앤 버터 샤도네이_ND','미국 화이트 와인 · 13.5% · 750ml','''브레드 앤 버터 샤도네이''는 부드러운 미네랄과 열대 과일 향이 균형을 이루는 풍부한 바닐라 빈과 아몬드향으로 시작되며 그 크리미 한 노트는 고소한 오크와 결합되어 길고 매끄러운 마무리로 이어집니다. 브레드 앤 버터 이름과 같이 특유의 구운 빵과 같은 고소함도 함께 느낄 수 있는데요. 브레드 앤 버터 샤도네이를 통해 와인의 다채로운 맛을 경험해보세요!

향: 바닐라, 오크, 버터
맛: 바나나, 빵, 사과, 치즈, 배, 복숭아
여운: 매끄럽고 긴 피니쉬','{"제품구분": "와인", "종류": "화이트 와인", "도수": "13.5%", "용량": "750ml", "원산지": "미국"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000000180','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00485.jpg',613,613,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000180','키햐 상품 사진 613px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/22/11/45/1000000180/1000000180_detail_039.png 640x640'),
('WI00486','(레드) 브레드 앤 버터 카버네 소비뇽_ND','미국 레드 와인 · 13.5% · 750ml','''브레드 앤 버터 까베르네 소비뇽''은 일반적으로 묵직하고 진득한 느낌을 주는 소비뇽과 달리 크리미한 텍스처와 부드럽운 풍미를 느낄 수 있습니다.
과실향과 함께 오크향이 은은하게 어우러지면서 적당한 바디감과 깔끔한 산도 덕분에 질리는 느낌 없이 기분 좋게 마실 수 있습니다.

향: 바닐라, 오크, 장작, 바이올렛
맛: 초콜릿, 자두, 체리, 커피, 버터
여운: 과실의 풍미와 오크의 풍미가 복합적으로 어우러진, 부드럽고 긴 여운','{"제품구분": "와인", "종류": "레드 와인", "도수": "13.5%", "용량": "750ml", "원산지": "미국"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000000177','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00486.jpg',617,617,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000177','키햐 상품 사진 617px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/22/11/45/1000000177/1000000177_detail_052.png 640x640'),
('WI00488','(화이트) 얄리-와일드스완 샤르도네','칠레 화이트 와인 · 13% · 750ml','얄리 와일드 스완 샤르도네는 칠레 유일의 와이너리 소유 밭에서 재배한 포도로 만든 데일리 와인입니다. 자연보호 습지에 위치한 얄리 와이너리는 친환경 농법으로 포도를 길러내 떼루아의 가치를 와인에 담아냅니다.
옅은 노란빛의 외관이 인상적이며, 파인애플, 파파야, 망고 등의 열대과일 아로마가 풍부하게 느껴집니다. 입 안에서는 프레쉬한 과실 풍미와 부드러운 산미가 균형을 이룹니다.
탱크 발효를 통해 상큼한 과일 향을 살리고, 와인 찌꺼기와 접촉시켜 숙성함으로써 산도는 부드럽게, 바디감은 한층 풍성하게 만들었습니다.
샤르도네 품종 본연의 매력을 가장 대중적으로 느낄 수 있는 제품으로, 크림 파스타나 해물 요리 등과 잘 어울리는 만능 페어링 와인이기도 합니다.

향: 파인애플, 망고 등 열대과일 향
맛: 신선한 과실 풍미, 부드러운 산미
여운: 깔끔하고 상쾌한 마무리','{"제품구분": "와인", "종류": "화이트 와인", "도수": "13%", "용량": "750ml", "원산지": "칠레"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000004641','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00488.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000004641','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/24/04/16/1000004641/pm-Yali-Wild-Swan-Chardonnay35.png 640x640'),
('WI00494','(레드) 그랑 아파쏘 풀리아 로쏘 2023','이탈리아 레드 와인 · 14.5% · 750ml','그랑 아파쏘 풀리아 로쏘는 이탈리아 남부 풀리아 지역에서 생산되는 가성비 좋은 데일리 레드 와인입니다. 시라, 카베르네 소비뇽, 네그로아마로 품종을 블렌딩하여 만든 이 와인은 산딸기, 자두 등의 붉은 과일 아로마와 빨간 꽃, 허브, 유칼립투스의 매력적인 향을 풍깁니다. 입 안에서는 말린 과실의 풍부한 풍미가 가득 느껴지며, 부드럽고 긴 여운을 남깁니다. 편하게 마시기 좋으면서도 품격 있는 맛을 자랑하는 그랑 아파쏘 풀리아 로쏘는 가격 대비 훌륭한 퀄리티를 자랑하는 와인입니다.

향: 산딸기, 자두, 허브
맛: 말린 과일, 딸기
여운: 부드러운, 긴 여운','{"제품구분": "와인", "종류": "레드 와인", "도수": "14.5%", "용량": "750ml", "원산지": "이탈리아"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000004629','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00494.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000004629','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/24/04/16/1000004629/pm-Gran-Appasso-Puglia-Rosso39.png 640x640'),
('WI00499','(레드) 마스카 델 타코 수수마니엘로','이탈리아 레드 와인 · 14.5% · 750ml','향: 잘 익은 블랙베리, 플럼, 다크 체리, 은은한 바닐라, 다크 초콜릿, 블랙 페퍼
맛: 입안을 꽉 채우는 묵직한 바디감, 부드럽고 벨벳 같은 타닌, 진한 검은 과실의 농축미
여운: 길고 우아하게 이어지는 붉은 과실의 여운, 따뜻한 스파이스 향','{"제품구분": "와인", "종류": "레드 와인", "도수": "14.5%", "용량": "750ml", "원산지": "이탈리아 > 뿔리아"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000019378','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00499.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000019378','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://godomall.speedycdn.net/0aecb35d97566a7153dd46c4ee5a1641/goods/1000019378/image/detail/pm-Masca-del-Tacco-Susumaniello-750ml42.png 640x640'),
('WI00500','(화이트) 배비치 블랙 라벨 말보로 소비뇽 블랑','뉴질랜드 화이트 와인 · 13% · 750ml','배비치 블랙 라벨 말보로 소비뇽블랑은 뉴질랜드 말보로 지역에서 생산된 100% 소비뇽블랑 품종의 화이트 와인입니다. 이 와인은 특히 열대 과일, 시트러스, 사과, 복숭아의 아로마와 함께 풀과 미네랄의 향이 복합적으로 느껴집니다. 이 와인은 갑각류, 샐러드, 진한 치즈와의 페어링이 추천됩니다.

향: 열대 과일, 시트러스, 사과, 복숭아, 풀, 미네랄
맛: 멜론, 구스베리, 라임, 구운 파인애플 아로마가 풍부하며 드라이하며 상쾌하면서 씁쓸한 맛
여운: 라임, 파인애플과 같은 과실 풍미','{"제품구분": "와인", "종류": "화이트 와인", "도수": "13%", "용량": "750ml", "원산지": "뉴질랜드"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000001418','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00500.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000001418','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/23/11/48/1000001418/pm-Babich%20Black%20Label%20Malborough%20Sauvignon%20Blanc.png 640x640')
) v(code,name,summary,d,spec,src,url,w,h,isrc,inote)
on conflict (key) do nothing;

insert into public.gw_prod_assets (key, name, summary, "desc", spec, desc_src, img_url, img_w, img_h, img_src, img_note, updated_by)
select v.code, v.name, v.summary, v.d, v.spec::jsonb, v.src, v.url, v.w, v.h, v.isrc, v.inote, 'claude 2026-12-19 pc1'
from (values
('WI00502','(스파클링) 보히가스, 리제르바 까바 브뤼','스페인 스파클링 와인 · 12.5% · 750ml','보히가스, 리제르바 까바 브뤼는 스페인에서 생산되는 스파클링 와인으로, 가볍고 상쾌한 맛이 특징입니다. 산미와 단맛이 잘 조화되어 있으며, 다양한 음식과 페어링하기 좋습니다.

향: 상큼한 백색 과일, 감귤류의 껍질과 흰 꽃, 시나몬 및 쿠키의 향기
맛: 전체적으로 균형 잡힌 산도를 지님. 크리미한 느낌을 주는 거품
여운: 균형 잡힌 마무리로 신선함과 볼륨감을 남김','{"제품구분": "와인", "종류": "스파클링 와인", "도수": "12.5%", "용량": "750ml", "원산지": "스페인"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000001504','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00502.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000001504','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/23/11/48/1000001504/pm-Bohigas%20Cava%20Brut%20Reserva.png 640x640'),
('WI00503','(스파클링) 생 클레어, 비카스 초이스 소비뇽 블랑 스파클링','뉴질랜드 스파클링 와인 · 13% · 750ml','생클레어 비카스 초이스 소비뇽 블랑 스파클링은 뉴질랜드 말보로 지역의 소비뇽 블랑 100%로 만들어진 스파클링 와인입니다. 연둣빛이 감도는 밝은 볏짚색을 띠며, 자몽, 멜론, 블랙커런트, 토마토 잎사귀 등의 상큼한 과일 향과 미네랄 터치가 어우러져 신선하고 활기찬 느낌을 줍니다. 입안에서는 시트러스와 패션프루트의 풍미가 돋보이며, 활기찬 탄산이 더해져 발랄한 인상을 남깁니다.
이 와인은 식전주로 안주 없이 즐기기 좋으며, 석화, 생선회, 스시 등 신선한 해산물과도 훌륭한 조화를 이룹니다.

향: 자몽, 멜론, 블랙커런트, 토마토 잎사귀
맛: 시트러스, 패션프루트, 미네랄리티
여운: 라임 껍질, 복숭아, 청사과','{"제품구분": "와인", "종류": "스파클링 와인", "도수": "13%", "용량": "750ml", "원산지": "뉴질랜드"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000011766','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00503.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000011766','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://godomall.speedycdn.net/0aecb35d97566a7153dd46c4ee5a1641/goods/1000011766/image/detail/pm-Saint-Clair-Vicar-s-Choice-Sauvignon-Blanc-Bubbles.png 640x640'),
('WI00505','(레드) 소그라페 실크 앤 스파이스_ND','포르투갈 레드 와인 · 13% · 750ml','소그라페 실크 앤 스파이스는 포르투갈 와인의 현대화된 양조 기술과 토착 품종의 개성을 잘 반영한 와인입니다. 와인의 이름처럼, 첫 맛은 실키하고 끝 맛은 스파이시한 것이 특징이며, 복합적인 향을 담은 루비 빛깔의 레드 블렌딩 와인입니다. 대항해시대 포르투갈 선원들의 용기와 탐험을 기념하는 해도 디자인의 라벨이 특징인 이 와인은, 2017년 Wine Enthusiast Best Buy Top 100에 선정된 바 있습니다.

향: 바닐라, 모카, 향신료 등의 복합적인 향, 잘 익은 과일 향
맛: 부드러운 타닌, 과일
여운: 길고 지속적인 여운','{"제품구분": "와인", "종류": "레드 와인", "도수": "13%", "용량": "750ml", "원산지": "포르투갈"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000002410','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00505.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000002410','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/24/02/06/1000002410/pm-Sogrape-Vinhos-Silk-Spice.png 640x640'),
('WI00506','(화이트) 스톤 베이 소비뇽 블랑_ND','뉴질랜드 화이트 와인 · 12.5% · 750ml','스톤 베이 소비뇽 블랑은 뉴질랜드 말보로 지역에서 생산된 소비뇽 블랑 품종 100%로 만들어진 와인입니다. 옅은 볏색을 띄고 있으며 신선한 청포도와 사과의 풍미가 은은하게 퍼지는 풀 내음과 어우러져 뉴질랜드 말보로의 청량한 자연을 느낄 수 있는 대표적인 와인입니다. 구스베리, 시트러스, 드라이 허브의 섬세한 향과 패션푸르트가 살짝 가미되어 청량함이 극대화 되고 상큼한 산미와 감귤 향의 밸런스가 조화로워 데일리로 마시기 좋은 화이트 와인입니다.

향: 허브, 레몬, 시트러스, 건초
맛: 상큼한, 청포도, 사과, 감귤, 허브
여운: 산뜻한, 신선한, 청포도, 부드러운','{"제품구분": "와인", "종류": "화이트 와인", "도수": "12.5%", "용량": "750ml", "원산지": "뉴질랜드"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000002329','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00506.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000002329','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/24/01/05/1000002329/pm-Stone-Bay-Sauvignon-Blanc.png 640x640'),
('WI00508','(레드) 앙시앙 땅 까베르네 시라_ND','프랑스 레드 와인 · 13.5% · 750ml','앙시앙 땅 까베르네/쉬라는 남프랑스 랑그독 지역에서 구세계 와인의 전통과 신세계 와인의 혁신이 어우러져 탄생한 와인입니다. 이름 ''앙시앙 땅''은 ''과거로부터''라는 뜻을 가진 프랑스어로, 오랜 역사를 상징하며 아버지들의 땀방울로 일군 포도밭에서 생산된 와인의 특별한 가치를 함축하고 있습니다. 이 와인은 까베르네 소비뇽과 쉬라를 각각 50%씩 블렌딩하여 강렬한 과실 풍미와 조화로운 여운을 자랑합니다.
아로마는 블루베리, 라즈베리와 같은 베리류와 함께 백후추, 타임 등의 허브 향이 느껴지며 은은한 바닐라와 스모키한 오크로 마무리됩니다. 미디엄 풀바디 와인으로 부드러운 타닌감이 돋보이며, 오랜 숙성이 선사하는 복합적이고 균형감 있는 풍미가 특징입니다.

향: 블루베리, 라즈베리, 백후추, 바닐라, 오크
맛: 복합적인 베리류 풍미와 허브, 밀키한 뉘앙스
여운: 오크와 과실의 긴 여운','{"제품구분": "와인", "종류": "레드 와인", "도수": "13.5%", "용량": "750ml", "원산지": "프랑스 > 랑그독"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000013911','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00508.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000013911','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/25/03/13/1000011977/pm-Anciens-Temps-Cabernet-Syrah.png 620x640'),
('WI00511','(스파클링) 틴테로 소리 그라멜라 모스카토 다스티_ND','이탈리아 스파클링 와인 · 5.5% · 750ml','틴테로 소리 그라멜라 모스카토 다스티는 이탈리아 피에몬테 지역에서 생산되는 스파클링 화이트 와인입니다.
살구, 엘더플라워, 감귤의 향과 아카시아 꿀, 잘 익은 복숭아의 맛이 어우러져 풍부한 맛과 향을 제공합니다. 낮은 알코올 도수(5.5%)와 잔잔하지만 오랫 동안 지속되는 고급스러운 기포가 풍미를 더욱 살려줘 질리지 않고 부담 없이 즐기기 좋습니다.

향: 살구, 엘더플라워, 감귤, 아카시아 꿀
맛: 잘 익은 복숭아, 달콤한 풍미, 부드러운
여운: 긴 여운, 균형있는 산미, 잔잔한 기포','{"제품구분": "와인", "종류": "스파클링 와인", "도수": "5.5%", "용량": "750ml", "원산지": "이탈리아 > 피에몬테"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000002331','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00511.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000002331','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/24/01/05/1000002331/pm-Tintero-Sori-Gramella-Moscato-Dasti.png 640x640'),
('WI00515','(스파클링) 프로메사모스카토','스페인 스파클링 와인 · 8% · 750ml','향: 잘 익은 복숭아, 살구, 향긋한 열대과일, 아카시아 꽃, 달콤한 꿀
맛: 입안을 부드럽게 감싸는 달콤한 과실 풍미, 자극적이지 않은 은은하고 경쾌한 질감
여운: 기분 좋게 이어지는 잔잔한 단맛, 끈적이지 않고 깔끔하게 떨어지는 목넘김','{"제품구분": "와인", "종류": "스파클링 와인", "도수": "8%", "용량": "750ml", "원산지": "스페인"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000019426','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00515.jpg',606,606,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000019426','키햐 상품 사진 606px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://godomall.speedycdn.net/0aecb35d97566a7153dd46c4ee5a1641/goods/1000019426/image/detail/pm-Promesa-Moscato-750ml36.png 640x640'),
('WI00517','(레드) 서브미션 까베르네 쇼비뇽','미국 레드 와인 · 14.5% · 750ml','짙은 자주색을 띠고 있으며, 잘익은 보이즌베리, 블랙베리, 잘 익은 오크나무와 혼합된 바다의 풍부한 향이 벨벳같이 부드럽고 풍성한 맛을 나타냅니다. 검붉은 진한 과일의 농축된 부드러운 피니쉬가 길게 여운을 줍니다.

향: 블랙베리, 체리, 건포도, 바닐라, 오크, 흑연
맛: 체리, 크리미, 바닐라, 초콜릿, 향신료
여운: 블랙체리, 라즈베리, 바닐라, 오크','{"제품구분": "와인", "종류": "레드 와인", "도수": "14.5%", "용량": "750ml", "원산지": "미국"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000002179','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00517.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000002179','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/24/01/03/1000002179/pm-Submission%20Carbernet%20Sauvignon.png 640x640')
) v(code,name,summary,d,spec,src,url,w,h,isrc,inote)
on conflict (key) do nothing;

insert into public.gw_prod_assets (key, name, summary, "desc", spec, desc_src, img_url, img_w, img_h, img_src, img_note, updated_by)
select v.code, v.name, v.summary, v.d, v.spec::jsonb, v.src, v.url, v.w, v.h, v.isrc, v.inote, 'claude 2026-12-19 pc1'
from (values
('WI00518','(레드) 무초마스 레드','가성비 최고 데일리 스페인 와인','무초 마스 레드는 진한 루비빛의 와인으로 잘 익은 블랙과실류의 향과 함께 가죽, 오크, 바니랄, 아몬드, 나무의 아로마가 부드럽게 복합적으로 느껴지는 레드 와인입니다.
입안 가득 과일향과 미네랄, 적당한 타닌감이 지속되며 마지막에 은은한 코코아 뉘앙스로 우아한 피니쉬로 마무리됩니다.
세련되고 깊은 맛에 비해 가성비 좋은 가격으로 데일리 스페인 와인으로 사랑받고 있습니다.

향: 레드 베리, 블랙 베리
맛: 바닐라, 블랙베리, 체리, 초콜렛, 오크
여운: 코코아, 가죽, 스모키','{"제품구분": "와인", "종류": "레드 와인", "도수": "14%", "용량": "750ml", "원산지": "스페인", "기준 상품": "무초 마스 레드 720ml (키햐)"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000000965','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00518.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000965','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/23/08/35/1000000965/pm-Mucho%20Mas%20Red.png 640x641; 기준 상품: 무초 마스 레드 720ml'),
('WI00519','(화이트) 무초마스 화이트','가성비 최고 데일리 스페인 화이트 와인','무초 마스 화이트는 복숭아, 살구, 배의 아로마와 함께 시트러스 뉘앙스와 입안을 가득 감싸는 열대과일의 풍미가 은은한 바닐라의 풍미와 조화롭게 느껴지는 매력적인 화이트 와인입니다.
매우 균형 잡힌 산도가 입안을 상쾌하게 적셔주며 복합적이고 미묘한 풍미를 느낄 수 있습니다.

향: 복숭아, 살구, 배
맛: 복숭아, 살구, 배, 열대과일, 시트러스, 바닐라
여운: 배, 시트러스, 바닐라','{"제품구분": "와인", "종류": "화이트 와인", "도수": "12.5%", "용량": "750ml", "원산지": "스페인", "기준 상품": "무초 마스 화이트 720ml (키햐)"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000000966','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00519.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000966','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/23/08/35/1000000966/pm-Mucho%20Mas%20White.png 640x641; 기준 상품: 무초 마스 화이트 720ml'),
('WI00520','(화이트) 인비보X사라제시카파커 말보로쇼블_ND','뉴질랜드 화이트 와인 · 13% · 750ml','인비보XSJP 말보로 쇼비뇽블랑은 뉴질랜드 신예 와이너리 ''인비보''와 섹스 앤 더 시티의 주인공으로 알려진 배우 ''사라 제시카 파커''가 만나 탄생시킨 브랜드입니다.
자몽, 패션 프룻, 레몬 껍질의 향이 잔 밖으로 쏟아져 나오는 듯하며, 첫 한 모금은 아주 달콤하지만 입 안에 머금을 수록 균형 잡힌 과실 향과 라임 향이 중점적으로 느껴지면서 산도와 함께 끊임없이 입안에서 맴돕니다. 은은하게 이어지는 청사과 캔디의 향기는 입 안을 상큼하게 만들어 굴과 같은 해산물과 먹으면 그 풍미가 더욱 잘 느껴집니다.

향: 자몽, 패션 프룻, 레몬 껍질
맛: 달콤한, 라임, 적당한 산도
여운: 청사과 캔디의 은은한 여운','{"제품구분": "와인", "종류": "화이트 와인", "도수": "13%", "용량": "750ml", "원산지": "뉴질랜드"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000000202','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00520.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000202','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/22/12/49/1000000202/1000000202_detail_062.png 640x640'),
('WI00521','(레드) 섹슈얼 초콜릿','미국 레드 와인 · 14.5% · 750ml','섹슈얼 초콜릿은 캘리포니아에서 생산된 레드 블렌드 와인으로, 시라, 진판델, 말벡을 사용해 농후하고 진한 풍미가 돋보입니다. 잘 익은 베리와 초콜릿, 이국적인 향신료가 어우러져 부드럽고 매혹적인 여운을 남기며, 여유로운 저녁이나 소중한 사람들과의 특별한 순간에 어울리는 와인입니다. 무겁지 않은 실키한 텍스처로 누구나 쉽게 즐길 수 있어 다양한 음식과도 궁합이 좋습니다.

향: 잘 익은 다크 베리, 이국적인 향신료, 은은한 초콜릿 향
맛: 풍부한 다크 프루트, 약간의 시나몬과 스파이스, 실키한 텍스처
여운: 부드럽고 실키함이 오래 남음, 다크 초콜릿의 여운','{"제품구분": "와인", "종류": "레드 와인", "도수": "14.5%", "용량": "750ml", "원산지": "미국"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000000176','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00521.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000176','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/22/11/45/1000000176/pm-Sexual%20Chocolate.png 640x640'),
('WI00522','(화이트) 클라우디베이 쇼비뇽블랑_ND','쇼비뇽 블랑 와인의 벤치마킹 대상, 클라우디베이 쇼비뇽 블랑','클라우디 베이 쇼비뇽 블랑은 잘 익은 패션 프루트, 복숭아, 라임과 풋풋한 풀내음이 입안 가득 퍼지는 경험을 선사하고, 미네랄과 오크향이 복합적으로 풍기는 밸런스가 아주 뛰어난 와인입니다. 클라우디 베이 쇼비뇽 블랑은 클라우디 베이의 가장 대표적인 와인으로 클라우디 베이를 뉴질랜드에서 가장 상징적인 와인 산지로 만들어준 장본인입니다. 또한 전 세계적으로 쇼비뇽 블랑에 대한 인식을 바꾼 와인으로 2011년 와인 스펙테이터에서 쇼비농 블랑 중 최고점인 92점을 받았습니다.

향: 라임, 자몽, 시트러스(감귤류)
맛: 레몬, 패션 프루트, 열대과일
여운: 패션 프루트와 백도, 청량한, 균형잡힌','{"제품구분": "와인", "종류": "화이트 와인", "도수": "14%", "용량": "750ml", "원산지": "뉴질랜드"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000000157','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00522.jpg',613,613,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000157','키햐 상품 사진 613px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/23/07/28/1000000816/1000000816_detail_019.png 640x640'),
('WI00536','(화이트) 까테나 자파타 알라모스 토론테스','아르헨티나 화이트 와인 · 토론테스 · 750ml','아르헨티나 살타(Salta) 고지대의 특성이 고스란이 담긴 토론테스 화이트 와인이다.
봄날의 볕을 연상시키는 레몬, 꽃의 아로마로 산뜻하고 상쾌한 피니시를 느낄 수 있다. 가볍고 산뜻한 맛이 선보이는 훌륭한 구조감과 깔끔한 피니시로 생선요리와 함께 즐기기 좋다.

어울리는 음식: 크림파스타, 연어구이, 각종 흰살생선요리','{"제품구분": "와인", "종류": "화이트 와인", "품종": "토론테스", "용량": "750ml", "원산지": "아르헨티나 > 멘도자", "생산자/브랜드": "까테나 자파타"}','https://www.shinsegae-lnb.com/html/product/wineView.html?idx=2093',null,null,null,null,null),
('WI00538','(화이트) 로버트 몬다비 프라이빗 셀렉션 버터리 샤도네이 2022','미국 화이트 와인 · 샤도네이 100% · 750ml','황금빛 볏짚 색에 잘 익은 파인애플, 달콤한 밀크 다르트와 크렘 브륄레 아로마가 느껴진다. 입 안에서는 풍부한 커스터드 파이, 바닐라 빈의 향이 토스티한 오크 향과 어우러지며, 피니쉬가 길게 이어진다. 풍미와 크리미한 질감을 위해 젖산 발효를 진행하며, 프렌치 오크에서 7개월 간 숙성한다.

어울리는 음식: 로스트 치킨, 페투치니 까르보나라, 구운 연어, 망고 그린 샐러드','{"제품구분": "와인", "종류": "화이트 와인", "품종": "샤도네이 100%", "용량": "750ml", "원산지": "미국 > 캘리포니아", "생산자/브랜드": "로버트 몬다비"}','https://www.shinsegae-lnb.com/html/product/wineView.html?idx=2149',null,null,null,null,null),
('WI00539','(레드) 라 크라사드 까리냥 올드 바인','프랑스 레드 와인 · 까리냥(Carignan) 100% · 750ml','테이스팅 노트
프랑스 남부 랑그독 지역의 부드럽고 매력적인 와인으로 달콤한 향과 잘 익은 과일 향이 뚜렷이 느껴지는 와인입니다.
까리냥은 프랑스에서 가장 널리 재배되는 품종 중 하나로 특히 프랑스 남부 랑그독 지역의 척박한 토양 환경에서 잘 자라는 품종입니다. 까리냥은 깊고 진한 붉은 색과 풍부한 탄닌 그리고 산미가 좋은 와인을 생산합니다. 특히 라 크라사드의 올드 바인 까리냥은 포도 나무 수령이 최소 40년 이상 된 포도나무에서 생산된 포도로 만든 와인으로 진한 붉은 색을 띠고 있으며 올드 바인 특유의 잘 익은 과일의 집중된 향과 달콤한 바닐라 향, 풍선 껌 향이 조화롭게 느껴집니다. 입안에서는 부드럽고 긴 여운을 가진 와인입니다.','{"제품구분": "와인", "종류": "레드 와인", "품종": "까리냥(Carignan) 100%", "용량": "750ml", "원산지": "프랑스 > 랑그독 루시용", "생산자/브랜드": "라 크라사드(La Croisade)", "음용온도": "16~18 ℃"}','https://www.naracellar.com/wine/wine_view.php?num=957','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00539.jpg',1200,1200,'https://www.naracellar.com/wine/wine_view.php?num=957','나라셀라 상품 사진 1200px bg=transparent; 원본 https://www.naracellar.com/img_wine/upload/big/3666989372_CL6rd1pG_a1ff384b8bdbfe6d0358756b57ee5f4b6c209d07.png 1000x3000')
) v(code,name,summary,d,spec,src,url,w,h,isrc,inote)
on conflict (key) do nothing;

insert into public.gw_prod_assets (key, name, summary, "desc", spec, desc_src, img_url, img_w, img_h, img_src, img_note, updated_by)
select v.code, v.name, v.summary, v.d, v.spec::jsonb, v.src, v.url, v.w, v.h, v.isrc, v.inote, 'claude 2026-12-19 pc1'
from (values
('WI00540','(스파클링) 빌라욜란다 모스카토 로제','이탈리아 스파클링 와인 · 5% · 750ml','빌라 욜란다 모스카토 로제는 투명한 분홍빛에 설탕에 절인 살구, 잘 익은 복숭아, 꿀, 체리의 향이 느껴지고, 풍부한 기포와 달콤한 과실의 미감이 어우러져 기분 좋고 풍성한 느낌을 주는 로제 스파클링 와인입니다.
누구나 즐겁고 편하기 즐길 수 있는 달달한 와인으로, 디저트 와인으로도 좋고 어느 상황에 즐겨도 다 어울리는 매력의 와인입니다.

향: 복숭아, 체리, 딸기
맛: 달콤한, 딸기잼, 복숭아, 플로럴
여운: 붉은 베리류의 풍미, 상큼한, 스파클링','{"제품구분": "와인", "종류": "스파클링 와인", "도수": "5%", "용량": "750ml", "원산지": "이탈리아"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000000437','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00540.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000437','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/23/05/19/1000000437/pm-Villa%20Jolanda%20Moscato%20Rose.png 640x640'),
('WI00543','(스파클링) 빌라욜란다 모스카토 다스티','이탈리아 스파클링 와인 · 5.5% · 750ml','이탈리아의 햇살 좋은 오후, 만발한 꽃과 과일 정원에 앉아있는 듯한 황홀한 기분을 선사하는 와인, ''빌라 욜란다 모스카토 다스티''입니다. 이 와인은 복잡한 설명이 필요 없는, 순수한 기쁨과 즐거움 그 자체입니다. 이탈리아 와인 등급 중 최상위인 DOCG 등급의 모스카토 다스티로, 뛰어난 품질과 대중적인 사랑을 동시에 받고 있는 명실상부한 이탈리아의 대표 스위트 스파클링 와인입니다.
잔에 따르는 순간, 섬세하고 부드러운 기포와 함께 피어오르는 아카시아 꿀과 흰 복숭아, 오렌지 꽃의 향기는 마치 향수처럼 감미롭습니다.

향: 아카시아 꿀, 흰 복숭아, 살구, 오렌지 꽃, 리치, 세이지의 향긋하고 달콤한 향연
맛: 기분 좋은 단맛과 섬세하고 부드러운 기포, 이를 받쳐주는 상큼한 산미의 완벽한 조화
여운: 꿀에 절인 과일과 향긋한 꽃의 여운이 입안에 깔끔하게 남음','{"제품구분": "와인", "종류": "스파클링 와인", "도수": "5.5%", "용량": "750ml", "원산지": "이탈리아 > 피에몬테 > 아스티"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000000363','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00543.jpg',638,638,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000363','키햐 상품 사진 638px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://godomall.speedycdn.net/0aecb35d97566a7153dd46c4ee5a1641/goods/1000000363/image/detail/1000000363_detail_041.png 640x652'),
('WI00549','(스파클링) 간치아 모스카토 다스티','최상급 산지에서 만들어진 모스카토','간치아 모스카토 다스티는 이탈리아의 피에몬테 지역에서 생산되는 스파클링 와인으로, 모스카토는 품종으로 만들어집니다. 모스카토는 특유의 달콤하고 과일 향이 풍부한 포도로, 이를 사용하여 만들어진 와인은 달콤하면서도 경쾌하고 상쾌한 맛과 향을 가지고 있습니다.
간치아 모스카토 다스티는 모스카토 포도의 최상급 산지에서 선택된 포도를 사용하여 만들어집니다. 이 와인은 이탈리아의 고풍스러운 와인 생산 지역에서 생산되며, 전통적인 방식으로 제조됩니다.
디저트 와인으로 적합합니다. 과일 샐러드, 딸기, 멜론, 케이크, 또는 치즈와 함께 즐기는 것이 좋습니다. 또한, 가벼운 음식과도 잘 어울리며, 특히 해산물과 함께 즐기기에 적합합니다.

향: 무화과, 복숭아, 꽃 향기
맛: 포도, 복숭아, 오렌지
여운: 달콤하고 깔끔한 여운','{"제품구분": "와인", "종류": "스파클링 와인", "도수": "7%", "용량": "750ml", "원산지": "이탈리아"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000000377','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00549.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000377','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/23/03/10/1000000377/pm-Gancia%20Moscato%20dAsti.png 640x640'),
('WI00559','(레드) 옐로우 테일 쉬라즈 187ml','호주 레드 와인 · 13.5% · 187ml','옐로우 테일 쉬라즈는 오스트레일리아를 대표하는 캐주얼한 와인 브랜드에서 선보이는 푸르티한 레드 와인입니다. 자두, 블랙베리 등 잘 익은 과일 향에 후추 스파이스 느낌이 더해져 매력적입니다. 입 안에는 부드럽고 매끄러운 질감, 달콤한 베리류 맛과 오크 풍미가 조화를 이루고, 타닌은 무겁지 않고 산뜻한 편이며 뒷맛에 과일과 스파이스 뉘앙스가 남습니다. 가볍게 즐기기 좋은 데일리 와인입니다.

향: 자두, 블랙베리, 후추, 바닐라
맛: 잘 익은 베리류, 달콤한 오크 풍미
여운: 적당한 여운, 과일','{"제품구분": "와인", "종류": "레드 와인", "도수": "13.5%", "용량": "187ml", "원산지": "호주", "기준 상품": "옐로우 테일, 쉬라즈 (키햐)"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000004391','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00559.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000004391','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/24/04/16/1000004391/pm-Yellow-Tail-Shiraz35.png 640x640; 기준 상품: 옐로우 테일, 쉬라즈'),
('WI00560','(레드) 옐로우 테일 까베르네 소비뇽 187ml','호주 레드 와인 · 13.5% · 187ml','옐로우 테일의 까베르네 소비뇽은 호주의 뉴 사우스 웨일즈 지역에서 생산되며, 바닐라와 민트, 초콜릿의 향이 어우러진 독특한 맛을 지닙니다. 특히 적포도와 라즈베리의 향이 살짝 나는 산미와 바닐라, 모카향이 입 안에서 퍼지며, 마지막에는 나무향이 은은하게 남습니다. 붉은 육류, 구운 양고기, 바비큐, 갈비와 함께 즐기기에 좋은 와인입니다.

향: 바닐라, 민트, 초콜릿
맛: 적포도향, 라즈베리, 산미, 바닐라, 모카향, 나무향
여운: 벨벳과 같은 부드러운 타닌의 마무리','{"제품구분": "와인", "종류": "레드 와인", "도수": "13.5%", "용량": "187ml", "원산지": "호주", "기준 상품": "옐로우 테일, 까베르네 소비뇽 (키햐)"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000001512','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00560.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000001512','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/23/11/48/1000001512/pm-Yellow%20Tail%20Cabernet%20Sauvignon.png 640x640; 기준 상품: 옐로우 테일, 까베르네 소비뇽'),
('WI00561','(화이트) 옐로우 테일 샤도네이 187ml','호주 화이트 와인 · 13.5% · 187ml','옐로우 테일의 샤도네이는 호주의 뉴 사우스 웨일즈 지역에서 생산된 와인으로, 복숭아와 멜론의 향이 어우러진 상큼하고 스모키한 향미가 특징입니다. 이 와인은 생선회와 특히 잘 어울리며, 대부분의 해산물, 생선류, 닭고기, 칠면조와도 잘 조화를 이룹니다.

향: 복숭아, 멜론, 오크
맛: 잘익은 복숭아와 멜론, 스모키한 향
여운: 부드러운 오크 향의 긴 여운','{"제품구분": "와인", "종류": "화이트 와인", "도수": "13.5%", "용량": "187ml", "원산지": "호주", "기준 상품": "옐로우 테일, 샤도네이 (키햐)"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000001523','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00561.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000001523','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/23/11/48/1000001523/pm-Yellow%20Tail%20Chardonnay.png 640x640; 기준 상품: 옐로우 테일, 샤도네이'),
('WI00563','(레드) G7 까베르네 소비뇽 187ml','칠레 레드 와인 · 13% · 187ml','G7 까베르네 소비뇽은 칠레의 론코미야 밸리에서 생산된 프리미엄 와인으로, 진한 블랙체리와 블랙베리 향이 돋보이며 부드러운 탄닌과 오크의 은은한 풍미가 조화를 이룹니다. 이 와인은 중간 바디와 잘 짜여진 구조를 자랑하며, 긴 피니시로 이어지는 과일 향과 약간의 스파이스가 독특한 마무리를 선사합니다. 구운 고기, 치즈와 훌륭한 페어링을 이루며, 다양한 요리와 잘 어울리는 만능 와인으로 추천됩니다.

향: 블랙체리, 블랙베리, 바닐라, 약간의 커피와 스파이스
맛: 다크 체리와 베리의 풍미, 부드러운 탄닌과 오크의 은은한 향
여운: 균형 잡힌 피니시, 긴 과일 여운과 가벼운 스파이스','{"제품구분": "와인", "종류": "레드 와인", "도수": "13%", "용량": "187ml", "원산지": "칠레", "기준 상품": "G7 까베르네 소비뇽 (키햐)"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000009617','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00563.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000009617','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://godomall.speedycdn.net/0aecb35d97566a7153dd46c4ee5a1641/goods/1000009617/image/detail/pm-G7-Cabernet-Sauvignon.png 640x640; 기준 상품: G7 까베르네 소비뇽'),
('WI00564','(레드) G7 메를로 187ml','칠레 레드 와인 · 메를로 100% · 187ml','밝은 루비색을 띠고 있으며 잘 익은 체리의 달콤하고 풍부한 향과 실크처럼 부드럽게 다듬어진 탄닌의 맛, 생동감 있는 산미와 약간의 바닐라 향이 우아한 여운을 남기며 다양한 종류의 음식과 곁들여 마시기 좋다.
Tip!
최고의 히트 브랜드 G7 버라이어탈 시리즈는 각 포도품종 고유의 풍미를 잘 살린 스타일로써, 가격부담 없이 누구나 편안하게 즐길 수 있는 와인이다.

어울리는 음식: 스테이크, 갈비찜, 불고기, 피자, 미트소스 파스타','{"제품구분": "와인", "종류": "레드 와인", "품종": "메를로 100%", "용량": "187ml", "원산지": "칠레 > 론코미야 밸리", "생산자/브랜드": "지세븐"}','https://www.shinsegae-lnb.com/html/product/wineView.html?idx=217',null,null,null,null,null)
) v(code,name,summary,d,spec,src,url,w,h,isrc,inote)
on conflict (key) do nothing;

insert into public.gw_prod_assets (key, name, summary, "desc", spec, desc_src, img_url, img_w, img_h, img_src, img_note, updated_by)
select v.code, v.name, v.summary, v.d, v.spec::jsonb, v.src, v.url, v.w, v.h, v.isrc, v.inote, 'claude 2026-12-19 pc1'
from (values
('WI00565','(화이트) G7 샤도네이 187ml','칠레 화이트 와인 · 샤르도네 100% · 187ml','밝은 황금빛을 띠고 있으며 잘 익은 살구와 배, 자몽 등 열대과일의 감미로운 향이 느껴진다. 입 안을 가득 채우는 과일의 풍부한 볼륨감과 크리미한 질감, 산뜻한 산미가 조화를 이루며 살짝 느껴지는 오렌지꽃 향기와 함께 길고 은은한 여운을 남긴다.
Tip!
최고의 히트 브랜드 G7 버라이어탈 시리즈는 각 포도품종 고유의 풍미를 잘 살린 스타일로써, 가격부담 없이 누구나 편안하게 즐길 수 있는 와인이다.

어울리는 음식: 신선한 샐러드, 굴, 생선구이, 치킨, 피자, 신선한 치즈','{"제품구분": "와인", "종류": "화이트 와인", "품종": "샤르도네 100%", "용량": "187ml", "원산지": "칠레 > 론코미야 밸리", "생산자/브랜드": "지세븐"}','https://www.shinsegae-lnb.com/html/product/wineView.html?idx=218',null,null,null,null,null),
('WI00567','(스파클링) 피치니 프로세코 엑스트라 드라이 200ml','이태리 스파클링 와인 · 글레라 100% · 200ml','사과, 레몬, 감귤류의 새콤달콤한 향과 아카시아 꽃 향이 약간의 쌉쌀한 맛과 어우러진다. 신선한 과일과 꽃의 캐릭터, 생동감 있는 기포가 입 안에서 청량한 느낌의 여운을 남긴다. 6~8℃ 정도로 차갑게 보관해 올리브나 치즈, 샐러드 등 간단한 안주나 생선요리, 매콤하게 요리한 해산물과 잘 어울린다.
샤르마(Charmat) 방식으로 양조한 스파클링 와인으로, 와이너리에서 엄선한 밭에서 재배한 포도로만 양조해 DOC 등급을 부여 받았다.
Tip!
피치니 와이너리 설립 130주년을 기념해 피치니에서 처음으로 생산한 스파클링 와인이다.

어울리는 음식: 숙성된 치즈','{"제품구분": "와인", "종류": "스파클링 와인", "품종": "글레라 100%", "용량": "200ml", "원산지": "이태리 > 베네토", "생산자/브랜드": "피치니"}','https://www.shinsegae-lnb.com/html/product/wineView.html?idx=2369',null,null,null,null,null),
('WI00570','(화이트) 시크릿 스톤 말보로 소비뇽 블랑 23','뉴질랜드 화이트 와인 · 소비뇽 블랑 · 750ml','뉴질랜드 말보로는 세계 어느 곳에서도 흉내 낼 수 없는 특유의 테루아를 반영한 자른 풀 향과 자몽의 강렬한 뉘앙스를 가진 소비뇽 블랑으로 국제적인 명성을 쌓아왔습니다. 시크릿 스톤 소비뇽 블랑은 말보로 지역 중에 서도 프리미엄 빈야드에서만 재배한 포도를 선별하여 양조하였습니다.
테이스팅 노트: 초록색의 띠를 가지고 있는 경쾌하고 밝은 레몬 색상에 후각을 자극하는 상큼한 시트러스 향과 핵과류의 과실향이 코를 즐겁게 합니다. 입에 머금자마자 느껴지는 신선한 산도와 알코올의 조화가 아름다운 와인으로 자몽 향의 풍미가 여운을 남깁니다.
와이너리 설명
''뉴질랜드의 상큼한 비밀'' 시크릿 스톤
2004년 설립된 시크릿 스톤은 뉴질랜드 남섬, 강바닥 깊은 곳에 숨겨져 있는 유례 깊은 ''그린스톤''으로부터 유래된 이름입니다.

어울리는 음식: 식전주로도 손색없으며 레몬을 곁들인 신선한 굴, 초밥, 숙성회와 같은 해산물 요리, 크림이나 오일을 베이스로한 파스타 요리','{"제품구분": "와인", "종류": "화이트 와인", "품종": "소비뇽 블랑", "용량": "750ml", "원산지": "뉴질랜드 > 말보로", "생산자/브랜드": "시크릿 스톤(Secret Stone)", "음용온도": "10-12 ℃"}','https://www.naracellar.com/wine/wine_view.php?num=1469','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00570.jpg',1200,1200,'https://www.naracellar.com/wine/wine_view.php?num=1469','나라셀라 상품 사진 1200px bg=transparent; 원본 https://www.naracellar.com/img_wine/upload/big/3666989372_iPCcuwfd_6047baa873c1df85b01a3fa6090b88b1bfe5be96.png 1000x3000'),
('WI00588','(레드) 카니버 카버네 소비뇽','미국 레드 와인 · 13.9% · 750ml','카니버 카버네 소비뇽은 강렬한 바디감과 탄닌이 특징적인 미국 캘리포니아 스타일의 와인입니다. 블랙베리와 자두 같은 검은 과실의 향이 농축되어 있으며, 달콤하면서도 강한 탄닌과 산도가 뒷맛을 깔끔하게 정리해줍니다. 커피, 초콜릿, 과일 향이 특징이며, 특히 육즙이 풍부한 스테이크와 함께할 때 그 매력을 더욱 느낄 수 있습니다.

향: 커피, 토스티, 초콜릿, 카라멜, 라즈베리
맛: 묵직한 바디감, 잘 익은 블랙베리, 달콤한
여운: 높은 산미, 부드러운 마무리','{"제품구분": "와인", "종류": "레드 와인", "도수": "13.9%", "용량": "750ml", "원산지": "미국"}','https://m.kihya.com/goods/goods_view.php?goodsNo=1000002752','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00588.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000002752','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/24/02/09/1000002752/pm-Carnivor-Cabernet-Sauvignon.png 640x640')
) v(code,name,summary,d,spec,src,url,w,h,isrc,inote)
on conflict (key) do nothing;

update public.gw_prod_assets a set img_url=v.url, img_w=v.w, img_h=v.h, img_src=v.src, img_note=concat_ws(' | ', a.img_note, v.note), updated_at=now(), updated_by='claude 2026-12-19 pc1'
from (values
('WI00471','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00471.jpg',1200,1200,'https://www.naracellar.com/wine/wine_view.php?num=1831','나라셀라 상품 사진 1200px bg=white; 원본 https://www.naracellar.com/img_wine/upload/wine/3076686614_ENJjkXG7_f1e09158c09cda3a9c43c7009bb71442b1169b4a.jpg 2558x3000'),
('WI00514','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00514.jpg',622,622,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000343','키햐 상품 사진 622px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/23/02/07/1000000343/1000000343_detail_058.png 640x640'),
('WI00568','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00568.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000005553','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/24/05/21/1000005553/pm-Veuve-Clicquot-Rose43.png 640x640'),
('WI00577','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00577.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000271','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/22/12/52/1000000271/pm-Taittinger%20Reserve%20Brut.png 640x640'),
('WI00579','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00579.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000008579','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://godomall.speedycdn.net/0aecb35d97566a7153dd46c4ee5a1641/goods/1000008579/image/detail/pm-Charles-Heidsieck-Brut-Reserve42.png 640x640'),
('WI00581','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WI00581.jpg',638,638,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000003276','키햐 상품 사진 638px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://godomall.speedycdn.net/0aecb35d97566a7153dd46c4ee5a1641/goods/1000003276/image/detail/1000003276_detail_023.png 640x652'),
('WH00369','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WH00369.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000134','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/22/09/39/1000000134/pm-Johnnie%20Walker%20Double%20Black.png 640x640'),
('WH00370','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WH00370.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000002201','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/24/01/04/1000002201/pm-Johnnie-Walker-Gold-Label-Reserve-Whisky.png 640x640'),
('WH00372','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WH00372.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000013936','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/24/01/01/1000001906/pm-Glenfiddich%2012y.png 640x640; 기준 상품: 글렌피딕 12년 500ml'),
('WH00373','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WH00373.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000583','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/23/06/24/1000000583/pm-Glenfiddich%2015y.png 640x640'),
('WH00374','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WH00374.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000000136','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/22/09/39/1000000136/pm-Monkey%20Shoulder.png 640x640'),
('WH00380','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WH00380.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000015474','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://godomall.speedycdn.net/0aecb35d97566a7153dd46c4ee5a1641/goods/1000015474/image/detail/1000015474_detail_018.png 640x640'),
('WH00385','https://jvzegpgnuolevutfgirt.supabase.co/storage/v1/object/public/gw-photos/h/prod/20261219b/WH00385.jpg',626,626,'https://m.kihya.com/goods/goods_view.php?goodsNo=1000013908','키햐 상품 사진 626px bg=transparent (600~799px, 화면에서 안 키움); 원본 https://kihyatr7690.cdn-nhncommerce.com/data/goods/25/05/20/1000012823/pm-Johnnie-Walker-Black-Ruby.png 640x640')
) v(code,url,w,h,src,note)
where a.key=v.code and a.img_url is null;
