// 고래 전자계약 (gw-sign, 2026-12-15) — harness/migrations/gw_22_esign_20261215.sql
// 하는 일
//  seal  : 본사(로그인)가 원본·쪽 그림을 gw-docs/sign/<dir>/ 에 올린 뒤 부른다. 서버가 파일을 직접 내려받아 SHA-256 을 계산하고
//          본사의 로그인으로 gw_sign_seal 을 불러 봉인한다(브라우저가 계산한 해시는 믿지 않는다).
//  pages : 서명자(로그인 없음, 링크 토큰)가 쪽 그림을 볼 수 있게 1시간짜리 서명 주소를 만든다.
//  hq    : 본사가 쪽 그림·원본을 볼 때(로그인 확인 뒤) 같은 서명 주소를 만든다.
// 비공개 저장소(gw-docs)는 본사 로그인만 읽을 수 있어서, 서명자에게는 이 함수가 짧게 열어 준다.
const VERSION = "sign-1";
const SB = () => Deno.env.get("SUPABASE_URL");
const SVC = () => Deno.env.get("SUPABASE_SERVICE_ROLE_KEY");
const ANON = () => Deno.env.get("SUPABASE_ANON_KEY");
const H = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info", "Access-Control-Allow-Methods": "POST, OPTIONS", "Content-Type": "application/json" };
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: H });
const sv = () => ({ apikey: SVC(), Authorization: "Bearer " + SVC() });
const TTL = 3600;

async function asUser(jwt, fn, args) { // 본사 로그인으로 RPC (권한 검사는 DB 함수가 한다)
  const r = await fetch(SB() + "/rest/v1/rpc/" + fn, { method: "POST", headers: { apikey: ANON(), Authorization: "Bearer " + jwt, "Content-Type": "application/json" }, body: JSON.stringify(args) });
  const t = await r.text(); let j = null; try { j = t ? JSON.parse(t) : null; } catch { j = t; }
  if (!r.ok) { const e = new Error((j && (j.message || j.msg)) || ("서버 " + r.status)); e.status = r.status === 401 ? 401 : 400; throw e; }
  return j;
}
async function svRest(path) {
  const r = await fetch(SB() + "/rest/v1/" + path, { headers: sv() });
  if (!r.ok) throw new Error("서버 " + r.status);
  return r.json();
}
async function list(dir) {
  const r = await fetch(SB() + "/storage/v1/object/list/gw-docs", { method: "POST", headers: { ...sv(), "Content-Type": "application/json" }, body: JSON.stringify({ prefix: "sign/" + dir + "/", limit: 200, sortBy: { column: "name", order: "asc" } }) });
  if (!r.ok) throw new Error("파일 목록을 못 읽었어요 " + r.status);
  return (await r.json()).filter((o) => o && o.name && o.id);
}
async function sha(path) {
  const r = await fetch(SB() + "/storage/v1/object/gw-docs/" + path.split("/").map(encodeURIComponent).join("/"), { headers: sv() });
  if (!r.ok) throw new Error("파일을 못 읽었어요 " + path);
  const b = new Uint8Array(await r.arrayBuffer());
  const h = await crypto.subtle.digest("SHA-256", b);
  return { hash: [...new Uint8Array(h)].map((x) => x.toString(16).padStart(2, "0")).join(""), size: b.length };
}
async function signUrls(paths) {
  if (!paths.length) return [];
  const r = await fetch(SB() + "/storage/v1/object/sign/gw-docs", { method: "POST", headers: { ...sv(), "Content-Type": "application/json" }, body: JSON.stringify({ expiresIn: TTL, paths }) });
  if (!r.ok) throw new Error("보기 주소를 못 만들었어요 " + r.status);
  const j = await r.json();
  return j.map((x) => (x.signedURL ? SB() + "/storage/v1" + x.signedURL : ""));
}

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
      if (pg.length > 60) return J({ error: "60쪽까지만 돼요" }, 400);
      const base = "sign/" + d.dir + "/";
      const s = await sha(base + src.name);
      const pages = [];
      for (const o of pg) { const h = await sha(base + o.name); pages.push({ path: base + o.name, hash: h.hash, size: h.size }); }
      const r = await asUser(jwt, "gw_sign_seal", { p_id: id, p: { src_path: base + src.name, src_hash: s.hash, pages } });
      return J({ ok: true, doc_hash: r.doc_hash, src_hash: s.hash, pages: pages.length, v: VERSION });
    }
    if (b.a === "pages") {
      const t = String(b.t || ""); if (!/^[0-9a-f]{36}$/.test(t)) return J({ error: "링크가 맞지 않아요" }, 400);
      const P = await svRest("gw_sign_parties?select=doc_id&token=eq." + t);
      if (!P.length) return J({ error: "링크가 맞지 않아요" }, 404);
      const D = await svRest("gw_sign_docs?select=status,pages,src_path,src_name&id=eq." + P[0].doc_id);
      const d = D[0]; if (!d || d.status === "작성중") return J({ error: "아직 준비 중인 문서예요" }, 400);
      const urls = await signUrls(d.pages.map((p) => p.path));
      const src = d.status === "완료" && d.src_path ? (await signUrls([d.src_path]))[0] : "";
      return J({ pages: d.pages.map((p, i) => ({ url: urls[i], hash: p.hash })), src, src_name: d.status === "완료" ? d.src_name : "", ttl: TTL, v: VERSION });
    }
    if (b.a === "hq") {
      const id = Number(b.id); if (!(id > 0)) return J({ error: "계약서 번호가 없어요" }, 400);
      const d = await asUser(jwt, "gw_sign_detail", { p_id: id });
      const urls = await signUrls((d.pages || []).map((p) => p.path));
      const src = d.src_path ? (await signUrls([d.src_path]))[0] : "";
      return J({ pages: (d.pages || []).map((p, i) => ({ url: urls[i], hash: p.hash })), src, ttl: TTL, v: VERSION });
    }
    return J({ error: "모르는 요청이에요", v: VERSION }, 400);
  } catch (e) {
    return J({ error: e.message || String(e), v: VERSION }, e.status || 500);
  }
}
if (!Deno.env.get("GW_SIGN_TEST")) Deno.serve(handle);
