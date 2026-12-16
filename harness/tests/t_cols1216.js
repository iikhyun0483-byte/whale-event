// 2026-12-16 점주 화면 수량 칸(1칸/2칸·칸 이름) 시험. 가짜 서버(jsdom), 운영 서버에 아무것도 안 보냄. 사용: npm i jsdom@24 && node harness/tests/t_cols1216.js collect.html
const {JSDOM}=require('jsdom');const fs=require('fs');
const HTML=fs.readFileSync(process.argv[2]||'collect.html','utf8').replace(/<link[^>]+>/g,'');
let R=[];const check=(n,ok,info='')=>{R.push(!!ok);console.log((ok?'PASS':'FAIL'),n,ok?'':JSON.stringify(info).slice(0,400))};
const IT=[{id:'i1',name:'달모어 12년',ml:700,pack:6,price:103000,list:108900,ad:5000,img:'',mall:true},{id:'i2',name:'탐나불린 쉐리',ml:700,pack:6,price:43400,list:43450,ad:2000,img:'',mall:true}];
const IN1={lines:['안내'],links:[],labels:{init:'발주수량',est:'예상 발주수량'},totals:true,explain:[{h:'발주수량',t:'본 조사가 끝나면 바로 발주 진행되는 수량이에요.',ex:'예) 달모어 12년 / 6'}]};
const IN2={lines:['안내'],links:[],labels:{init:'초기 발주수량',est:'예상 발주수량'},totals:true,explain:[{h:'초기 발주수량',t:'a',ex:''},{h:'예상 발주수량',t:'b',ex:''}]};
const ev=(mode,intro,mall=true)=>({open:true,locked:false,title:'[시험] 행사',period:'',deadline:'2026-12-23',stores:['[시험] 1호점'],qty_mode:mode,mall_order:mall,intro,items:IT});
const hqd=(mode,orders)=>({ok:true,qty_mode:mode,mall_order:true,items:IT.map(i=>({id:i.id,name:i.name,mall_product_no:1,mall_variant:'P0000AAA000A',mall_state:'ok'})),orders});
const ORD=[{store:'[시험] 1호점',name:'김',tail:'',lines:{i1:1},est:{i1:2},qty:1,amt:103000,at:'2026-12-15T05:00:00Z',sends:1,opinion:''}];
async function open(url,E,H,extra={}){const log=[];const dom=new JSDOM(HTML,{url,runScripts:'dangerously',pretendToBeVisual:true,beforeParse(w){
  w.fetch=async(u,o)=>{const fn=String(u).split('/rpc/')[1];const body=JSON.parse(o&&o.body||'{}');log.push([fn,body]);
   const out=extra[fn]!==undefined?extra[fn]:{event_get:E,event_hq_v2:H,event_hq_with_opinions:H,event_submit_v2:{r:'ok',token:null,mall_items:0},event_columns_set:{ok:true}}[fn];
   return {ok:true,status:200,json:async()=>out,clone(){return this},text:async()=>JSON.stringify(out)}};
  w.scrollTo=()=>{};w.Element.prototype.scrollIntoView=function(){};w.setInterval=()=>0;}});
  await new Promise(r=>setTimeout(r,300));return {w:dom.window,d:dom.window.document,log}}
const txt=d=>d.querySelector('#app').textContent+(d.querySelector('#bar')?'':'');
const fire=(w,el,t)=>el.dispatchEvent(new w.Event(t,{bubbles:true}));
(async()=>{
 // A 1칸 + 칸 이름
 let {w,d,log}=await open('http://x/collect.html?e=gw-t',ev('one',IN1),null);
 let t=txt(d);
 check('A1 1칸: 예상 글자 없음',!t.includes('예상'),t.slice(0,300));
 check('A2 발주수량 칸 이름과 설명',t.includes('발주수량 = 본 조사가 끝나면')&&d.querySelectorAll('.duo small').length===2&&[...d.querySelectorAll('.duo small')].every(x=>x.textContent==='발주수량'));
 check('A3 수량 입력은 품목마다 1개, 예상 입력 없음',d.querySelectorAll('[id^=q]').length===2&&!d.querySelector('#ei1'));
 check('A4 같은 카드 모양(grid·정상가·광고선전비)',d.querySelectorAll('.row.grid').length===2&&d.querySelectorAll('.kv').length===2);
 const st=d.querySelector('#st');st.value=st.options[1].value;fire(w,st,'change');d.querySelector('#nm').value='[시험] 점주';
 const q1=d.querySelector('#qi1');q1.value='6';fire(w,q1,'input');await new Promise(r=>setTimeout(r,50));
 let bar=d.querySelector('#bar').textContent;
 check('A5 하단: 발주수량 6병 618,000원 · 광고선전비 30,000원 · 예상 없음',bar.includes('발주수량 6병')&&bar.includes('618,000원')&&bar.includes('30,000원')&&!bar.includes('예상'),bar);
 check('A6 버튼 문구 그대로',bar.includes('본사에 보내고 고래몰에서 바로 주문하기'),bar);
 w.send();await new Promise(r=>setTimeout(r,200));
 const sb=log.find(x=>x[0]==='event_submit_v2');
 check('A7 보낼 때 lines 6, est 비움',sb&&sb[1].p_lines.i1===6&&JSON.stringify(sb[1].p_est)==='{}',sb);
 t=txt(d);check('A8 보낸 뒤 화면: 예상 없음, 합계 줄 3칸',t.includes('수량을 보냈어요')&&!t.includes('예상')&&d.querySelector('tr.tot').children.length===3,t.slice(0,300));
 // B 2칸(기존 모양) 회귀
 ({w,d,log}=await open('http://x/collect.html?e=gw-t',ev('two',IN2),null));t=txt(d);
 check('B1 2칸: 초기·예상 두 칸',d.querySelectorAll('#qi1,#ei1').length===2&&t.includes('예상 발주수량 = b'));
 const e1=d.querySelector('#ei1');e1.value='3';fire(w,e1,'input');bar=d.querySelector('#bar').textContent;
 check('B2 2칸 하단 3줄',bar.includes('예상 발주수량 3병')&&bar.includes('309,000원'),bar);
 // C 예전 행사(안내 없음)
 ({w,d,log}=await open('http://x/collect.html?e=gw-t',ev('two',null),null));t=txt(d);
 check('C1 예전 행사: 바로 주문·추가 예정',t.includes('바로 주문')&&t.includes('추가 예정')&&!d.querySelector('.row.grid'));
 ({w,d,log}=await open('http://x/collect.html?e=gw-t',ev('one',null,false),null));t=txt(d);
 check('C2 예전 1칸 행사(칸 이름 없음): 예전 한 줄 모양',!d.querySelector('.duo')&&d.querySelectorAll('[id^=q]').length===2);
 // D 본사 현황: 1칸으로 바꿔도 예전 예상 수량은 보임 + 편집기
 ({w,d,log}=await open('http://x/collect.html?e=gw-t#hq=tok',ev('one',IN1),hqd('one',ORD)));t=txt(d);
 check('D1 예전 응답 예상 수량 남아 보임',t.includes('예상 발주수량')&&t.includes('총 발주금액(초기+예상)'),t.slice(0,300));
 check('D2 편집기: 1칸 선택, 첫째 칸 발주수량, 둘째 칸 숨김',d.querySelector('#cols')&&d.querySelector('input[name=cn][value=one]').checked&&d.querySelector('#c1n').value==='발주수량'&&d.querySelector('#c2').style.display==='none'&&d.querySelector('#c1t').value.startsWith('본 조사가'));
 check('D3 고래몰 두 칸 체크 꺼짐',!d.querySelector('#tgTwo').checked);
 d.querySelector('input[name=cn][value=two]').checked=true;fire(w,d.querySelector('input[name=cn][value=two]'),'change');
 check('D4 2칸 고르면 둘째 칸 보임',d.querySelector('#c2').style.display==='block'&&d.querySelector('#c2n').value==='예상 발주수량');
 d.querySelector('#c2n').value='발주수량';await w.colsSave(d.querySelector('#csave'));
 check('D5 같은 이름은 막음',d.querySelector('#cmsg').textContent.includes('같아요')&&!log.some(x=>x[0]==='event_columns_set'));
 d.querySelector('#c2n').value='추가 예정';d.querySelector('#c2t').value='나중에';await w.colsSave(d.querySelector('#csave'));
 const cs=log.find(x=>x[0]==='event_columns_set');
 check('D6 저장 요청 내용',cs&&cs[1].p_slug==='gw-t'&&cs[1].p_token==='tok'&&cs[1].p.mode==='two'&&cs[1].p.init==='발주수량'&&cs[1].p.est==='추가 예정'&&cs[1].p.explain[1].t==='나중에',cs);
 check('D7 저장 뒤 완료 안내',d.querySelector('#cmsg')&&d.querySelector('#cmsg').textContent.includes('저장했어요'));
 await w.hq();check('D7b 자동 새로고침 뒤에도 완료 안내 남음',d.querySelector('#cmsg')&&d.querySelector('#cmsg').textContent.includes('저장했어요'));
 check('D7c 설명 칸 폭 꽉 참',d.querySelector('#c1t').getAttribute('style').includes('width:100%'));
 d.querySelector('input[name=cn][value=one]').checked=true;fire(w,d.querySelector('input[name=cn][value=one]'),'change');d.querySelector('#c1n').value='';await w.colsSave(d.querySelector('#csave'));
 check('D8 이름 빈칸 막음',d.querySelector('#cmsg').textContent.includes('첫째 칸 이름'));
 // E 1칸 + 예전 응답 없음 → 예상 표 없음
 ({w,d,log}=await open('http://x/collect.html?e=gw-t#hq=tok',ev('one',IN1),hqd('one',[{...ORD[0],est:{}}])));t=txt(d).replace(/예상 발주수량/g,'').replace(/칸 설명|예시/g,'');
 check('E1 새 1칸 행사 본사 현황에 예상 표 없음',!/예상/.test(txt(d).split('점주 화면 수량 칸')[0]),txt(d).slice(0,400));
 // F 2칸 기존 본사 현황 회귀
 ({w,d,log}=await open('http://x/collect.html?e=gw-t#hq=tok',ev('two',IN2),hqd('two',ORD)));t=txt(d);
 check('F1 2칸 본사 현황 그대로(총 발주금액·매장 × 품목)',t.includes('총 발주금액(초기+예상)')&&d.querySelector('#mx')&&d.querySelector('#tgTwo').checked&&d.querySelector('input[name=cn][value=two]').checked);
 // G 고래몰 안 쓰는 1칸 행사(예전 본사 화면)에도 편집기
 ({w,d,log}=await open('http://x/collect.html?e=gw-t#hq=tok',ev('one',null,false),{ok:true,orders:[]}));
 check('G1 예전 본사 화면에도 편집기',!!d.querySelector('#cols'));
 console.log('TOTAL',R.filter(Boolean).length,'/',R.length);
})();
