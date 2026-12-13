// 고래웨어 홍보엔진 목소리 (gw-tts, 2026-12-13)
// 홍보 문구를 AI 목소리(Gemini 음성 합성)로 읽어 소리 자료(PCM 16비트)를 돌려준다. 화면(홍보엔진)이 이 소리를 영상에 섞는다.
// 비공개 표(gw_server_keys)의 AI_GEMINI 키를 쓴다. 키가 없으면 {ready:false}만 돌려주고 바깥으로 아무 요청도 보내지 않는다.
// 선택 설정(gw_server_keys): TTS_MODEL(기본 gemini-2.5-flash-preview-tts), TTS_DAILY_MAX(하루 목소리 수 한도, 기본 30)
// 만든 기록은 gw_tts_log 에 남는다(누가·글자 수·길이). 하루 한도는 이 기록으로 센다.
import { createClient } from "jsr:@supabase/supabase-js@2";
const VERSION = "tts-1";
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info", "Access-Control-Allow-Methods": "GET, POST, OPTIONS" };
const H = { ...CORS, "Content-Type": "application/json" };
const db = createClient(Deno.env.get("SUPABASE_URL"), Deno.env.get("SUPABASE_SERVICE_ROLE_KEY"));
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: H });
const today = () => new Date(Date.now() + 9 * 3600_000).toISOString().slice(0, 10);
const API = Deno.env.get("GW_GEMINI_API") || "https://generativelanguage.googleapis.com";
const VOICES = ["Kore", "Puck", "Charon", "Aoede", "Leda", "Zephyr"];
const S = (v, n = 300) => String(v ?? "").replace(/[\u0000-\u001F]/g, " ").trim().slice(0, n);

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
  const { data } = await db.from("gw_server_keys").select("name,value").in("name", ["AI_GEMINI", "TTS_MODEL", "TTS_DAILY_MAX"]);
  const kv = (n) => String(((data || []).find((x) => x.name === n) || {}).value || "").trim();
  const m = kv("TTS_MODEL");
  return { key: kv("AI_GEMINI"), model: /^[a-z0-9.-]{3,60}$/.test(m) ? m : "gemini-2.5-flash-preview-tts", max: Math.max(1, Math.min(500, +kv("TTS_DAILY_MAX") || 30)) };
}
async function usedToday() {
  const { count } = await db.from("gw_tts_log").select("id", { count: "exact", head: true }).gte("at", today() + "T00:00:00+09:00");
  return count || 0;
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  if (req.method === "GET") return J({ v: VERSION });
  if (req.method !== "POST") return J({ ok: false, why: "POST 로 불러 주세요" }, 405);
  if (!(await hqOk(req))) return J({ ok: false, why: "고래웨어에 로그인해야 해요" }, 401);
  let b = {};
  try { b = (await req.json()) || {}; } catch { b = {}; }
  const c = await conf();
  if (b.do === "info") return J({ ok: true, v: VERSION, ready: !!c.key, model: c.model, used: c.key ? await usedToday() : 0, max: c.max, voices: VOICES });
  if (b.do !== "say") return J({ ok: false, why: "모르는 요청이에요" }, 400);
  if (!c.key) return J({ ok: false, ready: false, why: "목소리 AI 키가 아직 없어요" });
  const text = S(b.text, 200);
  if (text.length < 2) return J({ ok: false, why: "읽을 문구가 비어 있어요" }, 400);
  const used = await usedToday();
  if (used >= c.max) return J({ ok: false, why: `오늘 만들 수 있는 목소리 ${c.max}개를 다 썼어요. 내일 다시 만들 수 있어요` }, 429);
  const voice = VOICES.includes(b.voice) ? b.voice : "Kore";
  let r, j;
  try {
    r = await fetch(`${API}/v1beta/models/${c.model}:generateContent`, {
      method: "POST", headers: { "x-goog-api-key": c.key, "Content-Type": "application/json" }, signal: AbortSignal.timeout(50000),
      body: JSON.stringify({ contents: [{ parts: [{ text }] }], generationConfig: { responseModalities: ["AUDIO"], speechConfig: { voiceConfig: { prebuiltVoiceConfig: { voiceName: voice } } } } }),
    });
    j = await r.json().catch(() => ({}));
  } catch (_) {
    return J({ ok: false, why: "목소리 AI가 제때 답하지 않았어요. 조금 뒤에 다시 해 주세요" }, 504);
  }
  if (!r.ok) return J({ ok: false, why: r.status === 429 ? "목소리 AI가 지금 붐벼요. 조금 뒤에 다시 해 주세요" : r.status === 400 || r.status === 403 ? "목소리 AI가 요청을 받지 않았어요 (" + r.status + ")" : "목소리를 만들지 못했어요 (" + r.status + ")" }, 502);
  const part = (j?.candidates?.[0]?.content?.parts || []).find((p) => p?.inlineData?.data);
  const mime = String(part?.inlineData?.mimeType || "");
  if (!part || !/L16|pcm/i.test(mime)) return J({ ok: false, why: "목소리 자료 모양이 달라요" }, 502);
  const rate = +((mime.match(/rate=(\d+)/) || [])[1]) || 24000;
  const data = part.inlineData.data;
  const bytes = Math.floor(data.length * 3 / 4) - (data.endsWith("==") ? 2 : data.endsWith("=") ? 1 : 0);
  const seconds = +(bytes / 2 / rate).toFixed(2);
  await db.from("gw_tts_log").insert({ who: S(b.who, 30), chars: text.length, ms: Math.round(seconds * 1000), model: c.model });
  return J({ ok: true, rate, pcm16: data, seconds, voice, used: used + 1, max: c.max });
});
