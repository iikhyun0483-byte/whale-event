// POS 판매 파일 읽기 (엑셀·CSV). 키움포스·오케이포스 등 상품별 판매 내보내기 파일에서
// 코드·상품명·수량 칸을 제목 줄로 찾아 판매 줄을 만든다. 고래웨어와 가맹점 화면이 같이 쓴다.
(function(){
  const CODE=/^(상품\s*코드|상품코드|코드|바코드|품목\s*코드|메뉴\s*코드|plu|barcode|code)$/i,
        NAME=/^(상품\s*명|상품명|품명|품목명?|메뉴\s*명?|상품|name)$/i,
        QTY=/^(판매\s*수량|판매수량|수량|판매량|판매\s*개수|qty|count)$/i,
        DATE=/^(판매\s*일자?|일자|날짜|영업\s*일자?|date)$/i;
  const clean=v=>String(v==null?'':v).replace(/\s+/g,' ').trim();
  function grid(file){return new Promise((res,rej)=>{
    if(typeof XLSX==='undefined')return rej(Error('엑셀 읽기 도구를 불러오지 못했어요. 새로고침 후 다시 해 주세요'));
    const fr=new FileReader();fr.onerror=()=>rej(Error('파일을 읽지 못했어요'));
    fr.onload=()=>{try{const u8=new Uint8Array(fr.result);let wb;
      if(/\.(csv|txt)$/i.test(file.name)){let t;try{t=new TextDecoder('utf-8',{fatal:true}).decode(u8)}catch{t=new TextDecoder('euc-kr').decode(u8)}wb=XLSX.read(t.replace(/^\uFEFF/,''),{type:'string',raw:true})}
      else wb=XLSX.read(u8,{type:'array',cellDates:true});
      const out=[];for(const n of wb.SheetNames){const g=XLSX.utils.sheet_to_json(wb.Sheets[n],{header:1,defval:'',raw:false});if(g.length)out.push(g)}res(out)}catch(e){rej(Error('엑셀·CSV 파일이 아니에요'))}};
    fr.readAsArrayBuffer(file)})}
  async function posParse(file){
    const sheets=await grid(file);
    for(const g of sheets){
      for(let h=0;h<Math.min(g.length,30);h++){
        const head=g[h].map(clean),ci=head.findIndex(x=>CODE.test(x)),ni=head.findIndex(x=>NAME.test(x)),qi=head.findIndex(x=>QTY.test(x)),di=head.findIndex(x=>DATE.test(x));
        if(qi<0||(ci<0&&ni<0))continue;
        const m=new Map();let dates=new Set(),skip=0;
        for(const r of g.slice(h+1)){
          const code=ci>=0?clean(r[ci]):'',name=ni>=0?clean(r[ni]):'',q=Number(clean(r[qi]).replace(/[,\s개]/g,''));
          if(!code&&!name)continue;if(/^(합계|소계|총계|total)/i.test(name||code)){skip++;continue}
          if(!Number.isFinite(q)||q===0){skip++;continue}
          if(di>=0){const d=clean(r[di]).replace(/[./]/g,'-').match(/(20\d\d)-(\d{1,2})-(\d{1,2})/);if(d)dates.add(`${d[1]}-${d[2].padStart(2,'0')}-${d[3].padStart(2,'0')}`)}
          const k=code||'#'+name,o=m.get(k)||{code,name,qty:0};o.qty+=Math.round(q);m.set(k,o)}
        const rows=[...m.values()].filter(r=>r.qty>0);
        if(!rows.length)continue;
        return{rows,cols:{code:ci>=0?head[ci]:'',name:ni>=0?head[ni]:'',qty:head[qi]},date:dates.size===1?[...dates][0]:'',dates:[...dates].sort(),skip,total:rows.reduce((a,r)=>a+r.qty,0)}}}
    throw Error('판매 수량 칸을 찾지 못했어요. 제목 줄에 "상품코드(또는 상품명)"와 "수량" 칸이 있는 파일이어야 해요');
  }
  window.posParse=posParse;
})();
