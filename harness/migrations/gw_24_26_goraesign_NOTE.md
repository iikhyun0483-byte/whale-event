# 고래싸인 DB 변경 기록 (2026-12-15)

gw_22, gw_23, gw_27 은 이 폴더에 SQL 파일이 있습니다.
gw_24 ~ gw_26 은 Supabase 에 apply_migration 으로 바로 적용했고, 원문은 DB 의 `supabase_migrations.schema_migrations` 에 남아 있습니다.

| 버전 | 이름 | 내용 |
|---|---|---|
| 20261215053845 | gw_24_goraesign_20261215 | 서명 기한(expires_at), 약관 동의(agreed_at·agreed_terms), gw_portal_sign_agree, 기한 지남 상태 |
| 20261215054105 | gw_25_goraesign_kakao_20261215 | 카카오 연결 설정 gw_sign_cfg(관리자만 쓰기, 값은 화면에 안 보임), 인증번호(해시 저장·3분·5회 잠금) |
| 20261215054833 | gw_26_goraesign_features_20261215 | 참조자(cc), 첨부 요청(attach_req)·첨부파일, 템플릿(gw_sign_tpl), 진본 확인 gw_portal_sign_check |
| (execute_sql) | gw_26b | 필수 첨부파일을 안 내면 서명 거절 |

원문 꺼내기:

```sql
select version, name, array_to_string(statements, E';\n') from supabase_migrations.schema_migrations
where name like 'gw_2%goraesign%' order by version;
```
