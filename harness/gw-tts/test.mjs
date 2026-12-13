// gw-tts(홍보엔진 목소리) 시험: 가짜 Supabase와 가짜 음성 합성 서버를 이 파일 안에 두고 함수 파일(index.js)을 그대로 불러 돌린다. 바깥으로 나가는 요청은 없다.
// 실행: deno run --allow-all --config deno.json test.mjs
Deno.env.set("SUPABASE_URL", "http://supabase.mock"); Deno.env.set("SUPABASE_SERVICE_ROLE_KEY", "svc"); Deno.env.set("GW_GEMINI_API", "http://gemini.mock");
const R = []; const check = (n, ok, info) => { R.push(!!ok); console.log((ok ? "PASS " : "FAIL ") + n + " " + JSON.stringify(info ?? "").slice(0, 300)); };
const ST = { keys: [], log: [], gm: [], next: null };
const J = (o, s = 200, h = {}) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json", ...h } });
const PCM = btoa(String.fromCharCode(...new Uint8Array(48000))); // 1초(24kHz 16비트)
function supa(u, init) {
  const url = new URL(u), p = url.pathname, m = (init?.method || "GET").toUpperCase(), h = new Headers(init?.headers || {});
  if (p === "/auth/v1/user") { const t = (h.get("authorization") || "").replace(/^Bearer\s+/i, ""); return t === "good" ? J({ id: "u1", email: "hq@goraeware.kr" }) : t === "stranger" ? J({ id: "u2", email: "x@else.kr" }) : J({ msg: "bad" }, 401); }
  const t = p.replace("/rest/v1/", "");
  if (t === "gw_hq_logins") { const e = url.searchParams.get("email") || ""; return J(e === "eq.hq@goraeware.kr" ? { email: "hq@goraeware.kr" } : null, e === "eq.hq@goraeware.kr" ? 200 : 406); }
  if (t === "gw_server_keys") return J(ST.keys);
  if (t === "gw_tts_log") {
    if (m === "POST") { ST.log.push(JSON.parse(init.body)); return J(null, 201); }
    if (m === "HEAD") return new Response(null, { status: 200, headers: { "content-range": "*/" + ST.log.length } });
    return J([]);
  }
  return J({ message: "relation does not exist: " + t }, 404);
}
function gemini(u, init) {
  const url = new URL(u), h = new Headers(init?.headers || {}); let body = null; try { body = JSON.parse(init.body); } catch { /* 빈 몸 */ }
  ST.gm.push({ path: url.pathname, key: h.get("x-goog-api-key"), body });
  if (h.get("x-goog-api-key") !== "gm-key") return J({ error: "key" }, 403);
  if (ST.next) { const n = ST.next; ST.next = null; return n.s ? J({ error: "x" }, n.s) : J(n.j); }
  const g = body?.generationConfig || {};
  if (!/^\/v1beta\/models\/[a-z0-9.-]+:generateContent$/.test(url.pathname) || g.responseModalities?.[0] !== "AUDIO" || !g.speechConfig?.voiceConfig?.prebuiltVoiceConfig?.voiceName || !body?.contents?.[0]?.parts?.[0]?.text) return J({ error: "bad body" }, 400);
  return J({ candidates: [{ content: { parts: [{ inlineData: { mimeType: "audio/L16;codec=pcm;rate=24000", data: PCM } }] } }] });
}
globalThis.fetch = async (input, init) => {
  const u = typeof input === "string" ? input : input.url;
  const i2 = init || (typeof input === "object" ? { method: input.method, headers: input.headers, body: await input.clone().text().catch(() => undefined) } : {});
  if (u.startsWith("http://supabase.mock")) return supa(u, i2);
  if (u.startsWith("http://gemini.mock")) return gemini(u, i2);
  throw new Error("시험 중에 바깥으로 나가려는 요청: " + u);
};
let handler = null; Deno.serve = (h) => { handler = h; return { finished: Promise.resolve() }; };
await import("./index.js");
const call = async (body, tok = "good", method = "POST") => { const r = await handler(new Request("http://x/gw-tts", { method, headers: { authorization: "Bearer " + tok, "content-type": "application/json" }, body: method === "POST" ? JSON.stringify(body) : undefined })); return { s: r.status, j: await r.json().catch(() => null) }; };

let r = await call(null, "", "GET"); check("T01 GET은 판 이름만 준다(비밀 없음)", r.j.v === "tts-1" && Object.keys(r.j).length === 1, r.j);
r = await call({ do: "info" }, "bad"); check("T02 로그인 없이는 401", r.s === 401 && r.j.ok === false, r.j);
r = await call({ do: "info" }, "stranger"); check("T03 본사 명단에 없는 로그인도 401", r.s === 401, r.j);
r = await call({ do: "info" }); check("T04 키가 없으면 ready:false", r.j.ok && r.j.ready === false && r.j.max === 30, r.j);
r = await call({ do: "say", text: "안녕하세요" }); check("T05 키가 없으면 만들지 않고 바깥 요청도 0", r.j.ok === false && r.j.ready === false && ST.gm.length === 0, { j: r.j, out: ST.gm.length });
ST.keys = [{ name: "AI_GEMINI", value: " gm-key " }, { name: "TTS_DAILY_MAX", value: "2" }];
r = await call({ do: "info" }); check("T06 키가 있으면 ready, 한도는 설정값", r.j.ready === true && r.j.max === 2 && r.j.model === "gemini-2.5-flash-preview-tts" && r.j.used === 0, r.j);
r = await call({ do: "nope" }); check("T07 모르는 요청은 400", r.s === 400, r.j);
r = await call({ do: "say", text: " " }); check("T08 빈 문구는 400", r.s === 400 && ST.gm.length === 0, r.j);
r = await call({ do: "say", text: "비 오는 날엔 따뜻한 국물과 한 잔", who: "김익현", voice: "없는목소리" });
check("T09 목소리를 만들어 소리 자료와 길이를 준다(모르는 목소리 이름은 기본값)", r.j.ok && r.j.rate === 24000 && r.j.pcm16 === PCM && r.j.seconds === 1 && r.j.voice === "Kore" && r.j.used === 1, { ...r.j, pcm16: (r.j.pcm16 || "").length });
check("T10 바깥 요청 모양: 키는 머리글에, 문구와 목소리 설정", ST.gm.length === 1 && ST.gm[0].key === "gm-key" && ST.gm[0].body.contents[0].parts[0].text === "비 오는 날엔 따뜻한 국물과 한 잔" && ST.gm[0].path.endsWith("gemini-2.5-flash-preview-tts:generateContent"), ST.gm[0]);
check("T11 기록에 누가·글자 수·길이가 남는다(문구 자체는 남기지 않음)", ST.log.length === 1 && ST.log[0].who === "김익현" && ST.log[0].chars === 19 && ST.log[0].ms === 1000 && !("text" in ST.log[0]), ST.log[0]);
ST.next = { s: 429 }; r = await call({ do: "say", text: "두 번째 문구" }); check("T12 AI가 붐비면 알려 주고 기록하지 않는다", r.s === 502 && /붐벼/.test(r.j.why) && ST.log.length === 1, r.j);
ST.next = { j: { candidates: [{ content: { parts: [{ text: "소리 없음" }] } }] } }; r = await call({ do: "say", text: "두 번째 문구" }); check("T13 소리가 없는 답은 실패로 알린다", r.s === 502 && r.j.ok === false && ST.log.length === 1, r.j);
r = await call({ do: "say", text: "두 번째 문구" }); check("T14 두 번째 성공", r.j.ok && r.j.used === 2, { ok: r.j.ok, used: r.j.used });
const before = ST.gm.length; r = await call({ do: "say", text: "세 번째 문구" }); check("T15 하루 한도를 넘으면 429, 바깥 요청 없음", r.s === 429 && ST.gm.length === before, r.j);
r = await call({ do: "say", text: "가".repeat(500) }, "good"); check("T16 (한도 뒤에도) 긴 문구는 200자까지만 다룸", r.s === 429, r.j);
console.log("TOTAL " + R.filter(Boolean).length + " / " + R.length);
