/* 고래 전자계약 — 완료 증명서 (서명자 화면 sign.html 과 고래웨어 본사 화면이 함께 쓴다) 2026-12-15
   window.signCertHTML({doc, events, chain_ok, pages:[{url,hash,ok}]}) → HTML 문자열 (인쇄하면 PDF 로 저장)
   window.signCertCSS → 스타일 */
(function () {
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const kst = (t) => { if (!t) return ''; const d = new Date(t); const k = new Date(d.getTime() + 9 * 3600e3); const p = (n) => String(n).padStart(2, '0'); return `${k.getUTCFullYear()}-${p(k.getUTCMonth() + 1)}-${p(k.getUTCDate())} ${p(k.getUTCHours())}:${p(k.getUTCMinutes())}:${p(k.getUTCSeconds())}`; };
  const ua = (s) => { s = String(s || ''); const os = /iPhone|iPad/.test(s) ? 'iOS' : /Android/.test(s) ? 'Android' : /Windows/.test(s) ? 'Windows' : /Mac OS/.test(s) ? 'macOS' : ''; const br = /KAKAOTALK/i.test(s) ? '카카오톡' : /SamsungBrowser/.test(s) ? '삼성 인터넷' : /Edg\//.test(s) ? 'Edge' : /Chrome\//.test(s) ? 'Chrome' : /Safari\//.test(s) ? 'Safari' : ''; return [os, br].filter(Boolean).join(' · ') || (s ? '기타' : ''); };
  const mk = (p) => { const d = String(p || '').replace(/\D/g, ''); return d.length >= 10 ? d.slice(0, 3) + '-****-' + d.slice(-4) : String(p || ''); };

  // 고래싸인 약관 (서명자가 처음에 동의). 근거: 전자서명법 제3조, 전자문서 및 전자거래 기본법, 개인정보 보호법 제15조 제2항(목적·항목·보유기간·거부권), 상법 제33조(영업에 관한 중요서류 10년 보존)
  // 회사 정보: 사업자등록증(법인사업자, 성동세무서 2026-07-01 발급)·가맹계약서(2026.12.02 등록본) 기준
  window.SIGN_ORG = { name: '주식회사 고래맥주창고', bizno: '696-86-02424', ceo: '손인석', addr: '서울특별시 성동구 뚝섬로3길 11-5, 2층(성수동1가, 로컬하이브)', tel: '070-8833-3333' };
  const ORG = window.SIGN_ORG, ORGL = `${ORG.name}(사업자등록번호 ${ORG.bizno}, 대표 ${ORG.ceo}, ${ORG.addr}, 연락처 ${ORG.tel})`;
  window.SIGN_TERMS_VER = '고래싸인 이용약관 v1.1(2026-12-15), 개인정보 수집·이용 동의 v1.1(2026-12-15)';
  window.SIGN_TERMS = {
    use: { t: '고래싸인 이용약관 (전자서명 이용 동의)', body: [
      `제1조 (목적) 이 약관은 ${ORGL}(이하 "회사")가 운영하는 전자계약 서비스 "고래싸인"으로 문서에 전자서명하는 데 필요한 사항을 정합니다.`,
      '제2조 (전자서명의 효력) 서명자는 고래싸인에서 하는 전자서명이 손으로 한 서명·기명날인과 같은 효력을 가진다는 데 동의합니다. 전자서명법 제3조에 따라 전자서명은 전자적 형태라는 이유만으로 효력이 부인되지 않으며, 당사자가 약정으로 선택한 전자서명은 서명·기명날인의 효력을 가집니다.',
      '제3조 (서명 절차) 서명자는 ① 이 약관과 개인정보 수집·이용에 동의하고 ② 등록된 휴대폰 번호로 본인 확인을 한 뒤 ③ 문서를 끝까지 확인하고 입력란을 채워 ④ 서명(사인 또는 도장)합니다. 모든 서명자가 서명하면 문서가 완료됩니다.',
      '제4조 (기록과 증거) 회사는 열람·동의·본인 확인·서명·반려 시각, 접속 IP와 기기 정보, 문서와 서명의 고유값(SHA-256)을 앞 기록과 이어진 형태로 기록하며, 서명자는 이 기록이 체결 사실의 증거로 쓰이는 데 동의합니다.',
      '제5조 (수정과 반려) 서명이 시작된 문서는 고칠 수 없습니다. 내용이 틀리면 서명자는 서명하지 않고 사유를 적어 수정 요청(반려)할 수 있으며, 회사는 고친 문서를 새로 보냅니다.',
      '제6조 (완료 문서) 서명이 완료되면 서명자는 같은 링크에서 완료 문서와 감사 추적 인증서를 열람하고 저장할 수 있습니다.',
      '제7조 (서명자의 의무) 서명자는 본인 명의의 휴대폰으로만 서명하고, 서명 링크를 다른 사람에게 넘기지 않습니다.'] },
    privacy: { t: '개인정보 수집·이용 동의', rows: [
      ['수집·이용 목적', '전자계약 체결, 서명자 본인 확인, 계약 체결 사실의 증빙과 분쟁 대응'],
      ['수집 항목', '이름, 휴대폰 번호, 사인·도장 이미지, 문서에 입력한 내용, 접속 기록(일시, IP 주소, 기기·브라우저 정보)'],
      ['보유·이용 기간', '서명한 날부터 10년 (상법 제33조의 영업에 관한 중요서류 보존 기간). 기간이 끝나면 지체 없이 파기합니다.'],
      ['동의를 거부할 권리', '동의를 거부할 수 있습니다. 거부하면 고래싸인으로는 서명할 수 없고, 서면 계약 등 다른 방법으로 진행합니다.'],
      ['개인정보 처리자 · 문의', ORGL]] }
  };
  window.signKst = kst;
  window.signCertCSS = `
.cert{max-width:860px;margin:0 auto;background:#fff;color:#111;font-size:13px;line-height:1.55;word-break:keep-all}
.cert h1{font-size:22px;margin:0 0 4px}.cert h2{font-size:15px;margin:22px 0 8px;padding-bottom:4px;border-bottom:2px solid #111}
.cert .sub{color:#555}.cert table{width:100%;border-collapse:collapse;margin:4px 0}.cert th,.cert td{border:1px solid #bbb;padding:5px 7px;text-align:left;vertical-align:top}
.cert th{background:#f3f3f3;white-space:nowrap;font-weight:700}.cert .mono{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11px;word-break:break-all}
.cert .ok{color:#14532d;font-weight:800}.cert .bad{color:#b91c1c;font-weight:800}.cert .sig{height:64px;max-width:220px;object-fit:contain;background:#fff}
.cert .pg{margin:14px 0;border:1px solid #ccc;page-break-inside:avoid}.cert .pg>div>img{width:100%;display:block}.cert .pg div{font-size:11px;color:#555;padding:4px 8px;border-top:1px solid #eee}
.cert .note{background:#f6f6f4;border:1px solid #ddd;padding:10px 12px;border-radius:6px;margin-top:10px}
@media print{.cert{max-width:none}.cert .pg{page-break-before:always;border:0}.cert .pg div{display:none}.noprint{display:none!important}}`;

  const PC = ['#6B7280', '#1D4ED8', '#B45309', '#047857', '#7C3AED', '#BE123C', '#0E7490', '#4D7C0F', '#9D174D', '#1E3A8A', '#92400E'];
  window.signPartyColor = (o) => PC[o % PC.length];
  window.signFields = (d) => { try { return d && d.fields_txt ? JSON.parse(d.fields_txt) : []; } catch (e) { return []; } };
  // 쪽 위에 칸을 겹쳐 그린다. live = {ord, img, vals} 이면 서명 중인 사람의 값을 미리 보여 준다
  window.signOverlayHTML = function (d, page, live) {
    const F = window.signFields(d).filter((f) => f.page === page), P = d.parties || [];
    return F.map((f) => {
      const who = P.find((x) => x.ord === f.party), mine = live && live.ord === f.party, col = PC[f.party % PC.length];
      const vals = mine ? live.vals || {} : (who && who.vals) || {}, signed = who && who.status === '서명', img = mine ? live.img : signed ? who.sign_img : '';
      const st = `position:absolute;left:${f.x * 100}%;top:${f.y * 100}%;width:${f.w * 100}%;height:${f.h * 100}%;box-sizing:border-box;display:flex;align-items:center;justify-content:center;overflow:hidden;container-type:size;white-space:nowrap;font-size:12px;line-height:1;color:#111`;
      // 글자 크기는 칸 안쪽 span 에서 칸 크기 기준(cqh·cqw)으로 정한다. 칸 자신에 cq 단위를 주면 바깥(화면) 기준이 되어 글자가 화면만큼 커진다
      const T = (x) => `<span style="font-size:min(72cqh,14cqw)">${x}</span>`;
      let inner = '', filled = false;
      if (f.party === 0 && f.type === 'stamp') { const sg = (d.seals || {})[String(f.val || '').slice(5)]; inner = sg ? `<img src="${esc(sg)}" alt="회사 인감" style="max-width:100%;max-height:100%;object-fit:contain">` : `<span style="color:#c00;font-size:min(40cqh,12cqw)">회사 인감</span>`; filled = !!sg; }
      else if (f.party === 0) { inner = T(f.type === 'check' ? '✔' : esc(f.val)); filled = true; }
      else if (f.type === 'sign' || f.type === 'stamp') { if (img) { inner = `<img src="${esc(img)}" alt="" style="max-width:100%;max-height:100%;object-fit:contain">`; filled = true; } }
      else if (f.type === 'date') { const v = vals[f.id] || (mine ? '서명하는 날' : ''); if (v) { inner = T(esc(v)); filled = !!vals[f.id]; } }
      else if (f.type === 'text') { if (vals[f.id]) { inner = T(esc(vals[f.id])); filled = true; } }
      else if (f.type === 'check') { if (vals[f.id] === true) { inner = T('✔'); filled = true; } }
      const lab = { sign: '서명', stamp: '도장', date: '날짜', text: f.label || '글', check: f.label || '체크' }[f.type];
      if (!filled && !inner) inner = `<span style="color:${col};font-size:min(46cqh,12cqw);font-weight:700;text-align:center">${esc((who ? who.name + ' ' : '') + lab)}</span>`;
      const box = filled ? 'border:0' : `border:1.5px dashed ${col};background:${col}14`;
      return `<div class="sgf" data-f="${esc(f.id)}" style="${st};${box}">${inner}</div>`;
    }).join('');
  };
  // 가맹사업법 제7조·제11조 기록 (정보공개서 제공 / 가맹계약서)
  const frRow = (d) => { const m = d.meta || {};
    if (d.kind === '정보공개서 제공') return `<tr><th>가맹사업법 기록</th><td>정보공개서${m.with_contract ? '·가맹계약서(안)' : ''} 제공 · 가맹희망자가 처음 열어 본 시각과 수령 확인 시각은 아래 감사 기록에 서버 시각으로 남습니다(시행령 제6조: 정보통신망 게시 후 열람 시각 확인). 문서는 언제든 내려받아 인쇄할 수 있습니다.</td></tr>`;
    if (d.kind === '가맹계약서' && m.ok_from) return `<tr><th>가맹사업법 숙려기간</th><td>정보공개서 준 날 ${esc(m.info_given)} · 가맹계약서(안) 준 날 ${esc(m.contract_given)}${m.fr_doc ? ` (고래싸인 GW-SIGN-${esc(m.fr_doc)} 수령 확인)` : m.ext_how ? ' (' + esc(m.ext_how) + ')' : ''} → ${esc(m.days)}일 경과 후 ${esc(m.ok_from)}부터 체결 가능${m.advised ? ' · 변호사·가맹거래사 자문(7일)' + (m.advised_by ? ': ' + esc(m.advised_by) : '') : ''}</td></tr>`;
    return ''; };
  window.signCertHTML = function (X) {
    const d = X.doc || {}, P = d.parties || [], E = X.events || [], pages = X.pages || [];
    const allPage = pages.length && pages.every((p) => p.ok === true), somePageBad = pages.some((p) => p.ok === false);
    return `<div class="cert">
<h1>고래싸인 감사 추적 인증서</h1>
<div class="sub">${esc(ORG.name)} (사업자등록번호 ${esc(ORG.bizno)} · 대표 ${esc(ORG.ceo)} · ${esc(ORG.addr)} · ${esc(ORG.tel)}) · 고래싸인 · 문서 번호 GW-SIGN-${esc(d.id)}</div>
<h2>문서</h2>
<table><tr><th>문서 이름</th><td>${esc(d.title)}</td></tr>
<tr><th>종류</th><td>${esc(d.kind || '계약서')}</td></tr>
<tr><th>원본 파일</th><td>${esc(d.src_name || '-')}</td></tr>
<tr><th>쪽 수</th><td>${esc(d.n_pages || pages.length)}쪽</td></tr>
<tr><th>보낸 사람</th><td>${esc(d.created_by || '고래맥주창고 본사')} · ${esc(kst(d.sealed_at))}</td></tr>
<tr><th>상태</th><td>${d.status === '완료' ? `<span class="ok">모든 서명 완료</span> · ${esc(kst(d.done_at))}` : d.status === '반려' ? `<span class="bad">반려(수정 요청)</span> · ${esc(kst(d.rejected_at))}<br>${esc(d.reject_reason)}` : esc(d.status)}</td></tr>
${frRow(d)}${(d.cc || []).length ? `<tr><th>참조자</th><td>${d.cc.map((c) => esc(c.name)).join(', ')} (완료 알림)</td></tr>` : ''}
<tr><th>서명 방식</th><td>${d.ordered ? '순서대로' : '순서 없이'}${d.expires_at ? ' · 서명 기한 ' + esc(kst(d.expires_at).slice(0, 10)) : ''}${d.prev_id ? ` · 이전 버전 GW-SIGN-${esc(d.prev_id)}을 고친 새 버전` : ''}${d.next_id ? ` · 새 버전 GW-SIGN-${esc(d.next_id)}이 있음` : ''}</td></tr>
<tr><th>원본 지문(SHA-256)</th><td class="mono">${esc(d.src_hash)}</td></tr>
${d.fields_hash ? `<tr><th>입력 칸 지문(SHA-256)</th><td class="mono">${esc(d.fields_hash)}</td></tr>` : ''}
<tr><th>문서 지문(SHA-256)</th><td class="mono">${esc(d.doc_hash)}</td></tr>
${d.final_hash ? `<tr><th>완료 지문(SHA-256)</th><td class="mono">${esc(d.final_hash)}</td></tr>` : ''}
<tr><th>위변조 검사</th><td>${X.chain_ok === true ? '<span class="ok">기록 사슬 일치 · 고친 흔적 없음</span>' : X.chain_ok === false ? '<span class="bad">기록 사슬 불일치</span>' : '-'}${pages.length ? ' · ' + (allPage ? '<span class="ok">쪽 그림 지문 모두 일치</span>' : somePageBad ? '<span class="bad">쪽 그림 지문 불일치</span>' : '쪽 그림 확인 중') : ''}</td></tr></table>
<h2>서명한 사람</h2>
<table><tr><th>순서</th><th>이름 · 역할</th><th>휴대폰</th><th>동의 · 본인 확인</th><th>사인 · 도장</th><th>서명 시각 · 접속</th></tr>
${P.map((x) => `<tr><td>${esc(x.ord)}</td><td>${esc(x.name)}<br><span class="sub">${esc(x.role)}</span></td><td>${esc(mk(x.phone))}</td>
<td>${x.agreed_at ? '약관·개인정보 동의<br><span class="sub">' + esc(kst(x.agreed_at)) + '</span><br>' : ''}${x.verified_at ? esc(x.verify_method) + '<br><span class="sub">' + esc(kst(x.verified_at)) + '</span>' : '-'}</td>
<td>${x.sign_img ? `<img class="sig" src="${esc(x.sign_img)}" alt="${esc(x.name)} 서명">` : x.status === '반려' ? '<span class="bad">반려</span><br><span class="sub">' + esc(x.reject_reason) + '</span>' : '<span class="sub">아직 안 함</span>'}${(x.attachments || []).length ? '<br><span class="sub">첨부: ' + x.attachments.map((a) => esc(a.name) + ' <span class="mono">' + esc(String(a.hash || '').slice(0, 12)) + '…</span>').join(', ') + '</span>' : ''}${x.vals && Object.keys(x.vals).length ? '<br><span class="sub">' + window.signFields(d).filter((f) => f.party === x.ord && x.vals[f.id] !== undefined && f.type !== 'date').map((f) => esc((f.label || (f.type === 'check' ? '체크' : '글')) + ': ' + (x.vals[f.id] === true ? '✔' : x.vals[f.id] === false ? '안 함' : x.vals[f.id]))).join('<br>') + '</span>' : ''}</td>
<td>${x.signed_at ? esc(kst(x.signed_at)) + '<br><span class="sub">IP ' + esc(x.sign_ip || '-') + '</span><br><span class="mono">서명 지문 ' + esc(String(x.sign_hash || '').slice(0, 16)) + '…</span>' : '-'}</td></tr>`).join('')}</table>
<div class="note">서명한 사람은 서명 전에 고래싸인 이용약관(전자서명 이용 동의)과 개인정보 수집·이용에 동의했고, 서명할 때 "위 문서의 내용을 확인했고, 전자서명으로 체결하는 것에 동의합니다"에 동의했습니다. 전자서명법 제3조에 따라 전자서명은 전자적 형태라는 이유만으로 서명·기명날인의 효력이 부인되지 않으며, 당사자 간 약정에 따라 선택한 전자서명은 서명·기명날인의 효력을 가집니다.</div>
<h2>감사 기록 (모든 사건, 한국 시각)</h2>
<table><tr><th>시각</th><th>사건</th><th>누구</th><th>접속</th><th>기록 지문</th></tr>
${E.map((e) => `<tr><td>${esc(kst(e.at))}</td><td>${esc(e.action)}${e.detail && e.detail.via ? ' (' + esc(e.detail.via) + ')' : ''}${e.detail && e.detail.method ? ' (' + esc(e.detail.method) + ')' : ''}${e.detail && e.detail.reason ? ' — ' + esc(e.detail.reason) : ''}${e.detail && e.detail.how ? ' (' + esc(e.detail.how) + ')' : ''}${e.detail && e.detail.terms ? '<br><span class="sub">' + esc(e.detail.terms) + '</span>' : ''}</td><td>${esc(e.party || e.who || '')}</td><td>${esc(e.ip || '')}${e.ua ? '<br><span class="sub">' + esc(ua(e.ua)) + '</span>' : ''}</td><td class="mono">${esc(String(e.hash || '').slice(0, 16))}…</td></tr>`).join('')}</table>
<div class="note">기록 지문은 바로 앞 기록의 지문을 이어 붙여 계산합니다. 중간의 기록 하나라도 바뀌면 그 뒤 지문이 모두 달라져 위변조 검사에서 드러납니다. 문서 지문은 원본 파일과 모든 쪽 그림의 지문으로 계산하며, 서명할 때 서명자 화면의 문서 지문과 같아야만 서명이 받아들여집니다.</div>
<div class="note">진본 확인: https://iikhyun0483-byte.github.io/whale-event/sign-verify.html 에서 문서 번호(GW-SIGN-${esc(d.id)})와 ${d.final_hash ? '완료 지문' : '문서 지문'}을 넣으면 고래싸인 기록과 맞는지 누구나 확인할 수 있습니다.</div>
${pages.length ? `<h2>서명한 문서 (${pages.length}쪽)</h2>${pages.map((p, i) => `<div class="pg"><div style="position:relative"><img src="${esc(p.src || p.url)}" alt="${i + 1}쪽">${window.signOverlayHTML(d, i)}</div><div>${i + 1}쪽 · 지문 <span class="mono">${esc(String(p.hash).slice(0, 16))}…</span> ${p.ok === true ? '<span class="ok">일치</span>' : p.ok === false ? '<span class="bad">불일치</span>' : ''}</div></div>`).join('')}` : ''}
</div>`;
  };
})();
