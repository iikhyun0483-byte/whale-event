/* 고래맥주창고 본사 분석판 · POS 최신 자료 가져오기
   POS(키움포스·오케이포스) 화면에서 즐겨찾기 버튼을 누르면 실행된다.
   로그인된 본사 계정으로 지난달·이번 달 상품별 매출을 받아 분석판 창으로 넘긴다.
   비밀번호는 읽거나 저장하지 않는다. 서버 저장·검증은 분석판이 한다. */
(async () => {
  const APP = 'https://iikhyun0483-byte.github.io';
  const PAGE = APP + '/whale-event/hq-product-sales.html#sync';
  const sl = ms => new Promise(r => setTimeout(r, ms));
  const pad = n => String(n).padStart(2, '0');
  const now = new Date();
  const ym = d => d.getFullYear() + '-' + pad(d.getMonth() + 1);
  const cur = ym(now), prev = ym(new Date(now.getFullYear(), now.getMonth() - 1, 1));
  const today = cur + '-' + pad(now.getDate());
  const lastDay = m => new Date(+m.slice(0, 4), +m.slice(5), 0).getDate();
  const MONTHS = [prev, cur];

  // 진행 상황 표시
  const box = document.createElement('div');
  box.style.cssText = 'position:fixed;z-index:2147483647;right:16px;bottom:16px;width:340px;background:#fff;color:#15243b;border:2px solid #16233D;border-radius:10px;padding:14px 16px;font:14px/1.5 "Malgun Gothic",sans-serif;box-shadow:0 6px 24px rgba(0,0,0,.25)';
  box.innerHTML = '<b>고래 본사 분석판 · POS 자료 가져오기</b><div id="__wsl"></div>';
  document.body.appendChild(box);
  const log = (t, bad) => { const p = document.createElement('div'); p.textContent = t; if (bad) p.style.color = '#b23b2e'; box.querySelector('#__wsl').appendChild(p); };
  const done = () => { const b = document.createElement('button'); b.textContent = '닫기'; b.style.cssText = 'margin-top:8px;padding:4px 12px'; b.onclick = () => box.remove(); box.appendChild(b); };

  try {
    let payload;
    if (/kiwoompaypos\.co\.kr$/.test(location.hostname)) payload = { src: 'KIWOOM', items: await kiwoom() };
    else if (/okpos\.co\.kr$/.test(location.hostname)) payload = { src: 'OKPOS', items: await okpos() };
    else throw Error('키움포스 또는 오케이포스 화면에서 눌러 주세요');
    if (window.__wsDry) { window.__wsResult = payload; log('점검 모드: 분석판으로 보내지 않음'); done(); return; }
    await send(payload);
  } catch (e) { log('중단: ' + e.message, true); done(); }

  async function kiwoom() {
    log('키움포스: 상품별 매출 화면 여는 중…');
    const fr = document.createElement('iframe');
    fr.style.cssText = 'position:fixed;left:-9999px;top:0;width:1200px;height:900px';
    fr.src = '/views/PosSales/GoodsSalesList.aspx';
    document.body.appendChild(fr);
    await new Promise(r => fr.onload = r);
    const d = fr.contentDocument;
    const P = 'LayoutContent_MainContent_PageControlGoods_ucPopupStoreSearchClass_';
    if (!d.getElementById(P + 'btnPopup')) throw Error('키움포스 로그인이 풀렸습니다. 다시 로그인한 뒤 눌러 주세요');
    log('전체 매장 선택 중…');
    d.getElementById(P + 'btnPopup').click();
    let n = 0;
    for (let i = 0; i < 60; i++) { await sl(250); n = d.querySelectorAll('#' + P + 'divStoreList input[type=checkbox]').length; if (n > 1) break; }
    if (n < 2) throw Error('매장 목록을 불러오지 못했습니다');
    d.getElementById(P + 'popupStore').querySelector('#chkAllSelect').click();
    await sl(300);
    d.getElementById(P + 'btnSelect').click();
    await sl(500);
    const sel = d.getElementById(P + 'hdnSelected').value.split(',').filter(Boolean);
    if (sel.length < 2) throw Error('전체 매장 선택이 되지 않았습니다');
    log('매장 ' + sel.length + '곳 선택됨');
    const f = d.forms[0], B = 'ctl00$ctl00$LayoutContent$MainContent$PageControlGoods$';
    const out = [];
    for (const m of MONTHS) {
      const end = m === cur ? today : m + '-' + pad(lastDay(m));
      f.elements[B + 'ucDateRangeClass$txtStdt'].value = m + '-01';
      f.elements[B + 'ucDateRangeClass$txtEddt'].value = end;
      const fd = new FormData(f);
      for (const k of [...fd.keys()]) if (/\$btn|btnDummy/.test(k)) fd.delete(k);
      fd.set(B + 'ucGridExportClass$uc_btnExcel$popupExportReason$btnExportExcel', '파일 다운로드');
      fd.set('downloadToken', String(Date.now()));
      fd.set('__EVENTTARGET', '');
      const r = await fetch(f.action, { method: 'POST', body: fd, credentials: 'include' });
      const ct = r.headers.get('content-type') || '';
      if (!r.ok || !/spreadsheet/.test(ct)) throw Error(m + ' 엑셀을 받지 못했습니다 (' + r.status + ')');
      const buf = await r.arrayBuffer();
      out.push({ month: m, end, buf });
      log(m + ' (' + m + '-01 ~ ' + end + ') 받음');
    }
    fr.remove();
    return out;
  }

  async function okpos() {
    const H = top.frames.HistoryFrm || [...Array(top.frames.length).keys()].map(i => top.frames[i]).find(w => { try { return w.document.MainFrmPage } catch (e) { return false } });
    const base = H && H.document.MainFrmPage;
    if (!base) throw Error('오케이포스 본사 메인 화면에서 눌러 주세요 (로그인이 풀렸다면 다시 로그인)');
    log('오케이포스: 상품별월매출조회 화면 여는 중…');
    const name = '__wsyncO' + Date.now();
    const fr = document.createElement('iframe');
    fr.name = name;
    fr.style.cssText = 'position:fixed;left:-9999px;top:0;width:1200px;height:800px';
    document.body.appendChild(fr);
    const f = document.createElement('form');
    f.method = 'post'; f.action = '/sale/etc/prod_month010.jsp'; f.target = name;
    for (const e of base.elements) { if (!e.name) continue; const i = document.createElement('input'); i.type = 'hidden'; i.name = e.name; i.value = e.value; f.appendChild(i); }
    f.elements.pgm_id.value = '000691'; f.elements.pgm_nm.value = '상품별월매출조회';
    document.body.appendChild(f);
    const loaded = new Promise(r => fr.onload = r);
    f.submit(); await loaded; f.remove();
    let w;
    for (let i = 0; i < 40; i++) { await sl(250); w = fr.contentWindow; if (w.$ && w.document.form1) break; }
    const F = w.document.form1;
    if (!F || !F.month1) throw Error('상품별월매출조회 화면을 열지 못했습니다');
    if (F.ss_SHOP_NM && F.ss_SHOP_NM.value !== '전체') throw Error('매장선택이 전체가 아닙니다: ' + F.ss_SHOP_NM.value);
    const out = [];
    for (const m of MONTHS) {
      F.month1.value = m; F.ss_PAGE_SIZE.value = '50000'; F.S_METHOD.value = 'search';
      const r = await fetch('/ddd.htmlSheetAction', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8' }, body: w.$('#form1').serialize(), credentials: 'include' });
      const j = JSON.parse(await r.text());
      const D = j.Data || [];
      if (!j.Etc || +j.Etc.total_rows !== D.length) throw Error(m + ' 자료 일부만 받았습니다 (' + D.length + '/' + (j.Etc && j.Etc.total_rows) + ')');
      out.push({ month: m, end: m === cur ? today : null, shop: F.ss_SHOP_NM ? F.ss_SHOP_NM.value : '', rows: D.map(x => ({ c: x.PROD_CD, n: x.PROD_NM, l: x.LCLS_NM || '', m: x.MCLS_NM || '', q: x.MON_SUM_QTY, a: x.MON_SUM_AMT })) });
      log(m + ' 상품 ' + D.length + '개 받음');
    }
    fr.remove();
    return out;
  }

  async function send(payload) {
    let win = window.__wsw;
    if (!win || win.closed) win = window.open(PAGE, 'whale_hq');
    if (!win) throw Error('팝업이 막혔습니다. 주소창 오른쪽에서 팝업 허용 후 다시 눌러 주세요');
    log('분석판으로 보내는 중…');
    const ready = new Promise((res, rej) => {
      const t = setTimeout(() => rej(Error('분석판이 응답하지 않습니다')), 60000);
      addEventListener('message', function h(e) {
        if (e.origin !== APP || !e.data || e.data.type !== 'whale-ready') return;
        clearTimeout(t); removeEventListener('message', h); res();
      });
    });
    const ping = setInterval(() => { try { win.postMessage({ type: 'whale-ping' }, APP) } catch (e) {} }, 500);
    try { await ready } finally { clearInterval(ping) }
    const result = new Promise(res => addEventListener('message', function h(e) {
      if (e.origin !== APP || !e.data || e.data.type !== 'whale-sync-done') return;
      removeEventListener('message', h); res(e.data);
    }));
    win.postMessage({ type: 'whale-sync', payload }, APP);
    const r = await result;
    for (const t of r.lines || []) log(t, /실패|안 함/.test(t));
    log('완료 · 분석판 창에서 확인하세요');
    done();
  }
})();
