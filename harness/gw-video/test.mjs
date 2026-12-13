// gw-video(홍보엔진 AI 영상) 시험: 가짜 Supabase와 가짜 영상 AI 서버를 이 파일 안에 두고, 함수 파일(index.js)을 그대로 불러 돌린다. 바깥으로 나가는 요청은 없다.
// 실행: deno run --allow-all --config deno.json test.mjs
Deno.env.set("SUPABASE_URL", "http://supabase.mock"); Deno.env.set("SUPABASE_SERVICE_ROLE_KEY", "svc"); Deno.env.set("GW_RUNWAY_API", "http://runway.mock");
const R = []; const check = (n, ok, info) => { R.push(!!ok); console.log((ok ? "PASS " : "FAIL ") + n + " " + JSON.stringify(info ?? "").slice(0, 420)); };
const ST = { keys: [], log: [], rw: [], tasks: {}, next: null, cdn: 0 };
const J = (o, s = 200, h = {}) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json", ...h } });
function supa(u, init) {
  const url = new URL(u), p = url.pathname, m = (init?.method || "GET").toUpperCase(), h = new Headers(init?.headers || {});
  if (p === "/auth/v1/user") { const t = (h.get("authorization") || "").replace(/^Bearer\s+/i, ""); return t === "good" ? J({ id: "u1", email: "hq@goraeware.kr" }) : t === "stranger" ? J({ id: "u2", email: "x@else.kr" }) : J({ msg: "invalid" }, 401); }
  const t = p.replace("/rest/v1/", "");
  if (t === "gw_hq_logins") { const e = url.searchParams.get("email") || ""; return J(e === "eq.hq@goraeware.kr" ? [{ email: "hq@goraeware.kr" }] : []); }
  if (t === "gw_server_keys") return J(ST.keys);
  if (t === "gw_video_log") {
    if (m === "POST") { const row = JSON.parse(init.body); row.id = ST.log.length + 1; ST.log.push(row); return J(null, 201); }
    if (m === "PATCH") { const id = +(url.searchParams.get("id") || "").replace("eq.", ""); const row = ST.log.find((x) => x.id === id); if (row) Object.assign(row, JSON.parse(init.body)); return J(null, 204); }
    if (m === "HEAD") return new Response(null, { status: 200, headers: { "content-range": "*/" + ST.log.length } });
    const tk = url.searchParams.get("task_id"); if (tk) { const rows = ST.log.filter((x) => "eq." + x.task_id === tk); return J(rows.length ? rows[0] : null, rows.length ? 200 : 406); }
    return J(ST.log.map((x) => ({ credits: x.credits })));
  }
  return J({ message: "relation does not exist: " + t }, 404);
}
function runway(u, init) {
  const url = new URL(u), h = new Headers(init?.headers || {}), m = (init?.method || "GET").toUpperCase();
  let body = null; try { body = init?.body ? JSON.parse(init.body) : null; } catch { /* 빈 몸 */ }
  ST.rw.push({ path: url.pathname, m, auth: h.get("authorization"), ver: h.get("x-runway-version"), body });
  if (h.get("x-runway-version") !== "2024-11-06") return J({ error: "version" }, 400);
  if (h.get("authorization") !== "Bearer rw-key") return J({ error: "unauthorized" }, 401);
  if (ST.next) { const n = ST.next; ST.next = null; return J({ error: n.msg }, n.s); }
  if (url.pathname === "/v1/image_to_video" && m === "POST") {
    for (const k of Object.keys(body)) if (!["model", "promptImage", "promptText", "ratio", "duration"].includes(k)) return J({ error: "unknown field " + k }, 400);
    if (!["gen4_turbo", "gen4.5"].includes(body.model) || !/^data:image\//.test(body.promptImage) || ![5, 10].includes(body.duration) || !/^\d+:\d+$/.test(body.ratio)) return J({ error: "bad body" }, 400);
    const id = "11111111-2222-3333-4444-" + String(Object.keys(ST.tasks).length + 1).padStart(12, "0"); ST.tasks[id] = { id, status: "PENDING" }; return J({ id });
  }
  const mt = url.pathname.match(/^\/v1\/tasks\/([0-9a-f-]+)$/);
  if (mt && m === "GET") { const t = ST.tasks[mt[1]]; return t ? J(t) : J({ error: "not found" }, 404); }
  return J({ error: "no route" }, 404);
}
globalThis.fetch = async (input, init) => {
  const u = typeof input === "string" ? input : input.url;
  if (u.startsWith("http://supabase.mock")) return supa(u, init || (typeof input === "object" ? { method: input.method, headers: input.headers, body: await input.clone().text().catch(() => undefined) } : {}));
  if (u.startsWith("http://runway.mock")) return runway(u, init);
  if (u.startsWith("https://cdn.mock/")) { ST.cdn++; return new Response(new Uint8Array([0, 0, 0, 24, 102, 116, 121, 112, 109, 112, 52, 50]), { status: 200, headers: { "content-type": "video/mp4", "content-length": "12" } }); }
  throw new Error("시험 중에 바깥으로 나가려는 요청: " + u);
};
let handler = null; Deno.serve = (h) => { handler = h; return { finished: Promise.resolve() }; };
await import("./index.js");
const call = async (body, tok = "good", method = "POST") => { const r = await handler(new Request("http://x/gw-video", { method, headers: { authorization: "Bearer " + tok, "content-type": "application/json" }, body: method === "POST" ? JSON.stringify(body) : undefined })); const ct = r.headers.get("content-type") || ""; return { s: r.status, ct, j: ct.includes("json") ? await r.json() : null, bytes: ct.includes("json") ? null : new Uint8Array(await r.arrayBuffer()) }; };
const IMG = "data:image/jpeg;base64," + "A".repeat(2000);

let r = await call(null, "", "GET"); check("V01 GET은 판 이름과 코드 지문만 준다(비밀 없음)", r.j.v === "video-1" && /^[0-9a-f]{64}$/.test(r.j.hash) && Object.keys(r.j).length === 2, r.j);
r = await call({ do: "info" }, "bad"); check("V02 로그인 없이는 401", r.s === 401, r.j);
r = await call({ do: "info" }, "stranger"); check("V03 본사 명단에 없는 로그인도 401", r.s === 401, r.j);
r = await call({ do: "info" }); check("V04 키가 없으면 ready:false 이고 영상 AI에는 아무 요청도 안 감", r.j.ready === false && r.j.why === "nokey" && ST.rw.length === 0 && r.j.model === "gen4_turbo" && r.j.per === 5 && r.j.max === 5, r.j);
r = await call({ do: "start", image: IMG, seconds: 5, ratio: "960:960" }); check("V05 키가 없으면 시작도 안 하고 nokey", r.j.ok === false && r.j.why === "nokey" && ST.rw.length === 0 && ST.log.length === 0, r.j);
ST.keys = [{ name: "VIDEO_RUNWAY", value: "rw-key" }];
r = await call({ do: "info" }); check("V06 키가 있으면 ready:true, 오늘 0개, 이번 달 0", r.j.ready === true && r.j.used === 0 && r.j.month.n === 0 && r.j.month.credits === 0 && !JSON.stringify(r.j).includes("rw-key"), r.j);
r = await call({ do: "start", image: "http://evil/x.jpg", seconds: 5, ratio: "960:960" }); check("V07 사진이 data 주소가 아니면 거절(바깥 요청 없음)", r.j.ok === false && ST.rw.length === 0, r.j);
r = await call({ do: "start", image: IMG, seconds: 7, ratio: "960:960" }); check("V08 길이는 5·10초만", r.j.ok === false && /5초나 10초/.test(r.j.why) && ST.rw.length === 0, r.j);
r = await call({ do: "start", image: IMG, seconds: 5, ratio: "1:1" }); check("V09 정해진 모양이 아니면 거절", r.j.ok === false && ST.rw.length === 0, r.j);
r = await call({ do: "start", image: IMG, seconds: 5, ratio: "960:960", prompt: "카메라가 천천히 다가간다", who: "김익현" });
const sent = ST.rw[0] || {}; const id1 = r.j.id;
check("V10 시작: 영상 AI에 문서대로 보냄(주소·버전·키·모델·사진·모양·길이·설명)", r.j.ok === true && sent.path === "/v1/image_to_video" && sent.m === "POST" && sent.ver === "2024-11-06" && sent.auth === "Bearer rw-key" && sent.body.model === "gen4_turbo" && sent.body.promptImage === IMG && sent.body.ratio === "960:960" && sent.body.duration === 5 && sent.body.promptText === "카메라가 천천히 다가간다", { j: r.j, path: sent.path, keys: Object.keys(sent.body || {}) });
check("V11 시작하면 기록 1줄(누가·5초·25크레딧)과 답에 크레딧·오늘 사용 수", ST.log.length === 1 && ST.log[0].who === "김익현" && ST.log[0].seconds === 5 && ST.log[0].credits === 25 && ST.log[0].task_id === id1 && r.j.credits === 25 && r.j.used === 1 && r.j.max === 5, ST.log[0]);
r = await call({ do: "status", id: id1 }); check("V12 기다리는 중이면 wait", r.j.ok === true && r.j.state === "wait" && ST.log[0].status === "started", r.j);
ST.tasks[id1] = { id: id1, status: "RUNNING", progress: 0.42 }; r = await call({ do: "status", id: id1 }); check("V13 만드는 중이면 run 과 진행률", r.j.state === "run" && r.j.progress === 0.42, r.j);
r = await call({ do: "file", id: id1 }); check("V14 다 되기 전에 파일을 달라면 거절", r.j && r.j.ok === false && ST.cdn === 0, r.j);
ST.tasks[id1] = { id: id1, status: "SUCCEEDED", output: ["https://cdn.mock/out.mp4"] }; r = await call({ do: "status", id: id1 }); check("V15 다 되면 done, 기록도 done", r.j.state === "done" && ST.log[0].status === "done", { j: r.j, log: ST.log[0].status });
r = await call({ do: "file", id: id1 }); check("V16 파일: 영상 바이트를 그대로 건네고 다른 곳에서도 읽을 수 있게 허용 머리말", r.s === 200 && r.ct === "video/mp4" && r.bytes.length === 12 && ST.cdn === 1, { s: r.s, ct: r.ct, n: r.bytes && r.bytes.length });
r = await call({ do: "status", id: "99999999-0000-0000-0000-000000000000" }); const n0 = ST.rw.length; check("V17 고래웨어 기록에 없는 작업 번호는 영상 AI에 묻지도 않고 거절", r.j.ok === false && /고래웨어에서 만든 영상이 아니에요/.test(r.j.why), r.j);
r = await call({ do: "status", id: "../../v1/organization" }); check("V18 번호 모양이 아니면 거절(주소 끼워 넣기 막음)", r.j.ok === false && ST.rw.length === n0, r.j);
r = await call({ do: "start", image: IMG, seconds: 10, ratio: "720:1280" }); const id2 = r.j.id; check("V19 10초 세로: 50크레딧, 설명이 없으면 promptText 칸을 안 보냄", r.j.ok === true && r.j.credits === 50 && !("promptText" in ST.rw[ST.rw.length - 1].body) && ST.rw[ST.rw.length - 1].body.ratio === "720:1280", r.j);
ST.tasks[id2] = { id: id2, status: "FAILED", failure: "content moderation", failureCode: "SAFETY.INPUT.IMAGE" }; r = await call({ do: "status", id: id2 }); check("V20 실패하면 fail 과 까닭, 기록도 fail", r.j.state === "fail" && /content moderation/.test(r.j.why) && ST.log[1].status === "fail" && /content moderation/.test(ST.log[1].note), { j: r.j, log: ST.log[1] });
ST.tasks[id2] = { id: id2, status: "SUCCEEDED", output: ["http://10.0.0.5/secret"] }; r = await call({ do: "file", id: id2 }); check("V21 결과 주소가 https 바깥 주소가 아니면 가져오지 않음", r.j && r.j.ok === false && ST.cdn === 1, r.j);
r = await call({ do: "info" }); check("V22 정보: 오늘 2개, 이번 달 2개 75크레딧", r.j.used === 2 && r.j.month.n === 2 && r.j.month.credits === 75, r.j);
ST.next = { s: 429, msg: "rate" }; r = await call({ do: "start", image: IMG, seconds: 5, ratio: "960:960" }); check("V23 영상 AI가 붐비면 알기 쉬운 말로 알리고 기록은 안 늘림", r.j.ok === false && /붐벼요/.test(r.j.why) && ST.log.length === 2, r.j);
ST.next = { s: 401, msg: "bad key" }; r = await call({ do: "start", image: IMG, seconds: 5, ratio: "960:960" }); check("V24 키가 틀리면 '키가 맞지 않아요', 키 값은 답에 없음", r.j.ok === false && /키가 맞지 않아요/.test(r.j.why) && !JSON.stringify(r.j).includes("rw-key") && ST.log.length === 2, r.j);
ST.keys.push({ name: "VIDEO_DAILY_MAX", value: "2" }); const n1 = ST.rw.length; r = await call({ do: "start", image: IMG, seconds: 5, ratio: "960:960" }); check("V25 하루 한도(2개)를 넘으면 영상 AI에 보내지 않고 거절", r.j.ok === false && /한도 2개/.test(r.j.why) && ST.rw.length === n1 && ST.log.length === 2, r.j);
ST.keys = [{ name: "VIDEO_RUNWAY", value: "rw-key" }, { name: "VIDEO_MODEL", value: "gen4.5" }, { name: "VIDEO_DAILY_MAX", value: "50" }]; r = await call({ do: "start", image: IMG, seconds: 5, ratio: "960:960" }); check("V26 설정으로 모델을 바꾸면 그 모델로 보내고 크레딧도 그 값(5초 60)", r.j.ok === true && r.j.credits === 60 && ST.rw[ST.rw.length - 1].body.model === "gen4.5", r.j);
ST.keys = [{ name: "VIDEO_RUNWAY", value: "rw-key" }, { name: "VIDEO_MODEL", value: "weird-model" }]; r = await call({ do: "info" }); check("V27 모르는 모델 이름은 무시하고 기본 모델", r.j.model === "gen4_turbo" && r.j.per === 5, r.j);
r = await call({ do: "nope" }); check("V28 모르는 요청은 400", r.s === 400 && r.j.ok === false, r.j);
r = await call({ do: "start", image: "data:image/jpeg;base64," + "A".repeat(4_500_000), seconds: 5, ratio: "960:960" }); check("V29 너무 큰 사진은 거절", r.j.ok === false && /사진/.test(r.j.why), r.j);
console.log("TOTAL " + R.filter(Boolean).length + " / " + R.length);
