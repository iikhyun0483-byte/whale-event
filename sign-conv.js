/* 고래 전자계약 — 어떤 형식의 계약서든 쪽 그림(JPEG)으로 바꾼다 (2026-12-15)
   PDF·워드(docx)·한글(hwp·hwpx)·엑셀(xlsx·xls·csv)·사진(jpg·png·webp·gif·bmp)·글(txt)
   서명자는 이 쪽 그림을 보고 서명한다. 원본 파일도 그대로 함께 보관한다(봉인 때 서버가 둘 다 해시를 계산).
   window.signConvert(file, onProgress) → Promise<{pages:[Blob], how:string, warn:string}> */
(function () {
  const W = 1240, A4 = 1754, Q = 0.86, MAXP = 150; // A4 150dpi 폭
  const CDN = 'https://cdn.jsdelivr.net/npm/';
  const BASE = (document.currentScript && document.currentScript.src || location.href).replace(/[^/]*$/, '');
  const loaded = {};
  function js(src) {
    if (loaded[src]) return loaded[src];
    return (loaded[src] = new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = () => { delete loaded[src]; no(Error('필요한 도구를 못 불러왔어요. 인터넷 연결을 확인해 주세요')); }; document.head.appendChild(s); }));
  }
  const blobOf = (c) => new Promise((ok, no) => c.toBlob((b) => (b ? ok(b) : no(Error('그림을 못 만들었어요'))), 'image/jpeg', Q));
  function fit(src, w, h) { // 폭을 W 로 맞춘 흰 바탕 캔버스
    const s = W / w, c = document.createElement('canvas'); c.width = W; c.height = Math.max(1, Math.round(h * s));
    const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(src, 0, 0, c.width, c.height); return c;
  }
  function slice(c) { // 아주 긴 그림은 A4 높이로 나눈다
    if (c.height <= A4 * 1.15) return [c];
    const out = [];
    for (let y = 0; y < c.height && out.length < MAXP; y += A4) {
      const h = Math.min(A4, c.height - y), p = document.createElement('canvas'); p.width = W; p.height = A4;
      const x = p.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, W, A4); x.drawImage(c, 0, y, W, h, 0, 0, W, h); out.push(p);
    }
    return out;
  }
  function stage() { // 화면 밖 작업대 (A4 폭 794px = 96dpi)
    const d = document.createElement('div');
    d.style.cssText = 'position:fixed;left:-10000px;top:0;width:794px;background:#fff;color:#111;font-family:"Malgun Gothic","Apple SD Gothic Neo",sans-serif;z-index:-1';
    document.body.appendChild(d); return d;
  }
  async function shot(el) {
    await js(CDN + 'html2canvas@1.4.1/dist/html2canvas.min.js');
    const c = await window.html2canvas(el, { scale: W / Math.max(1, el.offsetWidth), backgroundColor: '#fff', useCORS: true, logging: false });
    return c;
  }
  // 문단 단위로 A4 쪽을 나눠 HTML 을 그림으로 (글이 쪽 경계에서 잘리지 않게)
  async function htmlPages(blocks, prog, css) {
    const st = stage(), pages = [];
    try {
      const pad = 64, inner = 1123 - pad * 2; // 794x1123 A4
      let page = null, body = null;
      const fresh = () => { page = document.createElement('div'); page.style.cssText = `width:794px;height:1123px;padding:${pad}px;box-sizing:border-box;overflow:hidden;background:#fff;font-size:14px;line-height:1.7;word-break:keep-all;${css || ''}`; body = document.createElement('div'); page.appendChild(body); st.appendChild(page); pages.push(page); };
      fresh();
      for (const b of blocks) {
        body.appendChild(b);
        if (body.offsetHeight > inner && body.childNodes.length > 1) { body.removeChild(b); fresh(); body.appendChild(b); }
        if (pages.length > MAXP) break;
      }
      const out = [];
      for (let i = 0; i < pages.length && i < MAXP; i++) { prog && prog(i + 1, pages.length); out.push(await blobOf(await shot(pages[i]))); }
      return out;
    } finally { st.remove(); }
  }
  const para = (t, tag) => { const p = document.createElement(tag || 'p'); p.style.margin = '0 0 6px'; p.style.whiteSpace = 'pre-wrap'; p.textContent = t; return p; };

  async function pdf(f, prog) {
    await js(CDN + 'pdfjs-dist@3.11.174/build/pdf.min.js');
    window.pdfjsLib.GlobalWorkerOptions.workerSrc = CDN + 'pdfjs-dist@3.11.174/build/pdf.worker.min.js';
    const d = await window.pdfjsLib.getDocument({ data: await f.arrayBuffer() }).promise;
    const n = Math.min(d.numPages, MAXP), out = [];
    for (let i = 1; i <= n; i++) {
      prog && prog(i, n);
      const p = await d.getPage(i), v0 = p.getViewport({ scale: 1 }), v = p.getViewport({ scale: W / v0.width });
      const c = document.createElement('canvas'); c.width = Math.round(v.width); c.height = Math.round(v.height);
      const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height);
      await p.render({ canvasContext: x, viewport: v }).promise; out.push(await blobOf(c));
    }
    return { pages: out, how: 'PDF ' + d.numPages + '쪽', warn: d.numPages > MAXP ? `앞 ${MAXP}쪽만 넣었어요` : '' };
  }
  async function image(f) {
    let bmp;
    try { bmp = await createImageBitmap(f); } catch (e) { throw Error('이 사진 형식은 열 수 없어요. JPG나 PNG로 바꿔서 올려 주세요'); }
    return { pages: (await Promise.all(slice(fit(bmp, bmp.width, bmp.height)).map(blobOf))), how: '사진', warn: '' };
  }
  async function docx(f, prog) {
    await js(CDN + 'jszip@3.10.1/dist/jszip.min.js');
    await js(CDN + 'docx-preview@0.3.6/dist/docx-preview.min.js');
    const st = stage(); st.style.width = 'auto';
    try {
      await window.docx.renderAsync(await f.arrayBuffer(), st, null, { inWrapper: false, breakPages: true, ignoreLastRenderedPageBreak: false, experimental: true, useBase64URL: true, renderHeaders: true, renderFooters: true });
      await new Promise((r) => setTimeout(r, 120));
      const secs = [...st.querySelectorAll('section.docx')].filter((s) => s.offsetHeight > 0);
      if (!secs.length) throw Error('워드 파일 안에 내용이 없어요');
      const out = [];
      for (let i = 0; i < secs.length && i < MAXP; i++) { prog && prog(i + 1, secs.length); const c = await shot(secs[i]); for (const p of slice(fit(c, c.width, c.height))) out.push(await blobOf(p)); }
      return { pages: out.slice(0, MAXP), how: '워드 ' + out.length + '쪽', warn: '' };
    } finally { st.remove(); }
  }
  async function hwp(f, prog) {
    await js(BASE + 'vendor/hwp.min.js?v=3');
    const st = stage(); st.style.width = 'auto';
    try {
      try { new window.HWPJS.Viewer(st, new Uint8Array(await f.arrayBuffer()), { type: 'array' }); } catch (e) { throw Error('한글 파일을 못 읽었어요. 한글에서 "PDF로 저장"한 뒤 올려 주세요'); }
      st.querySelectorAll('.hwpjs-header,.hwpjs-header-control').forEach((e) => e.remove());
      const pages = [...st.querySelectorAll('div[data-page-number]')].filter((d) => d.style.pageBreakAfter === 'always');
      if (!pages.length) throw Error('한글 파일 안에 쪽이 없어요. 한글에서 "PDF로 저장"한 뒤 올려 주세요');
      pages.forEach((p) => (p.style.boxShadow = 'none'));
      const out = [];
      for (let i = 0; i < pages.length && i < MAXP; i++) { prog && prog(i + 1, pages.length); const c = await shot(pages[i]); out.push(await blobOf(fit(c, c.width, c.height))); }
      return { pages: out, how: '한글 ' + out.length + '쪽', warn: '한글 파일은 표·글꼴 모양이 원본과 조금 다를 수 있어요. 모양이 중요하면 한글에서 "PDF로 저장"해 올려 주세요' };
    } finally { st.remove(); }
  }
  async function hwpx(f, prog) {
    await js(CDN + 'jszip@3.10.1/dist/jszip.min.js');
    const z = await window.JSZip.loadAsync(await f.arrayBuffer());
    const names = Object.keys(z.files).filter((n) => /^Contents\/section\d+\.xml$/i.test(n)).sort((a, b) => parseInt(a.replace(/\D/g, '')) - parseInt(b.replace(/\D/g, '')));
    if (!names.length) throw Error('한글(hwpx) 파일 안에 내용이 없어요');
    const blocks = [];
    for (const n of names) {
      const x = new DOMParser().parseFromString(await z.file(n).async('string'), 'application/xml');
      const ps = [...x.getElementsByTagName('*')].filter((e) => e.localName === 'p' && !(e.parentElement && e.parentElement.closest && false));
      for (const p of ps) {
        if ([...p.getElementsByTagName('*')].some((e) => e.localName === 'p')) continue; // 표 안 문단은 안쪽 것만
        const t = [...p.getElementsByTagName('*')].filter((e) => e.localName === 't').map((e) => e.textContent).join('');
        blocks.push(para(t || ' '));
      }
    }
    const pages = await htmlPages(blocks, prog);
    return { pages, how: '한글(hwpx) ' + pages.length + '쪽', warn: '한글(hwpx)은 글자만 옮겨요. 표·도장 모양이 중요하면 한글에서 "PDF로 저장"해 올려 주세요' };
  }
  async function sheet(f, prog) {
    await js(CDN + 'xlsx@0.18.5/dist/xlsx.full.min.js');
    const wb = window.XLSX.read(await f.arrayBuffer(), { type: 'array' });
    const blocks = [];
    for (const n of wb.SheetNames) {
      const h = document.createElement('div'); h.innerHTML = window.XLSX.utils.sheet_to_html(wb.Sheets[n], { header: '', footer: '' });
      const t = h.querySelector('table'); if (!t) continue;
      t.style.cssText = 'border-collapse:collapse;font-size:12px;width:100%;table-layout:fixed'; t.querySelectorAll('td,th').forEach((c) => (c.style.cssText = 'border:1px solid #999;padding:3px 5px;vertical-align:top;overflow:hidden;word-break:break-all'));
      if (wb.SheetNames.length > 1) blocks.push(para('[' + n + ']', 'h3'));
      // 표는 줄 단위로 쪽을 나눌 수 있게 줄마다 작은 표로
      const rows = [...t.rows];
      for (const r of rows) { const tt = t.cloneNode(false); const tb = document.createElement('tbody'); tb.appendChild(r.cloneNode(true)); tt.appendChild(tb); tt.style.marginTop = '-1px'; blocks.push(tt); }
    }
    if (!blocks.length) throw Error('엑셀 파일 안에 내용이 없어요');
    const pages = await htmlPages(blocks, prog);
    return { pages, how: '엑셀 ' + pages.length + '쪽', warn: '' };
  }
  async function text(f, prog) {
    const t = await f.text();
    const pages = await htmlPages(t.split(/\r?\n/).map((l) => para(l || ' ')), prog);
    return { pages, how: '글 ' + pages.length + '쪽', warn: '' };
  }


  // 양식(거래 조건 확인서)·특약을 A4 쪽으로: spec = {title, sub, rows:[[이름,값]], sections:[{h,text}], foot}
  window.signFormPages = async function (spec, prog) {
    const B = [], el = (tag, css, txt) => { const e = document.createElement(tag); if (css) e.style.cssText = css; if (txt != null) e.textContent = txt; return e; };
    if (spec.title) B.push(el('h1', 'font-size:24px;text-align:center;margin:0 0 6px;letter-spacing:2px', spec.title));
    if (spec.sub) B.push(el('p', 'text-align:center;color:#444;margin:0 0 18px;font-size:13px', spec.sub));
    if (spec.rows && spec.rows.length) {
      for (const [k, v, fk] of spec.rows) { // 줄마다 작은 표 → 쪽 경계에서 줄 단위로 나뉜다. fk 가 있으면 그 칸 자리를 marks 로 돌려준다(서명자 입력란 자동 배치)
        const t = el('table', 'width:100%;border-collapse:collapse;table-layout:fixed;margin-top:-1px'), tr = document.createElement('tr');
        const th = el('th', 'width:26%;border:1px solid #333;background:#f2f2f2;padding:8px 10px;text-align:left;vertical-align:top;font-size:14px', k);
        const td = el('td', 'border:1px solid #333;padding:8px 10px;white-space:pre-wrap;vertical-align:top;font-size:14px', v || ' ');
        if (fk) { td.dataset.field = fk; td.style.height = '44px'; }
        tr.append(th, td); t.appendChild(tr); B.push(t);
      }
      B.push(el('div', 'height:14px'));
    }
    for (const s of spec.sections || []) {
      if (!s.text || !String(s.text).trim()) continue;
      B.push(el('h2', 'font-size:17px;margin:14px 0 6px;padding-bottom:4px;border-bottom:2px solid #111', s.h));
      for (const line of String(s.text).split(/\r?\n/)) B.push(para(line || ' '));
    }
    if (spec.foot) { B.push(el('div', 'height:18px')); for (const line of String(spec.foot).split(/\n/)) B.push(el('p', 'margin:0 0 4px;font-size:13px;color:#333', line)); }
    if (spec.signBox && spec.signBox.length) { // 서명 자리: 이름 줄 (칸 자동 배치가 이 자리에 놓인다)
      B.push(el('div', 'height:16px'));
      for (const n of spec.signBox) { const d = el('div', 'display:flex;align-items:flex-end;gap:12px;margin:0 0 22px;font-size:14px;page-break-inside:avoid'); d.dataset.sign = n; d.append(el('span', 'min-width:170px', n), el('span', 'flex:1;border-bottom:1px solid #333;height:64px', ''), el('span', 'width:130px;border-bottom:1px solid #333;height:64px', '')); B.push(d); }
    }
    return htmlPagesWithMarks(B, prog);
  };
  // 서명 자리(data-sign)의 위치를 쪽 대비 비율로 같이 돌려준다 → 칸 자동 배치
  async function htmlPagesWithMarks(blocks, prog) {
    const st = stage(), pages = [], marks = [];
    try {
      const pad = 64, inner = 1123 - pad * 2;
      let page = null, body = null;
      const fresh = () => { page = document.createElement('div'); page.style.cssText = `width:794px;height:1123px;padding:${pad}px;box-sizing:border-box;overflow:hidden;background:#fff;font-size:14px;line-height:1.7;word-break:keep-all;position:relative`; body = document.createElement('div'); page.appendChild(body); st.appendChild(page); pages.push(page); };
      fresh();
      for (const b of blocks) { body.appendChild(b); if (body.offsetHeight > inner && body.childNodes.length > 1) { body.removeChild(b); fresh(); body.appendChild(b); } if (pages.length > MAXP) break; }
      pages.forEach((pg, i) => pg.querySelectorAll('[data-sign]').forEach((d) => { const r = d.getBoundingClientRect(), R = pg.getBoundingClientRect(), a = d.children[1].getBoundingClientRect(), c = d.children[2].getBoundingClientRect();
        marks.push({ name: d.dataset.sign, page: i, sign: { x: (a.left - R.left) / 794, y: (a.top - R.top) / 1123, w: a.width / 794, h: a.height / 1123 }, date: { x: (c.left - R.left) / 794, y: (c.top - R.top + 30) / 1123, w: c.width / 794, h: (c.height - 32) / 1123 } }); }));
      pages.forEach((pg, i) => pg.querySelectorAll('[data-field]').forEach((d) => { const r = d.getBoundingClientRect(), R = pg.getBoundingClientRect();
        marks.push({ field: d.dataset.field, page: i, rect: { x: (r.left - R.left + 6) / 794, y: (r.top - R.top + 8) / 1123, w: (r.width - 12) / 794, h: (r.height - 16) / 1123 } }); }));
      const out = [];
      for (let i = 0; i < pages.length && i < MAXP; i++) { prog && prog(i + 1, pages.length); out.push(await blobOf(await shot(pages[i]))); }
      return { pages: out, marks };
    } finally { st.remove(); }
  }
  window.signConvert = async function (f, prog) {
    const name = (f.name || '').toLowerCase(), ext = (name.match(/\.([a-z0-9]+)$/) || [, ''])[1];
    if (f.size > 50 * 1024 * 1024) throw Error('파일이 50MB보다 커요');
    let r;
    if (ext === 'pdf' || f.type === 'application/pdf') r = await pdf(f, prog);
    else if (/^(jpe?g|png|webp|gif|bmp|heic|heif)$/.test(ext) || /^image\//.test(f.type)) r = await image(f);
    else if (ext === 'docx') r = await docx(f, prog);
    else if (ext === 'hwp') r = await hwp(f, prog);
    else if (ext === 'hwpx') r = await hwpx(f, prog);
    else if (/^(xlsx|xls|csv)$/.test(ext)) r = await sheet(f, prog);
    else if (/^(txt|md)$/.test(ext)) r = await text(f, prog);
    else if (/^(doc|ppt|pptx|odt|rtf|pages|key|numbers)$/.test(ext)) throw Error(`.${ext} 파일은 바로 못 읽어요. 그 프로그램에서 "PDF로 저장"한 뒤 올려 주세요`);
    else throw Error('이 파일 형식은 못 읽어요. PDF·워드·한글·엑셀·사진으로 올려 주세요');
    if (!r.pages.length) throw Error('파일에서 쪽을 하나도 못 만들었어요');
    return r;
  };
  window.signSha = async function (blob) { const h = await crypto.subtle.digest('SHA-256', await blob.arrayBuffer()); return [...new Uint8Array(h)].map((x) => x.toString(16).padStart(2, '0')).join(''); };
})();
