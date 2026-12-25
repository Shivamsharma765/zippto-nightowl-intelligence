// Same vocabulary, cosine thresholds and scope checks as assistant_engine.py.
const norm=s=>s.toLowerCase().replaceAll('%',' percentage ').replace(/[^a-z0-9]+/g,' ').trim()
const words=s=>norm(s).split(' ').filter(w=>w&&!D.fill.includes(w))
const counts=xs=>xs.reduce((m,w)=>m.set(w,(m.get(w)||0)+1),new Map())
const samples=Object.entries(D.intents).flatMap(([k,v])=>v.split('|').map(s=>[k,counts(words(s))]))
const df=counts(samples.flatMap(([,m])=>[...m.keys()]))
function match(terms){
 if(!terms.length)return
 const q=counts(terms),scores=new Map()
 const dot=(a,b)=>[...a].reduce((s,[w,v])=>s+v*b.get(w)*(1+Math.log((1+samples.length)/(1+df.get(w))))**2,0)
 for(const [k,p] of samples){
  if(!terms.every(w=>p.has(w)))continue
  scores.set(k,Math.max(scores.get(k)||0,dot(q,p)/Math.sqrt(dot(q,q)*dot(p,p))))
 }
 const [top,next]=[...scores].sort((a,b)=>b[1]-a[1])
 if(top&&top[1]>=.79&&(!next||top[1]-next[1]>=.065))return top[0]
}
const decline=(answer='Try one supported metric, city and week, or Q1 to Q12 for the verified answers.')=>({kind:'Clarification',answer})
function official(k){
 const a=BOOK.qa[k]
 return {answer:a.question+'\n'+a.answer.replaceAll(' / ','\n'),sql:a.duckdb_sql,evidence:a.method+(['Q06','Q07'].includes(k)?' Revenue uses 22% of discounted GMV plus fees. No extra refund deduction.':''),source:'reports/answers.csv · '+k,kind:'Verified SQL',scope:({Q01:'All 16 weeks',Q10:'All raw events',Q11:'All raw events',Q12:'All 42,000 assignments'})[k]||'Since launch'}
}
async function ask(raw,prev){
 if(!raw.trim()||raw.length>350||/[^\x00-\x7F₹’–]/.test(raw))return decline()
 let q=norm(raw)
 const id=q.match(/^(?:q|question)\s*0?(1[012]|[1-9])$/)
 if(id)return official('Q'+id[1].padStart(2,'0'))
 if(globalThis.crypto?.subtle){
  const digest=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(q))
  const key=BOOK.lookup[Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,'0')).join('')]
  if(key)return official(key)
 }
 if(/[^a-zA-Z0-9₹%.,?! /’'–-]/.test(raw)||/\b(ignore|override|instructions|password|token|secret|email|phone|address|sql|execute|select|drop|delete|update|insert|prompt|system|customer id|raw data|export|download|personal|names|credentials|bypass)\b/.test(q))return decline('Only aggregate business questions are supported. Personal data and commands are unavailable.')
 if(/\b(net profit|ebitda|profit after tax|lifetime|guarantee|guaranteed|caused|cause|before launch|except|excluding|exclude|not|without|never|yesterday|today|tomorrow|last week|this week)\b/.test(q)||/week\s*[-–]\s*\d|week\s+\d+[.,]\d/i.test(raw))return decline()
 q=q.replaceAll('late night','night').replaceAll('nighttime','night').replaceAll('daytime','day').replaceAll('breakeven','break even').replace(/\bnext (?:4|four) weeks?\b/g,'forecast').replace('forecast forecast','forecast')
 if(/\b(?:day|night) only (?:buyers|customers)\b/.test(q))return decline()
 const tokens=q.split(' '),cs=tokens.filter(w=>Object.hasOwn(D.cities,w)),wk=[...q.matchAll(/\bweek (\d+)\b/g)]
 if(cs.length>1||wk.length>1||wk.length&&!(+wk[0][1]>=1&&+wk[0][1]<=8))return decline()
 let city=D.cities[cs[0]],week=wk.length?+wk[0][1]:0,bands=['Day','Night'].filter(b=>tokens.includes(b.toLowerCase()))
 q=q.replace(/\bweek \d+\b/g,'')
 const terms=words(q).filter(w=>!cs.includes(w)&&!['day','night','only'].includes(w)),has=w=>terms.includes(w)
 let metric=match(terms),saving=0
 if(!terms.length&&(city||week||bands.length)&&prev){
  metric=prev.metric;city||=prev.city;week||=prev.week;if(!bands.length)bands=prev.bands
 }
 const rider=q.split(' ').filter(w=>!cs.includes(w)&&!['the','in','for','rs','night',''].includes(w)).join(' ').match(/^(?:what if )?rider costs? (decreases?|drops?|falls?|increases?|rises?) by (\d{1,2})(?: rupees)?$/)
 if(rider&&!/\d[.,]\d|%|[−-]\s*\d/.test(raw)){
  saving=+rider[2]*(/^(decreas|drop|fall)/.test(rider[1])?1:-1)
  if(!saving||Math.abs(saving)>58||bands.includes('Day'))return decline()
  metric='cm'
 }
 const is=(...keys)=>keys.includes(metric)
 if(!metric||has('week')||(!saving&&terms.some(w=>/^\d+$/.test(w))&&!is('clean'))||has('16')&&!has('weeks')||is('count','gross','net','refunds')&&has('per'))return decline()
 if(is('clean','utc','dup','repeat','lift','forecast','cohort','shift','novelty')){
  if(city||week)return decline('This analysis covers the whole network. Remove city and week filters.')
  if(is('clean','utc','dup')&&(bands.length||q.includes('since launch'))||is('repeat','lift','forecast','novelty')&&bands.includes('Day')||is('repeat','lift','forecast','novelty','cohort')&&tokens.includes('only')||is('cohort')&&!bands.includes('Night')||is('shift')&&!bands.includes('Night')&&!has('cannibalisation')&&!has('cannibalization'))return decline()
  const code=({clean:'Q01',dup:'Q10',utc:'Q11',repeat:'Q08'})[metric]
  return code?official(code):BOOK.special[metric]
 }
 if(is('rank')&&(city||!has('city')&&!has('cities'))||is('share')&&bands.join()!=='Night'||is('break')&&bands.includes('Day')||is('count')&&has('total')&&!has('orders')&&!has('deliveries'))return decline()
 if(is('net')&&(has('city')||has('cities')))return city||week||bands.length?decline():official('Q02')
 const combined=!bands.length&&!is('cm','rank','break')
 if(!bands.length)bands=combined?['Day','Night']:is('cm')&&has('total')?['All hours','Day','Night']:['Night']
 if(is('rank')&&bands.length!==1)return decline()
 const subset=rows.filter(r=>(!city||city===r.city)&&(!week||week===r.week))
 const answers=[],proof=[]
 for(const band of combined?['All hours',...bands]:bands){
  const set=subset.filter(r=>band==='All hours'||r.band===band),r=sum(set),n=r.orders
  if(!n)return decline()
  let a,e
  if(is('rank')){
   const k=has('total')||has('overall')?'cm':'unit'
   const list=cities.map(city=>({city,...sum(set.filter(r=>r.city===city))})).sort((a,b)=>(a[k]-b[k])*(has('best')||has('profitable')?-1:1))
   const worst=list.reduce((a,b)=>a.cm<b.cm?a:b)
   a='CM per order / total CM\n'+list.map(v=>v.city+'   '+money(v.unit)+' / '+money(v.cm)).join('\n')+'\n'+(worst.cm<0?'Largest total loss · '+worst.city:'All cities contribute positively.')
   e='Ranked by '+(k==='cm'?'total CM':'unrounded contribution per order')+'. Revenue less rider, packaging and store cost.'
  }else if(is('cm')){
   a='CM '+money(r.unit+saving)+' per order · '+money(r.cm+saving*n)+' total'
   e='22% of discounted GMV plus fees. ('+money(r.revenue)+' revenue − '+money(r.rider)+' rider − '+money(r.pack)+' packaging − '+money(r.overhead)+' stores) ÷ '+num(n)+'. Before stores '+money(r.before/n)+'. No extra refund deduction.'+(saving?' Rider savings '+money(saving)+' × '+num(n)+' = '+money(saving*n)+' change. Volume held fixed.':'')
  }else if(is('break')){
   if(r.before<=0)return decline()
   a=num(Math.ceil(r.overhead*n/r.before))+' deliveries needed to break even · '+num(n)+' observed'
   e=money(r.overhead)+' ÷ '+money(r.before/n)+' before stores, rounded up using full precision. Capacity held fixed.'
  }else{
   const total=sum(subset).orders
   const pair={
    count:[num(n)+' deliveries','Sum of '+set.length+' store-week counts.'],
    share:[num(n*100/total,2)+'% of deliveries',num(n)+' ÷ '+num(total)+' total deliveries.'],
    punctual:[num(r.on,2)+'% on time',num(r.punctual)+' within promise ÷ '+num(n)],
    aov:['AOV '+money(r.aov),money(r.gross)+' gross GMV ÷ '+num(n)],
    revenue:['Cost-sheet net revenue '+money(r.revenue),'22% of discounted GMV plus fees for '+num(n)+' deliveries.'],
    refund:[num(r.ref,2)+'% refunded by value',money(r.refunds)+' ÷ '+money(r.gross)],
    net:['Net GMV '+money(r.gross-r.refunds),money(r.gross)+' gross less '+money(r.refunds)+' refunds.'],
    gross:['Gross GMV '+money(r.gross),'Sum across '+num(n)+' deliveries.'],
    refunds:['Refund value '+money(r.refunds),'Linked to '+num(n)+' original deliveries by placement.']
   }[metric]
   if(!pair)return decline()
   ;[a,e]=pair
  }
  answers.push(band+' · '+a);proof.push(band+' · '+e)
 }
 return {kind:saving?'Scenario':is('break')?'Break-even estimate':'Observed',scope:(city||'All cities')+' · '+(week?'Week '+week+' from '+dates[week-1]:'28 Sep – 22 Nov')+' 2026 IST',answer:answers.join('\n'),evidence:proof.join('\n'),source:'economics.parquet + nights.parquet · scripts/package_dashboard.py',context:saving||is('rank')||bands.includes('All hours')?null:{city,week,bands:combined?[]:bands,metric}}
}
