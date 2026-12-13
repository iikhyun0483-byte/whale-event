// gw-gorae2(Claude 판) 시험: 가짜 Supabase와 가짜 Claude 서버를 이 파일 안에 두고, 함수 파일(index.js)을 그대로 불러 돌린다. 바깥으로 나가는 요청은 없다.
// 실행: deno run --allow-all --config deno.json test.mjs
Deno.env.set("SUPABASE_URL", "http://supabase.mock"); Deno.env.set("SUPABASE_SERVICE_ROLE_KEY", "svc"); Deno.env.set("GW_CLAUDE_API", "http://claude.mock/v1/messages");
const R = []; const check = (n, ok, info) => { R.push(!!ok); console.log((ok ? "PASS " : "FAIL ") + n + " " + JSON.stringify(info ?? "").slice(0, 420)); };
const ST = { keys: [], aiLog: [], usedToday: 0, claude: [], script: [], status: [] };
const J = (o, s = 200, h = {}) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json", ...h } });
const CATALOG = { gw_tasks: ["id", "title", "owner", "due", "status", "memo"], gw_partners: ["id", "name", "kind", "active"], hqr_store_month: ["month", "name", "net"], gw_billing: ["store", "month", "kind", "amount", "memo"], gw_notices: ["title", "body", "status", "created_at", "pinned"], gw_items: ["code", "name", "cat", "supplier", "maker", "hidden"], gw_members: ["name", "role", "active", "sort"], gw_settings: ["key", "value"], gw_channels: ["id", "name", "sort"], gw_routines: ["id", "title", "owner", "cadence", "day", "active"], gw_gorae_notes: ["topic", "steps", "hidden"], gw_blocks: ["title", "detail", "cause", "fix", "prevent", "hidden"], gw_docs: ["title", "body", "file_name", "hidden"], gw_messages: ["body"], gw_kakao_summary: ["label", "hidden"] };
const ROWS = { gw_tasks: [{ id: 1, title: "발주서 보내기", owner: "김익현", due: "2026-12-14", status: "할 일", memo: "" }, { id: 2, title: "[시험] 지울 것", owner: "", due: null, status: "할 일", memo: "" }], gw_partners: [{ id: 1, name: "고래맥주창고 수원점", kind: "가맹점", active: true }, { id: 2, name: "고래맥주창고 동탄점", kind: "가맹점", active: true }], hqr_store_month: [{ month: "2026-11", name: "고래맥주창고 수원점", net: 1000 }, { month: "2026-11", name: "고래맥주창고 동탄점", net: 3000 }, { month: "2026-10", name: "고래맥주창고 수원점", net: 500 }], gw_billing: [{ store: "고래맥주창고 수원점", month: "2026-11", kind: "로열티", amount: 100, memo: "" }], gw_notices: [{ title: "연말 휴무", body: "", status: "게시", created_at: "2026-12-10", pinned: false }], gw_items: [{ code: "W1", name: "기네스", cat: "맥주", supplier: "디아지오", maker: "", hidden: false }], gw_members: [{ name: "김익현", role: "이사", active: true, sort: 1 }], gw_settings: [{ key: "cat_owners", value: JSON.stringify({ order: ["김익현"] }) }], gw_channels: [{ id: 1, name: "전체", sort: 1 }], gw_routines: [{ id: 5, title: "주간 보고", owner: "김익현", cadence: "매주", day: "월", active: true }], gw_gorae_notes: [{ topic: "품절 처리", steps: "1. 확인", hidden: false }], gw_blocks: [], gw_docs: [], gw_messages: [], gw_kakao_summary: [] };
function supa(u, init) {
  const url = new URL(u), p = url.pathname, m = (init?.method || "GET").toUpperCase(), h = new Headers(init?.headers || {});
  if (p === "/auth/v1/user") { const t = (h.get("authorization") || "").replace(/^Bearer\s+/i, ""); return t === "good" ? J({ id: "u1", email: "hq@goraeware.kr" }) : t === "stranger" ? J({ id: "u2", email: "x@else.kr" }) : J({ msg: "invalid" }, 401); }
  if (p.startsWith("/rest/v1/rpc/")) { const fn = p.split("/rpc/")[1]; if (fn === "gw_ai_catalog") return J(CATALOG); if (fn === "gw_orders_list") return J({ counts: { 주문: 1 }, rows: [{ store_name: "수원점", status: "주문", at: "2026-12-12", lines: [{ name: "기네스", qty: 2 }] }] }); if (fn === "gw_campaign_list") return J([{ slug: "dec", title: "12월 행사", open: true }]); if (fn === "gw_stock_overview") return J({ items: 0 }); return J({ message: "no fn" }, 404); }
  const t = p.replace("/rest/v1/", "");
  if (t === "gw_hq_logins") { const e = url.searchParams.get("email") || ""; return J(e === "eq.hq@goraeware.kr" ? [{ email: "hq@goraeware.kr" }] : []); }
  if (t === "gw_server_keys") return J(ST.keys);
  if (t === "gw_ai_log") { if (m === "POST") { ST.aiLog.push(JSON.parse(init.body)); return J(null, 201); } return new Response(null, { status: 200, headers: { "content-range": "*/" + ST.usedToday } }); }
  const rows = ROWS[t]; if (!rows) return J({ message: "relation does not exist: " + t }, 404);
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
  if (!Array.isArray(b.tools) || b.tools.length !== 19) bad("tools 수 " + (b.tools || []).length);
  for (const t of b.tools) { if (!/^[a-zA-Z0-9_-]{1,128}$/.test(t.name || "") || !t.description || t.input_schema?.type !== "object") bad("tool 모양 " + t.name); if (Object.keys(t).some(k => !["name", "description", "input_schema"].includes(k))) bad("tool 칸 " + Object.keys(t)); }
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
const realFetch = globalThis.fetch;
globalThis.fetch = async (input, init) => { const u = typeof input === "string" ? input : input.url; if (u.startsWith("http://supabase.mock")) return supa(u, init || (typeof input === "object" ? { method: input.method, headers: input.headers, body: await input.clone().text().catch(() => undefined) } : {})); if (u.startsWith("http://claude.mock")) return claude(u, init); throw new Error("시험 중 바깥 요청 금지: " + u); };
let handler = null; Deno.serve = (h) => { handler = h; return { finished: Promise.resolve() }; };
await import("./index.js");
const call = async (body, tok = "good", method = "POST") => { const r = await handler(new Request("http://f/gw-gorae2", { method, headers: tok ? { authorization: "Bearer " + tok, "content-type": "application/json" } : {}, body: method === "POST" ? JSON.stringify(body) : undefined })); return { s: r.status, j: await r.json().catch(() => null) }; };
const reset = (keys, script = [], status = []) => { ST.keys = keys; ST.script = script; ST.status = status; ST.claude = []; ST.aiLog = []; ST.usedToday = 0; };
const KEY = [{ name: "AI_CLAUDE", value: "sk-ant-test" }];

let r = await call({ q: "안녕" }, null); check("G01 로그인 없이 부르면 401", r.s === 401 && /로그인/.test(r.j.error), r);
r = await call({ q: "안녕" }, "stranger"); check("G02 본사 로그인 명단에 없는 사람도 401", r.s === 401, r);
r = await call(null, null, "GET"); const HASH = r.j.hash; check("G03 GET은 판 이름과 코드 확인 값만 준다(비밀 없음)", r.s === 200 && r.j.v === "claude-2" && /^[0-9a-f]{64}$/.test(HASH) && Object.keys(r.j).length === 2, r); console.log("SELFHASH " + HASH);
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
console.log(`TOTAL ${R.filter(Boolean).length} / ${R.length}`);
