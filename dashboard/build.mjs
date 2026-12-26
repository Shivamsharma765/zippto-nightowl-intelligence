import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
const read=p=>readFileSync(p,'utf8')
const [header,...lines]=read('reports/summary.csv').trim().split(/\r?\n/)
const fields=header.split(',')
const rows=lines.map(line=>{
  const values=line.split(',')
  if(values.length!==fields.length || values.slice(2).some(v=>!Number.isFinite(+v))) throw Error('Unexpected summary format')
  return Object.fromEntries(fields.map((k,i)=>[k,i<2?values[i]:+values[i]]))
})
if(rows.length!==10 || new Set(rows.map(r=>r.market+r.band)).size!==10) throw Error('Missing city or period')
mkdirSync('dist',{recursive:true})
const emit=(name,content)=>writeFileSync('dist/'+name,content)
const repeatMap=JSON.parse(read('dashboard/snapshot.json')).segments.repeats
for(const r of rows){
 const key=[r.market==='All'?'All cities':r.market,r.band==='Night'?'00–03':'Day','All groups'].join('|')
 const [repeat,buyers]=repeatMap[key][7]
 r.repeat=(100*repeat/buyers).toFixed(2)+'%'
}
emit('index.html',read('dashboard/overview.html').replace('__ROWS__',JSON.stringify(rows).replaceAll('<','\\u003c')))
emit('streamlit.html',read('dashboard/index.html'))
emit('app.py',read('dashboard/release.py'))
import {createHash} from 'node:crypto'
const overview=read('dashboard/overview.html')
const bundle=read('dashboard/snapshot.json')
const hash=createHash('sha256').update(read('dashboard/release.py').replaceAll('\r\n','\n')).digest('hex')
if(JSON.parse(bundle).release!==hash)throw Error('Run python scripts/package_fast.py after rebuilding release.py')
const scripts=['math','charts','views','local-chat','ui'].map(n=>read('dashboard/'+n+'.js')).join('\n')
const fast=read('dashboard/fast.html')
 .replace('__STYLE__',()=>overview.split('<style>')[1].split('</style>')[0])
 .replace('__BRAND__',()=>overview.split('<header>')[1].split('<nav')[0])
 .replace('__DATA__',()=>bundle.replaceAll('<','\\u003c'))
 .replace('__JS__',()=>scripts+'\n'+overview.slice(overview.lastIndexOf('document.addEventListener'),overview.lastIndexOf('</script>')))
emit('explore.html',fast)
