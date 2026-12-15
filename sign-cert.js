/* 고래 전자계약 — 완료 증명서 (서명자 화면 sign.html 과 고래웨어 본사 화면이 함께 쓴다) 2026-12-15
   window.signCertHTML({doc, events, chain_ok, pages:[{url,hash,ok}]}) → HTML 문자열 (인쇄하면 PDF 로 저장)
   window.signCertCSS → 스타일 */
(function () {
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const kst = (t) => { if (!t) return ''; const d = new Date(t); const k = new Date(d.getTime() + 9 * 3600e3); const p = (n) => String(n).padStart(2, '0'); return `${k.getUTCFullYear()}-${p(k.getUTCMonth() + 1)}-${p(k.getUTCDate())} ${p(k.getUTCHours())}:${p(k.getUTCMinutes())}:${p(k.getUTCSeconds())}`; };
  const ua = (s) => { s = String(s || ''); const os = /iPhone|iPad/.test(s) ? 'iOS' : /Android/.test(s) ? 'Android' : /Windows/.test(s) ? 'Windows' : /Mac OS/.test(s) ? 'macOS' : ''; const br = /KAKAOTALK/i.test(s) ? '카카오톡' : /SamsungBrowser/.test(s) ? '삼성 인터넷' : /Edg\//.test(s) ? 'Edge' : /Chrome\//.test(s) ? 'Chrome' : /Safari\//.test(s) ? 'Safari' : ''; return [os, br].filter(Boolean).join(' · ') || (s ? '기타' : ''); };
  const mk = (p) => { const d = String(p || '').replace(/\D/g, ''); return d.length >= 10 ? d.slice(0, 3) + '-****-' + d.slice(-4) : String(p || ''); };
  window.signKst = kst;
  window.signCertCSS = `
.cert{max-width:860px;margin:0 auto;background:#fff;color:#111;font-size:13px;line-height:1.55;word-break:keep-all}
.cert h1{font-size:22px;margin:0 0 4px}.cert h2{font-size:15px;margin:22px 0 8px;padding-bottom:4px;border-bottom:2px solid #111}
.cert .sub{color:#555}.cert table{width:100%;border-collapse:collapse;margin:4px 0}.cert th,.cert td{border:1px solid #bbb;padding:5px 7px;text-align:left;vertical-align:top}
.cert th{background:#f3f3f3;white-space:nowrap;font-weight:700}.cert .mono{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11px;word-break:break-all}
.cert .ok{color:#14532d;font-weight:800}.cert .bad{color:#b91c1c;font-weight:800}.cert .sig{height:64px;max-width:220px;object-fit:contain;background:#fff}
.cert .pg{margin:14px 0;border:1px solid #ccc;page-break-inside:avoid}.cert .pg img{width:100%;display:block}.cert .pg div{font-size:11px;color:#555;padding:4px 8px;border-top:1px solid #eee}
.cert .note{background:#f6f6f4;border:1px solid #ddd;padding:10px 12px;border-radius:6px;margin-top:10px}
@media print{.cert{max-width:none}.cert .pg{page-break-before:always;border:0}.cert .pg div{display:none}.noprint{display:none!important}}`;
  window.signCertHTML = function (X) {
    const d = X.doc || {}, P = d.parties || [], E = X.events || [], pages = X.pages || [];
    const allPage = pages.length && pages.every((p) => p.ok === true), somePageBad = pages.some((p) => p.ok === false);
    return `<div class="cert">
<h1>전자서명 완료 증명서</h1>
<div class="sub">고래맥주창고 전자계약 · 문서 번호 GW-SIGN-${esc(d.id)}</div>
<h2>문서</h2>
<table><tr><th>문서 이름</th><td>${esc(d.title)}</td></tr>
<tr><th>종류</th><td>${esc(d.kind || '계약서')}</td></tr>
<tr><th>원본 파일</th><td>${esc(d.src_name || '-')}</td></tr>
<tr><th>쪽 수</th><td>${esc(d.n_pages || pages.length)}쪽</td></tr>
<tr><th>보낸 사람</th><td>${esc(d.created_by || '고래맥주창고 본사')} · ${esc(kst(d.sealed_at))}</td></tr>
<tr><th>상태</th><td>${d.status === '완료' ? `<span class="ok">모든 서명 완료</span> · ${esc(kst(d.done_at))}` : esc(d.status)}</td></tr>
<tr><th>원본 지문(SHA-256)</th><td class="mono">${esc(d.src_hash)}</td></tr>
<tr><th>문서 지문(SHA-256)</th><td class="mono">${esc(d.doc_hash)}</td></tr>
${d.final_hash ? `<tr><th>완료 지문(SHA-256)</th><td class="mono">${esc(d.final_hash)}</td></tr>` : ''}
<tr><th>위변조 검사</th><td>${X.chain_ok === true ? '<span class="ok">기록 사슬 일치 · 고친 흔적 없음</span>' : X.chain_ok === false ? '<span class="bad">기록 사슬 불일치</span>' : '-'}${pages.length ? ' · ' + (allPage ? '<span class="ok">쪽 그림 지문 모두 일치</span>' : somePageBad ? '<span class="bad">쪽 그림 지문 불일치</span>' : '쪽 그림 확인 중') : ''}</td></tr></table>
<h2>서명한 사람</h2>
<table><tr><th>순서</th><th>이름 · 역할</th><th>휴대폰</th><th>본인 확인</th><th>서명</th><th>서명 시각 · 접속</th></tr>
${P.map((x) => `<tr><td>${esc(x.ord)}</td><td>${esc(x.name)}<br><span class="sub">${esc(x.role)}</span></td><td>${esc(mk(x.phone))}</td>
<td>${x.verified_at ? esc(x.verify_method) + '<br><span class="sub">' + esc(kst(x.verified_at)) + '</span>' : '-'}</td>
<td>${x.sign_img ? `<img class="sig" src="${esc(x.sign_img)}" alt="${esc(x.name)} 서명">` : '<span class="sub">아직 안 함</span>'}</td>
<td>${x.signed_at ? esc(kst(x.signed_at)) + '<br><span class="sub">IP ' + esc(x.sign_ip || '-') + '</span><br><span class="mono">서명 지문 ' + esc(String(x.sign_hash || '').slice(0, 16)) + '…</span>' : '-'}</td></tr>`).join('')}</table>
<div class="note">서명한 사람은 서명할 때 "위 문서의 내용을 확인했고, 전자서명으로 체결하는 것에 동의합니다"에 동의했습니다. 전자서명법 제3조에 따라 전자서명은 전자적 형태라는 이유만으로 서명·기명날인의 효력이 부인되지 않으며, 당사자 간 약정에 따라 선택한 전자서명은 서명·기명날인의 효력을 가집니다.</div>
<h2>감사 기록 (모든 사건, 한국 시각)</h2>
<table><tr><th>시각</th><th>사건</th><th>누구</th><th>접속</th><th>기록 지문</th></tr>
${E.map((e) => `<tr><td>${esc(kst(e.at))}</td><td>${esc(e.action)}${e.detail && e.detail.via ? ' (' + esc(e.detail.via) + ')' : ''}${e.detail && e.detail.method ? ' (' + esc(e.detail.method) + ')' : ''}</td><td>${esc(e.party || e.who || '')}</td><td>${esc(e.ip || '')}${e.ua ? '<br><span class="sub">' + esc(ua(e.ua)) + '</span>' : ''}</td><td class="mono">${esc(String(e.hash || '').slice(0, 16))}…</td></tr>`).join('')}</table>
<div class="note">기록 지문은 바로 앞 기록의 지문을 이어 붙여 계산합니다. 중간의 기록 하나라도 바뀌면 그 뒤 지문이 모두 달라져 위변조 검사에서 드러납니다. 문서 지문은 원본 파일과 모든 쪽 그림의 지문으로 계산하며, 서명할 때 서명자 화면의 문서 지문과 같아야만 서명이 받아들여집니다.</div>
${pages.length ? `<h2>서명한 문서 (${pages.length}쪽)</h2>${pages.map((p, i) => `<div class="pg"><img src="${esc(p.src || p.url)}" alt="${i + 1}쪽"><div>${i + 1}쪽 · 지문 <span class="mono">${esc(String(p.hash).slice(0, 16))}…</span> ${p.ok === true ? '<span class="ok">일치</span>' : p.ok === false ? '<span class="bad">불일치</span>' : ''}</div></div>`).join('')}` : ''}
</div>`;
  };
})();
