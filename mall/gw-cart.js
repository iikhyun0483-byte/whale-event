/* 고래웨어 주문 모으기 → 고래몰 장바구니 자동 담기 (gw-cart.js)
   점주가 주문 모으기 링크에서 "고래몰에서 바로 주문하기"를 누르면 ?gwo=<열쇠> 로 고래몰이 열린다.
   1) 열쇠를 이 탭에 기억 (로그인 화면을 거쳐도 이어지게)
   2) 로그인돼 있으면 고래웨어에서 그 매장의 "바로 주문" 품목을 받아 장바구니에 담고 장바구니 화면으로 보낸다
   3) 주문완료 화면(order_result)에서 주문번호를 고래웨어에 알려 본사 화면이 "고래몰 주문 완료"가 된다
   담는 품목·수량은 고래웨어 서버가 정한다. 이 스크립트는 다른 일을 하지 않는다. */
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
  var path = location.pathname;
  var onBasket = /\/order\/basket\.html/.test(path), onResult = /\/order\/order_result\.html/.test(path), onLogin = /\/member\/login\.html|\/intro\/member\.html/.test(path);

  // 1) 열쇠 찾기: 주소의 gwo, 또는 로그인 화면 returnUrl 안의 gwo
  function findTok(){
    var q = new URLSearchParams(location.search), t = q.get('gwo');
    if (!t) { var ru = q.get('returnUrl') || q.get('return_url') || ''; var m = decodeURIComponent(ru).match(/[?&]gwo=([a-f0-9]{36})/); if (m) t = m[1]; }
    return t && TOK.test(t) ? t : null;
  }
  var t = findTok();
  if (t) {
    var cur = get();
    if (!cur || cur.t !== t || cur.step === 'order') put({t:t, step:'new', at:Date.now()});
    if (!onLogin && new URLSearchParams(location.search).get('gwo')) {
      var u = new URL(location.href); u.searchParams.delete('gwo'); history.replaceState(null, '', u.pathname + u.search + u.hash);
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
  function loggedIn(){
    var A = window.CAPP_ASYNC_METHODS;
    if (A && typeof A.IS_LOGIN === 'boolean') return A.IS_LOGIN;
    return /(^|;\s*)(iscache|isLogin)=/.test(document.cookie) ? true : null;
  }

  async function fill(st){
    var A = await waitFor(function(){ var a = window.CAPP_ASYNC_METHODS; return a && a.AppCommon && typeof a.AppCommon.addCart === 'function' && a; }, 12000);
    if (!A) { bar('고래몰 화면을 다 불러오지 못했어요. 새로고침해 주세요.', 'warn'); return; }
    var li = await waitFor(function(){ var v = loggedIn(); return v === null ? null : {v:v}; }, 4000);
    if (li && li.v === false) {
      bar('로그인해 주세요. 로그인하면 행사 수량이 장바구니에 이어서 담겨요.');
      if (!onLogin) location.href = '/member/login.html?returnUrl=' + encodeURIComponent('/?gwo=' + st.t);
      return;
    }
    bar('행사 수량을 장바구니에 담는 중이에요…');
    var d; try { d = await rpc('event_mall_cart', {p_token: st.t}); } catch(e) { d = null; }
    if (!d || !d.ok) { put(null); bar('주문 정보를 찾지 못했어요. 주문 모으기 링크에서 다시 눌러 주세요.', 'warn'); return; }
    var items = (d.items || []).filter(function(i){ return i.product_no > 0 && i.quantity > 0 && /^P.{11}$/.test(i.variants_code); });
    if (!items.length) { put(null); bar('고래몰에 담을 "바로 주문" 품목이 없어요.', 'warn'); return; }
    if (d.cart_at && !st.again) {
      var el = bar('이 주문은 ' + new Date(d.cart_at).toLocaleString('ko-KR', {month:'numeric', day:'numeric', hour:'2-digit', minute:'2-digit'}) + '에 이미 장바구니에 담았어요. 다시 담으면 수량이 더해져요.<div style="display:flex;gap:8px;margin-top:10px"><button type="button" data-gw="go" style="flex:1;height:44px;border:0;border-radius:10px;background:#fff;color:#1F1E1D;font-weight:800">장바구니 보기</button><button type="button" data-gw="again" style="flex:1;height:44px;border:1px solid #fff;border-radius:10px;background:transparent;color:#fff;font-weight:800">한 번 더 담기</button></div>');
      el.querySelector('[data-gw="go"]').onclick = function(){ put({t:st.t, step:'cart', at:st.at}); location.href = '/order/basket.html'; };
      el.querySelector('[data-gw="again"]').onclick = function(){ st.again = 1; fill(st); };
      return;
    }
    var bad = [];
    for (var k = 0; k < items.length; k += 10) {
      var part = items.slice(k, k + 10);
      try { await A.AppCommon.addCart('A0000', 'P', part.map(function(i){ return {product_no: i.product_no, variants_code: i.variants_code, quantity: i.quantity}; })); }
      catch(e) {
        for (var j = 0; j < part.length; j++) { // 묶음이 실패하면 하나씩 다시 담아 어떤 품목이 안 되는지 찾는다
          try { await A.AppCommon.addCart('A0000', 'P', [{product_no: part[j].product_no, variants_code: part[j].variants_code, quantity: part[j].quantity}]); }
          catch(e2) { bad.push(part[j].name); }
        }
      }
    }
    if (bad.length === items.length) { bar('장바구니에 담지 못했어요. 잠시 뒤 주문 모으기 링크에서 다시 눌러 주세요.', 'warn'); return; }
    try { await rpc('event_mall_mark', {p_token: st.t, p_step: 'cart', p_ref: null}); } catch(e) {}
    var miss = (d.missing || []).map(function(i){ return i.name; }).concat(bad);
    put({t: st.t, step: 'cart', at: st.at, miss: miss});
    location.href = '/order/basket.html';
  }

  function basketNote(st){
    var m = st.miss && st.miss.length ? '<br><span style="font-weight:500">자동으로 안 담긴 품목: ' + esc(st.miss.join(', ')) + ' (본사가 따로 챙겨요)</span>' : '';
    var el = bar('행사 "바로 주문" 수량을 담았어요. 확인하고 <b>주문하기</b>를 눌러 주세요.' + m + '<button type="button" data-gw="x" aria-label="안내 닫기" style="position:absolute;top:6px;right:8px;width:32px;height:32px;border:0;background:transparent;color:inherit;font-size:20px">×</button>', 'ok');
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
    if (st.step === 'new') { if (onLogin) { bar('로그인하면 행사 수량이 장바구니에 이어서 담겨요.'); return; } fill(st); return; }
    if (st.step === 'cart' && onBasket && !st.noted) { basketNote(st); st.noted = 1; put(st); }
  }
  window.__gwCartTest = {findTok: findTok, get: get, put: put, run: run};
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
})();
