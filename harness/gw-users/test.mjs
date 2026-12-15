// gw-users 시험: 가짜 로그인 서비스·가짜 표를 이 파일 안에 두고 index.js 를 그대로 불러 돌린다. 바깥으로 나가는 요청 없음.
// 실행: deno run --allow-all --config deno.json test.mjs
Deno.env.set("SUPABASE_URL", "http://supabase.mock"); Deno.env.set("SUPABASE_SERVICE_ROLE_KEY", "svc"); Deno.env.set("GW_USERS_TEST", "1");
const R = []; const check = (n, ok, info) => { R.push(!!ok); console.log((ok ? "PASS " : "FAIL ") + n + " " + JSON.stringify(info ?? "").slice(0, 300)); };
const J = (o, s = 200) => new Response(o === null || s === 204 ? null : JSON.stringify(o), { status: s, headers: { "content-type": "application/json" } });
let ST;
function reset() {
  ST = {
    tokens: { admin: "boss@goraeware.kr", staff: "kim@goraeware.kr", off: "gone@goraeware.kr", outsider: "store@example.com" },
    users: [{ id: "u1", email: "boss@goraeware.kr" }, { id: "u2", email: "kim@goraeware.kr" }, { id: "u3", email: "gone@goraeware.kr" }, { id: "u4", email: "store@example.com" }, { id: "u5", email: "lost@goraeware.kr" }],
    accts: [{ email: "boss@goraeware.kr", member: "대표", role: "admin", active: true }, { email: "kim@goraeware.kr", member: "김직원", role: "staff", active: true }, { email: "gone@goraeware.kr", member: "퇴사자", role: "staff", active: false }],
    members: [{ id: 1, name: "대표", role: "대표", active: true }, { id: 2, name: "김직원", role: "사원", active: true }, { id: 3, name: "최인식", role: "의장", active: true }],
    log: [], bans: [], links: [], svcOk: true, failLink: false,
  };
}
const filt = (rows, url) => rows.filter((r) => [...url.searchParams].every(([k, v]) => k === "select" || (v.startsWith("eq.") ? String(r[k]) === decodeURIComponent(v.slice(3)) : v === "is.true" ? r[k] === true : true)));
globalThis.fetch = async (input, init = {}) => {
  const url = new URL(typeof input === "string" ? input : input.url), p = url.pathname, m = (init.method || "GET").toUpperCase(), h = new Headers(init.headers || {});
  if (url.host !== "supabase.mock") return J({ error: "outside" }, 599);
  const body = init.body ? JSON.parse(init.body) : null;
  if (p === "/auth/v1/user") { const t = (h.get("authorization") || "").replace(/^Bearer\s+/i, ""); const e = ST.tokens[t]; return e ? J({ id: "x", email: e }) : J({ msg: "bad jwt" }, 401); }
  if (h.get("authorization") !== "Bearer svc") return J({ msg: "need service" }, 401);
  if (p === "/auth/v1/admin/generate_link") {
    ST.links.push(body); if (ST.failLink) return J({ msg: "boom" }, 500);
    const ex = ST.users.find((u) => u.email === body.email);
    if (body.type === "invite" && ex) return J({ msg: "A user with this email address has already been registered" }, 422);
    if (body.type === "recovery" && !ex) return J({ msg: "User not found" }, 404);
    if (!ex) ST.users.push({ id: "n" + ST.users.length, email: body.email });
    return J({ properties: { hashed_token: "tok-" + body.type + "-" + body.email }, id: "x", email: body.email });
  }
  if (p === "/auth/v1/admin/users" && m === "GET") return J({ users: ST.users });
  if (p.startsWith("/auth/v1/admin/users/") && m === "PUT") { ST.bans.push({ id: p.split("/").pop(), ...body }); return J({ id: p.split("/").pop() }); }
  const t = p.replace("/rest/v1/", ""); const tbl = t === "gw_hq_accounts" ? ST.accts : t === "gw_members" ? ST.members : t === "gw_log" ? ST.log : null;
  if (!tbl) return J({ message: "no table " + t }, 404);
  if (m === "GET") return J(filt(tbl, url));
  if (m === "POST") { tbl.push(body); return J(null, 201); }
  if (m === "PATCH") { filt(tbl, url).forEach((r) => Object.assign(r, body)); return J(null, 204); }
  return J({}, 405);
};
const { handle, toEmail } = await import("./index.js");
const call = async (tok, body, method = "POST") => { const r = await handle(new Request("http://f/gw-users", { method, headers: tok ? { authorization: "Bearer " + tok } : {}, body: method === "POST" ? JSON.stringify(body) : undefined })); return { s: r.status, j: await r.json().catch(() => null) }; };

reset();
check("U01 아이디 → 내부 메일: 'Son' → son@goraeware.kr, 메일은 그대로, 잘못된 모양은 거절", toEmail("Son").email === "son@goraeware.kr" && toEmail("a@b.co").email === "a@b.co" && toEmail("한글").err && toEmail("").err && toEmail("a b").err, [toEmail("Son"), toEmail("한글")]);
let r = await call(null, { mode: "invite", id: "x", name: "y" });
check("U02 로그인 안 하면 401", r.s === 401, r);
r = await call("staff", { mode: "invite", id: "x", name: "y" });
check("U03 일반 사용자는 403 (관리자만)", r.s === 403, r);
r = await call("off", { mode: "invite", id: "x", name: "y" });
check("U04 멈춘 계정은 관리자였어도 401", r.s === 401, r);
r = await call("outsider", { mode: "invite", id: "x", name: "y" });
check("U05 계정 표에 없는 로그인(점주 등)은 401", r.s === 401, r);
r = await call("admin", { mode: "invite", id: "son", name: "손인석", title: "대표" });
const a1 = ST.accts.find((a) => a.email === "son@goraeware.kr"), m1 = ST.members.find((m) => m.name === "손인석");
check("U06 등록: 링크 토큰을 돌려주고, 계정 표(일반·사용 중·등록한 사람)와 직원 명단(직책)에 넣고 기록을 남긴다", r.s === 200 && r.j.ok && r.j.token === "tok-invite-son@goraeware.kr" && r.j.kind === "invite" && a1 && a1.role === "staff" && a1.active && a1.invited_by === "대표" && m1 && m1.role === "대표" && ST.log.some((l) => l.action === "사용자 등록" && /손인석 \(son\)/.test(l.detail)), { r, a1, m1, log: ST.log });
check("U07 등록 응답과 기록 어디에도 비밀번호가 없다", !JSON.stringify(r.j).match(/password/i) && !JSON.stringify(ST.links).match(/password/i), ST.links);
r = await call("admin", { mode: "invite", id: "choi", name: "최인식", title: "의장", role: "admin" });
check("U08 이미 명단에 있는 이름(최인식)은 명단을 새로 만들지 않고 이어 붙인다 · 관리자로 달라고 해도 일반으로만 등록(관리자는 한 명)", r.j.ok && ST.members.filter((m) => m.name === "최인식").length === 1 && ST.accts.find((a) => a.email === "choi@goraeware.kr").role === "staff", r);
ST.accts.find((a) => a.email === "choi@goraeware.kr").role = "admin"; // 아래 U21(관리자가 여럿인 옛 자료) 시험용
r = await call("admin", { mode: "invite", id: "son", name: "손인석2" });
check("U09 같은 아이디 두 번 등록은 409", r.s === 409 && r.j.exists, r);
r = await call("admin", { mode: "invite", id: "son2", name: "손인석" });
check("U10 같은 이름을 다른 아이디에 또 붙이면 409 (기록 주인이 섞이지 않게)", r.s === 409, r);
r = await call("admin", { mode: "invite", id: "store@example.com", name: "점주" });
check("U11 점주 등 다른 곳 계정 메일은 건드리지 않고 409", r.s === 409 && !ST.accts.find((a) => a.email === "store@example.com"), r);
r = await call("admin", { mode: "invite", id: "lost", name: "잃은사람" });
check("U12 로그인 서비스에만 남아 있던 고래웨어 아이디는 '비밀번호 다시 정하는 링크'로 이어 붙인다", r.j.ok && r.j.kind === "recovery" && r.j.token === "tok-recovery-lost@goraeware.kr", r);
r = await call("admin", { mode: "invite", id: "", name: "x" }); const r2 = await call("admin", { mode: "invite", id: "abc", name: "" });
check("U13 아이디·이름이 비면 400", r.s === 400 && r2.s === 400, [r, r2]);
ST.failLink = true; r = await call("admin", { mode: "invite", id: "fail", name: "실패" }); ST.failLink = false;
check("U14 링크를 못 만들면 502이고 계정 표에 반쯤 들어가지 않는다", r.s === 502 && !ST.accts.find((a) => a.email === "fail@goraeware.kr"), r);
r = await call("admin", { mode: "link", email: "kim@goraeware.kr" });
check("U15 비밀번호 링크: recovery 토큰 + 기록", r.j.ok && r.j.kind === "recovery" && r.j.token === "tok-recovery-kim@goraeware.kr" && ST.log.some((l) => l.action === "비밀번호 링크 만듦"), r);
r = await call("admin", { mode: "link", email: "gone@goraeware.kr" });
check("U16 멈춘 계정에는 링크를 만들지 않는다(먼저 다시 켜야)", r.s === 409, r);
r = await call("admin", { mode: "off", email: "kim@goraeware.kr" });
const k = ST.accts.find((a) => a.email === "kim@goraeware.kr");
check("U17 사용 멈춤: 계정 표 active=false·멈춘 사람·시각, 로그인 서비스 차단(100년), 기록", r.j.ok && k.active === false && k.off_by === "대표" && k.off_at && ST.bans.some((b) => b.id === "u2" && b.ban_duration === "876000h") && ST.log.some((l) => l.action === "사용자 사용 멈춤"), { k, bans: ST.bans });
r = await call("staff", { mode: "invite", id: "z", name: "z" });
check("U18 멈춘 뒤에는 그 사람 로그인으로 아무것도 못 한다", r.s === 401, r);
r = await call("admin", { mode: "on", email: "kim@goraeware.kr" });
check("U19 다시 켜기: active=true, 차단 풀기(none), 멈춤 표시 지움", r.j.ok && k.active === true && k.off_at === null && ST.bans.some((b) => b.id === "u2" && b.ban_duration === "none"), k);
r = await call("admin", { mode: "off", email: "boss@goraeware.kr" });
check("U20 내 계정은 멈출 수 없다", r.s === 409, r);
ST.tokens.choi = "choi@goraeware.kr";
r = await call("choi", { mode: "off", email: "kim@goraeware.kr" }); const r21b = await call("admin", { mode: "on", email: "kim@goraeware.kr" });
ST.accts.find((a) => a.email === "choi@goraeware.kr").role = "staff";
ST.accts.push({ email: "adm2@goraeware.kr", member: "관리2", role: "admin", active: true }); ST.tokens.adm2 = "adm2@goraeware.kr";
const r21c = await call("adm2", { mode: "off", email: "boss@goraeware.kr" }); // 관리자 2명 → 다른 관리자 멈춤 가능
await call("adm2", { mode: "on", email: "boss@goraeware.kr" }).catch(() => {}); // boss 는 멈춰서 못 함 → adm2 가 다시 켬
const r21d = await call("admin", { mode: "off", email: "adm2@goraeware.kr" }); // 관리자 둘 → 가능
ST.accts.find((a) => a.email === "adm2@goraeware.kr").active = true; ST.accts.find((a) => a.email === "adm2@goraeware.kr").role = "staff";
ST.accts.push({ email: "adm3@goraeware.kr", member: "관리3", role: "admin", active: false });
const onlyOne = ST.accts.filter((a) => a.role === "admin" && a.active).map((a) => a.email);
ST.accts.find((a) => a.email === "kim@goraeware.kr").role = "admin"; ST.tokens.kim2 = "kim@goraeware.kr";
ST.accts.find((a) => a.email === "kim@goraeware.kr").role = "staff";
ST.accts.push({ email: "x1@goraeware.kr", member: "x1", role: "admin", active: true }); ST.tokens.x1 = "x1@goraeware.kr";
ST.accts.find((a) => a.email === "boss@goraeware.kr").role = "staff";
const r21e = await call("x1", { mode: "off", email: "x1@goraeware.kr" });
ST.accts.find((a) => a.email === "boss@goraeware.kr").role = "admin";
check("U21 다른 관리자가 둘 이상이면 관리자도 멈출 수 있고, 남은 관리자 하나는 멈출 수 없다(자기 자신 포함)", r.j.ok && r21b.j.ok && r21c.j.ok && r21d.j.ok && r21e.s === 409, { r, r21c, r21d, r21e, onlyOne });
r = await call("admin", { mode: "off", email: "nobody@goraeware.kr" });
check("U22 없는 계정은 404 · 모르는 요청은 400", r.s === 404 && (await call("admin", { mode: "zzz" })).s === 400, r);
r = await call(null, null, "GET");
check("U23 GET 은 판 번호만 (로그인 불필요, 자료 없음)", r.s === 200 && r.j.v === "users-2" && Object.keys(r.j).length === 1, r);
const outside = []; const f0 = globalThis.fetch; globalThis.fetch = async (u, i) => { const h = new URL(typeof u === "string" ? u : u.url).host; if (h !== "supabase.mock") outside.push(h); return f0(u, i); };
await call("admin", { mode: "invite", id: "last", name: "마지막" }); globalThis.fetch = f0;
check("U24 바깥(메일 발송 등)으로 나가는 요청이 없다", outside.length === 0, outside);
console.log(`TOTAL ${R.filter(Boolean).length} / ${R.length}`); Deno.exit(R.every(Boolean) ? 0 : 1);
