/* 상품 사진 공통 (2026-12-17 김익현 이사 지시: "행사·광선비 포함 고주에 모든 곳에서 상품명이나 사진을 누르면 상품 사진이 나와야")
 * 쓰는 법
 *   ProdPhoto.init({rpc, sb})            화면 파일이 자기 rpc(함수 이름, 인자) 와 Supabase 주소를 넘김
 *   ProdPhoto.open(name, {img, code})    사진 창 열기. img(행사 파일에서 읽은 사진) → code(상품 코드) → 이름 순서로 찾음
 *   ProdPhoto.find(names) → Promise<{이름: {code,name,url}}>   이름으로 상품 사진 찾기(서버 gw_prod_photos, 한 번 찾은 이름은 기억)
 *   ProdPhoto.attr(name,{img,code})      글자에 붙일 속성 문자열(누를 수 있게 role·tabindex 포함)
 *   글자에 data-pp="상품 이름" (선택: data-pp-img, data-pp-code) 를 붙이면 누를 때 사진 창이 뜸. 줄을 누르는 다른 동작보다 먼저 받음
 * 색·간격은 ds/tokens.css 역할 토큰만 쓴다. */
(function () {
  'use strict';
  let RPC = null, SB = '';
  const CACHE = {}; // 이름 → {code,name,url} | null(사진 없음)
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fileUrl = f => SB + '/storage/v1/object/public/catalog-photos/' + encodeURIComponent(f);
  const okImg = u => /^https:\/\//.test(String(u || ''));

  async function find(names) {
    const want = [...new Set((names || []).map(n => String(n || '').trim()).filter(Boolean))].filter(n => !(n in CACHE));
    if (want.length && RPC) {
      for (let i = 0; i < want.length; i += 150) {
        const part = want.slice(i, i + 150);
        let rows = [];
        try { rows = (await RPC('gw_prod_photos', { p_names: part })) || [] } catch (e) { rows = null }
        if (rows === null) continue; // 서버 오류면 기억하지 않음(다음에 다시)
        part.forEach(n => { CACHE[n] = null });
        rows.forEach(r => { if (r && r.n && (r.url || r.file)) CACHE[r.n] = { code: r.code, name: r.name, url: r.url || fileUrl(r.file), asset: !!r.url } }); // url = 정리본(공식 원본 정리) 우선
      }
    }
    const out = {};
    (names || []).forEach(n => { const k = String(n || '').trim(); if (CACHE[k]) out[k] = CACHE[k] });
    return out;
  }

  let box = null, prevFocus = null;
  function css() {
    if (document.getElementById('ppCss')) return;
    const st = document.createElement('style'); st.id = 'ppCss';
    st.textContent = `.pp-scrim{position:fixed;inset:0;z-index:2147483000;background:var(--bg-overlay);display:flex;align-items:center;justify-content:center;padding:var(--s-4)}
.pp-card{background:var(--bg-surface);color:var(--text-primary);border-radius:var(--r-xl);box-shadow:var(--sh-lg);width:min(560px,100%);max-height:calc(100vh - 2*var(--s-4));display:flex;flex-direction:column;overflow:hidden}
.pp-hd{display:flex;align-items:center;gap:var(--s-3);padding:var(--s-3) var(--s-3) var(--s-3) var(--s-5);border-bottom:1px solid var(--line-subtle)}
.pp-hd b{flex:1;min-width:0;font:var(--t-title3);word-break:keep-all}
.pp-x{min-width:var(--touch,44px);min-height:var(--touch,44px);border:none;background:transparent;color:var(--text-secondary);border-radius:var(--r-full);cursor:pointer;font:var(--t-body1)}
.pp-x:hover{background:var(--bg-subtle)}.pp-x:focus-visible{outline:none;box-shadow:var(--focus-ring)}
.pp-bd{padding:var(--s-4);overflow:auto}
.pp-img{display:block;max-width:100%;max-height:min(64vh,520px);width:auto;height:auto;margin:0 auto;object-fit:contain;background:var(--bg-subtle);border-radius:var(--r-lg)}
.pp-none{display:flex;align-items:center;justify-content:center;text-align:center;min-height:200px;background:var(--bg-subtle);border-radius:var(--r-lg);color:var(--text-secondary);font:var(--t-body2);padding:var(--s-5);word-break:keep-all}
.pp-ft{margin:var(--s-3) 0 0;color:var(--text-secondary);font:var(--t-body3);word-break:keep-all}
[data-pp]{cursor:zoom-in}[data-pp]:hover{text-decoration:underline;text-underline-offset:3px}
img[data-pp]:hover{text-decoration:none;outline:2px solid var(--brand-line);outline-offset:1px}`;
    document.head.appendChild(st);
  }
  function close() { if (!box) return; box.remove(); box = null; document.removeEventListener('keydown', onKey, true); try { prevFocus && prevFocus.focus() } catch (e) { } }
  function onKey(e) { if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close() } }
  function paint(name, body, foot) {
    if (!box) return;
    box.querySelector('.pp-bd').innerHTML = body + (foot ? `<p class="pp-ft">${foot}</p>` : '');
  }
  async function open(name, opt) {
    opt = opt || {}; name = String(name || '').trim() || '상품';
    css(); close(); prevFocus = document.activeElement;
    box = document.createElement('div'); box.className = 'pp-scrim'; box.id = 'ppBox';
    box.innerHTML = `<div class="pp-card" role="dialog" aria-modal="true" aria-labelledby="ppT"><div class="pp-hd"><b id="ppT">${esc(name)}</b><button type="button" class="pp-x" aria-label="사진 닫기" title="닫기">✕</button></div><div class="pp-bd"><div class="pp-none" role="status">사진을 찾는 중이에요</div></div></div>`;
    box.addEventListener('click', e => { if (e.target === box || e.target.closest('.pp-x')) close() });
    document.body.appendChild(box); document.addEventListener('keydown', onKey, true);
    setTimeout(() => { const x = box && box.querySelector('.pp-x'); x && x.focus() }, 20);
    const show = (url, foot) => paint(name, `<img class="pp-img" src="${esc(url)}" alt="${esc(name)} 사진">`, foot);
    if (okImg(opt.img)) { show(opt.img, '행사 파일에 붙어 있던 사진이에요'); return }
    const keys = [opt.code, name].map(x => String(x || '').trim()).filter(Boolean);
    const got = await find(keys);
    const hit = keys.map(k => got[k]).find(Boolean);
    if (!box) return;
    if (hit) { show(hit.url, (hit.asset ? '정리된 상품 사진 · ' : '상품 목록 사진 · ') + esc(hit.name || '') + (hit.code ? ' (' + esc(hit.code) + ')' : '')); return }
    // 상품 목록에 사진 파일이 없으면 고래몰 상품 페이지 대표 사진(12-17 수집, gw_prod_info)
    let P = null; try { P = RPC ? await RPC('gw_prod_info', { p_code: opt.code || null, p_name: name }) : null } catch (e) { P = null }
    if (!box) return;
    const au = P && /^https:\/\/jvzegpgnuolevutfgirt\.supabase\.co\/storage\/v1\/object\/public\//.test(String(P.img || '')) ? P.img : '';
    const mu = P && Array.isArray(P.imgs) ? P.imgs.find(u => /^https:\/\/(www\.)?whalebeermall\.com\/(web|file)\//.test(String(u || ''))) : '';
    if (au) show(au, '정리된 상품 사진 · ' + esc(P.name || ''));
    else if (mu) show(mu, '고래몰 상품 사진 · ' + esc(P.name || '') + (P.pno ? ' (고래몰 ' + esc(P.pno) + ')' : ''));
    else paint(name, `<div class="pp-none">이 상품의 사진을 아직 찾지 못했어요.<br>상품 목록에 사진이 올라오면 여기서도 보여요.</div>`);
  }
  // 누를 때: data-pp 가 붙은 글자·사진 (줄 전체를 누르는 동작보다 먼저)
  function onClick(e) {
    const el = e.target.closest && e.target.closest('[data-pp]');
    if (!el || e.defaultPrevented) return;
    if (e.target.closest('input,select,textarea,button:not([data-pp]),a[href]:not([data-pp])')) return;
    e.preventDefault(); e.stopPropagation();
    open(el.dataset.pp, { img: el.dataset.ppImg, code: el.dataset.ppCode });
  }
  function onKeyEl(e) { if ((e.key === 'Enter' || e.key === ' ') && e.target.matches && e.target.matches('[data-pp]')) onClick(e) }
  document.addEventListener('click', onClick, true);
  document.addEventListener('keydown', onKeyEl, true);
  // 글자에 붙일 속성 문자열: <b ${ProdPhoto.attr(이름,{img,code})}>이름</b>
  const attr = (name, o) => { o = o || {}; const n = String(name || '').trim(); if (!n) return '';
    return `data-pp="${esc(n)}"${okImg(o.img) ? ` data-pp-img="${esc(o.img)}"` : ''}${o.code ? ` data-pp-code="${esc(o.code)}"` : ''} role="button" tabindex="0" title="${esc(n)} 사진 보기"` };
  window.ProdPhoto = { init(o) { RPC = o.rpc; SB = o.sb || '' }, open, find, close, attr, url: fileUrl };
})();
