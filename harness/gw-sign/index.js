// 고래싸인 (gw-sign, 2026-12-15) — harness/migrations/gw_22 ~ gw_27
// seal  : 본사(로그인)가 원본·쪽 그림을 gw-docs/sign/<dir>/ 에 올린 뒤 부른다. 서버가 SHA-256 을 계산해 본사 로그인으로 gw_sign_seal(칸 정보 포함)
// pages : 서명자 링크 토큰으로 쪽 그림 1시간 보기 주소 / hq : 본사 보기 주소
// otp   : 서명자 본인 확인 인증번호를 카카오 알림톡으로 보낸다(번호는 DB에 해시로만)
// notify: 본사가 서명 요청 알림톡을 보낸다 / after: 서명 뒤 다음 순서 사람에게 요청, 모두 끝나면 완료 알림(참조자 포함)
// attach: 서명자가 요청받은 첨부파일(사업자등록증 등)을 낸다. 10MB 까지, 서버가 SHA-256 을 계산해 기록
// att   : 본사가 첨부파일을 열어 본다
// 카카오(솔라피) 키는 gw_sign_cfg 표에만 있고 이 함수(service_role)만 읽는다. 화면·채팅에 키를 보이지 않는다.
const VERSION = "sign-4";
const SB = () => Deno.env.get("SUPABASE_URL");
const SVC = () => Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
const ANON = () => Deno.env.get("SUPABASE_ANON_KEY");
const H = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info", "Access-Control-Allow-Methods": "POST, OPTIONS", "Content-Type": "application/json" };
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: H });
const sv = () => ({ apikey: SVC(), Authorization: "Bearer " + SVC() });
const TTL = 3600;
const hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, "0")).join("");
const mask = (p) => String(p || "").replace(/^(\d{3})\d+(\d{4})$/, "$1-****-$2");

async function asUser(jwt, fn, args) {
  const r = await fetch(SB() + "/rest/v1/rpc/" + fn, { method: "POST", headers: { apikey: ANON(), Authorization: "Bearer " + jwt, "Content-Type": "application/json" }, body: JSON.stringify(args) });
  const t = await r.text(); let j = null; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  if (!r.ok) { const e = new Error((j && (j.message || j.msg)) || ("서버 " + r.status)); e.status = r.status === 401 ? 401 : 400; throw e; }
  return j;
}
async function svRpc(fn, args) {
  const r = await fetch(SB() + "/rest/v1/rpc/" + fn, { method: "POST", headers: { ...sv(), "Content-Type": "application/json" }, body: JSON.stringify(args) });
  const t = await r.text(); let j = null; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  if (!r.ok) { const e = new Error((j && (j.message || j.msg)) || ("서버 " + r.status)); e.status = 400; throw e; }
  return j;
}
async function svRest(path, init = {}) {
  const r = await fetch(SB() + "/rest/v1/" + path, { ...init, headers: { ...sv(), "Content-Type": "application/json", ...(init.headers || {}) } });
  if (!r.ok) throw new Error("서버 " + r.status);
  const t = await r.text(); return t ? JSON.parse(t) : null;
}
async function list(dir) {
  const r = await fetch(SB() + "/storage/v1/object/list/gw-docs", { method: "POST", headers: { ...sv(), "Content-Type": "application/json" }, body: JSON.stringify({ prefix: "sign/" + dir + "/", limit: 500, sortBy: { column: "name", order: "asc" } }) });
  if (!r.ok) throw new Error("파일 목록을 못 읽었어요 " + r.status);
  return (await r.json()).filter((o) => o && o.name && o.id);
}
async function sha(path) {
  const r = await fetch(SB() + "/storage/v1/object/gw-docs/" + path.split("/").map(encodeURIComponent).join("/"), { headers: sv() });
  if (!r.ok) throw new Error("파일을 못 읽었어요 " + path);
  const b = new Uint8Array(await r.arrayBuffer());
  return { hash: hex(await crypto.subtle.digest("SHA-256", b)), size: b.length };
}
async function signUrls(paths) {
  if (!paths.length) return [];
  const r = await fetch(SB() + "/storage/v1/object/sign/gw-docs", { method: "POST", headers: { ...sv(), "Content-Type": "application/json" }, body: JSON.stringify({ expiresIn: TTL, paths }) });
  if (!r.ok) throw new Error("보기 주소를 못 만들었어요 " + r.status);
  const j = await r.json();
  return j.map((x) => (x.signedURL ? SB() + "/storage/v1" + x.signedURL : ""));
}
// ── 카카오 알림톡 (솔라피) ──
async function cfg() {
  const rows = await svRest("gw_sign_cfg?select=k,v");
  const c = {}; for (const r of rows || []) c[r.k] = r.v; return c;
}
const kakaoOn = (c) => !!(c.api_key && c.api_secret && c.pf_id && c.tpl_req && c.tpl_otp);
async function solapi(c, msgs) { // msgs: [{to, templateId, variables}]
  const date = new Date().toISOString(), salt = hex(crypto.getRandomValues(new Uint8Array(16)));
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(c.api_secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = hex(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(date + salt)));
  const messages = msgs.map((m) => {
    const o = { to: m.to, type: "ATA", kakaoOptions: { pfId: c.pf_id, templateId: m.templateId, variables: m.variables, disableSms: !c.sender } };
    if (c.sender) o.from = c.sender;
    return o;
  });
  const r = await fetch(Deno.env.get("GW_SOLAPI_URL") || "https://api.solapi.com/messages/v4/send-many/detail", { method: "POST", headers: { Authorization: `HMAC-SHA256 apiKey=${c.api_key}, date=${date}, salt=${salt}, signature=${sig}`, "Content-Type": "application/json" }, body: JSON.stringify({ messages }) });
  const t = await r.text(); let j = null; try { j = JSON.parse(t); } catch { j = { raw: t.slice(0, 300) }; }
  if (!r.ok) throw new Error("카카오 알림톡을 보내지 못했어요: " + ((j && (j.errorMessage || j.message)) || r.status));
  const fail = (j && j.failedMessageList) || [];
  if (fail.length) throw new Error("카카오 알림톡 접수 실패: " + (fail[0].statusMessage || fail[0].reason || "알 수 없음"));
  return j;
}
const until = (d) => (d.expires_at ? new Date(new Date(d.expires_at).getTime() + 9 * 3600e3).toISOString().slice(0, 10) : "없음");
const reqMsg = (c, d, x) => ({ to: x.phone, templateId: c.tpl_req, variables: { "#{이름}": x.name, "#{문서}": d.title, "#{기한}": until(d), "#{토큰}": x.token } });

export async function handle(req) {
  if (req.method === "OPTIONS") return new Response("ok", { headers: H });
  if (req.method !== "POST") return J({ error: "POST 만 돼요", v: VERSION }, 405);
  let b = {}; try { b = await req.json(); } catch { return J({ error: "요청 형식이 맞지 않아요" }, 400); }
  const jwt = String(req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "");
  try {
    if (b.a === "seal") {
      const id = Number(b.id); if (!(id > 0)) return J({ error: "계약서 번호가 없어요" }, 400);
      const d = await asUser(jwt, "gw_sign_detail", { p_id: id });
      if (d.status !== "작성중") return J({ error: "이미 보낸 계약서예요" }, 400);
      const L = await list(d.dir);
      const src = L.find((o) => /^src\./.test(o.name));
      const pg = L.filter((o) => /^p\d{3}\.(jpg|png)$/.test(o.name)).sort((a, c) => a.name.localeCompare(c.name));
      if (!src) return J({ error: "원본 파일이 올라가지 않았어요" }, 400);
      if (!pg.length) return J({ error: "쪽 그림이 올라가지 않았어요" }, 400);
      if (pg.length > 150) return J({ error: "150쪽까지만 돼요" }, 400);
      const base = "sign/" + d.dir + "/";
      const s = await sha(base + src.name);
      const pages = [];
      for (let i = 0; i < pg.length; i += 6) { // 6쪽씩 함께 지문 계산 (정보공개서처럼 쪽이 많은 문서)
        const part = await Promise.all(pg.slice(i, i + 6).map(async (o) => { const h = await sha(base + o.name); return { path: base + o.name, hash: h.hash, size: h.size }; }));
        pages.push(...part);
      }
      const r = await asUser(jwt, "gw_sign_seal", { p_id: id, p: { src_path: base + src.name, src_hash: s.hash, pages, fields_txt: String(b.fields_txt || "").slice(0, 200000) } });
      return J({ ok: true, doc_hash: r.doc_hash, src_hash: s.hash, pages: pages.length, v: VERSION });
    }
    if (b.a === "pages") {
      const t = String(b.t || ""); if (!/^[0-9a-f]{36}$/.test(t)) return J({ error: "링크가 맞지 않아요" }, 400);
      const P = await svRest("gw_sign_parties?select=doc_id&token=eq." + t);
      if (!P.length) return J({ error: "링크가 맞지 않아요" }, 404);
      const D = await svRest("gw_sign_docs?select=status,kind,pages,src_path,src_name&id=eq." + P[0].doc_id);
      const d = D[0]; if (!d || d.status === "작성중") return J({ error: "아직 준비 중인 문서예요" }, 400);
      const urls = await signUrls(d.pages.map((p) => p.path));
      const open = d.status === "완료" || d.kind === "정보공개서 제공"; // 정보공개서는 받은 사람이 언제든 내려받아 인쇄할 수 있어야 한다 (가맹사업법 시행령 제6조 제1항 단서)
      const src = open && d.src_path ? (await signUrls([d.src_path]))[0] : "";
      return J({ pages: d.pages.map((p, i) => ({ url: urls[i], hash: p.hash })), src, src_name: open ? d.src_name : "", ttl: TTL, v: VERSION });
    }
    if (b.a === "hq") {
      const id = Number(b.id); if (!(id > 0)) return J({ error: "계약서 번호가 없어요" }, 400);
      const d = await asUser(jwt, "gw_sign_detail", { p_id: id });
      const urls = await signUrls((d.pages || []).map((p) => p.path));
      const src = d.src_path ? (await signUrls([d.src_path]))[0] : "";
      return J({ pages: (d.pages || []).map((p, i) => ({ url: urls[i], hash: p.hash })), src, ttl: TTL, v: VERSION });
    }
    if (b.a === "otp") {
      const t = String(b.t || ""); if (!/^[0-9a-f]{36}$/.test(t)) return J({ error: "링크가 맞지 않아요" }, 400);
      const c = await cfg(); if (!kakaoOn(c)) return J({ error: "카카오 알림톡이 아직 연결되지 않았어요" }, 400);
      const o = await svRpc("gw_sign_otp_new", { p_token: t });
      await solapi(c, [{ to: o.phone, templateId: c.tpl_otp, variables: { "#{인증번호}": o.code, "#{문서}": o.title } }]);
      return J({ ok: true, to: mask(o.phone), sec: 180, v: VERSION });
    }
    if (b.a === "attach") {
      const t = String(b.t || ""); if (!/^[0-9a-f]{36}$/.test(t)) return J({ error: "링크가 맞지 않아요" }, 400);
      const rid = String(b.rid || ""); if (!/^a\d{1,2}$/.test(rid)) return J({ error: "첨부 요청이 맞지 않아요" }, 400);
      const name = String(b.name || "첨부").slice(0, 120), ext = ((name.match(/\.([A-Za-z0-9]{1,8})$/) || [, "bin"])[1]).toLowerCase();
      if (!/^(pdf|jpg|jpeg|png|webp|heic|gif|hwp|hwpx|docx|xlsx|zip)$/.test(ext)) return J({ error: "PDF·사진·한글·워드·엑셀 파일만 낼 수 있어요" }, 400);
      const bin = Uint8Array.from(atob(String(b.data || "")), (ch) => ch.charCodeAt(0));
      if (!bin.length) return J({ error: "파일이 비어 있어요" }, 400);
      if (bin.length > 10 * 1024 * 1024) return J({ error: "첨부파일은 10MB까지예요" }, 400);
      const P = await svRest("gw_sign_parties?select=id,doc_id&token=eq." + t); if (!P.length) return J({ error: "링크가 맞지 않아요" }, 404);
      const D = await svRest("gw_sign_docs?select=dir&id=eq." + P[0].doc_id);
      const path = "sign/" + D[0].dir + "/att-" + P[0].id + "-" + rid + "-" + Date.now() + "." + ext;
      const up = await fetch(SB() + "/storage/v1/object/gw-docs/" + path, { method: "POST", headers: { ...sv(), "Content-Type": String(b.type || "application/octet-stream"), "x-upsert": "false" }, body: bin });
      if (!up.ok) return J({ error: "첨부파일을 올리지 못했어요 " + up.status }, 500);
      const hash = hex(await crypto.subtle.digest("SHA-256", bin));
      await svRpc("gw_sign_attach_add", { p_token: t, p_rid: rid, p: { name, path, hash, size: bin.length } });
      return J({ ok: true, hash, size: bin.length, v: VERSION });
    }
    if (b.a === "att") {
      const id = Number(b.id); if (!(id > 0)) return J({ error: "계약서 번호가 없어요" }, 400);
      await asUser(jwt, "gw_sign_detail", { p_id: id }); // 본사 로그인 확인
      const P = await svRest("gw_sign_parties?select=id,attachments&doc_id=eq." + id);
      const all = P.flatMap((x) => (x.attachments || []).map((a) => ({ party: x.id, rid: a.rid, name: a.name, path: a.path, hash: a.hash, size: a.size })));
      const urls = await signUrls(all.map((a) => a.path));
      return J({ files: all.map((a, i) => ({ party: a.party, rid: a.rid, name: a.name, hash: a.hash, size: a.size, url: urls[i] })), v: VERSION });
    }
    if (b.a === "notify") { // 본사: 서명 요청 알림톡 (party 없으면 지금 서명할 차례인 사람 모두)
      const id = Number(b.id); if (!(id > 0)) return J({ error: "계약서 번호가 없어요" }, 400);
      const d = await asUser(jwt, "gw_sign_detail", { p_id: id });
      if (d.status !== "진행") return J({ error: "서명 받는 중인 문서만 보낼 수 있어요" }, 400);
      const c = await cfg(); if (!kakaoOn(c)) return J({ error: "카카오 알림톡이 아직 연결되지 않았어요" }, 400);
      let P = d.parties.filter((x) => x.status !== "서명" && x.status !== "반려");
      if (d.ordered) P = P.filter((x) => !d.parties.some((q) => q.ord < x.ord && q.status !== "서명"));
      if (b.party) P = P.filter((x) => x.id === Number(b.party));
      if (!P.length) return J({ error: "지금 보낼 사람이 없어요(앞 순서가 끝나지 않았거나 모두 서명했어요)" }, 400);
      await solapi(c, P.map((x) => reqMsg(c, d, x)));
      for (const x of P) await asUser(jwt, "gw_sign_sent", { p_party: x.id, p_via: "카카오 알림톡" });
      return J({ ok: true, sent: P.map((x) => x.name), v: VERSION });
    }
    if (b.a === "after") { // 서명자 화면이 서명 직후 부른다: 다음 순서 요청 / 완료 알림 (보낼 것이 없으면 조용히 끝)
      const t = String(b.t || ""); if (!/^[0-9a-f]{36}$/.test(t)) return J({ error: "링크가 맞지 않아요" }, 400);
      const c = await cfg(); if (!kakaoOn(c)) return J({ ok: true, skipped: "kakao off", v: VERSION });
      const P0 = await svRest("gw_sign_parties?select=doc_id&token=eq." + t); if (!P0.length) return J({ error: "링크가 맞지 않아요" }, 404);
      const D = await svRest("gw_sign_docs?select=id,title,status,ordered,expires_at,done_notified,cc&id=eq." + P0[0].doc_id); const d = D[0];
      const P = await svRest("gw_sign_parties?select=id,ord,name,phone,token,status,sent_at&order=ord&doc_id=eq." + d.id);
      if (d.status === "완료" && !d.done_notified && c.tpl_done) {
        const u = await svRest("gw_sign_docs?id=eq." + d.id + "&done_notified=is.false", { method: "PATCH", headers: { Prefer: "return=representation" }, body: JSON.stringify({ done_notified: true }) });
        if (!u || !u.length) return J({ ok: true, v: VERSION }); // 다른 서명자 화면이 이미 보냄
        // 참조자는 링크 없이 완료 사실만 받는다(완료 템플릿의 버튼은 서명자 첫 번째 링크 = 본사가 보는 문서)
        const first = P[0];
        const cc = (d.cc || []).map((x) => ({ to: x.phone, templateId: c.tpl_done, variables: { "#{이름}": x.name, "#{문서}": d.title, "#{토큰}": first.token } }));
        await solapi(c, P.map((x) => ({ to: x.phone, templateId: c.tpl_done, variables: { "#{이름}": x.name, "#{문서}": d.title, "#{토큰}": x.token } })).concat(cc));
        return J({ ok: true, done: P.length, cc: cc.length, v: VERSION });
      }
      if (d.status === "진행" && d.ordered) {
        const nx = P.find((x) => x.status !== "서명");
        if (nx && !nx.sent_at && P.filter((x) => x.ord < nx.ord).every((x) => x.status === "서명")) {
          await svRest("gw_sign_parties?id=eq." + nx.id, { method: "PATCH", body: JSON.stringify({ sent_at: new Date().toISOString(), sent_via: "카카오 알림톡(자동)" }) });
          await solapi(c, [reqMsg(c, d, nx)]);
          return J({ ok: true, next: nx.name, v: VERSION });
        }
      }
      return J({ ok: true, v: VERSION });
    }
    return J({ error: "모르는 요청이에요", v: VERSION }, 400);
  } catch (e) {
    return J({ error: e.message || String(e), v: VERSION }, e.status || 500);
  }
}
if (!Deno.env.get("GW_SIGN_TEST")) Deno.serve(handle);
