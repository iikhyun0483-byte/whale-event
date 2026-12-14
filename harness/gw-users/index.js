// 고래웨어 사용자 계정 관리 (gw-users, 2026-12-15) — docs/user-admin-spec.md
// 관리자만 부를 수 있다. 하는 일: 처음 들어오는 링크 만들기(초대), 비밀번호 다시 정하는 링크 만들기, 사용 멈춤·다시 켜기.
// 비밀번호는 이 함수도 관리자도 모른다. 링크를 받은 본인이 고래웨어 화면(#/join)에서 정한다.
// 링크는 메일로 보내지 않는다(메일 발송 설정이 필요 없음). 관리자 화면이 돌려받은 토큰으로 링크를 만들어 카톡으로 전한다.
// 계정 표: gw_hq_accounts (active=false 이면 gw_hq_logins 보기에서 빠져 모든 기능이 즉시 막힘)
const VERSION = "users-1";
const SB = () => Deno.env.get("SUPABASE_URL");
const SVC = () => Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
const H = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info", "Access-Control-Allow-Methods": "GET, POST, OPTIONS", "Content-Type": "application/json" };
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: H });
const S = (v, n) => String(v ?? "").trim().slice(0, n);
const DOMAIN = "goraeware.kr";
const BAN = "876000h"; // 100년: 사용 멈춤

const sv = () => ({ apikey: SVC(), Authorization: "Bearer " + SVC() });
async function rest(path, init = {}) {
  const r = await fetch(SB() + "/rest/v1/" + path, { ...init, headers: { ...sv(), "Content-Type": "application/json", Prefer: "return=representation", ...(init.headers || {}) } });
  const t = await r.text(); let j = null; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  if (!r.ok) { const e = new Error((j && (j.message || j.msg)) || ("서버 " + r.status)); e.status = r.status; throw e; }
  return j;
}
async function auth(path, init = {}) {
  const r = await fetch(SB() + "/auth/v1/" + path, { ...init, headers: { ...sv(), "Content-Type": "application/json", ...(init.headers || {}) } });
  const t = await r.text(); let j = null; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  return { ok: r.ok, status: r.status, j };
}
const q = (v) => encodeURIComponent(v);
const acct = async (email) => ((await rest(`gw_hq_accounts?email=eq.${q(email)}&select=*`)) || [])[0] || null;
const log = (who, action, detail) => rest("gw_log", { method: "POST", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ who: S(who, 30), action, detail: S(detail, 300) }) }).catch(() => {});

export function toEmail(id) {
  const s = S(id, 80).toLowerCase();
  if (!s) return { err: "아이디를 적어 주세요" };
  if (s.includes("@")) return /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(s) ? { email: s } : { err: "메일 주소 모양이 아니에요" };
  if (!/^[a-z0-9][a-z0-9._-]{1,29}$/.test(s)) return { err: "아이디는 영문 소문자·숫자로 2~30자예요 (. _ - 가능)" };
  return { email: s + "@" + DOMAIN };
}

async function caller(req) {
  const tok = (req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "").trim();
  if (!tok || tok.startsWith("sb_")) return null;
  const r = await auth("user", { headers: { Authorization: "Bearer " + tok } });
  const email = String(r.j?.email || "").toLowerCase();
  if (!r.ok || !email) return null;
  const a = await acct(email);
  if (!a || !a.active) return null;
  return a;
}
async function userIdByEmail(email) {
  for (let page = 1; page <= 20; page++) {
    const r = await auth(`admin/users?page=${page}&per_page=200`);
    const list = r.j?.users || [];
    const u = list.find((x) => String(x.email || "").toLowerCase() === email);
    if (u) return u;
    if (list.length < 200) break;
  }
  return null;
}
async function link(type, email) {
  const r = await auth("admin/generate_link", { method: "POST", body: JSON.stringify({ type, email }) });
  const tok = r.j?.properties?.hashed_token || r.j?.hashed_token;
  return { ok: r.ok && !!tok, status: r.status, token: tok, msg: r.j?.msg || r.j?.message || r.j?.error_description || "" };
}

async function invite(me, b) {
  const e = toEmail(b.id); if (e.err) return J({ ok: false, why: e.err }, 400);
  const name = S(b.name, 20), title = S(b.title, 30), role = b.role === "admin" ? "admin" : "staff";
  if (!name) return J({ ok: false, why: "이름을 적어 주세요" }, 400);
  if (await acct(e.email)) return J({ ok: false, why: "이미 등록된 아이디예요. 목록에서 '비밀번호 링크'를 만들어 주세요", exists: true }, 409);
  const same = await rest(`gw_hq_accounts?member=eq.${q(name)}&active=is.true&select=email`);
  if (same && same.length) return J({ ok: false, why: `'${name}' 이름은 이미 다른 아이디가 쓰고 있어요` }, 409);
  let kind = "invite", L = await link("invite", e.email);
  if (!L.ok) {
    // 로그인 서비스에는 있는데 계정 표에는 없는 아이디: 고래웨어 아이디(@goraeware.kr)만 이어 붙인다. 다른 곳(점주 등) 계정은 건드리지 않는다
    if ((L.status === 422 || /already|registered|exists/i.test(L.msg)) && e.email.endsWith("@" + DOMAIN)) { kind = "recovery"; L = await link("recovery", e.email); }
    else if (L.status === 422 || /already|registered|exists/i.test(L.msg)) return J({ ok: false, why: "이 메일은 다른 곳(점주 화면 등)에서 이미 쓰고 있어요. 다른 아이디로 해 주세요" }, 409);
    if (!L.ok) return J({ ok: false, why: "링크를 만들지 못했어요 (" + (L.msg || L.status) + ")" }, 502);
  }
  const mem = await rest(`gw_members?name=eq.${q(name)}&select=id,name,role,active`);
  if (mem && mem.length) await rest(`gw_members?name=eq.${q(name)}`, { method: "PATCH", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ active: true, ...(title ? { role: title } : {}) }) });
  else await rest("gw_members", { method: "POST", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ name, role: title || null, active: true }) });
  await rest("gw_hq_accounts", { method: "POST", headers: { Prefer: "return=minimal" }, body: JSON.stringify({ email: e.email, member: name, role, active: true, invited_by: me.member || me.email, invited_at: new Date().toISOString() }) });
  await log(me.member || me.email, "사용자 등록", `${name} (${e.email.endsWith("@" + DOMAIN) ? e.email.split("@")[0] : e.email}) · ${role === "admin" ? "관리자" : "일반"}`);
  return J({ ok: true, email: e.email, name, kind, token: L.token });
}
async function relink(me, b) {
  const email = S(b.email, 120).toLowerCase(); const a = await acct(email);
  if (!a) return J({ ok: false, why: "그런 계정이 없어요" }, 404);
  if (!a.active) return J({ ok: false, why: "사용을 멈춘 계정이에요. 먼저 다시 켜 주세요" }, 409);
  const L = await link("recovery", email);
  if (!L.ok) return J({ ok: false, why: "링크를 만들지 못했어요 (" + (L.msg || L.status) + ")" }, 502);
  await log(me.member || me.email, "비밀번호 링크 만듦", a.member || email);
  return J({ ok: true, email, name: a.member, kind: "recovery", token: L.token });
}
async function onoff(me, b, on) {
  const email = S(b.email, 120).toLowerCase(); const a = await acct(email);
  if (!a) return J({ ok: false, why: "그런 계정이 없어요" }, 404);
  if (!on && email === String(me.email).toLowerCase()) return J({ ok: false, why: "내 계정은 멈출 수 없어요" }, 409);
  if (!on && a.role === "admin") {
    const admins = await rest("gw_hq_accounts?role=eq.admin&active=is.true&select=email");
    if ((admins || []).length <= 1) return J({ ok: false, why: "관리자는 최소 한 명 있어야 해요" }, 409);
  }
  const u = await userIdByEmail(email);
  if (u) { const r = await auth("admin/users/" + u.id, { method: "PUT", body: JSON.stringify({ ban_duration: on ? "none" : BAN }) }); if (!r.ok) return J({ ok: false, why: "로그인 서비스에서 바꾸지 못했어요 (" + r.status + ")" }, 502); }
  await rest(`gw_hq_accounts?email=eq.${q(email)}`, { method: "PATCH", headers: { Prefer: "return=minimal" }, body: JSON.stringify(on ? { active: true, off_at: null, off_by: null } : { active: false, off_at: new Date().toISOString(), off_by: me.member || me.email }) });
  await log(me.member || me.email, on ? "사용자 다시 켬" : "사용자 사용 멈춤", a.member || email);
  return J({ ok: true, email, active: on });
}

export async function handle(req) {
  if (req.method === "OPTIONS") return new Response("ok", { headers: H });
  if (req.method === "GET") return J({ v: VERSION });
  let b = {}; try { b = await req.json(); } catch { /* 빈 몸 */ }
  let me;
  try { me = await caller(req); } catch (_) { return J({ ok: false, why: "로그인을 확인하지 못했어요" }, 503); }
  if (!me) return J({ ok: false, why: "고래웨어에 로그인해야 해요" }, 401);
  if (me.role !== "admin") return J({ ok: false, why: "관리자만 할 수 있어요" }, 403);
  try {
    if (b.mode === "invite") return await invite(me, b);
    if (b.mode === "link") return await relink(me, b);
    if (b.mode === "off") return await onoff(me, b, false);
    if (b.mode === "on") return await onoff(me, b, true);
    return J({ ok: false, why: "모르는 요청이에요" }, 400);
  } catch (e) { return J({ ok: false, why: "처리하지 못했어요: " + String(e?.message || e).slice(0, 160) }, 500); }
}
if (!Deno.env.get("GW_USERS_TEST")) Deno.serve(handle);
