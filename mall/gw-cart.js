/* 고주에 주문 모으기 → 고래몰 장바구니 자동 담기 (gw-cart.js)
   점주가 주문 모으기 링크에서 "고래몰에서 바로 주문하기"를 누르면 ?gwo=<열쇠> 로 고래몰이 열린다.
   1) 열쇠를 이 탭에 기억 (로그인 화면을 거쳐도 이어지게)
   2) 로그인돼 있으면 고주에에서 그 매장의 "바로 주문" 품목을 받아 장바구니에 담고 장바구니 화면으로 보낸다
   3) 주문완료 화면(order_result)에서 주문번호를 고주에에 알려 본사 화면이 "고래몰 주문 완료"가 된다
   담는 품목·수량은 고주에 서버가 정한다. 이 스크립트는 다른 일을 하지 않는다. */
(function(){
  'use strict';
  if (window.__gwCart) return; window.__gwCart = 1;
  var API = 'https://jvzegpgnuolevutfgirt.supabase.co/rest/v1/rpc/';
  var KEY = 'sb_publishable_G0VE5OfYbaiRP-wZOR1r0Q_NgOAh-BE';
  var TOK = /^[a-f0-9]{36}$/, LS = 'gw_cart', DAY = 864e5;
  function rpc(fn, body){ return fetch(API + fn, {method:'POST', headers:{apikey:KEY, 'Content-Type':'application/json'}, body:JSON.stringify(body)}).then(function(r){ if(!r.ok) throw new Error('http ' + r.status); return r.json(); }); }
  function get(){ try { var v = JSON.parse(localStorage.getItem(LS) || 'null'); if (v && TOK.test(v.t) && Date.now() - v.at < DAY) return v; } catch(e){} return null; }
  function put(v){ try { if (v) { v.at = v.at || Date.now(); localStorage.setItem(LS, JSON.stringify(v)); } else localStorage.removeItem(LS); } catch(e){} }
  function esc(s){ return String(s == null ? '' : s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
  var path = location.pathname, BASE = (path.match(/^\/skin-skin\d+/) || [''])[0]; // 디자인 미리보기 주소에서도 같은 디자인으로 이동
  var onBasket = /\/order\/basket\.html/.test(path), onResult = /\/order\/order_result\.html/.test(path), onLogin = /\/member\/login\.html|\/intro\/member\.html/.test(path);

  // 1) 열쇠 찾기: 주소의 gwo, 또는 로그인 화면 returnUrl 안의 gwo
  function findTok(){
    var q = new URLSearchParams(location.search), t = q.get('gwo') || (location.hash.match(/[#&]gwo=([a-f0-9]{36})/) || [])[1];
    if (!t) { var ru = q.get('returnUrl') || q.get('return_url') || ''; var m = decodeURIComponent(ru).match(/[?&]gwo=([a-f0-9]{36})/); if (m) t = m[1]; }
    return t && TOK.test(t) ? t : null;
  }
  var t = findTok();
  if (t) {
    var cur = get();
    if (!cur || cur.t !== t || cur.step === 'order') put({t:t, step:'new', at:Date.now()});
    if (!onLogin && (new URLSearchParams(location.search).get('gwo') || /gwo=/.test(location.hash))) {
      var u = new URL(location.href); u.searchParams.delete('gwo'); history.replaceState(null, '', u.pathname + u.search + (/gwo=/.test(u.hash) ? '' : u.hash));
    }
  }

  // 화면 안내 띠
  function bar(html, kind){
    var id = 'gw-cart-bar', el = document.getElementById(id);
    if (!el) { el = document.createElement('div'); el.id = id; el.setAttribute('role', 'status');
      el.style.cssText = 'position:fixed;left:12px;right:12px;bottom:12px;z-index:2147483000;padding:14px 16px;border-radius:12px;font:600 15px/1.5 -apple-system,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;box-shadow:0 8px 24px rgba(0,0,0,.18);word-break:keep-all';
      (document.body || document.documentElement).appendChild(el); }
    el.style.background = kind === 'warn' ? '#FFF1E0' : kind === 'ok' ? '#E5F5EC' : '#1F1E1D';
    el.style.color = kind === 'warn' ? '#7A3E00' : kind === 'ok' ? '#14532D' : '#FFFFFF';
    el.innerHTML = html; return el;
  }
  function waitFor(test, ms){ return new Promise(function(res){ var t0 = Date.now(); (function tick(){ var v; try { v = test(); } catch(e){} if (v) return res(v); if (Date.now() - t0 > ms) return res(null); setTimeout(tick, 150); })(); }); }
  // 고래몰 서버의 로그인 상태: true / false / null(모름)
  async function serverLogin(){
    try {
      var r = await fetch('/exec/front/order/basket/?command=select_prdcnt&basket_type=all_buy', {credentials: 'include', cache: 'no-store'});
      var j = await r.json(); return j && j.isLogin === 'T' ? true : j && j.isLogin === 'F' ? false : null;
    } catch(e) { return null; }
  }
  function loggedIn(){
    var A = window.CAPP_ASYNC_METHODS;
    if (A && typeof A.IS_LOGIN === 'boolean') return A.IS_LOGIN;
    return /(^|;\s*)(iscache|isLogin)=/.test(document.cookie) ? true : null;
  }

  async function fill(st){
    var A = await waitFor(function(){ var a = window.CAPP_ASYNC_METHODS; return a && a.AppCommon && typeof a.AppCommon.addCart === 'function' && a; }, 12000);
    if (!A) { bar('고래몰 화면을 다 불러오지 못했어요. 새로고침해 주세요.', 'warn'); return; }
    var li = await waitFor(function(){ var v = loggedIn(); return v === null ? null : {v:v}; }, 4000);
    // 2026-12-16 실측: 고래몰 화면의 IS_LOGIN 은 화면을 불러오는 순간의 쿠키로만 정해져서, 로그인 상태인데도 false 일 때가 있다.
    // false 면 고래몰 서버에 한 번 더 물어보고, 서버도 로그아웃이라고 할 때만 로그인 화면으로 보낸다.
    if (li && li.v === false && (await serverLogin()) === true) li = {v: true};
    if (li && li.v === false) {
      bar('로그인해 주세요. 로그인하면 행사 수량이 장바구니에 이어서 담겨요.');
      if (!onLogin) location.href = BASE + '/member/login.html?returnUrl=' + encodeURIComponent(BASE + '/?gwo=' + st.t);
      return;
    }
    bar('행사 수량을 장바구니에 담는 중이에요…');
    var d; try { d = await rpc('event_mall_cart', {p_token: st.t}); } catch(e) { d = null; }
    if (d && d.closed) { put(null); bar('이 행사는 ' + (d.end ? (+String(d.end).slice(5,7)) + '.' + (+String(d.end).slice(8,10)) + '에 ' : '') + '끝나서 고래몰 장바구니에 담지 않아요. 문의는 본사로 해 주세요.', 'warn'); return; }
    if (!d || !d.ok) { put(null); bar('주문 정보를 찾지 못했어요. 주문 모으기 링크에서 다시 눌러 주세요.', 'warn'); return; }
    var items = (d.items || []).filter(function(i){ return i.product_no > 0 && i.quantity > 0 && /^P.{11}$/.test(i.variants_code); });
    if (!items.length) { put(null); bar('고래몰에 담을 "' + esc(d.label || '바로 주문') + '" 품목이 없어요.', 'warn'); return; }
    if (d.cart_at && !st.again) {
      var el = bar('이 주문은 ' + new Date(d.cart_at).toLocaleString('ko-KR', {month:'numeric', day:'numeric', hour:'2-digit', minute:'2-digit'}) + '에 이미 장바구니에 담았어요. 다시 맞추면 장바구니의 행사 수량이 이 주문 수량으로 맞춰져요(더해지지 않아요).<div style="display:flex;gap:8px;margin-top:10px"><button type="button" data-gw="go" style="flex:1;height:44px;border:0;border-radius:10px;background:#fff;color:#1F1E1D;font-weight:800">장바구니 보기</button><button type="button" data-gw="again" style="flex:1;height:44px;border:1px solid #fff;border-radius:10px;background:transparent;color:#fff;font-weight:800">다시 맞추기</button></div>');
      el.querySelector('[data-gw="go"]').onclick = function(){ put({t:st.t, step:'cart', at:st.at}); location.href = BASE + '/order/basket.html'; };
      el.querySelector('[data-gw="again"]').onclick = function(){ st.again = 1; fill(st); };
      return;
    }
    // 2026-12-16 다시 보내면 수량이 더해지던 문제: 장바구니의 지금 수량을 읽고, 같은 행사로 전에 담은 몫(prev)을 뺀 뒤
    // 이번 주문 수량으로 맞춘다. 점주가 따로 담아 둔 몫(지금 수량 - 전에 담은 몫)은 그대로 둔다.
    var cartRows = await readBasket(), have = {}, rowsBy = {}, prev = (d.prev && typeof d.prev === 'object') ? d.prev : {};
    (cartRows || []).forEach(function(x){ var key = x.product_no + ':' + x.opt_id; have[key] = (have[key] || 0) + (+x.quantity || 0); (rowsBy[key] = rowsBy[key] || []).push(x); });
    var bad = [], why = [], carted = {}, adj = [];
    // 이번에 0개로 뺀 품목(전에 담았던 것)도 함께 맞춘다: 장바구니의 행사 몫만 빼고 점주가 따로 담은 몫은 남긴다
    var zero = (d.zero || []).filter(function(i){ return i.product_no > 0 && /^P.{11}$/.test(i.variants_code); });
    var all = items.concat(zero.map(function(i){ return {product_no: i.product_no, variants_code: i.variants_code, quantity: 0, name: i.name, zero: 1}; }));
    for (var k = 0; k < all.length; k++) {
      var it = all[k], msg = '', key = it.product_no + ':' + it.variants_code.slice(-4);
      var c = cartRows ? (have[key] || 0) : 0, p = cartRows ? (+prev[key] || 0) : 0, target = Math.max(0, c - p) + it.quantity, delta = target - c;
      bar('행사 수량을 장바구니에 담는 중이에요… (' + (k + 1) + '/' + all.length + ')');
      if (delta > 0) msg = await addOne(A, it, delta);
      else if (delta < 0) { msg = (await delRows(rowsBy[key] || [])) ? '' : 'reduce failed'; if (!msg && target > 0) msg = await addOne(A, it, target); }
      if (msg) { if (!it.zero) bad.push(it.name); why.push(it.name + ': ' + (it.zero ? '장바구니에서 행사 수량을 빼지 못했어요' : reason(msg))); }
      else { it.target = target; it.key = key; if (it.quantity > 0) carted[key] = it.quantity; if (p > 0 && delta !== 0) adj.push(it.name + ' ' + c + '→' + target); } // 같은 행사로 전에 담은 몫이 있을 때만 "맞췄어요"(다른 데서 담아 둔 몫에 더한 건 맞춘 게 아님)
    }
    // 2026-12-16 실측: 패키지 상품(6969 중국술 6입 등)은 고래몰이 "담았다"고 답해도 장바구니에 줄이 안 생긴다.
    // 담은 뒤 장바구니를 다시 읽어 수량이 실제로 맞는지 확인하고, 안 맞으면 안 담긴 품목으로 알린다(못 읽으면 건너뜀).
    if (cartRows) {
      var after = await readBasket();
      if (after) {
        var have2 = {};
        after.forEach(function(x){ var kk = x.product_no + ':' + x.opt_id; have2[kk] = (have2[kk] || 0) + (+x.quantity || 0); });
        all.forEach(function(it){
          if (!it.key || it.zero || (have2[it.key] || 0) >= it.target) return;
          bad.push(it.name); delete carted[it.key];
          why.push(it.name + ': 고래몰이 담았다고 답했지만 장바구니에 없어요(패키지·옵션 상품, 직접 담아 주세요)');
        });
      }
    }
    if (bad.length === items.length) { var mix = why.some(function(w){ return /함께 주문|장바구니 상품|Failed to add/.test(w); });
      try { await rpc('event_mall_mark', {p_token: st.t, p_step: 'fail', p_ref: why.join('|')}); } catch(e) {} bar(mix ? '장바구니에 함께 주문할 수 없는 다른 상품(비품 등)이 있어서 담지 못했어요. 장바구니의 그 상품을 먼저 주문하거나 지운 뒤, 주문 모으기 링크에서 다시 눌러 주세요. <a href="' + BASE + '/order/basket.html" style="color:inherit;font-weight:800;text-decoration:underline">장바구니 보기</a>' : '장바구니에 담지 못했어요(' + esc(why.join(', ')) + '). 본사에도 알렸어요.', 'warn'); return; }
    try { await rpc('event_mall_mark', {p_token: st.t, p_step: 'cart', p_ref: JSON.stringify(carted)}); } catch(e) {}
    if (bad.length) { try { await rpc('event_mall_mark', {p_token: st.t, p_step: 'fail', p_ref: why.join('|')}); } catch(e) {} }
    var miss = (d.missing || []).map(function(i){ return i.name; }).concat(why);
    put({t: st.t, step: 'cart', at: st.at, miss: miss, lab: d.label || '', adj: adj});
    location.href = BASE + '/order/basket.html';
  }

  // 한 품목 담기: 고래몰은 실패를 오류로 던지거나 {errors:[...]} 로 돌려주므로 둘 다 실패로 본다. 배송비 착불(C) 상품은 한 번 더 시도
  async function addOne(A, it, q){
    var msg = '';
    for (var pf = 0; pf < 2; pf++) {
      msg = '';
      try {
        var r = await A.AppCommon.addCart('A0000', pf ? 'C' : 'P', [{product_no: it.product_no, variants_code: it.variants_code, quantity: q}]);
        if (!r || r.errors || !r.cart) msg = (r && r.errors && r.errors[0] && r.errors[0].message) || 'unknown';
      } catch(e) { msg = (e && (e.message || e.error)) || 'failed'; }
      if (!/shipping fee payment method/i.test(msg)) break;
    }
    return msg;
  }
  // 장바구니 지금 상태(고래몰 장바구니 화면에 들어 있는 aBasketProductData). 못 읽으면 null → 예전처럼 더하기만 한다
  async function readBasket(){
    try {
      var r = await fetch(BASE + '/order/basket.html', {credentials: 'include', cache: 'no-store'}); if (!r.ok) return null;
      var t = await r.text(), rows = [], re = /aBasketProductData\[\d+\]\s*=\s*(\{.*?\});\s*\n/g, m;
      // 장바구니 화면이 아니거나 고래몰 화면 구조가 바뀌어 장바구니 목록 선언(빈 배열로 시작하는 줄)이 없으면 "못 읽음"으로 본다
      if (!/var\s+aBasketProductData\s*=\s*\[\s*\]/.test(t)) return null;
      while ((m = re.exec(t))) { try { rows.push(JSON.parse(m[1])); } catch(e) {} }
      return rows;
    } catch(e) { return null; }
  }
  // 장바구니 줄 지우기(고래몰 장바구니 화면의 "삭제"와 같은 요청)
  async function delRows(rows){
    if (!rows.length) return true;
    try {
      var body = new URLSearchParams({command: 'select_delete', delvtype: rows[0].delvtype || 'A',
        checked_product: rows.map(function(x){ return [x.product_no, x.opt_id, x.is_set_product, x.basket_prd_no, x.custom_data_idx == null ? '' : x.custom_data_idx, x.delvtype].join(':'); }).join(','),
        ch_ref: (window.CAFE24 && CAFE24.getChRefData && CAFE24.getChRefData()) || ''});
      var r = await fetch(BASE + '/exec/front/order/basket/', {method: 'POST', credentials: 'include', headers: {'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8', 'X-Requested-With': 'XMLHttpRequest'}, body: body});
      return r.ok;
    } catch(e) { return false; }
  }

  function reason(m){
    m = String(m);
    if (/minimum purchase quantity is (\d+)/i.test(m)) return '최소 ' + m.match(/(\d+)/)[1] + '개부터 주문 가능';
    if (/does not exist|invalid variant/i.test(m)) return '고래몰에 없는 상품이거나 코드가 달라요';
    if (/sold ?out|품절/i.test(m)) return '품절';
    if (/Failed to add/i.test(m)) return '장바구니의 다른 상품과 함께 주문할 수 없거나 품절';
    return m.slice(0, 60);
  }
  function basketNote(st){
    var m = (st.adj && st.adj.length ? '<br><span style="font-weight:500">전에 담은 행사 수량을 이번 수량으로 맞췄어요: ' + esc(st.adj.join(', ')) + '</span>' : '') +
            (st.miss && st.miss.length ? '<br><span style="font-weight:500">자동으로 안 담긴 품목: ' + esc(st.miss.join(', ')) + ' (본사가 따로 챙겨요)</span>' : '');
    var el = bar('행사 "' + esc(st.lab || '바로 주문') + '"' + (st.lab ? '을' : ' 수량을') + ' 담았어요. 확인하고 <b>주문하기</b>를 눌러 주세요.' + m + '<button type="button" data-gw="x" aria-label="안내 닫기" style="position:absolute;top:6px;right:8px;width:32px;height:32px;border:0;background:transparent;color:inherit;font-size:20px">×</button>', 'ok');
    el.querySelector('[data-gw="x"]').onclick = function(){ el.remove(); };
  }

  async function report(st){
    var txt = (document.body && document.body.innerText) || '', m = txt.match(/\b(\d{8}-\d{7})\b/);
    var ref = m ? m[1] : null;
    try { var r = await rpc('event_mall_mark', {p_token: st.t, p_step: 'order', p_ref: ref}); if (r === 'ok' || r === 'not_found') put(null); } catch(e) {}
  }

  function run(){
    var st = get(); if (!st) return;
    if (onResult) { if (st.step === 'cart') report(st); return; }
    if (st.step === 'new') {
      if (onLogin) { bar('로그인하면 행사 수량이 장바구니에 이어서 담겨요.'); serverLogin().then(function(v){ if (v === true) location.replace(BASE + '/'); }); return; }
      fill(st); return;
    }
    if (st.step === 'cart' && onBasket && !st.noted) { basketNote(st); st.noted = 1; put(st); }
  }

  // 2026-12-17 고래몰 상태 자동 확인(읽기만): 로그인한 사람이 고래몰을 열면 6시간에 한 번, 고주에 행사에 쓰는 상품 몇십 개의 상세 페이지를 읽어
  // 판매 중·품절·옵션·없어짐을 고주에에 알린다. 번호가 없거나 없어진 행사 상품은 이름으로 검색해 새 번호 후보를 알린다(연결은 고주에 서버가 정함).
  // 장바구니에 담지 않고, 다른 버튼도 누르지 않는다. 담기 중(gwo 열쇠가 있을 때)·로그인 화면에서는 돌지 않는다.
  var LIVE = 'gw_live_at', LIVE_GAP = 6 * 36e5, LIVE_STEP = 1500;
  function sleep(ms){ return new Promise(function(r){ setTimeout(r, ms); }); }
  function jsVar(html, name){ var m = html.match(new RegExp('(?:var\\s+|window\\.)' + name + "\\s*=\\s*'((?:[^'\\\\]|\\\\.)*)'")); return m ? m[1] : null; }
  function jsonVar(html, name){
    var raw = jsVar(html, name); if (!raw) return null;
    try { return JSON.parse(raw); } catch(e) {}
    try { return JSON.parse(raw.replace(/\\'/g, "'").replace(/\\\\/g, '\\')); } catch(e) {}
    return null;
  }
  function hidden(el){ for (var x = el; x && x.nodeType === 1; x = x.parentElement) { if (/\bdisplaynone\b/.test(x.className || '') || /display\s*:\s*none/i.test(x.getAttribute('style') || '')) return true; } return false; }
  // 상세 페이지 글 → {pno, code, name, state, items, has_option, min_qty} (로그인 화면이면 null)
  function parseDetail(pno, html, finalUrl){
    if (/member\/login\.html|intro\/member\.html|protected\/member_passport_login/.test(finalUrl || '')) return null;
    var item = jsVar(html, 'item_code'), code = jsVar(html, 'product_code'), opt = jsonVar(html, 'option_stock_data');
    var items = opt && typeof opt === 'object' ? Object.keys(opt).filter(function(k){ var v = opt[k] || {}; return /^P[0-9A-Z]{11}$/.test(k) && v.is_selling !== 'F' && v.is_display !== 'F'; }) : [];
    if (!items.length && item && /^P[0-9A-Z]{11}$/.test(item)) items = [item];
    if (!code && items[0]) code = items[0].slice(0, 8);
    var doc = new DOMParser().parseFromString(html, 'text/html');
    var nm = doc.querySelector('.headingArea h2, .infoArea h2, .prdName'), og = doc.querySelector('meta[property="og:title"]');
    var name = ((nm && nm.textContent) || (og && og.getAttribute('content')) || '').replace(/\s*-\s*whalebeermall.*$/i, '').trim();
    if (!code && !items.length) return {pno: pno, state: 'gone', name: name};
    var buy = doc.querySelector('#actionBuy'), buyEl = buy && (buy.closest('a,button') || buy);
    var sold = [].some.call(doc.querySelectorAll('#actionSoldout, .soldout, .sold_out, .infoArea .btnArea *, .xans-product-action *'), function(e){ return !e.children.length && /SOLD ?OUT|품절/i.test(e.textContent || '') && !hidden(e); });
    var hasOpt = jsVar(html, 'has_option') === 'T' || (opt && Object.keys(opt).length > 1) || !!doc.querySelector('select[id^="product_option_id"], select[option_title]');
    var state = sold || (buyEl && hidden(buyEl)) ? 'soldout' : !items.length ? 'soldout' : hasOpt && items.length > 1 ? 'option' : 'ok';
    return {pno: pno, code: code, name: name, state: state, items: items, has_option: !!hasOpt, min_qty: parseInt(jsVar(html, 'product_min'), 10) || null};
  }
  async function readDetail(pno){
    try { var r = await fetch(BASE + '/product/detail.html?product_no=' + pno, {credentials: 'include', cache: 'no-store'}); if (r.status === 403 || r.status === 429) return 'stop';
      if (r.status === 404) return {pno: pno, state: 'gone'}; return parseDetail(pno, await r.text(), r.url); } catch(e) { return undefined; }
  }
  function kw(name){ var t = String(name).replace(/\([^)]*\)|\[[^\]]*\]/g, ' ').trim().split(/\s+/)[0] || ''; return t; }
  function compact(s){ return String(s || '').toLowerCase().replace(/\([^)]*\)|\[[^\]]*\]|\d+(\.\d+)?\s*(ml|l)\b/g, '').replace(/[^0-9a-z가-힣]/g, ''); }
  async function searchMall(q){
    try { var r = await fetch(BASE + '/product/search.html?keyword=' + encodeURIComponent(q), {credentials: 'include', cache: 'no-store'}); if (!r.ok) return [];
      var doc = new DOMParser().parseFromString(await r.text(), 'text/html'), out = [];
      [].forEach.call(doc.querySelectorAll('[id^="anchorBoxId_"]'), function(el){ var n = el.querySelector('.name, .prdName, .description .name'), im = el.querySelector('img[alt]');
        out.push({pno: +el.id.replace('anchorBoxId_', ''), name: ((n && n.textContent) || (im && im.alt) || '').replace(/^\s*상품명\s*:\s*/, '').trim()}); });
      return out.filter(function(x){ return x.pno > 0; });
    } catch(e) { return []; }
  }
  async function liveCheck(){
    try { if (Date.now() - (+localStorage.getItem(LIVE) || 0) < LIVE_GAP) return; localStorage.setItem(LIVE, String(Date.now())); } catch(e) { return; }
    if ((await serverLogin()) !== true) { try { localStorage.removeItem(LIVE); } catch(e) {} return; }
    var w; try { w = await rpc('event_mall_watch', {}); } catch(e) { return; }
    var rows = [], found = [], seen = {};
    for (var i = 0; i < (w.check || []).length; i++) { var d = await readDetail(w.check[i]); if (d === 'stop' || d === null) return; if (d) { rows.push(d); seen[d.pno] = 1; } await sleep(LIVE_STEP); }
    for (var j = 0; j < (w.search || []).length && found.length < 100; j++) {
      var q = w.search[j], k = kw(q), core = compact(q), dg = core.replace(/\D/g, ''); if (!k) continue;
      var res = await searchMall(k); if (!res.length && /^더/.test(k)) res = await searchMall(k.slice(1)); await sleep(LIVE_STEP);
      var hit = res.filter(function(x){ var c = compact(x.name); return !seen[x.pno] && c.replace(/\D/g, '') === dg && (c.indexOf(core.replace(/^더/, '')) >= 0 || core.indexOf(c) >= 0); }).slice(0, 3);
      for (var h = 0; h < hit.length; h++) { var dd = await readDetail(hit[h].pno); if (dd === 'stop' || dd === null) return; if (dd) { dd.q = q; found.push(dd); seen[dd.pno] = 1; } await sleep(LIVE_STEP); }
    }
    try { await rpc('event_mall_live_report', {p_rows: rows, p_found: found}); } catch(e) {}
  }
  window.__gwLive = {parseDetail: parseDetail, compact: compact, kw: kw, run: liveCheck};
  window.__gwCartTest = {findTok: findTok, get: get, put: put, run: run};
  function start(){ run(); if (!onLogin && !get() && !window.__gwNoLive) setTimeout(function(){ liveCheck(); }, 8000); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
