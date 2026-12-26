const {bonus:B,exp:E,BOOK}=D
const rows=D.cells.map(a=>Object.fromEntries(D.fields.map((k,i)=>[k,a[i]])))
const cities=[...new Set(rows.map(r=>r.city))]
const dates=['28 Sep','05 Oct','12 Oct','19 Oct','26 Oct','02 Nov','09 Nov','16 Nov']
const num=(n,k=0)=>n.toLocaleString('en-US',{minimumFractionDigits:k,maximumFractionDigits:k})
const money=n=>(n<0?'−':'')+'₹'+num(Math.abs(n),2)
const columns=['orders','gross','refunds','revenue','rider','pack','overhead','punctual','nights','idle']
function sum(set,share=0){
 const r={}
 for(const c of columns)r[c]=set.reduce((v,a)=>v+Math.round(a[c]*10000),0)/10000
 r.before=r.revenue-r.rider-r.pack-share*r.refunds
 r.cm=r.before-r.overhead
 r.unit=r.cm/r.orders
 r.aov=r.gross/r.orders
 r.on=100*r.punctual/r.orders
 r.ref=100*r.refunds/r.gross
 return r
}
const escapeHTML=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')

const coverage=new Map(rows.map(r=>[[r.city,r.location,r.week,r.band].join('|'),r]))
const segments=D.segments.rows.map(([city,location,week,hour,arm,orders,gross,refunds,revenue,rider,pack,punctual,overhead])=>{
 const band=hour==='00–03'?'Night':'Day'
 const base=coverage.get([city,location,week,band].join('|'))
 return {city,location,week,hour,arm,band,orders,gross,refunds,revenue,rider,pack,punctual,overhead,nights:base.nights,idle:base.idle}
})
function selectedRows({city,store,start,end,hour,arm}){
 // Use the original totals for combined arms. Specific daytime bands have no fixed night costs.
 const source=arm==='All groups'&&(hour==='All'||hour==='00–03')?rows:segments
 return source.filter(r=>(city==='All cities'||r.city===city)&&(store==='All stores'||r.location===store)&&r.week>=start&&r.week<=end&&(arm==='All groups'||arm===r.arm)&&(hour==='All'||hour==='00–03'&&r.band==='Night'||hour===r.hour))
}
function repeatPair({city,store,start,end,hour,arm,band}){
 const scope=store==='All stores'?city:city+'/'+store
 const windowKey=hour==='All'?(band==='Night'?'00–03':'Day'):hour
 return D.segments.repeats[[scope,windowKey,arm].join('|')]?.[(start-1)*(18-start)/2+end-start]||[0,0]
}
