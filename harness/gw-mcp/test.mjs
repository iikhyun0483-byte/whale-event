// gw-mcp(외부 에이전트 문) 시험: 가짜 Supabase와 가짜 도구 목록을 이 파일 안에 두고 함수 파일(index.js)을 그대로 불러 돌린다. 바깥으로 나가는 요청은 없다.
// 실행: deno run --allow-all test.mjs
Deno.env.set("SUPABASE_URL", "http://supabase.mock"); Deno.env.set("SUPABASE_SERVICE_ROLE_KEY", "svc"); Deno.env.set("GW_TOOLS_URL", "http://tools.mock/agent-tools.json");
const R = []; const check = (n, ok, info) => { R.push(!!ok); console.log((ok ? "PASS " : "FAIL ") + n + " " + JSON.stringify(info ?? "").slice(0, 300)); };
const K1 = "gwa_" + "a".repeat(64), K2 = "gwa_" + "b".repeat(64), ST = { rpc: [] };
const TOOLS = JSON.parse(await Deno.readTextFile(new URL("../../agent-tools.json", import.meta.url)));
const J = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { "content-type": "application/json" } });
globalThis.fetch = async (input, init) => {
  const u = typeof input === "string" ? input : input.url;
  if (u.startsWith("http://tools.mock")) return J(TOOLS);
  if (u.startsWith("http://supabase.mock/rest/v1/rpc/")) {
    const fn = u.split("/rpc/")[1], body = JSON.parse(init.body || "{}"), h = new Headers(init.headers); ST.rpc.push({ fn, body, auth: h.get("authorization") });
    if (fn === "gw_agent_auth") return J(body.p_key === K1 ? { id: 2, name: "Duet", level: "work" } : body.p_key === K2 ? { id: 3, name: "Viewer", level: "propose" } : null);
    if (fn === "gw_agent_work") return J({ did: body.p_do, what: body.p?.what ?? null });
    if (fn === "gw_agent_push") return J({ id: 77, status: "대기" });
    if (fn === "gw_agent_read") return J([]);
    if (fn === "gw_agent_watch") return J({ clear: true });
    return J({ message: "no fn" }, 404);
  }
  throw new Error("시험 중에 바깥으로 나가려는 요청: " + u);
};
let handler = null; Deno.serve = (h) => { handler = h; return { finished: Promise.resolve() }; };
await import("./index.js");
const req = async (path, body, method = "POST") => { const r = await handler(new Request("http://x/functions/v1/gw-mcp/" + path, { method, headers: { "content-type": "application/json" }, body: method === "POST" ? JSON.stringify(body) : undefined })); return { s: r.status, j: await r.json().catch(() => null) }; };
const mcp = (path, method, params, id = 1) => req(path, { jsonrpc: "2.0", id, method, params });

let r = await req("gwa_" + "c".repeat(64) + "/work", null, "GET"); check("M01 모르는 열쇠는 404", r.s === 404, r.j);
r = await req(K1 + "/work", null, "GET"); check("M02 일하는 동료 주소: 이름·등급·도구 수", r.j.agent === "Duet" && r.j.level === "같이 일하는 동료" && r.j.mode === "일하는 동료(도구 13개)", r.j);
r = await mcp(K1 + "/work", "initialize", { protocolVersion: "2025-06-18" }); check("M03 initialize: 판 1.5.0, 안내에 홍보물은 gw_promo 제안으로", r.j.result.serverInfo.version === "1.5.0" && /gw_promo/.test(r.j.result.instructions) && r.j.result.protocolVersion === "2025-06-18", r.j.result.serverInfo);
r = await mcp(K1 + "/work", "tools/list"); const names = r.j.result.tools.map((t) => t.name);
check("M04 /work 도구 13개: 일하기 10 + 할 일 제안 + 홍보물 제안 + 제안 상태", names.length === 13 && names.includes("gw_promo") && names.includes("gw_card_task") && names.includes("gw_data") && !names.includes("gw_notice"), names);
const gd = r.j.result.tools.find((t) => t.name === "gw_data"); check("M05 gw_data 설명에 rates·flags·morning·wx·biz 가 있다", ["rates", "flags", "morning", "wx", "biz"].every((k) => gd.description.includes(k) && gd.inputSchema.properties.what.description.includes(k)), gd.inputSchema.properties.what);
const pr = r.j.result.tools.find((t) => t.name === "gw_promo"); check("M06 gw_promo: 제목은 꼭, 설명·이유는 선택", pr.inputSchema.required.join() === "title" && ["title", "sub", "why"].every((k) => pr.inputSchema.properties[k]), pr.inputSchema);
ST.rpc.length = 0; r = await mcp(K1 + "/work", "tools/call", { name: "gw_data", arguments: { what: "flags" } });
check("M07 gw_data what=flags 는 그대로 서버 함수로 간다(에이전트 번호와 함께)", !r.j.result.isError && ST.rpc.some((x) => x.fn === "gw_agent_work" && x.body.p_agent_id === 2 && x.body.p_do === "data" && x.body.p.what === "flags"), ST.rpc.map((x) => x.fn));
ST.rpc.length = 0; r = await mcp(K1 + "/work", "tools/call", { name: "gw_promo", arguments: { title: "비 오는 날엔 따뜻한 정종", sub: "어묵탕이 기다려요", why: "강원 12시간 비 17mm", extra: "버림" } });
const push = ST.rpc.find((x) => x.fn === "gw_agent_push");
check("M08 gw_promo 는 실행하지 않고 제안으로만 올라간다(정해진 칸만 보냄)", !r.j.result.isError && /제안 번호 77/.test(r.j.result.content[0].text) && push && push.body.p_tool === "gw_promo" && push.body.p_args.title === "비 오는 날엔 따뜻한 정종" && push.body.p_args.sub === "어묵탕이 기다려요" && !("extra" in push.body.p_args), push?.body);
r = await mcp(K1 + "/work", "tools/call", { name: "gw_promo", arguments: { sub: "제목 없음" } }); check("M09 제목이 없으면 올리지 않는다", r.j.result.isError && /title/.test(r.j.result.content[0].text), r.j.result.content[0].text);
r = await mcp(K1 + "/work", "tools/call", { name: "gw_notice", arguments: { title: "공지" } }); check("M10 /work 에서 묶음 밖 도구(공지 제안)는 거절", r.j.result.isError && /만 쓸 수 있어요/.test(r.j.result.content[0].text), r.j.result.content[0].text.slice(0, 60));
r = await mcp(K2 + "/work", "tools/list"); check("M11 제안만 하는 연결이 /work 로 오면 점검 도구 3개만", r.j.result.tools.map((t) => t.name).join() === "gw_watch,gw_card_task,gw_proposal_status", r.j.result.tools.map((t) => t.name));
r = await mcp(K2, "tools/call", { name: "gw_data", arguments: { what: "sales" } }); check("M12 제안만 하는 연결은 업무 자료 도구를 못 쓴다", r.j.result.isError, r.j.result.content[0].text.slice(0, 50));
r = await mcp(K1, "tools/list"); check("M13 전체 주소: 읽기 6 + 일하기 10 + 제안 도구 전부(홍보물 포함)", r.j.result.tools.length === 16 + TOOLS.length && r.j.result.tools.some((t) => t.name === "gw_promo"), r.j.result.tools.length);
r = await req(K1 + "/work/call", { tool: "gw_my_work", args: {} }); check("M14 간단 API(/call)도 같은 규칙", r.s === 200 && r.j.ok === true, r.j);
r = await mcp(K1 + "/watch", "tools/call", { name: "gw_watch", arguments: {} }); check("M15 점검 주소는 gw_watch", !r.j.result.isError && /clear/.test(r.j.result.content[0].text), r.j.result.content[0].text);
ST.rpc.length = 0; r = await mcp(K1 + "/work", "tools/call", { name: "gw_data", arguments: { what: "log", hours: 48, q: "Duet" } });
check("M17 gw_data what=log 는 hours·q 를 함께 서버로 보낸다", !r.j.result.isError && ST.rpc.some((x) => x.fn === "gw_agent_work" && x.body.p.what === "log" && x.body.p.hours === "48" && x.body.p.q === "Duet"), ST.rpc.map((x) => x.body.p));
check("M18 gw_data 설명에 products·partners·log 와 hours 칸이 있다", ["products", "partners", "log"].every((k) => gd.description.includes(k) && gd.inputSchema.properties.what.description.includes(k)) && gd.inputSchema.properties.hours, gd.inputSchema.properties);
check("M16 서버로 갈 때는 서비스 열쇠를 쓴다(에이전트 열쇠를 넘기지 않음)", ST.rpc.every((x) => x.auth === "Bearer svc"), ST.rpc.length);
console.log("TOTAL " + R.filter(Boolean).length + " / " + R.length);
