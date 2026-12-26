import fs from 'node:fs'
import assert from 'node:assert/strict'
const read=path=>fs.readFileSync(path,'utf8')
const D=JSON.parse(read('dashboard/snapshot.json'))
const html=read('dist/index.html')
for(const mode of ['analytics','python','overview']) assert(html.includes('data-mode="'+mode+'"'))
assert(html.includes('embedded.srcdoc=runtimeMarkup'))
assert(!/href="\.\/(explore|streamlit)\.html"/.test(html))
for(const name of ['explore','streamlit'])assert(read('dist/'+name+'.html').includes('url=./'))
new Function(html.split('<script>')[1].split('</script>')[0])
const {ask,rows,sum,selectedRows,repeatPair}=new Function('D',read('dashboard/math.js')+'\n'+read('dashboard/local-chat.js')+'\nreturn {ask,rows,sum,selectedRows,repeatPair}')(D)
let errors=0
const [cases,checks]=JSON.parse(read(0))
for(const [f,[orders,gmv,cm,twice,buyers]] of checks){
 const r=sum(selectedRows(f).filter(a=>a.band===f.band))
 assert.equal(r.orders,orders)
 assert(Math.abs(r.gross-gmv)<.005 && Math.abs(r.cm-cm)<.005)
 assert.deepEqual(repeatPair(f),[twice,buyers])
}
console.log(checks.length,'M5 slices matched independent DuckDB checks')
for(const [q,value] of cases){
 const a=await ask(q)
 if(value===null?a.kind!=='Clarification':!a.answer.includes(value)){
  console.error(q,value,a.answer.slice(0,110));errors++
 }
}
for(const q of D.choices)assert.notEqual((await ask(q)).kind,'Clarification',q)
const x=await ask('Mumbai night CM per order'),y=await ask('And Hyderabad?',x.context)
assert.match(y.answer,/−₹52.14/)
assert.match((await ask('Day?',y.context)).answer,/₹97.14/)
const [header,...lines]=read('reports/summary.csv').trim().split(/\r?\n/)
for(const line of lines){
 const r=Object.fromEntries(header.split(',').map((k,i)=>[k,line.split(',')[i]]))
 const slice=rows.filter(a=>a.band===r.band&&(r.market==='All'||a.city===r.market))
 for(const [rate,col] of [[0,'cm_sheet'],[.22,'cm_reversed'],[1,'cm_full_loss']]){
  const t=sum(slice,rate)
  assert.equal(t.orders,+r.orders)
  assert(Math.abs(t.cm-r[col])<.005,col)
 }
}
assert.equal(errors,0)
console.log(cases.length,'prompt checks, all suggestions, follow-ups and 30 contribution scenarios passed')
