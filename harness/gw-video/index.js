// 고래웨어 홍보엔진 AI 영상 (gw-video, 2026-12-13)
// 사진 한 장을 영상 AI(Runway)에 보내 실제로 움직이는 짧은 영상을 받아 온다. 글자는 화면(홍보엔진)이 나중에 또렷하게 얹는다.
// 비공개 표(gw_server_keys)에 VIDEO_RUNWAY 키가 있을 때만 일한다. 키가 없으면 {ready:false}만 돌려주고 바깥으로 아무 요청도 보내지 않는다.
// 선택 설정(gw_server_keys): VIDEO_MODEL(gen4_turbo·gen4.5, 기본 gen4_turbo), VIDEO_DAILY_MAX(하루 영상 수 한도, 기본 5)
// 만든 기록은 gw_video_log 에 남는다(누가·몇 초·크레딧 어림값). 하루 한도는 이 기록으로 센다.
import { createClient } from "jsr:@supabase/supabase-js@2";
const VERSION = "video-1";
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info", "Access-Control-Allow-Methods": "GET, POST, OPTIONS" };
const H = { ...CORS, "Content-Type": "application/json" };
const db = createClient(Deno.env.get("SUPABASE_URL"), Deno.env.get("SUPABASE_SERVICE_ROLE_KEY"));
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: H });
const today = () => new Date(Date.now() + 9 * 3600_000).toISOString().slice(0, 10);
const API = Deno.env.get("GW_RUNWAY_API") || "https://api.dev.runwayml.com";
const RV = "2024-11-06";
const MODELS = { gen4_turbo: 5, "gen4.5": 12 }; // 1초에 드는 크레딧(1크레딧 = 0.01달러)
const RATIOS = ["1280:720", "720:1280", "1104:832", "832:1104", "960:960", "1584:672"];
const S = (v, n = 300) => String(v ?? "").replace(/[\u0000-\u001F]/g, " ").trim().slice(0, n);
const okId = (v) => /^[0-9a-fA-F-]{8,64}$/.test(String(v || ""));

async function hqOk(req) {
  const tok = (req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "").trim();
  if (!tok || tok.startsWith("sb_")) return false;
  const { data, error } = await db.auth.getUser(tok);
  const email = (data?.user?.email || "").toLowerCase();
  if (error || !email) return false;
  const { data: row } = await db.from("gw_hq_logins").select("email").eq("email", email).maybeSingle();
  return !!row;
}
async function conf() {
  const { data } = await db.from("gw_server_keys").select("name,value").in("name", ["VIDEO_RUNWAY", "VIDEO_MODEL", "VIDEO_DAILY_MAX"]);
  const kv = (n) => String(((data || []).find((x) => x.name === n) || {}).value || "").trim();
  const model = MODELS[kv("VIDEO_MODEL")] ? kv("VIDEO_MODEL") : "gen4_turbo";
  return { key: kv("VIDEO_RUNWAY"), model, per: MODELS[model], max: Math.max(1, Math.min(200, +kv("VIDEO_DAILY_MAX") || 5)) };
}
async function usedToday() {
  const { count } = await db.from("gw_video_log").select("id", { count: "exact", head: true }).gte("at", today() + "T00:00:00+09:00");
  return count || 0;
}
async function monthUse() {
  const { data } = await db.from("gw_video_log").select("credits").gte("at", today().slice(0, 7) + "-01T00:00:00+09:00");
  const rows = data || [];
  return { n: rows.length, credits: rows.reduce((a, r) => a + (+r.credits || 0), 0) };
}
async function rw(key, path, init) {
  const r = await fetch(API + path, { ...(init || {}), headers: { Authorization: "Bearer " + key, "X-Runway-Version": RV, "Content-Type": "application/json" } });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw Error(r.status === 401 ? "영상 AI 키가 맞지 않아요" : r.status === 429 ? "영상 AI가 지금 붐벼요. 조금 뒤에 다시 해 주세요" : "영상 AI가 요청을 받지 않았어요 (" + r.status + ") " + S(j.error || j.message, 200));
  return j;
}
async function mine(id) {
  if (!okId(id)) return null;
  const { data } = await db.from("gw_video_log").select("id,task_id,status").eq("task_id", id).maybeSingle();
  return data || null;
}
const safeOut = (u) => { try { const x = new URL(String(u)); return x.protocol === "https:" && !/^(localhost|\[|\d+\.\d+\.\d+\.\d+$)/.test(x.hostname); } catch { return false; } };

async function selfHash() { // 올라간 코드가 시험한 코드와 같은지 확인하는 값(비밀 정보 없음)
  const parts = [VERSION, RV, hqOk, conf, usedToday, monthUse, rw, mine, safeOut, handle, S, okId, J, today].map((f) => typeof f === "function" ? f.toString() : String(f));
  parts.push(JSON.stringify(MODELS), JSON.stringify(RATIOS), JSON.stringify(H));
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(parts.join("\n")));
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

async function handle(req) {
  if (req.method === "OPTIONS") return new Response("ok", { headers: H });
  if (req.method === "GET") return J({ v: VERSION, hash: await selfHash() });
  if (!(await hqOk(req))) return J({ error: "고래웨어에 로그인해야 해요" }, 401);
  const b = await req.json().catch(() => ({}));
  const act = String(b.do || "");
  const c = await conf();
  if (act === "info") return J({ ok: true, ready: !!c.key, why: c.key ? "" : "nokey", model: c.model, per: c.per, max: c.max, used: await usedToday(), month: await monthUse() });
  if (!c.key) return J({ ok: false, why: "nokey" });
  try {
    if (act === "start") {
      const image = String(b.image || ""), seconds = +b.seconds, ratio = String(b.ratio || ""), prompt = S(b.prompt, 500), who = S(b.who, 30);
      if (!/^data:image\/(jpeg|png|webp);base64,[A-Za-z0-9+/=]+$/.test(image) || image.length > 4_400_000) return J({ ok: false, why: "사진을 읽지 못했어요. 다른 사진으로 해 주세요" });
      if (seconds !== 5 && seconds !== 10) return J({ ok: false, why: "길이는 5초나 10초만 돼요" });
      if (!RATIOS.includes(ratio)) return J({ ok: false, why: "이 모양은 영상으로 만들 수 없어요" });
      const used = await usedToday();
      if (used >= c.max) return J({ ok: false, why: "오늘 AI 영상 한도 " + c.max + "개를 다 썼어요. 내일 다시 만들 수 있어요" });
      const body = { model: c.model, promptImage: image, ratio, duration: seconds };
      if (prompt) body.promptText = prompt;
      const j = await rw(c.key, "/v1/image_to_video", { method: "POST", body: JSON.stringify(body) });
      if (!okId(j.id)) throw Error("영상 AI가 작업 번호를 주지 않았어요");
      const credits = seconds * c.per;
      const { error } = await db.from("gw_video_log").insert({ who, model: c.model, seconds, ratio, credits, task_id: String(j.id), status: "started" });
      if (error) throw Error("기록을 남기지 못했어요");
      return J({ ok: true, id: String(j.id), credits, used: used + 1, max: c.max });
    }
    if (act === "status" || act === "file") {
      const row = await mine(b.id);
      if (!row) return J({ ok: false, why: "고래웨어에서 만든 영상이 아니에요" });
      const t = await rw(c.key, "/v1/tasks/" + row.task_id, { method: "GET" });
      const st = String(t.status || "").toUpperCase();
      const state = st === "SUCCEEDED" ? "done" : st === "FAILED" || st === "CANCELLED" ? "fail" : st === "PENDING" || st === "THROTTLED" ? "wait" : "run";
      const out = Array.isArray(t.output) ? String(t.output[0] || "") : "";
      if (act === "status") {
        if ((state === "done" || state === "fail") && row.status !== state) await db.from("gw_video_log").update({ status: state, note: state === "fail" ? S(t.failure || t.failureCode || st, 200) : "" }).eq("id", row.id);
        return J({ ok: true, state, progress: typeof t.progress === "number" ? Math.max(0, Math.min(1, t.progress)) : null, why: state === "fail" ? S(t.failure || t.failureCode || "영상 AI가 만들지 못했어요", 200) : "" });
      }
      if (state !== "done" || !safeOut(out)) return J({ ok: false, why: "영상이 아직 준비되지 않았어요" });
      const f = await fetch(out);
      if (!f.ok || !f.body) return J({ ok: false, why: "만든 영상을 가져오지 못했어요 (" + f.status + ")" });
      if (+(f.headers.get("content-length") || 0) > 80_000_000) return J({ ok: false, why: "영상이 너무 커요" });
      return new Response(f.body, { status: 200, headers: { ...CORS, "Content-Type": "video/mp4", "Cache-Control": "no-store" } });
    }
    return J({ ok: false, why: "모르는 요청이에요" }, 400);
  } catch (e) {
    return J({ ok: false, why: String(e?.message || e).slice(0, 300) });
  }
}
Deno.serve(handle);
