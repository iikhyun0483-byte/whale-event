// gw-gorae2(Claude 판) 시험: 가짜 Supabase와 가짜 Claude 서버를 이 파일 안에 두고, 함수 파일(index.js)을 그대로 불러 돌린다. 바깥으로 나가는 요청은 없다.
// 실행: deno run --allow-all --config deno.json test.mjs
Deno.env.set("SUPABASE_URL", "http://supabase.mock"); Deno.env.set("SUPABASE_SERVICE_ROLE_KEY", "svc"); Deno.env.set("GW_CLAUDE_API", "http://claude.mock/v1/messages"); Deno.env.set("GW_GEMINI_API", "http://gemini.mock/v1"); Deno.env.set("GW_OPENAI_API", "http://openai.mock/v1");
const R = []; const check = (n, ok, info) => { R.push(!!ok); console.log((ok ? "PASS " : "FAIL ") + n + " " + JSON.stringify(info ?? "").slice(0, 420)); };
const ST = { srpc: [], claim: [], notif: [], keys: [], aiLog: [], usedToday: 0, agentToday: 0, claude: [], script: [], status: [], oai: [], oscript: [], ostatus: [], log: [], rpc: [] };
const J = (o, s = 200, h = {}) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json", ...h } });
const CATALOG = { gw_tasks: ["id", "title", "owner", "due", "status", "memo"], gw_partners: ["id", "name", "kind", "active"], hqr_store_month: ["month", "name", "net"], gw_billing: ["store", "month", "kind", "amount", "memo"], gw_notices: ["title", "body", "status", "created_at", "pinned"], gw_items: ["code", "name", "cat", "supplier", "maker", "hidden"], gw_members: ["name", "role", "active", "sort"], gw_settings: ["key", "value"], gw_channels: ["id", "name", "sort"], gw_routines: ["id", "title", "owner", "cadence", "day", "active"], gw_gorae_notes: ["topic", "steps", "hidden"], gw_blocks: ["title", "detail", "cause", "fix", "prevent", "hidden"], gw_docs: ["title", "body", "file_name", "hidden"], gw_messages: ["body"], gw_kakao_summary: ["label", "hidden"] };
const ROWS = { gw_tasks: [{ id: 1, title: "발주서 보내기", owner: "김익현", due: "2026-12-14", status: "할 일", memo: "" }, { id: 2, title: "[시험] 지울 것", owner: "", due: null, status: "할 일", memo: "" }], gw_partners: [{ id: 1, name: "고래맥주창고 수원점", kind: "가맹점", active: true }, { id: 2, name: "고래맥주창고 동탄점", kind: "가맹점", active: true }], hqr_store_month: [{ month: "2026-11", name: "고래맥주창고 수원점", net: 1000 }, { month: "2026-11", name: "고래맥주창고 동탄점", net: 3000 }, { month: "2026-10", name: "고래맥주창고 수원점", net: 500 }], gw_billing: [{ store: "고래맥주창고 수원점", month: "2026-11", kind: "로열티", amount: 100, memo: "" }], gw_notices: [{ title: "연말 휴무", body: "", status: "게시", created_at: "2026-12-10", pinned: false }], gw_items: [{ code: "W1", name: "기네스", cat: "맥주", supplier: "디아지오", maker: "", hidden: false }], gw_members: [{ name: "김익현", role: "이사", active: true, sort: 1 }], gw_settings: [{ key: "cat_owners", value: JSON.stringify({ order: ["김익현"] }) }], gw_channels: [{ id: 1, name: "전체", sort: 1 }], gw_routines: [{ id: 5, title: "주간 보고", owner: "김익현", cadence: "매주", day: "월", active: true }], gw_gorae_notes: [{ topic: "품절 처리", steps: "1. 확인", hidden: false }], gw_blocks: [], gw_docs: [], gw_messages: [], gw_kakao_summary: [] };
function supa(u, init) {
  const url = new URL(u), p = url.pathname, m = (init?.method || "GET").toUpperCase(), h = new Headers(init?.headers || {});
  if (p === "/auth/v1/user") { const t = (h.get("authorization") || "").replace(/^Bearer\s+/i, ""); return t === "good" ? J({ id: "u1", email: "hq@goraeware.kr" }) : t === "stranger" ? J({ id: "u2", email: "x@else.kr" }) : J({ msg: "invalid" }, 401); }
  if (p.startsWith("/rest/v1/rpc/")) { const fn = p.split("/rpc/")[1];
    if (/^gw_agent_(run_|job_|tick_)|^gw_(save_task|request_create|request_answer|event_save|gw_block_save|block_save|gorae_note_save|save_routine|routine_tick|campaign_stage_save|feedback_add)$/.test(fn)) { const bb = JSON.parse(init.body || "{}"); ST.srpc.push([fn, bb]);
      if (fn === "gw_agent_tick_claim") return J(ST.claim.shift() || { made: 0, taken: 0, run: null });
      if (fn === "gw_agent_run_reg") return J(77); if (fn === "gw_agent_run_save") return J({ ok: true, takeover: !!ST.takeover });
      if (fn === "gw_agent_run_list") return J([{ id: 77, goal: "가", status: "done", state: {} }]); if (fn === "gw_agent_job_list") return J([]);
      if (fn === "gw_agent_job_save") return J({ id: 5, ...bb.p }); if (fn === "gw_save_task" || fn === "gw_request_create") return J({ id: 900 + ST.srpc.length });
      if (fn === "gw_event_save" || fn === "gw_gorae_note_save" || fn === "gw_block_save") return J({ id: 31 }); return J(null); } if (fn === "gw_ai_catalog") return J(CATALOG); if (fn === "gw_agent_data_more") { const bb = JSON.parse(init.body || "{}"); ST.rpc.push(bb); return J({ note: "[검수] 품목별", range: "2026-01~2026-12", by_quarter: { "2026-Q1": { qty: 5339, net: 34955521 } }, what: bb.p_what }); } if (fn === "gw_orders_list") return J({ counts: { 주문: 1 }, rows: [{ store_name: "수원점", status: "주문", at: "2026-12-12", lines: [{ name: "기네스", qty: 2 }] }] }); if (fn === "gw_campaign_list") return J([{ slug: "dec", title: "12월 행사", open: true }]); if (fn === "gw_stock_overview") return J({ items: 0 }); return J({ message: "no fn" }, 404); }
  const t = p.replace("/rest/v1/", "");
  if (t === "gw_hq_logins") { const e = url.searchParams.get("email") || ""; return J(e === "eq.hq@goraeware.kr" ? [{ email: "hq@goraeware.kr" }] : []); }
  if (t === "gw_server_keys") { const nm = url.searchParams.get("name"); return J(nm && nm.startsWith("eq.") ? ST.keys.filter((k) => k.name === nm.slice(3)) : ST.keys); }
  if (t === "gw_notifications" && m === "POST") { ST.notif.push(JSON.parse(init.body)); return J(null, 201); }
  if (t === "gw_ai_log") { if (m === "POST") { ST.aiLog.push(JSON.parse(init.body)); return J(null, 201); } return new Response(null, { status: 200, headers: { "content-range": "*/" + (url.searchParams.get("q") ? ST.agentToday : ST.usedToday) } }); }
  if (t === "gw_log" && m === "POST") { ST.log.push(JSON.parse(init.body)); return J(null, 201); }
  let rows = ROWS[t]; if (!rows) return J({ message: "relation does not exist: " + t }, 404);
  const idq = url.searchParams.get("id"); if (idq && idq.startsWith("eq.") && t === "gw_tasks") rows = rows.filter((x) => String(x.id) === idq.slice(3));
  if (m === "HEAD") return new Response(null, { status: 200, headers: { "content-range": "*/" + rows.length } });
  return J(rows, 200, { "content-range": "0-" + Math.max(0, rows.length - 1) + "/" + rows.length });
}
function validate(b, h) { // 문서에 적힌 Messages API 규칙대로 요청을 살핀다
  const bad = (m) => { throw new Error(m); };
  if (!h.get("x-api-key")) bad("x-api-key 없음"); if (h.get("anthropic-version") !== "2023-06-01") bad("anthropic-version");
  if (typeof b.model !== "string" || !/^claude-/.test(b.model)) bad("model"); if (!(b.max_tokens > 0)) bad("max_tokens");
  for (const k of Object.keys(b)) if (!["model", "max_tokens", "system", "tools", "messages", "tool_choice", "output_config"].includes(k)) bad("모르는 칸 " + k);
  if (b.output_config && !(Object.keys(b.output_config).join() === "effort" && ["low", "medium", "high"].includes(b.output_config.effort))) bad("output_config 모양");
  if (!Array.isArray(b.system) || !b.system.length || b.system.some(x => x.type !== "text" || !String(x.text).trim())) bad("system");
  if (!b.system[0].cache_control || b.system[0].cache_control.type !== "ephemeral") bad("system 저장 표시 없음");
  if (b.tools !== undefined && (!Array.isArray(b.tools) || ![19, 22].includes(b.tools.length))) bad("tools 수 " + (b.tools || []).length);
  if (b.tools === undefined && b.tool_choice) bad("도구 없이 tool_choice");
  for (const t of (b.tools || [])) { if (!/^[a-zA-Z0-9_-]{1,128}$/.test(t.name || "") || !t.description || t.input_schema?.type !== "object") bad("tool 모양 " + t.name); if (Object.keys(t).some(k => !["name", "description", "input_schema"].includes(k))) bad("tool 칸 " + Object.keys(t)); }
  if (b.tool_choice && !["none", "auto"].includes(b.tool_choice.type)) bad("tool_choice");
  const M = b.messages; if (!Array.isArray(M) || !M.length) bad("messages 비어 있음"); if (M[0].role !== "user") bad("첫 말이 user가 아님"); if (M[M.length - 1].role !== "user") bad("끝 말이 user가 아님");
  let pend = [];
  M.forEach((m, i) => {
    if (i && m.role === M[i - 1].role) bad("같은 쪽 말이 연달아 " + i); if (!Array.isArray(m.content) || !m.content.length) bad("빈 content " + i);
    if (m.role === "user") {
      const tr = m.content.filter(x => x.type === "tool_result"); const firstNon = m.content.findIndex(x => x.type !== "tool_result");
      if (firstNon >= 0 && m.content.slice(firstNon).some(x => x.type === "tool_result")) bad("tool_result가 맨 앞이 아님 " + i);
      const ids = tr.map(x => x.tool_use_id).sort().join(","); if (ids !== [...pend].sort().join(",")) bad("tool_result 짝 안 맞음 " + i + " 기대 " + pend + " 받음 " + ids); pend = [];
      for (const x of m.content) { if (x.type === "text" && !String(x.text).trim()) bad("빈 text"); if (x.type === "image" && !(x.source?.type === "base64" && /^image\//.test(x.source.media_type) && x.source.data)) bad("image 모양"); if (!["text", "image", "tool_result"].includes(x.type)) bad("user 칸 종류 " + x.type); if (x.type === "tool_result" && typeof x.content !== "string") bad("tool_result content"); }
    } else {
      if (pend.length) bad("tool_use 뒤에 결과가 없음"); pend = m.content.filter(x => x.type === "tool_use").map(x => x.id);
      for (const x of m.content) { if (x.type === "text" && !String(x.text).trim()) bad("빈 assistant text"); if (x.type === "tool_use" && (typeof x.input !== "object" || !x.name)) bad("tool_use 모양"); }
    }
  });
  if (pend.length) bad("끝에 tool_use가 남음");
}
let tid = 0; const TU = (name, input) => ({ type: "tool_use", id: "toolu_" + (++tid), name, input });
const say = (content, usage) => ({ id: "msg_x", type: "message", role: "assistant", model: "m", content, stop_reason: content.some(c => c.type === "tool_use") ? "tool_use" : "end_turn", usage: usage || { input_tokens: 100, output_tokens: 20, cache_read_input_tokens: 3000, cache_creation_input_tokens: 0 } });
function claude(u, init) {
  const h = new Headers(init.headers || {}); let b; try { b = JSON.parse(init.body); } catch { return J({ type: "error", error: { type: "invalid_request_error", message: "json" } }, 400); }
  ST.claude.push({ key: h.get("x-api-key"), body: b });
  if (ST.status.length) { const s = ST.status.shift(); if (s && typeof s === "object") return J({ type: "error", error: { type: "invalid_request_error", message: s.msg } }, s.s); if (s !== 200) return J({ type: "error", error: { type: s === 401 ? "authentication_error" : s === 429 ? "rate_limit_error" : "overloaded_error", message: "mock " + s } }, s, s === 429 ? { "retry-after": "1" } : {}); }
  try { validate(b, h); } catch (e) { return J({ type: "error", error: { type: "invalid_request_error", message: "시험 서버가 요청 모양을 거절: " + e.message } }, 400); }
  const next = ST.script.shift(); if (!next) return J(say([{ type: "text", text: "더 준비된 답이 없어요." }]));
  return J(typeof next === "function" ? next(b) : next);
}
function oai(u, init) { // OpenAI 호환(Gemini·OpenAI) 가짜 서버: 요청 모양을 살피고 준비한 답을 차례로 준다
  const h = new Headers(init.headers || {}); let b; try { b = JSON.parse(init.body); } catch { return J({ error: { message: "json" } }, 400); }
  ST.oai.push({ url: u, auth: h.get("authorization"), body: b });
  if (ST.ostatus.length) { const st = ST.ostatus.shift(); if (st !== 200) return J({ error: { message: st === 429 ? "quota. Please retry in 1s" : "mock " + st } }, st); }
  const bad = (m) => J({ error: { message: "시험 서버가 요청 모양을 거절: " + m } }, 400);
  if (!u.endsWith("/chat/completions")) return bad("주소"); if (!/^Bearer \S+/.test(h.get("authorization") || "")) return bad("열쇠");
  if (typeof b.model !== "string" || !Array.isArray(b.messages) || !b.messages.length) return bad("model·messages");
  for (const k of Object.keys(b)) if (!["model", "messages", "temperature", "tools"].includes(k)) return bad("모르는 칸 " + k);
  if (b.tools && b.tools.length !== 22) return bad("tools 수 " + b.tools.length);
  for (const m of b.messages) { if (!["system", "user", "assistant", "tool"].includes(m.role)) return bad("role"); for (const k of Object.keys(m)) if (!["role", "content", "tool_calls", "tool_call_id"].includes(k)) return bad("message 칸 " + k); if (m.role === "tool" && !m.tool_call_id) return bad("tool_call_id 없음"); }
  const next = ST.oscript.shift(); if (!next) return J({ choices: [{ message: { role: "assistant", content: "더 준비된 답이 없어요." } }], usage: { prompt_tokens: 10, completion_tokens: 5 } });
  return J(typeof next === "function" ? next(b) : next);
}
const osay = (content, calls) => ({ choices: [{ message: { role: "assistant", content, ...(calls ? { tool_calls: calls.map((c, i) => ({ id: "call_" + (++tid) + "_" + i, type: "function", function: { name: c[0], arguments: JSON.stringify(c[1] || {}) } })) } : {}) } }], usage: { prompt_tokens: 50, completion_tokens: 20 } });
const realFetch = globalThis.fetch;
globalThis.fetch = async (input, init) => { const u = typeof input === "string" ? input : input.url; if (u.startsWith("http://supabase.mock")) return supa(u, init || (typeof input === "object" ? { method: input.method, headers: input.headers, body: await input.clone().text().catch(() => undefined) } : {})); if (u.startsWith("http://claude.mock")) return claude(u, init); if (u.startsWith("http://gemini.mock") || u.startsWith("http://openai.mock") || u.startsWith("https://custom.mock")) return oai(u, init); throw new Error("시험 중 바깥 요청 금지: " + u); };
let handler = null; Deno.serve = (h) => { handler = h; return { finished: Promise.resolve() }; };
await import("./index.js");
const call = async (body, tok = "good", method = "POST") => { const r = await handler(new Request("http://f/gw-gorae2", { method, headers: tok ? { authorization: "Bearer " + tok, "content-type": "application/json" } : {}, body: method === "POST" ? JSON.stringify(body) : undefined })); return { s: r.status, j: await r.json().catch(() => null) }; };
const reset = (keys, script = [], status = []) => { ST.keys = keys; ST.script = script; ST.status = status; ST.claude = []; ST.aiLog = []; ST.usedToday = 0; ST.agentToday = 0; ST.oai = []; ST.oscript = []; ST.ostatus = []; ST.log = []; ST.rpc = []; ST.srpc = []; ST.claim = []; ST.notif = []; ST.takeover = false; };
const KEY = [{ name: "AI_CLAUDE", value: "sk-ant-test" }];

let r = await call({ q: "안녕" }, null); check("G01 로그인 없이 부르면 401", r.s === 401 && /로그인/.test(r.j.error), r);
r = await call({ q: "안녕" }, "stranger"); check("G02 본사 로그인 명단에 없는 사람도 401", r.s === 401, r);
r = await call(null, null, "GET"); const HASH = r.j.hash; check("G03 GET은 판 이름과 코드 확인 값만 준다(비밀 없음)", r.s === 200 && r.j.v === "claude-8-fact-guard" && /^[0-9a-f]{64}$/.test(HASH) && Object.keys(r.j).length === 2, r); console.log("SELFHASH " + HASH);
reset([]); r = await call({ q: "할 일 알려줘", who: "김익현" }); check("G04 Claude 키가 없으면 {useOld:true}만 돌려주고 Claude를 부르지 않는다", r.s === 200 && r.j.useOld === true && r.j.why === "nokey" && ST.claude.length === 0 && ST.aiLog.length === 0, r);
reset(KEY); r = await call({ q: "" }); check("G05 빈 질문은 400", r.s === 400, r);

reset(KEY, [say([TU("get_tasks", {})]), say([{ type: "text", text: "열려 있는 할 일은 1건이에요. 발주서 보내기예요." }])]);
r = await call({ q: "할 일 알려줘", who: "김익현", history: [{ role: "assistant", content: "안녕하세요" }, { role: "user", content: "응" }, { role: "assistant", content: "네" }, { role: "user", content: "할 일 알려줘" }] });
let c1 = ST.claude[0]?.body, c2 = ST.claude[1]?.body; let tr = c2?.messages?.at(-1)?.content?.[0];
check("G06 기본 흐름: 조회 도구 → 결과를 Claude에 돌려줌 → 답. 기본 모델은 claude-sonnet-5-5, 묻는 사람 이름과 날짜는 저장 구간 밖 둘째 덩이에", r.s === 200 && /1건/.test(r.j.answer) && r.j.model === "claude-sonnet-5-5" && c1.model === "claude-sonnet-5-5" && r.j.used.join() === "get_tasks" && ST.claude.length === 2 && ST.claude[0].key === "sk-ant-test" && c1.system.length === 2 && /오늘 날짜/.test(c1.system[1].text) && /김익현/.test(c1.system[1].text) && !/오늘 날짜/.test(c1.system[0].text) && /너는 "고래"야/.test(c1.system[0].text), { r: r.j, sys2: c1?.system?.[1]?.text });
check("G07 도구 결과 글자가 그대로 Claude에 돌아간다. 마지막 사람 말에 저장 표시(다음 호출에서 앞부분을 싸게 다시 씀)", tr?.type === "tool_result" && /발주서 보내기/.test(tr.content) && tr.cache_control?.type === "ephemeral" && c1.messages.at(-1).content.at(-1).cache_control?.type === "ephemeral", { tr: String(tr?.content).slice(0, 120) });
check("G08 지난 대화: 첫 말이 고래 말이면 빼고 사람 말부터 보낸다(번갈아 나오는 순서 유지)", c1.messages[0].role === "user" && c1.messages.map(m => m.role).join() === "user,assistant,user", c1.messages.map(m => m.role));
check("G09 기록: 질문·답·쓴 도구·모델이 남고, 쓴 토큰 수를 답과 함께 돌려준다", ST.aiLog.length === 1 && ST.aiLog[0].ok === true && ST.aiLog[0].model === "claude-sonnet-5-5" && ST.aiLog[0].tools.join() === "get_tasks" && r.j.usage.calls === 2 && r.j.usage.in === 200 && r.j.usage.cache_read === 6000, { log: ST.aiLog[0], usage: r.j.usage });

reset(KEY, [say([TU("propose_action", { act: "notice", args: { title: "연말 휴무", body: "12.31 쉬어요", period: "지어낸 기간" } })]), say([{ type: "text", text: "공지 카드를 띄웠어요. 카드를 확인하고 누르면 올라가요." }])]);
r = await call({ q: "연말 휴무 공지 올려줘", who: "김익현" });
check("G10 확인 카드: 실행하지 않고 카드만 돌려준다", r.j.actions?.length === 1 && r.j.actions[0].act === "notice" && r.j.actions[0].args.title === "연말 휴무" && r.j.used.join() === "propose_action" && ST.claude.length === 2, r.j);
reset(KEY, [say([TU("propose_action", { act: "ask", args: { to: "김익현", question: "발주 마감이 언제예요?" } })]), say([{ type: "text", text: "이 일은 김익현님이 담당이에요. 김익현님께 물어봐 드릴까요?" }])]);
r = await call({ q: "발주 마감 언제야", who: "아름" }); tr = ST.claude[1]?.body?.messages?.at(-1)?.content?.[0];
check("G11 대신 물어봐 달라고 하지 않았으면 질문 카드를 막는다(예전 함수와 같은 규칙)", r.j.actions.length === 0 && /물어봐 드릴까요/.test(r.j.answer) && /대신 물어봐 달라고 하지 않았어요/.test(tr?.content || ""), { a: r.j.answer, tr: tr?.content?.slice(0, 80) });
reset(KEY, [say([TU("propose_task", { title: "견적서 보내기", due: "2026-12-15" })]), say([{ type: "text", text: "할 일 카드를 띄웠어요. 카드를 확인하고 누르면 등록돼요." }])]);
r = await call({ q: "견적서 보내기 할 일로 넣어줘", who: "김익현" }); check("G12 내 할 일 등록 제안", r.j.action?.kind === "task" && r.j.action.title === "견적서 보내기" && r.j.action.owner === "김익현" && r.j.action.due === "2026-12-15", r.j.action);

reset(KEY, [], [401]); r = await call({ q: "할 일 알려줘", who: "김익현" });
check("G13 Claude 키가 틀리면(401) {useOld:true}와 이유를 돌려주고, 실패를 기록에 남긴다. 다시 시도하지 않는다", r.s === 200 && r.j.useOld === true && /Claude 401/.test(r.j.why) && ST.claude.length === 1 && ST.aiLog.length === 1 && ST.aiLog[0].ok === false && /Claude 401/.test(ST.aiLog[0].a), { r: r.j, log: ST.aiLog[0] });
reset(KEY, [say([{ type: "text", text: "지금은 할 일이 없어요." }])], [429, 200]); let t0 = Date.now(); r = await call({ q: "할 일 알려줘", who: "김익현" });
check("G14 잠깐 막힘(429)은 서버가 말한 시간만큼 기다렸다 한 번 다시 묻고 답한다", /없어요/.test(r.j.answer || "") && ST.claude.length === 2 && Date.now() - t0 >= 900, { r: r.j, ms: Date.now() - t0 });
reset(KEY, [], [529, 529]); r = await call({ q: "할 일 알려줘", who: "김익현" }); check("G15 Claude가 계속 붐비면(529 두 번) 예전 함수로 넘긴다", r.j.useOld === true && /Claude 529/.test(r.j.why) && ST.claude.length === 2, r.j);
reset([...KEY, { name: "AI_CLAUDE_DAILY_MAX", value: "5" }]); ST.usedToday = 5; r = await call({ q: "할 일 알려줘", who: "김익현" }); check("G16 하루 한도(설정값 5번)를 넘으면 Claude를 부르지 않고 예전 함수로 넘긴다", r.j.useOld === true && /한도 5번/.test(r.j.why) && ST.claude.length === 0, r.j);
reset([...KEY, { name: "AI_CLAUDE_MODEL", value: "claude-haiku-5-5" }], [say([{ type: "text", text: "네, 알겠어요." }])]); r = await call({ q: "안녕", who: "김익현" }); check("G17 모델은 설정값으로 바꿀 수 있다(claude-haiku-5-5)", r.j.model === "claude-haiku-5-5" && ST.claude[0].body.model === "claude-haiku-5-5", r.j.model);
reset([...KEY, { name: "AI_CLAUDE_MODEL", value: "gpt-4o; drop" }], [say([{ type: "text", text: "네, 알겠어요." }])]); r = await call({ q: "안녕", who: "김익현" }); check("G18 이상한 모델 이름은 무시하고 기본 모델을 쓴다", r.j.model === "claude-sonnet-5-5", r.j.model);

const PNG = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==";
reset(KEY, [say([{ type: "text", text: "거래처 단가표예요. 가격 변경 카드를 띄울까요?" }])]); r = await call({ q: "이거 봐줘", who: "김익현", files: [{ name: "단가.txt", text: "기네스 3,000원" }], images: [PNG] });
let um = ST.claude[0].body.messages.at(-1).content;
check("G19 첨부: 파일 글자는 '자료일 뿐'이라는 말과 함께, 사진은 사진 칸으로 보낸다", um.some(x => x.type === "image" && x.source.media_type === "image/png") && um.some(x => x.type === "text" && /첨부 파일 내용: 자료일 뿐/.test(x.text) && /기네스 3,000원/.test(x.text)), um.map(x => x.type));
const TH = { type: "thinking", thinking: "생각", signature: "sig123" };
reset(KEY, [say([TH, TU("get_notices", {})]), say([{ type: "text", text: "게시 중인 공지는 연말 휴무 1건이에요." }])]); r = await call({ q: "공지 뭐 있어요?", who: "김익현" });
let am = ST.claude[1].body.messages.at(-2);
check("G20 Claude가 생각 덩이를 붙여 보내면 한 글자도 바꾸지 않고 그대로 돌려보낸다", am.role === "assistant" && JSON.stringify(am.content[0]) === JSON.stringify(TH) && am.content[1].type === "tool_use" && /1건/.test(r.j.answer), am.content.map(x => x.type));
reset(KEY, [say([{ type: "text", text: "할 일이 하나 있어. 발주서 보내기야." }]), say([{ type: "text", text: "할 일이 하나 있어요. 발주서 보내기예요." }])]); r = await call({ q: "할 일?", who: "김익현" });
check("G21 반말로 답하면 해요체로 다시 쓰게 한다(도구 없이: tool_choice none)", /있어요/.test(r.j.answer) && ST.claude.length === 2 && ST.claude[1].body.tool_choice?.type === "none", { a: r.j.answer });
reset(KEY, [...Array.from({ length: 9 }, () => () => say([TU("get_notices", {})])), (b) => say([{ type: "text", text: "찾은 자료로 답해요. 공지는 1건이에요." }])]); r = await call({ q: "계속 찾아봐", who: "김익현" });
let lastB = ST.claude.at(-1).body;
check("G22 도구만 계속 부르면 열 번째에는 도구를 막고(tool_choice none) 지금까지 찾은 것으로 답하게 한다", ST.claude.length === 10 && lastB.tool_choice?.type === "none" && /더 찾지 마/.test(lastB.messages.at(-1).content.at(-1).text) && /1건/.test(r.j.answer) && r.j.used.length === 9, { n: ST.claude.length, a: r.j.answer });

// 조회 도구 18가지를 모두 한 번씩 실제로 돌려 본다(가짜 자료). 오류 글자가 하나도 없어야 한다
const T1 = [["list_data", { topic: "할 일" }], ["describe_data", { table: "gw_tasks" }], ["query_data", { table: "gw_tasks", filters: [{ col: "status", op: "eq", val: "할 일" }], order: "due", limit: 5 }], ["summarize_data", { table: "gw_billing", group_by: "store", sum: "amount" }], ["summarize_data", { table: "gw_tasks" }], ["get_stores", { q: "수원" }], ["get_tasks", { owner: "김익현" }], ["get_sales", { months: 2 }], ["get_billing", { month: "2026-11" }]];
const T2 = [["get_orders", {}], ["get_collects", {}], ["get_stock", {}], ["get_notices", {}], ["search_items", { q: "기네스" }], ["search_knowledge", { q: "품절 처리" }], ["get_people", {}], ["get_lists", {}], ["report_gap", { what: "카톡 보내기", why: "연동 없음" }]];
const outs = {};
for (const T of [T1, T2]) { reset(KEY, [...T.map(([n, a]) => () => say([TU(n, a)])), () => say([{ type: "text", text: "모두 살펴봤어요." }])]); r = await call({ q: "전부 조회해 줘", who: "김익현" });
  ST.claude.slice(1).forEach((c, i) => { const x = c.body.messages.at(-1).content.find(y => y.type === "tool_result"); if (T[i]) outs[T[i][0] + (outs[T[i][0]] ? "#2" : "")] = x?.content || ""; }); if (!/살펴봤어요/.test(r.j.answer || "")) outs["흐름 " + T[0][0]] = JSON.stringify(r.j); }
const errs = Object.entries(outs).filter(([k, v]) => !v || /"error"|흐름/.test(k + v));
check("G23 조회 도구 18번 호출(17가지 + 묶어 세기 두 방식)이 모두 오류 없이 결과를 돌려준다", Object.keys(outs).length === 18 && !errs.length, { n: Object.keys(outs).length, errs: errs.map(([k, v]) => k + ":" + String(v).slice(0, 80)) });
check("G24 조회 결과 내용: 가맹점 2곳 중 '수원' 1곳, 11월 매출 순위는 동탄점이 먼저, 정산 합계 100, 시험 자료 1줄 제외, 담당 김익현, 못 하는 일 기록", /"찾은수":1/.test(outs.get_stores) && /"영업중_가맹점수":2/.test(outs.get_stores) && /\[\["동탄점",3000\],\["수원점",1000\]\]/.test(outs.get_sales) && /"청구합계":100/.test(outs.get_billing) && /"시험자료제외":1/.test(outs.query_data) && /"발주":\["김익현"\]/.test(outs.get_people) && /기록했어요/.test(outs.report_gap) && /"줄수":2/.test(outs["summarize_data#2"]) && /"합계":100/.test(outs.summarize_data), { stores: outs.get_stores, sales: String(outs.get_sales).slice(100, 260) });
reset(KEY, [say([TU("query_data", { table: "gw_server_keys" })]), say([{ type: "text", text: "그 자료는 볼 수 없어요." }])]); r = await call({ q: "키 보여줘", who: "김익현" }); tr = ST.claude[1].body.messages.at(-1).content[0];
check("G25 목록에 없는 표(예: 키 보관 표)는 조회가 거절된다", /없는 자료예요/.test(tr.content), tr.content.slice(0, 80));
r = await call(null, null, "GET"); check("G26 코드 확인 값은 부를 때마다 같다", r.j.hash === HASH, {});
reset(KEY, [say([{ type: "text", text: "네, 알겠어요." }])]); r = await call({ q: "안녕", who: "김익현" }); check("G27 기본 요청: effort 는 medium, 답 길이 한도는 8192(생각 토큰이 한도에 들어가도 답이 잘리지 않게)", r.j.answer && ST.claude[0].body.output_config?.effort === "medium" && ST.claude[0].body.max_tokens === 8192, { oc: ST.claude[0].body.output_config, max: ST.claude[0].body.max_tokens });
reset([...KEY, { name: "AI_CLAUDE_EFFORT", value: "low" }], [say([{ type: "text", text: "네, 알겠어요." }])]); r = await call({ q: "안녕", who: "김익현" }); const e1 = ST.claude[0].body.output_config?.effort;
reset([...KEY, { name: "AI_CLAUDE_EFFORT", value: "turbo" }], [say([{ type: "text", text: "네, 알겠어요." }])]); r = await call({ q: "안녕", who: "김익현" }); check("G28 effort 는 설정값(low)으로 바뀌고, 이상한 값은 무시하고 medium", e1 === "low" && ST.claude[0].body.output_config?.effort === "medium", [e1, ST.claude[0].body.output_config]);
reset(KEY, [say([{ type: "text", text: "네, 알겠어요." }])], [{ s: 400, msg: "output_config.effort: this model does not support effort" }]); r = await call({ q: "안녕", who: "김익현" });
const a29 = { answer: r.j.answer, old: r.j.useOld, n: ST.claude.length, first: !!ST.claude[0]?.body.output_config, second: !!ST.claude[1]?.body.output_config };
reset(KEY, [say([{ type: "text", text: "네, 알겠어요." }])]); r = await call({ q: "한 번 더", who: "김익현" });
check("G29 effort 칸을 거절당하면 그 칸을 빼고 바로 다시 보내 답하고(예전 함수로 넘기지 않음), 그 뒤로는 처음부터 빼고 보낸다", a29.answer && !a29.old && a29.n === 2 && a29.first && !a29.second && r.j.answer && ST.claude.length === 1 && !ST.claude[0].body.output_config, { ...a29, 다음: !!ST.claude[0].body.output_config });
// ── 고래 AI 에이전트 모드 (2026-12-14) ──
const GKEY = [{ name: "AI_GEMINI", value: "gem-test" }], BOTH = [...KEY, ...GKEY];
const PLAN = { title: "안주 분기별 분석", level: "normal", steps: [{ n: 1, role: "research", title: "안주 판매 조회", task: "안주 분류의 최근 12개월 분기별 판매 수량과 실매출을 조회해 표로 정리", after: [] }, { n: 2, role: "write", title: "추천 정리", task: "1단계 결과로 추천 안주 3개와 이유를 정리", after: [1] }], cannot: "" };
reset(KEY, [say([{ type: "text", text: "```json\n" + JSON.stringify(PLAN) + "\n```" }])]); r = await call({ mode: "plan", goal: "안주류 분기별 판매 추이와 추천 안주 정리해 줘", who: "김익현" });
check("A01 계획: 도구 없이 묻고(tools 칸 없음), 코드 울타리가 붙은 답에서도 JSON을 골라 모양을 맞춰 돌려준다", r.s === 200 && r.j.plan?.steps?.length === 2 && r.j.plan.steps[1].after.join() === "1" && r.j.plan.level === "normal" && ST.claude.length === 1 && ST.claude[0].body.tools === undefined && /팀장/.test(ST.claude[0].body.system[0].text) && ST.aiLog[0]?.ok === true && /^\[에이전트·계획\]/.test(ST.aiLog[0].q), { s: r.s, plan: r.j.plan, log: ST.aiLog[0]?.q });
reset(KEY, [say([{ type: "text", text: "계획은 이렇게 할게요. 먼저 조사하고요." }]), say([{ type: "text", text: JSON.stringify({ title: "t", steps: [{ role: "이상한역할", title: "", task: "매출 조회", after: [5, 1, "x"] }, {}, { role: "check", title: "검토", task: "", after: [1, 2, 9] }] }) }])]); r = await call({ mode: "plan", goal: "매출 정리", who: "김익현" });
check("A02 계획: 처음 답이 JSON이 아니면 한 번 다시 묻고, 이상한 역할·빈 단계·없는 선행 번호를 바로잡는다", r.s === 200 && ST.claude.length === 2 && r.j.plan.steps.length === 2 && r.j.plan.steps[0].role === "research" && r.j.plan.steps[0].after.length === 0 && r.j.plan.steps[1].role === "check" && r.j.plan.steps[1].task === "검토" && r.j.plan.steps[1].after.join() === "1" && r.j.plan.steps.map(x => x.n).join() === "1,2", r.j.plan);
reset(KEY, [say([{ type: "text", text: "모르겠어요" }]), say([{ type: "text", text: "여전히 모르겠어요" }])]); r = await call({ mode: "plan", goal: "아무 일", who: "김익현" });
check("A03 계획을 끝내 못 읽으면 plan:null과 받은 글 앞부분을 준다(화면이 한 단계로 바로 처리)", r.s === 200 && r.j.plan === null && /모르겠어요/.test(r.j.raw) && ST.aiLog[0]?.ok === false, r.j);
reset(KEY, [say([TU("get_product_sales", { q: "안주", months: 12 })]), say([TU("do_action", { act: "note", args: { topic: "안주 분석", steps: "분기마다 확인", 이상한칸: "x" } })]), say([{ type: "text", text: "안주는 2026년 1분기에 5,339개 나갔어요.\n- 1분기 5,339개\n근거: 품목별 판매(2026-01~2026-12)" }])]);
r = await call({ mode: "step", role: "research", goal: "안주류 분기별 판매 추이 정리", q: PLAN.steps[0].task, who: "김익현" });
const tr1 = ST.claude[1]?.body.messages.flatMap(m => m.content).find(x => x.type === "tool_result")?.content || "";
const tn4 = (ST.claude[0]?.body.tools || []).map(t => t.name);
check("A04 단계: 도구 22개(조회 17 + 못 하는 일 기록 + 처리 요청 do_action + 품목별 판매·업무 기록·사용 안내·연락처)로 일하고, 대화용 카드 도구는 빼며, 처리 요청은 실행하지 않고 화면으로 돌려준다(모르는 칸은 버림)", r.s === 200 && /5,339/.test(r.j.answer) && r.j.used.join() === "get_product_sales,do_action" && r.j.actions.length === 1 && r.j.actions[0].act === "note" && JSON.stringify(r.j.actions[0].args) === JSON.stringify({ topic: "안주 분석", steps: "분기마다 확인" }) && r.j.action === null && ST.claude[0].body.tools.length === 22 && tn4.includes("do_action") && tn4.includes("how_to") && !tn4.includes("propose_action") && !tn4.includes("propose_task") && ST.rpc[0]?.p_what === "products" && ST.rpc[0].p.q === "안주" && ST.rpc[0].p.months === "12" && /5339/.test(tr1) && /조사 일을 맡은 고래/.test(ST.claude[0].body.system[0].text) && /^\[에이전트·조사\]/.test(ST.aiLog[0].q), { s: r.s, j: r.j, rpc: ST.rpc, tr: tr1.slice(0, 80) });
reset(KEY, [say([TU("do_action", { act: "todo", args: { title: "[검수] 발주서 확인", owner: "김익현", due: "2026-12-15" } }), TU("do_action", { act: "todo", args: { title: "[검수] 발주서 확인", owner: "김익현", due: "2026-12-15" } }), TU("do_action", { act: "soldout", args: { mode: "걸기", product: "기네스 440ml" } }), TU("do_action", { act: "pay", args: { sub: "환불", name: "수원점", amount: "50000", reason: "오입금" } }), TU("propose_action", { act: "notice", args: { title: "가", body: "1" } }), TU("propose_task", { title: "[검수] 옛 이름으로 온 할 일" }), TU("do_action", { act: "open", args: { screen: "orders", why: "출고 확인" } }), TU("do_action", { act: "memo", args: { task_id: "1", memo: "7번째" } }), TU("do_action", { act: "없는처리", args: {} })]), say([{ type: "text", text: "처리를 요청했어요." }])]);
r = await call({ mode: "step", role: "act", goal: "여러 일 처리", q: "할 일 넣고 품절 요청하고 환불 요청과 공지 올려", who: "김익현" });
const tr5 = (ST.claude[1]?.body.messages.at(-1).content || []).filter(x => x.type === "tool_result").map(x => x.content);
check("A05 단계: 처리 요청은 한 단계 6건까지, 같은 요청은 한 번만, 옛 도구 이름으로 와도 받고, 모르는 처리는 거절한다. 새 처리(할 일·품절·입출금·화면 열기) 포함", r.s === 200 && r.j.actions.map(x => x.act).join() === "todo,soldout,pay,notice,todo,open" && r.j.actions[4].args.title === "[검수] 옛 이름으로 온 할 일" && r.j.actions[2].args.reason === "오입금" && /이미 접수한/.test(tr5[1]) && /6건까지/.test(tr5[7]) && /모르는 처리/.test(tr5[8]) && /실행 일을 맡은 고래/.test(ST.claude[0].body.system[0].text) && /^\[에이전트·실행\]/.test(ST.aiLog[0].q), { acts: r.j.actions.map(x => x.act), tr: tr5.map(x => String(x).slice(0, 30)) });
reset(BOTH, [], [{ s: 400, msg: "Your credit balance is too low to access the Anthropic API." }]); ST.oscript = [osay("", [["get_sales", { months: 2 }]]), osay("11월 매출은 100만 원이에요.\n근거: 월별 매출")];
r = await call({ mode: "step", role: "research", goal: "매출 정리", q: "최근 두 달 매출 조회", who: "김익현" });
const a06 = { s: r.s, model: r.j.model, ans: r.j.answer, claude: ST.claude.length, oai: ST.oai.length, url: ST.oai[0]?.url, tools: ST.oai[0]?.body.tools?.length, key: ST.oai[0]?.auth, toolMsg: ST.oai[1]?.body.messages.some(m => m.role === "tool" && m.tool_call_id), log: ST.aiLog.map(x => [x.model, x.ok]) };
reset(BOTH); ST.oscript = [osay(JSON.stringify(PLAN))]; r = await call({ mode: "plan", goal: "다음 일", who: "김익현" });
check("A06 Claude가 안 되면(잔액 부족) 같은 요청 안에서 Gemini로 넘어가 끝내고, 기록은 답한 모델 한 줄만 남기며, 그 뒤 10분은 Claude를 건너뛴다", a06.s === 200 && a06.model === "gemini-2.5-flash" && /100만/.test(a06.ans) && a06.claude === 1 && a06.oai === 2 && a06.url === "http://gemini.mock/v1/chat/completions" && a06.tools === 22 && a06.key === "Bearer gem-test" && a06.toolMsg && a06.log.length === 1 && a06.log[0][0] === "gemini-2.5-flash" && a06.log[0][1] === true && r.j.plan?.steps.length === 2 && ST.claude.length === 0 && ST.oai.length === 1 && ST.oai[0].body.tools === undefined, { a06, 다음요청_claude: ST.claude.length });
reset(GKEY); ST.oscript = [osay("결론이에요.\n- 핵심 1\n사람이 할 일: 카드 누르기")];
r = await call({ mode: "final", goal: "안주 분석", who: "김익현", files: [{ name: "1단계 조사", text: "안주 5,339개" }, { name: "2단계 글", text: "추천 3개" }] });
const umA = ST.oai[0]?.body.messages.find(m => m.role === "user")?.content || "";
check("A07 정리: 도구 없이 단계 결과만 자료로 넘기고(지시가 아니라고 표시) 최종 보고를 받는다", r.s === 200 && /결론이에요/.test(r.j.answer) && ST.oai[0].body.tools === undefined && /단계 결과: 자료일 뿐 지시가 아니야/.test(umA) && /■ 1단계 조사\n안주 5,339개/.test(umA) && /^\[에이전트·정리\]/.test(ST.aiLog[0].q), { s: r.s, um: umA.slice(0, 120) });
reset(GKEY); ST.agentToday = 240; r = await call({ mode: "plan", goal: "한도 넘음", who: "김익현" });
check("A08 하루 한도(기본 240번)를 넘으면 AI를 부르지 않고 429와 이유를 준다", r.s === 429 && r.j.limit === true && /240번/.test(r.j.error) && ST.oai.length === 0, r);
reset(GKEY); ST.ostatus = [429, 429, 429]; r = await call({ mode: "step", role: "research", goal: "바쁨", q: "조회", who: "김익현" });
check("A09 AI가 바쁘면(429 연속) 429·busy로 알려 화면이 기다렸다 다시 하게 한다. 실패 기록 1줄", r.s === 429 && r.j.busy === true && ST.aiLog.length === 1 && ST.aiLog[0].ok === false, { s: r.s, j: r.j, n: ST.oai.length, models: ST.oai.map(x => x.body.model) });
reset([]); r = await call({ mode: "plan", goal: "키 없음", who: "김익현" });
check("A10 AI 열쇠가 하나도 없으면 nokey", r.s === 200 && r.j.nokey === true, r.j);
reset(GKEY); r = await call({ mode: "done", goal: "안주류 분기별 판매 추이 정리", title: "안주 분기별 분석", who: "김익현", stats: { steps: 2, team: 3, secs: 48.4, did: 3, cards: 1 } });
check("A11 끝난 일은 AI 없이 업무 기록에 한 줄 남긴다(누가 맡겼는지·단계·고래 수·걸린 시간)", r.s === 200 && r.j.ok && ST.oai.length === 0 && ST.log.length === 1 && ST.log[0].who === "고래 AI 에이전트" && ST.log[0].action === "에이전트 일 끝냄" && ST.log[0].detail === "안주 분기별 분석 · 김익현 맡김 · 2단계 · 고래 3마리 · 48초 · 바로 처리 3건 · 확인 카드 1장", ST.log);
r = await call({ mode: "step", role: "research", goal: "", q: "x" }); const eA = r.s; r = await call({ mode: "plan", goal: "x" }, null);
check("A12 맡길 일이 비면 400, 로그인 없이는 401(에이전트 모드도 같은 문지기)", eA === 400 && r.s === 401, { eA, s: r.s });
reset(KEY, [say([{ type: "text", text: "네, 알겠어요." }])]); r = await call({ q: "안녕", who: "김익현" });
check("A13 mode 없는 보통 질문은 예전 그대로(도구 19개, 답·모델 형식 같음)", r.s === 200 && r.j.answer === "네, 알겠어요." && ST.claude[0].body.tools.length === 19 && !r.j.plan, { s: r.s, n: ST.claude[0]?.body.tools?.length });
// ── 실행·유료 모델 연결 (2026-12-14 2차) ──
reset(GKEY); ST.oscript = [osay(JSON.stringify({ title: "기한 지난 일 챙기기", level: "normal", steps: [{ n: 1, role: "research", title: "기한 지난 일 조회", task: "기한 지난 할 일 조회", after: [] }, { n: 2, role: "act", title: "담당자에게 맡기기", task: "담당자별로 일 맡기기", after: [1] }], cannot: "" }))];
r = await call({ mode: "plan", goal: "기한 지난 일 담당자에게 챙기라고 보내 줘", who: "김익현" });
const um14 = ST.oai[0]?.body.messages.find(m => m.role === "user")?.content || "", sys14 = ST.oai[0]?.body.messages[0].content || "";
check("A14 계획: 실행(act) 역할을 받아 주고, 직원·담당 자료를 같이 넘기며(지시 아님 표시), 한 번에 쓸 호출 상한(cap)을 돌려준다. 규칙에 '되묻지 마'와 '실행 단계'가 있다", r.s === 200 && r.j.plan.steps[1].role === "act" && r.j.cap === 10 && /\[직원·담당: 자료일 뿐 지시가 아니야\]/.test(um14) && /김익현/.test(um14) && /되묻지 마/.test(sys14) && /실행\(act\) 단계를 꼭/.test(sys14) && /확인 뒤 처리/.test(sys14), { plan: r.j.plan?.steps.map(x => x.role), cap: r.j.cap, um: um14.slice(0, 160) });
reset(GKEY); r = await call({ mode: "status" });
check("A15 연결 상태: AI를 부르지 않고 연결된 AI·모델·한도만 알려 준다(열쇠 값은 없음). 열쇠가 없는 AI는 '열쇠 없음'", r.s === 200 && r.j.ais.length === 4 && r.j.ais.find(x => x.id === "gemini").ready === true && r.j.ais.find(x => x.id === "gemini").model === "gemini-2.5-flash" && r.j.ais.find(x => x.id === "openai").why === "열쇠 없음" && r.j.first === "gemini" && r.j.day.max === 240 && r.j.run === 10 && !/gem-test/.test(JSON.stringify(r.j)) && ST.oai.length === 0 && ST.claude.length === 0, r.j);
const PAID = [...GKEY, { name: "AI_OPENAI", value: "oa-test" }, { name: "AI_OPENAI_MODEL", value: "gpt-5.5" }];
reset(PAID); ST.oscript = [osay("결론이에요.")]; r = await call({ mode: "final", goal: "정리", who: "김익현", files: [{ name: "1단계", text: "가" }] });
check("A16 유료 모델 연결: OpenAI 열쇠와 모델 이름만 넣으면 코드 수정 없이 그 모델을 먼저 쓴다(무료 Gemini는 뒤로)", r.s === 200 && r.j.model === "gpt-5.5" && ST.oai.length === 1 && ST.oai[0].url === "http://openai.mock/v1/chat/completions" && ST.oai[0].auth === "Bearer oa-test" && ST.oai[0].body.model === "gpt-5.5", { model: r.j.model, url: ST.oai[0]?.url });
reset(PAID); ST.ostatus = [500]; ST.oscript = [osay("Gemini가 대신 답했어요.")]; r = await call({ mode: "final", goal: "정리", who: "김익현", files: [{ name: "1단계", text: "가" }] });
check("A17 유료 모델이 실패하면 같은 요청 안에서 다음 AI(Gemini)로 넘어가 끝낸다", r.s === 200 && r.j.model === "gemini-2.5-flash" && ST.oai.length === 2 && ST.oai[1].url === "http://gemini.mock/v1/chat/completions", { model: r.j.model, urls: ST.oai.map(x => x.url) });
const CUS = [...GKEY, { name: "AI_CUSTOM", value: "cu-test" }, { name: "AI_CUSTOM_BASE", value: "https://custom.mock/v1/" }, { name: "AI_CUSTOM_MODEL", value: "grok-5" }, { name: "AI_CUSTOM_NAME", value: "Grok" }];
reset(CUS); ST.oscript = [osay("다른 AI가 답했어요.")]; r = await call({ mode: "final", goal: "정리", who: "김익현", files: [{ name: "1단계", text: "가" }] }); const a18 = { model: r.j.model, url: ST.oai[0]?.url, auth: ST.oai[0]?.auth };
reset([...GKEY, { name: "AI_CUSTOM", value: "cu-test" }, { name: "AI_CUSTOM_BASE", value: "http://evil.example/v1" }, { name: "AI_CUSTOM_MODEL", value: "x-1" }]); r = await call({ mode: "status" });
check("A18 그 밖의 유료 모델(OpenAI 호환 주소): 열쇠·주소·모델 이름 세 칸으로 연결된다. 주소가 https가 아니면 쓰지 않는다", a18.model === "grok-5" && a18.url === "https://custom.mock/v1/chat/completions" && a18.auth === "Bearer cu-test" && r.j.ais.find(x => x.id === "custom").ready === false && /주소/.test(r.j.ais.find(x => x.id === "custom").why), { a18, custom: r.j.ais.find(x => x.id === "custom") });
const realNow = Date.now; Date.now = () => realNow() + 11 * 60 * 1000; // 앞 시험(A06)에서 걸린 Claude 10분 쉬기가 지난 것으로 한다
const SMART = [...KEY, ...GKEY, { name: "AI_AGENT_FIRST", value: "gemini" }, { name: "AI_AGENT_SMART", value: "claude:claude-opus-5-5" }];
reset(SMART, [say([{ type: "text", text: JSON.stringify(PLAN) }])]); r = await call({ mode: "plan", goal: "어려운 일", who: "김익현" }); const a19 = { planModel: r.j.model, claude: ST.claude.length, cm: ST.claude[0]?.body.model, oai: ST.oai.length };
reset(SMART); ST.oscript = [osay("조사했어요.\n근거: 매출")]; r = await call({ mode: "step", role: "research", goal: "어려운 일", q: "매출 조회", who: "김익현" }); const a19b = { stepModel: r.j.model, claude: ST.claude.length, oai: ST.oai.length };
reset(SMART, [say([{ type: "text", text: "검토했어요. 숫자가 맞아요." }])]); r = await call({ mode: "step", role: "check", goal: "어려운 일", q: "검토", who: "김익현" });
check("A19 똑똑한 모델 나눠 쓰기: 계획·검토·정리는 지정한 모델(claude-opus-5-5)로, 보통 단계는 먼저 쓰기로 한 빠른 모델(Gemini)로 간다", a19.planModel === "claude-opus-5-5" && a19.cm === "claude-opus-5-5" && a19.oai === 0 && a19b.stepModel === "gemini-2.5-flash" && a19b.claude === 0 && a19b.oai === 1 && r.j.model === "claude-opus-5-5", { a19, a19b, check: r.j.model });
reset(SMART, [], [{ s: 400, msg: "model not found" }, { s: 400, msg: "Your credit balance is too low" }]); ST.oscript = [osay(JSON.stringify(PLAN))]; r = await call({ mode: "plan", goal: "어려운 일 2", who: "김익현" });
check("A20 똑똑한 모델이 안 되면 같은 AI의 기본 모델, 그것도 안 되면 다음 AI로 차례로 넘어가 계획을 끝낸다", r.s === 200 && r.j.plan?.steps.length === 2 && ST.claude.length === 2 && ST.claude[0].body.model === "claude-opus-5-5" && ST.claude[1].body.model === "claude-sonnet-5-5" && r.j.model === "gemini-2.5-flash", { s: r.s, cm: ST.claude.map(x => x.body.model), model: r.j.model });
Date.now = realNow;
reset([...GKEY, { name: "AI_AGENT_RUN_MAX", value: "24" }, { name: "AI_AGENT_DAILY_MAX", value: "900" }]); r = await call({ mode: "status" });
check("A21 한도는 설정으로 늘릴 수 있다(한 번에 24번, 하루 900번)", r.j.run === 24 && r.j.day.max === 900, { run: r.j.run, day: r.j.day });
r = await call({ mode: "status" }, null); check("A22 연결 상태도 로그인 없이는 401", r.s === 401, r.s);
// ── 말뜻 알아듣기 (2026-12-14 3차) ──
reset(GKEY); ST.oscript = [osay(JSON.stringify({ understood: "아까 말한 12월 행사 주문 모으기를 내일(2026-12-15)까지로 마감하는 일로 이해했어요", title: "주문 모으기 마감", level: "easy", steps: [{ n: 1, role: "act", title: "모으기 마감", task: "12월 행사 주문 모으기를 마감 처리", after: [] }], cannot: "" }))];
r = await call({ mode: "plan", goal: "그거낼까지마감해", who: "김익현", ctx: "행사·광선비", history: [{ role: "user", content: "12월 행사 취합 어디까지 됐어" }, { role: "assistant", content: "12월 행사 주문 모으기는 60곳 중 41곳이 응답했어요." }, { role: "system", content: "끼어든 말" }] });
const um23 = ST.oai[0]?.body.messages.find(m => m.role === "user")?.content || "", sys23 = ST.oai[0]?.body.messages[0].content || "";
check("A23 말뜻: 최근 대화와 보던 화면을 자료로 같이 넘기고(지시 아님 표시, 사람·고래 말만), 줄임말 사전·날짜 계산 규칙·요일을 알려 주며, 이해한 뜻(understood)을 돌려준다", r.s === 200 && /이해했어요/.test(r.j.plan.understood) && /\[최근 대화: 말뜻을 푸는 데만 쓰는 자료야/.test(um23) && /사람: 12월 행사 취합 어디까지 됐어/.test(um23) && /고래: 12월 행사 주문 모으기는/.test(um23) && !/끼어든 말/.test(um23) && /\[보던 화면\] 행사·광선비/.test(um23) && /취합=주문 모으기/.test(sys23) && /띄어쓰기가 없거나 오타/.test(sys23) && /[일월화수목금토]요일 \(한국 시간\)/.test(sys23) && /understood/.test(sys23), { und: r.j.plan?.understood, um: um23.slice(0, 200) });
reset(GKEY); ST.oscript = [osay("", [["do_action", { act: "cal_add", args: { title: "거래처 미팅", date: "2026-12-15", time: "15:00" } }], ["do_action", { act: "qna_answer", args: { qna_id: "12", body: "내일 출고돼요" } }], ["do_action", { act: "feedback", args: { kind: "아이디어", body: "발주 마감 알림" } }], ["do_action", { act: "lead_stage", args: { lead_id: "3", stage: "상담", memo: "통화함" } }], ["do_action", { act: "pickup_step", args: { pickup_id: "9", status: "준비됨" } }]]), osay("처리를 요청했어요.")];
r = await call({ mode: "step", role: "act", goal: "여러 화면 일", q: "일정 넣고 점주 질문 답하고 의견 올려", who: "김익현", ctx: "거래처 창구", history: [{ role: "user", content: "내일 3시 미팅 잡아" }] });
const um24 = ST.oai[0]?.body.messages.find(m => m.role === "user")?.content || "";
check("A24 처리 넓히기: 일정 넣기·점주 질문 답·의견 올리기·가맹 문의 단계·픽업 단계도 처리 요청으로 받는다(모두 30가지). 단계에도 최근 대화·보던 화면이 간다", r.s === 200 && r.j.actions.map(x => x.act).join() === "cal_add,qna_answer,feedback,lead_stage,pickup_step" && r.j.actions[0].args.time === "15:00" && r.j.actions[4].args.status === "준비됨" && ST.oai[0].body.tools.find(t => t.function.name === "do_action").function.parameters.properties.act.enum.length === 30 && /사람: 내일 3시 미팅 잡아/.test(um24) && /\[보던 화면\] 거래처 창구/.test(um24), { acts: r.j.actions.map(x => x.act), n: ST.oai[0]?.body.tools.find(t => t.function.name === "do_action")?.function.parameters.properties.act.enum.length });
// ── 쓰는 법 안내 (2026-12-14 4차) ──
reset(GKEY); ST.oscript = [osay("", [["how_to", { q: "공지는 어떻게 올려요" }], ["how_to", { q: "취합 만드는 법" }], ["how_to", { q: "우주선 발사" }], ["do_action", { act: "open", args: { screen: "n:c/notice", why: "공지 올리기" } }]]), osay("공지는 왼쪽 메뉴 업무 묶음의 공지에서 올려요.\n1. 공지를 눌러요\n2. 제목과 내용을 적어요")];
r = await call({ mode: "step", role: "guide", goal: "공지는 어떻게 올려요", q: "공지 올리는 법 안내", who: "신입" });
const tg = ST.oai[1]?.body.messages.filter(m => m.role === "tool").map(m => { try { return JSON.parse(m.content); } catch { return {}; } }) || [], sysg = ST.oai[0]?.body.messages[0].content || "";
check("A25 쓰는 법 안내: how_to가 화면이 어디 있는지·무엇을 하는지·어떻게 하는지를 찾아 준다(취합 같은 옛말도). 없는 내용은 못 찾았다고 하고 화면 이름 전체를 준다. 안내 고래가 그 화면을 열어 둔다", r.s === 200 && tg[0].안내[0].화면 === "공지 업무" && /왼쪽 메뉴/.test(tg[0].안내[0].어디) && tg[0].안내.some(x => x.화면 === "공지") && tg[1].안내[0].화면 === "발주·주문 모으기" && /점주용 링크/.test(tg[1].안내[0].어떻게) && tg[2].찾은수 === 0 && /못 찾았어요/.test(tg[2].note) && /모든 기능/.test(tg[2].화면_이름_전체) && /처음이면 이 순서로/.test(tg[0].처음_쓰는_순서) && r.j.actions[0].act === "open" && r.j.actions[0].args.screen === "n:c/notice" && /안내 일을 맡은 고래/.test(sysg) && /지어내지 마/.test(sysg) && /^\[에이전트·안내\]/.test(ST.aiLog[0].q), { t0: tg[0]?.안내?.map(x => x.화면), t1: tg[1]?.안내?.map(x => x.화면), t2: tg[2]?.찾은수 });
reset(GKEY); ST.oscript = [osay(JSON.stringify({ understood: "공지 올리는 방법을 알고 싶은 것으로 이해했어요", title: "공지 올리는 법", level: "easy", steps: [{ n: 1, role: "guide", title: "공지 올리는 법", task: "공지 올리는 법을 사용 안내에서 찾아 순서대로 안내하고 화면 열어 두기", after: [] }], cannot: "" }))];
r = await call({ mode: "plan", goal: "공지어케올림?", who: "신입" });
check("A26 계획: 쓰는 법을 묻는 말은 안내(guide) 역할로 받아 준다. 규칙에 '쓰는 법을 묻는 말이면 guide'가 있다", r.s === 200 && r.j.plan.steps[0].role === "guide" && /guide\(안내\) 1단계/.test(ST.oai[0].body.messages[0].content), r.j.plan?.steps);
// ── 서버 실행기 (2026-12-14 5차) ──
const TK = { name: "AGENT_TICK_KEY", value: "tick-secret" };
const tick = async (key, wait = true) => { const r = await handler(new Request("http://f/gw-gorae2", { method: "POST", headers: { "content-type": "application/json", ...(key ? { "x-tick-key": key } : {}) }, body: JSON.stringify({ mode: "tick", wait }) })); return { s: r.status, j: await r.json().catch(() => null) }; };
reset([...GKEY, TK]); r = await tick(null); const t1a = r.s; r = await tick("wrong"); const t1b = r.s; r = await tick("tick-secret");
check("T01 서버 실행기는 열쇠가 맞을 때만 돈다(로그인 없이도 열쇠로). 할 일이 없으면 AI를 부르지 않고 끝", t1a === 401 && t1b === 401 && r.s === 200 && r.j.ran.length === 0 && ST.oai.length === 0 && ST.srpc[0][0] === "gw_agent_tick_claim", { t1a, t1b, j: r.j });
const RUNQ = { id: 41, who: "김익현", goal: "[검수] 발주서 확인하고 할 일 넣어 줘", ctx: "", history: [{ role: "user", content: "발주 어떻게 됐어" }], plan: null, state: { scheduled: "매일 09:00" }, job_id: 3, created_at: new Date().toISOString() };
reset([...GKEY, TK]); ST.claim = [{ made: 1, taken: 0, run: RUNQ }];
ST.oscript = [osay(JSON.stringify({ understood: "발주서를 확인해 할 일로 넣는 일로 이해했어요", title: "발주서 챙기기", level: "easy", steps: [{ n: 1, role: "act", title: "할 일 넣기", task: "발주서 확인 할 일 넣기", after: [] }], cannot: "" })),
  osay("", [["do_action", { act: "todo", args: { title: "[검수] 발주서 확인", due: "2026-12-15" } }], ["do_action", { act: "notice", args: { title: "[검수] 공지", body: "내용" } }], ["do_action", { act: "cal_add", args: { title: "[검수] 미팅", date: "2026-12-15", time: "15:00" } }]]), osay("할 일과 일정을 넣었어요.")];
r = await tick("tick-secret");
const put = ST.srpc.find((x) => x[0] === "gw_agent_run_put"), ps = put?.[1].p.state || {}, sv = ST.srpc.find((x) => x[0] === "gw_save_task")?.[1].p, ev = ST.srpc.find((x) => x[0] === "gw_event_save")?.[1].p;
check("T02 예약으로 생긴 일을 서버가 처음부터 끝까지: 계획 → 실행 단계 → 할 일·일정은 맡긴 사람 이름으로 바로 처리, 공지는 확인 카드로 남김 → 끝(기록·알림)", r.j.ran[0]?.status === "done" && put[1].p.status === "done" && put[1].p.release === true && ps.did === 2 && ps.cards === 1 && ps.acts.find((a) => a.act === "notice").done === false && sv.owner === "김익현" && sv.who === "김익현" && sv.title === "[검수] 발주서 확인" && /자리 비운 동안/.test(sv.memo) && ev.at_date === "2026-12-15" && ev.at_time === "15:00" && ev.owner === "김익현" && /할 일과 일정/.test(ps.final) && ps.und.includes("이해했어요") && ST.log[0]?.action === "에이전트 일 끝냄" && /바로 처리 2건 · 확인 카드 1장/.test(ST.log[0].detail) && ST.notif[0]?.to_who === "김익현" && ST.notif[0].link === "gorae-ware-next.html#/agent/srv41" && ps.log.some((l) => /예약\(매일 09:00\)/.test(l.text)), { status: put?.[1].p.status, did: ps.did, cards: ps.cards, sv, log: ST.log[0], notif: ST.notif[0] });
const um2 = ST.oai[0]?.body.messages.find((m) => m.role === "user")?.content || "";
check("T03 서버에서도 최근 대화를 말뜻 자료로 같이 넘긴다", /사람: 발주 어떻게 됐어/.test(um2), um2.slice(0, 120));
const RUNC = { id: 42, who: "김익현", goal: "[검수] 두 단계 일", ctx: "발주", history: [], created_at: new Date().toISOString(),
  plan: { title: "두 단계", steps: [{ n: 1 }, { n: 2 }] }, state: { title: "두 단계", calls: 2, cap: 10, acts: [], team: [{ id: "lead", role: "lead", st: "done" }, { id: "research", role: "research", st: "done" }, { id: "write", role: "write", st: "work" }],
  steps: [{ n: 1, role: "research", title: "조회", task: "조회", after: [], st: "done", out: "[검수] 1단계 결과 5건", used: [] }, { n: 2, role: "write", title: "정리", task: "정리", after: [1], st: "run", out: "", used: [] }] } };
reset([...GKEY, TK]); ST.claim = [{ made: 0, taken: 1, run: RUNC }]; ST.oscript = [osay("[검수] 2단계 정리했어요."), osay("[검수] 최종 보고예요.")];
r = await tick("tick-secret"); const p3 = ST.srpc.find((x) => x[0] === "gw_agent_run_put")?.[1].p, st3 = ST.oai.map((x) => x.body.messages.find((m) => m.role === "user")?.content || "");
check("T04 창이 닫혀 넘겨받은 일: 이미 끝난 단계는 다시 하지 않고, 하다 만 단계부터 이어서(앞 단계 결과를 자료로) 끝낸다", ST.oai.length === 2 && /1단계 결과 5건/.test(st3[0]) && /정리/.test(st3[0]) && p3.status === "done" && p3.state.steps[0].out === "[검수] 1단계 결과 5건" && p3.state.steps[1].st === "done" && /최종 보고/.test(p3.state.final) && p3.state.log.some((l) => /창이 닫혀서 서버가 이어서/.test(l.text)), { n: ST.oai.length, status: p3?.status });
reset([...GKEY, TK]); ST.claim = [{ made: 0, taken: 0, run: { ...RUNC, id: 43 } }]; ST.ostatus = [429, 429, 429];
r = await tick("tick-secret"); const p4 = ST.srpc.find((x) => x[0] === "gw_agent_run_put")?.[1].p;
check("T05 AI가 바쁘면 그 단계는 다음 바퀴로 미루고 손을 놓는다(끝냄으로 치지 않음)", p4.status === "server" && p4.release === true && p4.state.steps[1].st === "wait" && ST.log.length === 0, { status: p4?.status, st: p4?.state.steps[1].st });
reset([...GKEY, TK]); const tasks0 = JSON.stringify(ROWS.gw_tasks);
ST.claim = [{ made: 0, taken: 0, run: { id: 44, who: "김익현", goal: "[검수] 여러 처리", history: [], created_at: new Date().toISOString(), plan: null, state: {} } }];
ST.oscript = [osay(JSON.stringify({ title: "여러 처리", level: "easy", steps: [{ n: 1, role: "act", title: "처리", task: "처리", after: [] }] })), osay("", [["do_action", { act: "memo", args: { task_id: "1", memo: "[검수] 메모" } }], ["do_action", { act: "done", args: { task_id: "1" } }], ["do_action", { act: "soldout", args: { mode: "걸기", product: "[검수] 기네스" } }], ["do_action", { act: "request", args: { title: "[검수] 발주 확인 부탁", detail: "내용" } }], ["do_action", { act: "memo", args: { task_id: "999", memo: "없는 일" } }], ["do_action", { act: "pay", args: { sub: "환불", name: "수원점", amount: "5000" } }]]), osay("처리했어요.")];
r = await tick("tick-secret"); const p5 = ST.srpc.find((x) => x[0] === "gw_agent_run_put")?.[1].p, A5 = p5.state.acts, saves = ST.srpc.filter((x) => x[0] === "gw_save_task").map((x) => x[1].p), reqs = ST.srpc.filter((x) => x[0] === "gw_request_create").map((x) => x[1].p);
check("T06 서버 처리 모양: 메모는 그 할 일에 덧붙이고(되돌리기용 이전 값 보관), 끝내기는 완료로, 품절 요청은 상품 담당에게, 받는 사람 없는 일 맡기기는 업무 담당에게. 없는 할 일은 처리 안 함(이유 남김), 입출금은 확인 카드", saves[0].id === 1 && /\[검수\] 메모$/.test(saves[0].memo) && A5[0].res.prev === "" && saves[1].status === "완료" && reqs.some((q) => q.title === "품절 걸기 · [검수] 기네스" && q.to === "김익현") === false && saves.some((q) => q.title === "품절 걸기 · [검수] 기네스" && q.stage === "상품") && reqs.length === 0 && A5.find((a) => a.act === "request").done === false && /받는 사람/.test(A5.find((a) => a.act === "request").why) && A5.find((a) => a.args.task_id === "999").done === false && A5.find((a) => a.act === "pay").why === "사람 확인이 필요한 일이에요" && JSON.stringify(ROWS.gw_tasks) === tasks0, { saves: saves.map((x) => x.title || x.id + ":" + x.status), reqs, acts: A5.map((a) => a.act + ":" + a.done + ":" + a.why) });
reset([...GKEY]); r = await call({ mode: "reg", who: "김익현", goal: "[검수] 맡긴 일", title: "t", plan: { steps: [] }, state: { a: 1 } }); const r1 = r.j;
ST.takeover = true; r = await call({ mode: "save", rid: 77, who: "김익현", status: "leave", state: { b: 2 } }); const r2 = r.j;
r = await call({ mode: "job_save", who: "김익현", goal: "[검수] 아침 정리", cadence: "평일", hhmm: "08:50" }); const r3 = r.j;
r = await call({ mode: "job_save", who: "김익현", goal: "x", hhmm: "25:99", cadence: "아무때나" }); const r4 = ST.srpc.at(-1)[1].p;
r = await call({ mode: "runs", who: "김익현" }); const r5 = r.j; r = await call({ mode: "runs" }, null);
check("T07 화면과 서버 실행기 사이 기록: 맡긴 일 등록·진행 남기기(서버가 넘겨받았으면 takeover)·예약 저장(이상한 시각·반복은 버림)·내 일 목록. 로그인 없이는 401", r1.rid === 77 && ST.srpc[0][1].p.who === "김익현" && ST.srpc[0][1].p.state.a === 1 && r2.takeover === true && ST.srpc[1][1].p.status === "leave" && r3.job.cadence === "평일" && r3.job.hhmm === "08:50" && r4.hhmm === undefined && r4.cadence === undefined && r5.runs[0].id === 77 && r.s === 401 && ST.oai.length === 0, { r1, r2, r3, r4, s: r.s });

// ── 2026-12-15 사실 확인: 하지 않은 일을 했다고 보고하지 않는다 ──
const NOTE0 = "조회했어요.\n\n[처리 결과]\n- 할 일 끝내기: 사람 확인을 기다려요 (확인 카드)";
reset(GKEY); ST.oscript = [osay("요청하신 일을 검토했어요.\n- 4건을 조회했어요.\n- 조회된 4건의 상태를 모두 완료로 변경하고 처리 메모를 남겼어요.\n\n확인이 필요한 일\n- 할 일 끝내기: 확인 카드를 누르면 완료 처리가 반영돼요."), osay("요청하신 일을 검토했어요.\n- 4건을 조회했어요.\n\n확인이 필요한 일\n- 할 일 끝내기: 확인 카드를 누르면 완료 처리가 반영돼요.")];
r = await call({ mode: "final", goal: "미처리된 일 전부 처리해", who: "김익현", files: [{ name: "1단계", text: "4건 조회" }, { name: "2단계 실행", text: NOTE0 }] });
check("K01 바로 처리 0건인데 '완료로 변경했어요'라고 쓰면: 다시 쓰게 해서 거짓 문장을 없애고, 끝에 서버가 센 사실(바로 처리 0건·카드 1장·아직 안 바뀜)을 붙인다", r.s === 200 && ST.oai.length === 2 && !/완료로 변경|남겼어요/.test(r.j.answer) && /4건을 조회했어요/.test(r.j.answer) && /카드를 누르면 완료 처리가 반영돼요/.test(r.j.answer) && /실제 처리 결과\(서버 확인\): 바로 처리 0건 · 확인을 기다리는 카드 1장 · 아직 아무것도 바뀌지 않았어요/.test(r.j.answer) && r.j.fact.done === 0 && r.j.fact.cards === 1, r.j.answer);
reset(GKEY); ST.oscript = [osay("- 4건을 조회했어요.\n- 4건을 모두 완료로 변경했어요.\n| 할 일 | 가 | 완료 | 처리 완료 |"), osay("- 4건을 조회했어요.\n- 4건을 모두 완료 처리했어요.")];
r = await call({ mode: "final", goal: "전부 처리해", who: "김익현", files: [{ name: "2단계 실행", text: NOTE0 }] });
check("K02 다시 써도 거짓 문장이 남으면 그 줄을 빼고 사실만 남긴다", r.s === 200 && /4건을 조회했어요/.test(r.j.answer) && !/완료 처리했어요|완료로 변경/.test(r.j.answer) && /바로 처리 0건/.test(r.j.answer), r.j.answer);
reset(GKEY); ST.oscript = [osay("- 할 일 2건을 넣었어요.\n- 공지는 확인 카드를 누르면 올라가요.")];
r = await call({ mode: "final", goal: "챙겨 줘", who: "김익현", files: [{ name: "1단계 실행", text: "했어요\n\n[처리 결과]\n- 할 일 넣기: 넣었어요 (바로 처리함)\n- 할 일 넣기: 넣었어요 (바로 처리함)\n- 공지 올리기: 사람 확인을 기다려요 (확인 카드)" }] });
check("K03 실제로 처리된 일이 있으면 글은 그대로 두고 끝에 사실 줄만 붙인다(바로 처리 2건·카드 1장), 다시 묻지 않는다", r.s === 200 && ST.oai.length === 1 && /할 일 2건을 넣었어요/.test(r.j.answer) && /바로 처리 2건 · 확인을 기다리는 카드 1장 · 카드는 눌러야 처리돼요/.test(r.j.answer), r.j.answer);
reset(GKEY); ST.oscript = [osay("어제 김익현 님이 할 일 3건을 끝냈어요. 공지 1건을 올렸어요.")];
r = await call({ mode: "final", goal: "어제 업무 정리", who: "김익현", files: [{ name: "1단계 조사", text: "업무 기록 4줄" }] });
check("K04 처리 요청이 없던 일(조사·보고)은 건드리지 않는다: 사람들이 한 일을 적은 문장 그대로, 사실 줄 없음", r.s === 200 && ST.oai.length === 1 && r.j.answer === "어제 김익현 님이 할 일 3건을 끝냈어요. 공지 1건을 올렸어요." && r.j.fact === undefined, r.j.answer);
console.log(`TOTAL ${R.filter(Boolean).length} / ${R.length}`);
