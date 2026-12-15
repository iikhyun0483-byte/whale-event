/* 고래싸인 — 완료 문서 PDF 내보내기 (2026-12-15)
   서명·도장·날짜·입력값을 쪽 그림 위에 박아 넣은 완료 문서 + 감사 추적 인증서를 한 PDF로 만든다.
   window.signExportPDF({doc, events, chain_ok, pages:[{src|url}]}, {name}) → Promise<Blob> (그리고 내려받기)
   window.signBurnPage(doc, pageIndex, imgSrc) → Promise<canvas> (칸을 박아 넣은 쪽) */
(function () {
  const CDN = 'https://cdn.jsdelivr.net/npm/';
  const loaded = {};
  const js = (src) => loaded[src] || (loaded[src] = new Promise((ok, no) => { const s = document.createElement('script'); s.src = src; s.onload = ok; s.onerror = () => { delete loaded[src]; no(Error('PDF 도구를 못 불러왔어요. 인터넷 연결을 확인해 주세요')); }; document.head.appendChild(s); }));
  const img = (src) => new Promise((ok, no) => { const i = new Image(); i.crossOrigin = 'anonymous'; i.onload = () => ok(i); i.onerror = () => no(Error('그림을 못 읽었어요')); i.src = src; });
  const FONT = '"Malgun Gothic","Apple SD Gothic Neo","Noto Sans KR",sans-serif';

  window.signBurnPage = async function (d, page, src) {
    const im = await img(src), c = document.createElement('canvas'); c.width = im.naturalWidth; c.height = im.naturalHeight;
    const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0);
    const F = (window.signFields ? window.signFields(d) : []).filter((f) => f.page === page), P = d.parties || [];
    for (const f of F) {
      const who = P.find((p) => p.ord === f.party), X = f.x * c.width, Y = f.y * c.height, W = f.w * c.width, H = f.h * c.height;
      const vals = (who && who.vals) || {};
      const sealSrc = f.party === 0 && f.type === 'stamp' ? (d.seals || {})[String(f.val || '').slice(5)] : '';
      if (sealSrc || ((f.type === 'sign' || f.type === 'stamp') && who && who.sign_img)) {
        const s = await img(sealSrc || who.sign_img), k = Math.min(W / s.naturalWidth, H / s.naturalHeight), w = s.naturalWidth * k, h = s.naturalHeight * k;
        x.drawImage(s, X + (W - w) / 2, Y + (H - h) / 2, w, h); continue;
      }
      let t = '';
      if (f.party === 0 && f.type === 'stamp') continue;
      if (f.party === 0) t = f.type === 'check' ? '✔' : String(f.val || '');
      else if (f.type === 'date' || f.type === 'text') t = String(vals[f.id] || '');
      else if (f.type === 'check') t = vals[f.id] === true ? '✔' : '';
      if (!t) continue;
      let fs = Math.max(8, H * 0.72); x.font = `${fs}px ${FONT}`;
      while (x.measureText(t).width > W && fs > 7) { fs -= 1; x.font = `${fs}px ${FONT}`; }
      x.fillStyle = '#111'; x.textBaseline = 'middle'; x.textAlign = 'center'; x.fillText(t, X + W / 2, Y + H / 2, W);
    }
    return c;
  };

  window.signExportPDF = async function (X, opt) {
    opt = opt || {};
    await js(CDN + 'jspdf@2.5.1/dist/jspdf.umd.min.js');
    await js(CDN + 'html2canvas@1.4.1/dist/html2canvas.min.js');
    const { jsPDF } = window.jspdf, d = X.doc || {};
    const pdf = new jsPDF({ unit: 'pt', format: 'a4', compress: true }), PW = 595.28, PH = 841.89;
    pdf.setProperties({ title: (d.title || '고래싸인 문서') + ' - 완료 문서', subject: '고래싸인 완료 문서와 감사 추적 인증서', creator: '고래싸인 (주식회사 고래맥주창고)', keywords: 'GW-SIGN-' + d.id + ' ' + (d.final_hash || d.doc_hash || '') });
    let first = true;
    const put = (canvas) => { const r = canvas.height / canvas.width; let w = PW, h = PW * r; if (h > PH) { h = PH; w = PH / r; } if (!first) pdf.addPage(); first = false; pdf.addImage(canvas.toDataURL('image/jpeg', 0.9), 'JPEG', (PW - w) / 2, (PH - h) / 2, w, h, undefined, 'FAST'); };
    const pages = X.pages || [];
    for (let i = 0; i < pages.length; i++) { opt.prog && opt.prog(`문서 ${i + 1}/${pages.length}쪽`); put(await window.signBurnPage(d, i, pages[i].src || pages[i].url)); }
    // 감사 추적 인증서 (쪽 그림은 빼고)
    opt.prog && opt.prog('감사 추적 인증서');
    const st = document.createElement('div'); st.style.cssText = 'position:fixed;left:-10000px;top:0;width:794px;background:#fff;padding:40px;box-sizing:border-box;z-index:-1';
    st.innerHTML = `<style>${window.signCertCSS}</style>` + window.signCertHTML({ doc: d, events: X.events, chain_ok: X.chain_ok, pages: [] });
    document.body.appendChild(st);
    try {
      const cv = await window.html2canvas(st, { scale: 2, backgroundColor: '#fff', useCORS: true, logging: false });
      const sliceH = Math.round(cv.width * (PH / PW));
      for (let y = 0; y < cv.height; y += sliceH) {
        const h = Math.min(sliceH, cv.height - y), p = document.createElement('canvas'); p.width = cv.width; p.height = sliceH;
        const g = p.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, p.width, p.height); g.drawImage(cv, 0, y, cv.width, h, 0, 0, cv.width, h); put(p);
      }
    } finally { st.remove(); }
    const blob = pdf.output('blob');
    if (opt.download !== false) {
      const name = (opt.name || `${d.title || '고래싸인'}_완료`).replace(/[\\/:*?"<>|]/g, ' ').slice(0, 80) + '.pdf';
      const u = URL.createObjectURL(blob), a = document.createElement('a'); a.href = u; a.download = name; document.body.appendChild(a); a.click(); a.remove();
      setTimeout(() => URL.revokeObjectURL(u), 60000);
    }
    return blob;
  };
})();
