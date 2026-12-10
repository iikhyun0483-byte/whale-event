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
  let MONTHS = [prev, cur];
  if (/^20\d\d-\d\d$/.test(window.__wsFrom || '') && window.__wsFrom <= prev) { // 과거 전체 가져오기
    MONTHS = []; for (let d0 = new Date(+window.__wsFrom.slice(0, 4), +window.__wsFrom.slice(5) - 1, 1); ym(d0) <= cur; d0 = new Date(d0.getFullYear(), d0.getMonth() + 1, 1)) MONTHS.push(ym(d0));
  }
  window.__wsFrom = undefined;

  // 진행 상황 표시
  const box = document.createElement('div');
  box.style.cssText = 'position:fixed;z-index:2147483647;right:16px;bottom:16px;width:340px;background:#fff;color:#15243b;border:2px solid #16233D;border-radius:10px;padding:14px 16px;font:14px/1.5 "Malgun Gothic",sans-serif;box-shadow:0 6px 24px rgba(0,0,0,.25)';
  box.innerHTML = '<b>고래 본사 분석판 · POS 자료 가져오기</b><div id="__wsl"></div>';
  document.body.appendChild(box);
  const log = (t, bad) => { const p = document.createElement('div'); p.textContent = t; if (bad) p.style.color = '#b23b2e'; box.querySelector('#__wsl').appendChild(p); };
  const done = () => { const b = document.createElement('button'); b.textContent = '닫기'; b.style.cssText = 'margin-top:8px;padding:4px 12px'; b.onclick = () => box.remove(); box.appendChild(b); };

  const MODE = window.__wsMode === 'settle' ? 'settle' : 'sales';
  window.__wsMode = undefined; // 다음 버튼 누를 때 영향 없게
  const ORIG_PAGE = PAGE;
  try {
    if (!/kiwoompaypos\.co\.kr$|okpos\.co\.kr$/.test(location.hostname)) throw Error('키움포스 또는 오케이포스 화면에서 눌러 주세요');
    const isK = /kiwoompaypos/.test(location.hostname);
    if (MODE === 'settle') {
      log('정산 자료 가져오기 · ' + (isK ? '키움포스' : '오케이포스'));
      const conn = await connect(APP + '/whale-event/hq-settlement.html#sync');
      const payload = isK ? await kiwoomSettle(conn.jobs) : await okposSettle(conn.jobs);
      await deliver(conn.win, payload);
      return;
    }
    let payload;
    payload = isK ? { src: 'KIWOOM', items: await kiwoom() } : { src: 'OKPOS', items: await okpos() };
    if (window.__wsDry) { window.__wsResult = payload; log('점검 모드: 분석판으로 보내지 않음'); done(); return; }
    await send(payload);
  } catch (e) { log('중단: ' + e.message, true); done(); }

  function openPanel(page) { // 팝업이 막히면 POS 화면 안에 작은 창으로 연다
    let fr = document.getElementById('__wsApp');
    if (fr) fr.remove();
    fr = document.createElement('iframe'); fr.id = '__wsApp';
    fr.style.cssText = 'position:fixed;right:16px;top:16px;width:min(560px,92vw);height:min(460px,70vh);z-index:2147483646;border:2px solid #16233D;border-radius:10px;background:#fff';
    fr.src = page; document.body.appendChild(fr);
    return fr.contentWindow;
  }
  // ── 정산 모드: 매장별 월 매출 + 행사 대상 매장별 상품 실적 ──
  async function connect(page) {
    let win = window.__wsw;
    if (!win || win.closed) win = window.open(page, 'whale_settle');
    if (!win) win = openPanel(page);
    log('정산판과 연결 중…');
    const jobs = await new Promise((res, rej) => {
      const t = setTimeout(() => rej(Error('정산판이 응답하지 않습니다')), 60000);
      const ping = setInterval(() => { try { win.postMessage({ type: 'whale-ping', mode: 'settle' }, APP) } catch (e) {} }, 500);
      addEventListener('message', function h(e) {
        if (e.origin !== APP || !e.data || e.data.type !== 'whale-ready') return;
        clearTimeout(t); clearInterval(ping); removeEventListener('message', h); res(e.data.jobs || {});
      });
    });
    return { win, jobs };
  }
  async function deliver(win, payload) {
    if (window.__wsDry) { window.__wsResult = payload; log('점검 모드: 정산판으로 보내지 않음'); done(); return; }
    log('정산판으로 보내는 중…');
    const result = new Promise(res => addEventListener('message', function h(e) {
      if (e.origin !== APP || !e.data || e.data.type !== 'whale-sync-done') return;
      removeEventListener('message', h); res(e.data);
    }));
    win.postMessage({ type: 'whale-settle', payload }, APP);
    const r = await result;
    for (const t of r.lines || []) log(t, /실패|안 함|오류/.test(t));
    log('완료 · 정산판 창에서 확인하세요');
    done();
  }
  function clamp(a, b) { return a < b ? a : b; }
  async function kiwoomFrame(path) {
    const fr = document.createElement('iframe');
    fr.style.cssText = 'position:fixed;left:-9999px;top:0;width:1200px;height:900px';
    fr.src = path; document.body.appendChild(fr);
    await new Promise(r => fr.onload = r);
    return fr;
  }
  async function kiwoomPickAll(d, P) {
    if (!d.getElementById(P + 'btnPopup')) throw Error('키움포스 로그인이 풀렸습니다. 다시 로그인한 뒤 눌러 주세요');
    d.getElementById(P + 'btnPopup').click();
    let n = 0;
    for (let i = 0; i < 60; i++) { await sl(250); n = d.querySelectorAll('#' + P + 'divStoreList input[type=checkbox]').length; if (n > 1) break; }
    if (n < 2) throw Error('매장 목록을 불러오지 못했습니다');
    d.getElementById(P + 'popupStore').querySelector('#chkAllSelect').click(); await sl(300);
    d.getElementById(P + 'btnSelect').click(); await sl(500);
    return d.getElementById(P + 'hdnSelected').value.split(',').filter(Boolean);
  }
  async function kiwoomExport(f, btn) {
    const fd = new FormData(f);
    for (const k of [...fd.keys()]) if (/\$btn|btnDummy/.test(k)) fd.delete(k);
    fd.set(btn, '파일 다운로드'); fd.set('downloadToken', String(Date.now())); fd.set('__EVENTTARGET', '');
    const r = await fetch(f.action, { method: 'POST', body: fd, credentials: 'include' });
    if (!r.ok || !/spreadsheet/.test(r.headers.get('content-type') || '')) throw Error('엑셀을 받지 못했습니다 (' + r.status + ')');
    return r.arrayBuffer();
  }
  async function kiwoomSettle(jobs) {
    const out = { src: 'KIWOOM', stores: [], events: [] };
    log('키움포스: 매장별 매출 받는 중…');
    let fr = await kiwoomFrame('/views/PosSales/StoreSaleList.aspx');
    let d = fr.contentDocument, f = d.forms[0], B = 'ctl00$ctl00$LayoutContent$MainContent$ctl00$';
    const all = await kiwoomPickAll(d, 'LayoutContent_MainContent_ctl00_ucPopupStoreSearchDay_');
    for (const m of (jobs.months || MONTHS)) {
      const end = m === cur ? today : m + '-' + pad(lastDay(m));
      f.elements[B + 'ucDateRangeDay$txtStdt'].value = m + '-01';
      f.elements[B + 'ucDateRangeDay$txtEddt'].value = end;
      out.stores.push({ month: m, end, buf: await kiwoomExport(f, B + 'ucGridExportDay$uc_btnExcel$popupExportReason$btnExportExcel') });
      log(m + ' 매장별 매출 받음');
    }
    fr.remove();
    out.hourly = [];
    try {
      fr = await kiwoomFrame('/views/PosSales/TermSaleList.aspx');
      d = fr.contentDocument; f = d.forms[0]; B = 'ctl00$ctl00$LayoutContent$MainContent$ctl00$';
      for (const m of (jobs.months || MONTHS)) {
        const end = m === cur ? today : m + '-' + pad(lastDay(m));
        f.elements[B + 'ucPopupStoreSearchTime$hdnSelected'].value = all.join(',');
        f.elements[B + 'ucDateRangeTime$txtStdt'].value = m + '-01';
        f.elements[B + 'ucDateRangeTime$txtEddt'].value = end;
        out.hourly.push({ month: m, end, buf: await kiwoomExport(f, B + 'ucGridExportTime$uc_btnExcel$popupExportReason$btnExportExcel') });
        log(m + ' 시간대별 매출 받음');
      }
      fr.remove();
    } catch (e) { log('시간대별 매출 못 받음: ' + e.message, true); }
    const evs = (jobs.events || []).filter(e => (e.stores && e.stores.KIWOOM || []).length);
    if (evs.length) {
      fr = await kiwoomFrame('/views/PosSales/GoodsSalesList.aspx');
      d = fr.contentDocument; f = d.forms[0]; B = 'ctl00$ctl00$LayoutContent$MainContent$PageControlGoods$';
      if (!f.elements[B + 'ucPopupStoreSearchClass$hdnSelected']) throw Error('상품별 매출 화면을 열지 못했습니다');
      for (const e of evs) {
        const to = clamp(e.d_to, today), list = e.stores.KIWOOM.filter(c => all.includes(c));
        log('행사 #' + e.id + ' ' + e.name + ': 매장 ' + list.length + '곳 상품 실적 받는 중…');
        const files = [];
        for (const c of list) {
          f.elements[B + 'ucPopupStoreSearchClass$hdnSelected'].value = c;
          f.elements[B + 'ucDateRangeClass$txtStdt'].value = e.d_from;
          f.elements[B + 'ucDateRangeClass$txtEddt'].value = to;
          files.push({ code: c, buf: await kiwoomExport(f, B + 'ucGridExportClass$uc_btnExcel$popupExportReason$btnExportExcel') });
        }
        out.events.push({ id: e.id, from: e.d_from, to, files });
        log('행사 #' + e.id + ' 받음 (' + files.length + '곳)');
      }
      fr.remove();
    }
    return out;
  }
  async function okposFrame(action, pgm, nm) {
    const H = top.frames.HistoryFrm || [...Array(top.frames.length).keys()].map(i => top.frames[i]).find(w => { try { return w.document.MainFrmPage } catch (e) { return false } });
    const base = H && H.document.MainFrmPage;
    if (!base) throw Error('오케이포스 본사 메인 화면에서 눌러 주세요 (로그인이 풀렸다면 다시 로그인)');
    const name = '__wsO' + Date.now() + Math.random().toString(36).slice(2);
    const fr = document.createElement('iframe'); fr.name = name;
    fr.style.cssText = 'position:fixed;left:-9999px;top:0;width:1200px;height:800px';
    document.body.appendChild(fr);
    const f = document.createElement('form'); f.method = 'post'; f.action = action; f.target = name;
    for (const e of base.elements) { if (!e.name) continue; const i = document.createElement('input'); i.type = 'hidden'; i.name = e.name; i.value = e.value; f.appendChild(i); }
    if (pgm === '000000') { const mm = H.document.documentElement.outerHTML.match(new RegExp("\\[4\\] = '(\\d+)';\\s*menu_arr\\[\\d+\\]\\[5\\] = '" + nm + "'")); if (mm) pgm = mm[1]; }
    f.elements.pgm_id.value = pgm; f.elements.pgm_nm.value = nm;
    document.body.appendChild(f);
    const loaded = new Promise(r => fr.onload = r); f.submit(); await loaded; f.remove();
    return fr;
  }
  async function okposQuery(w) {
    const r = await fetch('/ddd.htmlSheetAction', { method: 'POST', headers: { 'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8' }, body: w.$('#form1').serialize(), credentials: 'include' });
    return JSON.parse(await r.text());
  }
  async function okposSettle(jobs) {
    const out = { src: 'OKPOS', stores: [], events: [] };
    log('오케이포스: 매장별 매출 받는 중…');
    let fr = await okposFrame('/sale/shopsale/shopsale010.jsp', '000203', '매장별매출분석');
    let w;
    for (let i = 0; i < 40; i++) { await sl(250); try { w = fr.contentWindow.frames[0]; if (w && w.$ && w.document.form1 && w.document.form1.date1_1) break; } catch (e) {} }
    if (!w || !w.document.form1) throw Error('매장별매출분석 화면을 열지 못했습니다');
    let F = w.document.form1;
    for (const m of (jobs.months || MONTHS)) {
      const end = m === cur ? today : m + '-' + pad(lastDay(m));
      let D = [], j = {};
      for (let t = 0; t < 3 && !D.length; t++) { // 화면을 막 연 직후 첫 조회가 비어 오는 경우가 있어 다시 조회
        if (t) await sl(1200);
        F.date1_1.value = m + '-01'; F.date1_2.value = end; F.ss_SEL_CNT.value = '500'; F.S_METHOD.value = 'search';
        j = await okposQuery(w); D = j.Data || [];
      }
      out.stores.push({ month: m, end, rows: D.map(x => [x.SHOP_CD, x.SHOP_NM, +x.TOT_SALE_AMT || 0, +x.TOT_DC_AMT || 0, +x.DCM_SALE_AMT || 0]), total: D.length ? +D[0].SUM_SALE_AMT : 0 });
      log(m + ' 매장 ' + D.length + '곳 받음');
    }
    fr.remove();
    out.gender = [];
    try {
      fr = await okposFrame('/sale/etc/custnum010.jsp', '000000', '객수매출현황');
      let g;
      for (let i = 0; i < 40; i++) { await sl(250); try { g = fr.contentWindow.frames[0]; if (g && g.$ && g.document.form1 && g.document.form1.SHEETSEQ) break; } catch (e) {} }
      const G = g.document.form1;
      for (const m of (jobs.months || MONTHS)) {
        G.date1_1.value = m + '-01'; G.date1_2.value = m === cur ? today : m + '-' + pad(lastDay(m)); G.S_METHOD.value = 'search'; G.SHEETSEQ.value = '1';
        let j = {};
        for (let t = 0; t < 3; t++) { if (t) await sl(1200); j = await okposQuery(g); if ((j.Data || []).length) break; }
        out.gender.push({ month: m, rows: (j.Data || []).filter(x => x.COM_CD_NM).map(x => [x.COM_CD_NM, +x.FD_GST_CNT || 0, +x.DCM_SALE_AMT || 0]) });
      }
      fr.remove();
      log('객층(성별) 자료 받음');
    } catch (e) { log('객층 자료 못 받음: ' + e.message, true); }
    const evs = (jobs.events || []).filter(e => (e.stores && e.stores.OKPOS || []).length);
    if (evs.length) {
      fr = await okposFrame('/sale/etc/prod_month010.jsp', '000691', '상품별월매출조회');
      for (let i = 0; i < 40; i++) { await sl(250); w = fr.contentWindow; if (w.$ && w.document.form1 && w.document.form1.month1) break; }
      F = w.document.form1;
      for (const e of evs) {
        const to = clamp(e.d_to, today);
        const months = []; for (let d0 = new Date(e.d_from.slice(0, 7) + '-01'); ym(d0) <= to.slice(0, 7); d0 = new Date(d0.getFullYear(), d0.getMonth() + 1, 1)) months.push(ym(d0));
        log('행사 #' + e.id + ' ' + e.name + ': 매장 ' + e.stores.OKPOS.length + '곳 상품 실적 받는 중…');
        const rows = [];
        for (const c of e.stores.OKPOS) for (const m of months) {
          F.month1.value = m; F.ss_PAGE_SIZE.value = '50000'; F.S_METHOD.value = 'search'; F.ss_SHOP_CD.value = c; F.ss_SHOP_NM.value = c;
          const j = await okposQuery(w), D = j.Data || [];
          if (j.Etc && +j.Etc.total_rows !== D.length) throw Error('오케이포스 ' + c + ' ' + m + ' 자료 일부만 받았습니다');
          for (const x of D) {
            let q = 0, a = 0;
            for (let dd = 1; dd <= 31; dd++) { const day = m + '-' + pad(dd); if (day < e.d_from || day > to) continue; q += +(x['DATE_' + pad(dd) + '_QTY'] || 0); a += +(x['DATE_' + pad(dd) + '_AMT'] || 0); }
            if (q || a) rows.push({ store: c, c: x.PROD_CD, n: x.PROD_NM, l: x.LCLS_NM || '', m: x.MCLS_NM || '', q, a });
          }
        }
        F.ss_SHOP_CD.value = ''; F.ss_SHOP_NM.value = '전체';
        out.events.push({ id: e.id, from: e.d_from, to, rows });
        log('행사 #' + e.id + ' 받음 (' + rows.length + '행)');
      }
      fr.remove();
    }
    return out;
  }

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
    if (!win) win = openPanel(PAGE);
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
