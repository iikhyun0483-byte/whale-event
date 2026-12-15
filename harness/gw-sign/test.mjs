// gw-sign 시험: 가짜 Supabase·가짜 솔라피를 이 파일 안에 두고 index.js 를 그대로 불러 돌린다. 바깥으로 나가는 요청 없음.
// 실행: deno run --allow-all harness/gw-sign/test.mjs
Deno.env.set("SUPABASE_URL", "http://supabase.mock"); Deno.env.set("SUPABASE_SERVICE_ROLE_KEY", "svc"); Deno.env.set("SUPABASE_ANON_KEY", "anon"); Deno.env.set("GW_SIGN_TEST", "1");
Deno.env.set("GW_SOLAPI_URL", "http://solapi.mock/messages/v4/send-many/detail");
const R = []; const check = (n, ok, info) => { R.push(!!ok); console.log((ok ? "PASS " : "FAIL ") + n + " " + JSON.stringify(info ?? "").slice(0, 300)); };
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json" } });
const TK1 = "a".repeat(36), TK2 = "b".repeat(36);
let ST;
function reset(kakao = true) {
  ST = {
    cfg: kakao ? [{ k: "api_key", v: "KEY" }, { k: "api_secret", v: "SECRET" }, { k: "pf_id", v: "PF1" }, { k: "tpl_req", v: "TREQ" }, { k: "tpl_otp", v: "TOTP" }, { k: "tpl_done", v: "TDONE" }] : [],
    doc: { id: 7, title: "1월 조건 확인서", status: "진행", ordered: true, expires_at: "2026-12-31T14:59:59Z", done_notified: false, dir: "d".repeat(24), cc: [{ name: "최의장", phone: "01055556666" }] },
    parties: [{ id: 1, ord: 1, name: "박부장", phone: "01011112222", token: TK1, status: "서명", sent_at: "x", attachments: [] }, { id: 2, ord: 2, name: "이대리", phone: "01033334444", token: TK2, status: "열람", sent_at: null, attachments: [{ rid: "a1", name: "사업자등록증.pdf", path: "sign/d/att-2-a1.pdf", hash: "h", size: 10 }] }],
    sol: [], rpc: [], patch: [], solFail: false, up: [], att: [],
  };
}
globalThis.fetch = async (input, init = {}) => {
  const u = new URL(typeof input === "string" ? input : input.url), m = (init.method || "GET").toUpperCase(), body = typeof init.body === "string" ? JSON.parse(init.body) : null, h = init.headers || {};
  if (u.host === "solapi.mock") {
    ST.sol.push({ auth: h.Authorization, body });
    if (ST.solFail) return J({ errorCode: "ValidationError", errorMessage: "템플릿이 없어요" }, 400);
    return J({ groupInfo: { count: { total: body.messages.length } }, failedMessageList: [] });
  }
  if (u.pathname === "/rest/v1/gw_sign_cfg") return J(ST.cfg);
  if (u.pathname.startsWith("/storage/v1/object/gw-docs/") && m === "POST") { ST.up.push([u.pathname, init.body.length]); return J({ Key: "x" }); }
  if (u.pathname === "/storage/v1/object/sign/gw-docs") return J(body.paths.map((p) => ({ signedURL: "/object/sign/gw-docs/" + p + "?token=t" })));
  if (u.pathname === "/rest/v1/gw_sign_parties" && m === "GET") { const t = u.searchParams.get("token"); return J(t ? ST.parties.filter((p) => "eq." + p.token === t).map((p) => ({ id: p.id, doc_id: 7 })) : ST.parties); }
  if (u.pathname === "/rest/v1/gw_sign_parties" && m === "PATCH") { ST.patch.push(["party", u.search, body]); const id = +u.searchParams.get("id").slice(3); Object.assign(ST.parties.find((p) => p.id === id), body); return new Response(null, { status: 204 }); }
  if (u.pathname === "/rest/v1/gw_sign_docs" && m === "GET") return J([ST.doc]);
  if (u.pathname === "/rest/v1/gw_sign_docs" && m === "PATCH") { ST.patch.push(["doc", u.search, body]); if (ST.doc.done_notified) return J([]); Object.assign(ST.doc, body); return J([ST.doc]); }
  if (u.pathname.startsWith("/rest/v1/rpc/")) {
    const fn = u.pathname.split("/").pop(); ST.rpc.push([fn, h.Authorization, body]);
    if (fn === "gw_sign_otp_new") { if (h.Authorization !== "Bearer svc") return J({ message: "서버만" }, 400); return J({ code: "123456", phone: "01033334444", name: "이대리", title: ST.doc.title }); }
    if (fn === "gw_sign_detail") { if (h.Authorization !== "Bearer hq") return J({ message: "고래웨어에 로그인해야 해요" }, 401); return J({ ...ST.doc, parties: ST.parties }); }
    if (fn === "gw_sign_sent") return J({ ok: true });
    if (fn === "gw_sign_attach_add") { if (h.Authorization !== "Bearer svc") return J({ message: "서버만" }, 400); ST.att.push(body); return J({ ok: true }); }
  }
  return J({ message: "모르는 요청 " + u.pathname }, 404);
};
const { handle } = await import("./index.js");
const call = async (b, jwt) => { const r = await handle(new Request("http://x/", { method: "POST", headers: { "content-type": "application/json", ...(jwt ? { authorization: "Bearer " + jwt } : {}) }, body: JSON.stringify(b) })); return { s: r.status, j: await r.json() }; };

reset();
let r = await call({ a: "otp", t: TK2 });
const m0 = ST.sol[0];
check("K01 인증번호: 서버 권한으로 번호를 만들고 알림톡(ATA, 인증번호 템플릿)으로 보낸다", r.s === 200 && r.j.to === "010-****-4444" && ST.rpc[0][1] === "Bearer svc" && m0.body.messages[0].type === "ATA" && m0.body.messages[0].kakaoOptions.templateId === "TOTP" && m0.body.messages[0].kakaoOptions.variables["#{인증번호}"] === "123456" && m0.body.messages[0].to === "01033334444", [r, m0 && m0.body]);
check("K02 솔라피 인증 머리말: HMAC-SHA256 apiKey·date·salt·signature, 비밀키는 요청에 안 실림", /^HMAC-SHA256 apiKey=KEY, date=\d{4}-\d\d-\d\dT[\d:.]+Z, salt=[0-9a-f]{32}, signature=[0-9a-f]{64}$/.test(m0.auth) && !JSON.stringify(m0).includes("SECRET"), m0.auth);
// 서명 값 검증: 같은 date+salt 로 다시 계산
{ const mm = m0.auth.match(/date=([^,]+), salt=([^,]+), signature=(\w+)/); const key = await crypto.subtle.importKey("raw", new TextEncoder().encode("SECRET"), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]); const sig = [...new Uint8Array(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(mm[1] + mm[2])))].map((x) => x.toString(16).padStart(2, "0")).join("");
  check("K03 서명값 = HMAC-SHA256(비밀키, date+salt)", sig === mm[3], [sig.slice(0, 12), mm[3].slice(0, 12)]); }
check("K04 발신번호가 없으면 문자 대체 발송을 끈다(disableSms)", m0.body.messages[0].kakaoOptions.disableSms === true && !("from" in m0.body.messages[0]), m0.body.messages[0]);
reset(false); r = await call({ a: "otp", t: TK2 });
check("K05 카카오 미연결이면 인증번호를 안 보내고 알려 준다", r.s === 400 && /연결되지/.test(r.j.error) && ST.sol.length === 0, r);
reset(); ST.solFail = true; r = await call({ a: "otp", t: TK2 });
check("K06 솔라피가 거절하면 그 사유를 그대로 알려 준다", r.s >= 400 && /템플릿이 없어요/.test(r.j.error), r);
reset(); r = await call({ a: "notify", id: 7 });
check("K07 본사 로그인 없이 서명 요청 알림톡을 못 보낸다", r.s === 401 && ST.sol.length === 0, r);
r = await call({ a: "notify", id: 7 }, "hq"); const m1 = ST.sol[0] && ST.sol[0].body.messages;
check("K08 순서 서명: 지금 차례인 사람(이대리)에게만 요청 템플릿으로 보내고 보낸 기록을 남긴다", r.s === 200 && m1.length === 1 && m1[0].to === "01033334444" && m1[0].kakaoOptions.templateId === "TREQ" && m1[0].kakaoOptions.variables["#{토큰}"] === TK2 && m1[0].kakaoOptions.variables["#{기한}"] === "2026-12-31" && ST.rpc.some((x) => x[0] === "gw_sign_sent" && x[2].p_party === 2 && x[2].p_via === "카카오 알림톡"), [r, m1]);
reset(); ST.parties[0].status = "열람"; r = await call({ a: "notify", id: 7, party: 2 }, "hq");
check("K09 앞 순서가 안 끝났으면 뒷사람에게 보내지 않는다", r.s === 400 && ST.sol.length === 0, r);
reset(); r = await call({ a: "after", t: TK1 });
check("K10 서명 뒤(순서 서명): 다음 사람에게 자동으로 요청을 보내고 보낸 때를 적는다", r.s === 200 && r.j.next === "이대리" && ST.sol.length === 1 && ST.parties[1].sent_via === "카카오 알림톡(자동)", [r, ST.patch]);
r = await call({ a: "after", t: TK1 });
check("K11 같은 사람에게 두 번 자동 요청하지 않는다", r.s === 200 && ST.sol.length === 1, r);
reset(); ST.doc.status = "완료"; ST.parties[1].status = "서명"; r = await call({ a: "after", t: TK2 }); const m2 = ST.sol[0] && ST.sol[0].body.messages;
check("K12 모두 서명하면 서명자 모두와 참조자에게 완료 알림(각자 자기 링크)", r.s === 200 && m2.length === 3 && m2[2].to === "01055556666" && m2.every((x) => x.kakaoOptions.templateId === "TDONE") && m2[0].kakaoOptions.variables["#{토큰}"] === TK1 && m2[1].kakaoOptions.variables["#{토큰}"] === TK2 && ST.doc.done_notified === true, m2);
r = await call({ a: "after", t: TK1 });
check("K13 완료 알림은 한 번만", r.s === 200 && ST.sol.length === 1, r);
reset(false); r = await call({ a: "after", t: TK1 });
check("K14 카카오 미연결이면 서명 뒤 처리는 조용히 넘어간다", r.s === 200 && r.j.skipped === "kakao off" && ST.sol.length === 0, r);
reset(); r = await call({ a: "attach", t: TK2, rid: "a1", name: "사업자등록증.pdf", type: "application/pdf", data: btoa("PDFDATA") });
check("K16 첨부파일: 서버가 올리고 SHA-256 을 계산해 서버 권한으로 기록", r.s === 200 && ST.up.length === 1 && /\/gw-docs\/sign\/d{24}\/att-2-a1-\d+\.pdf$/.test(ST.up[0][0]) && ST.att[0].p.hash === r.j.hash && r.j.hash.length === 64 && ST.att[0].p_rid === "a1", [r, ST.up, ST.att]);
r = await call({ a: "attach", t: TK2, rid: "a1", name: "악성.exe", data: btoa("x") });
check("K17 첨부파일: 허용하지 않는 형식은 거절", r.s === 400 && ST.up.length === 1, r);
r = await call({ a: "att", id: 7 });
check("K18 첨부파일 보기: 본사 로그인 없으면 못 본다", r.s === 401, r);
r = await call({ a: "att", id: 7 }, "hq");
check("K19 첨부파일 보기: 본사는 1시간짜리 보기 주소를 받는다", r.s === 200 && r.j.files.length === 1 && r.j.files[0].url.includes("/object/sign/gw-docs/sign/d/att-2-a1.pdf") && !("path" in r.j.files[0]), r);
r = await call({ a: "otp", t: "zz" });
check("K15 링크 형식이 틀리면 거절", r.s === 400, r);
reset(); ST.doc.pages = [{ path: "sign/d/p001.jpg", hash: "h" }]; ST.doc.src_path = "sign/d/src.zip"; ST.doc.src_name = "정보공개서 외 1개.zip"; ST.doc.kind = "계약서"; r = await call({ a: "pages", t: TK2 });
check("K20 진행 중인 일반 계약서는 서명자에게 원본 파일을 주지 않는다", r.s === 200 && r.j.src === "" && r.j.pages.length === 1, r);
ST.doc.kind = "정보공개서 제공"; r = await call({ a: "pages", t: TK2 });
check("K21 정보공개서 제공 문서는 서명 전에도 원본을 내려받을 수 있다 (시행령 제6조 인쇄·출력)", r.s === 200 && r.j.src.includes("src.zip") && r.j.src_name === "정보공개서 외 1개.zip", r);
console.log(`TOTAL ${R.filter(Boolean).length} / ${R.length}`);
Deno.exit(R.every(Boolean) ? 0 : 1);
