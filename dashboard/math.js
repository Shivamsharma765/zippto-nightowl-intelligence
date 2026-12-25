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
