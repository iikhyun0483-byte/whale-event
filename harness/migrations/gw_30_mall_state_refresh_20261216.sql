-- 2026-12-16 고래몰 상품 상태 다시 반영(데이터만, 운영 DB에 적용함)
-- 근거: 12-16 고래몰 전수 실측(상품번호 2,535개, 옵션 포함 1,595건 실제 장바구니 담기). 결과표: 시트 「고래몰 장바구니 담기 전수 결과」
-- 바뀐 것: gw_mall_products 에서 ok/soldout 이던 23개가 고래몰에서 상품 페이지가 없어짐(삭제·진열 안 함) → live_state='gone'
--   열린 행사 gw-261214-89861, gw-261216-caaf8(달모어·탐나불린 11종)이 이 상품들을 쓴다. 이제 점주 화면·장바구니 담기에서 "고래몰 주문 안 됨"으로 빠짐.
--   본사가 고래몰에 다시 진열하면 다시 확인해서 ok 로 돌린다.
update public.gw_mall_products set live_state = 'gone', soldout = null, checked_at = now()
 where product_no in (2595,9227,2596,2598,9751,9752,9753,9755,9756,9758,9770,9922,9972,9973,9974,9975,9976,9978,9979,9980,9981,9982,9983);
-- 되돌리기(바꾸기 전 값):
-- update public.gw_mall_products set live_state='soldout', soldout=true  where product_no in (2595,9227);
-- update public.gw_mall_products set live_state='ok',      soldout=false where product_no in (2596,2598,9751,9752,9753,9755,9756,9758,9770,9922,9972,9973,9974,9975,9976,9978,9979,9980,9981,9982,9983);
