const pages=['Unit economics','Store explorer','Fee experiment','Daytime behaviour','Demand forecast','Ask the data']
const defaultFilters={city:'All cities',store:'All stores',band:'Night',hour:'All',arm:'All groups',start:1,end:8,refund:'Cost sheet'}
const f={...defaultFilters}
let page=0,rank=1,desc=false,search='',tableData,displayData,level=95,volume=B.outlook.at(-1).orders,delta=0,field='frequency'
const refunds={'Cost sheet':0,'Reverse 22%':.22,'Full refund loss':1}
const select=(id,title,opts,v)=>'<label>'+title+'<select id="'+id+'">'+opts.map(x=>'<option '+(x==v?'selected':'')+'>'+x+'</option>').join('')+'</select></label>'
const hero=(scope,title,sub)=>'<section class="intro"><small>'+scope+'</small><h1>'+title+'</h1><p>'+sub+'</p></section>'
const kpis=items=>'<section class="kpis">'+items.map(([a,b])=>'<article><p>'+a+'</p><strong class="'+(String(b).startsWith('−')?'neg':'')+'">'+b+'</strong></article>').join('')+'</section>'
const card=(name,detail,content)=>'<article><h2>'+name+'</h2><p>'+detail+'</p>'+content+'</article>'
const detail=(title,body)=>'<details><summary>'+title+'</summary>'+body+'</details>'
const table=(keys,records)=>'<div class="scroller"><table><thead><tr>'+keys.map(k=>'<th>'+k+'</th>').join('')+'</tr></thead><tbody>'+records.map(a=>'<tr>'+a.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'
const grid=(records,keys)=>table(keys.map(k=>k.replaceAll('_',' ')),records.map(r=>keys.map(k=>typeof r[k]==='number'?num(r[k],Number.isInteger(r[k])?0:2):r[k])))
const range=(n,m)=>Array.from({length:m-n+1},(_,i)=>i+n)
function filters(){
 if(page>1){$('#filters').innerHTML='';return}
 const stores=[...new Set(rows.filter(a=>a.city===f.city).map(a=>a.location))]
 $('#filters').innerHTML=select('city','City',['All cities',...cities],f.city)+(stores.length?select('store','Store',['All stores',...stores],f.store):'')+select('band','Delivery window',['Night','Day'],f.band)+select('hour','Hour band (IST)',['All','00–03','04–05','06–21','22–23'],f.hour)+select('arm','Experiment group',['All groups','Control','Free delivery'],f.arm)+select('start','From week',range(1,8),f.start)+select('end','Through week',range(1,8),f.end)+select('refund','Refund treatment',Object.keys(refunds),f.refund)+'<button onclick="resetFilters()">Reset filters</button>'
 all('#filters select').forEach(el=>el.onchange=()=>{
  f[el.id]=['start','end'].includes(el.id)?+el.value:el.value
  if(el.id==='band')f.hour='All'
  if(el.id==='hour'&&f.hour!=='All')f.band=f.hour==='00–03'?'Night':'Day'
  if(el.id==='city')f.store='All stores'
  if(f.start>f.end){if(el.id==='start')f.end=f.start;else f.start=f.end}
  search='';render();$('#'+el.id).focus({preventScroll:true})
 })
}
function resetFilters(){Object.assign(f,defaultFilters);search='';render()}
const cols=['Area','CM / order','Total CM','Orders','On time %','Refund %','AOV','Store-nights','Idle nights','Total GMV']
function operations(){
 const {city,store,start,end,band,refund}=f,share=refunds[refund]
 const slice=selectedRows(f)
 const chosen=slice.filter(r=>r.band===band)
 const scope=[city,store,band,f.hour==='All'?'Full window':f.hour+' IST',f.arm,refund].join(' / ')
 if(!chosen.length)return hero(scope,'No deliveries in this selection','Weeks '+start+'–'+end+' · No delivered orders were recorded here. Repeat rate and unit metrics are undefined.')+kpis([['Deliveries','0'],['Total GMV',money(0)],['Repeat rate','—'],['CM / order','—']])
 const [twice,buyers]=repeatPair(f)
 const r=sum(chosen,share),n=r.orders
 let out=hero(scope,band+' deliveries '+(r.cm<0?'lose ':'earn ')+money(Math.abs(r.unit))+' per order',dates[start-1]+' – '+['04 Oct','11 Oct','18 Oct','25 Oct','01 Nov','08 Nov','15 Nov','22 Nov'][end-1]+' 2026 · Before store costs '+money(r.before/n)+' per delivery · Store allocation '+money(r.overhead/n))
 out+=kpis([['Deliveries',num(n)],['Contribution',money(r.cm)],['Average order',money(r.aov)],['On time',num(r.on,1)+'%'],['Total GMV',money(r.gross)],['Repeat rate',num(100*twice/buyers,2)+'%']])
 out+='<p class="sample">'+num(twice)+' of '+num(buyers)+' distinct buyers placed at least two delivered orders in this selection. '+(f.arm==='All groups'?'':'Group totals describe deliveries and allocated costs. Use Fee experiment for effects per assigned customer.')+'</p>'
 if(page===0){
  const weeks=range(start,end)
  const series=['Day','Night'].map(name=>({name,y:weeks.map(w=>sum(slice.filter(a=>a.week===w&&a.band===name),share).unit)})).filter(s=>s.y.every(Number.isFinite))
  out+='<div class="panels">'+card('Contribution per order','INR · Week starting',chart(weeks.map(w=>dates[w-1]),series,{zero:true,focus:series.findIndex(s=>s.name===band)}))+card('Where the money goes',band+' · INR per delivery',chart(['Revenue','Rider','Pack','Refund','Store','CM'],[{name:'₹ per delivery',y:[r.revenue,-r.rider,-r.pack,-share*r.refunds,-r.overhead,r.cm].map(v=>v/n)}],{water:true}))+'</div>'
 }
 const area=a=>store!=='All stores'?dates[a.week-1]:city==='All cities'&&!page?a.city:a.city+' · '+a.location
 tableData=[...new Set(chosen.map(area))].map(k=>{
  const t=sum(chosen.filter(a=>area(a)===k),share)
  return [k,t.unit,t.cm,t.orders,t.on,t.ref,t.aov,t.nights,t.idle,t.gross]
 })
 out+=card(page?'Store performance':'Compare operating areas',store==='All stores'?'Select an area to drill down. Store numbers are local to each city.':'Weekly breakdown for this store.',
 '<div class="lineup">'+select('rank','Rank by',cols.slice(1),cols[rank])+'<label>Search breakdown<input id="search" type="search" value="'+escapeHTML(search)+'"></label><button class="ctl" onclick="downloadCSV()">Download CSV ↓</button></div><div id="ranks"></div>')
 return out+detail('How to read these numbers','<p>Night covers 00:00–03:59 IST. Contribution equals 22% of discounted GMV plus delivery fees less rider, packaging and night store costs. Totals are divided by delivered orders. AOV uses gross merchandise value. On time means actual minutes ≤ promised minutes.</p><p>₹2,300 per enabled store-night including zero orders. Store-nights reflect coverage across both groups. Fixed costs follow the original order allocations. This slice includes '+r.nights+' store-nights and '+r.idle+' idle nights. Daytime overhead is unspecified.</p><p>Refund % is refunded rupees divided by gross GMV, attributed to the original placement. The cost sheet leaves refund liability unspecified. Reverse 22% removes merchandise margin on refunds. Full refund loss deducts the entire refund.</p>')
}
function drill(i){
 if(f.store!=='All stores')return
 const [city,store]=displayData[i][0].split(' · ')
 f.city=city;f.store=store||'All stores';search='';render();scrollTo(0,0)
}
function changeRank(i){desc=rank===i?!desc:false;rank=i;$('#rank').value=cols[i];rankTable()}
function rankTable(){
 displayData=tableData.filter(a=>a[0].toLowerCase().includes(search.toLowerCase())).sort((a,b)=>(a[rank]-b[rank])*(desc?-1:1))
 const max=Math.max(...displayData.map(a=>Math.abs(a[rank])))||1
 const val=(x,i)=>num(x,[3,7,8].includes(i)?0:2)
 const drillable=f.store==='All stores'
 $('#ranks').innerHTML=displayData.map((a,i)=>'<button class="rank" '+(drillable?'onclick="drill('+i+')"':'disabled')+'><span>'+a[0]+'</span><span class="track"><i style="background:'+(a[rank]<0?palette[0]:palette[1])+';width:'+100*Math.abs(a[rank])/max+'%"></i></span><span>'+val(a[rank],rank)+'</span></button>').join('')+table(cols.map((k,i)=>i?'<button onclick="changeRank('+i+')">'+k+(i===rank?desc?' ↓':' ↑':'')+'</button>':k),displayData.map((a,i)=>a.map((v,j)=>j?val(v,j):drillable?'<button onclick="drill('+i+')">'+v+'</button>':v)))
}
function downloadCSV(){
 const text=[cols,...displayData.map(row=>row.map(v=>typeof v==='number'?+v.toFixed(2):v))].map(a=>a.join(',')).join('\r\n')
 const link=document.createElement('a');link.href=URL.createObjectURL(new Blob(['\ufeff'+text],{type:'text/csv'}));link.download='zippto_'+f.band.toLowerCase()+'.csv';link.click();setTimeout(()=>URL.revokeObjectURL(link.href),2000)
}
function experiment(){
 return hero('Free delivery / 42,000 assignments / 28 Sep – 22 Nov 2026','More orders, less contribution','Free delivery lifted night orders by 14.85% and reduced night contribution by ₹12.48 per assigned customer, including zero buyers.')+
 kpis([['Control orders / user','0.6501'],['Free orders / user','0.7467'],['Lift · 95% CI','10.09–19.83%'],['Combined CM change','−₹7.47']])+
 '<p>Night conversion rose from 21.18% to 21.53% (+0.35 percentage points, 95% CI −0.43 to +1.14, p=0.377). Night AOV changed from ₹474.54 to ₹475.54 (+₹0.99 before rounding, 95% CI −₹4.21 to +₹6.19, p=0.708). Neither change is statistically clear.</p>'+
 card('The early lift faded','Weekly relative lift · Shading shows individual 95% intervals.',chart(dates,[{name:'Lift',y:E.lift_pct}],{low:E.low_pct,high:E.high_pct,suffix:'%'})+'<p>Weeks 1–2 averaged 31.90% lift. Weeks 3–8 averaged 9.37%. The pattern is consistent with novelty, though its cause remains uncertain.</p><p>Keep the ₹25 fee. The ₹10.05 gain in merchandise margin per assigned customer fell short of ₹16.25 in lost fees and ₹6.28 in extra fulfilment costs.</p>')+
 detail('Experiment design and weekly evidence','<p>20,902 control and 21,098 free-delivery users. Two-sided Welch p &lt; 0.001 for orders. Baseline activity differed by 1.05 percentage points. Adjusting for prior activity and city gave a similar order effect. The assignment process is undocumented.</p><p>Night CM effect 95% CI −₹14.16 to −₹10.80. Combined CM effect −₹13.77 to −₹1.16, assuming unchanged capacity and cost sheet.</p>'+table(['Week','Lift %','Low %','High %','Holm p'],dates.map((v,i)=>[v,...['lift_pct','low_pct','high_pct','holm_p'].map(k=>E[k][i].toPrecision(5))])))
}
function daytime(){
 const groups=B.profiles.filter(a=>a.level_name==='cohort'),[a,b]=groups
 const fields={frequency:'Day orders',spend:'Day GMV (₹)',contribution:'Day contribution (₹)'}
 const c=B.comparisons.find(a=>a.contrast==='night_minus_no_night'&&a.metric==='change_orders')
 return hero('Customers / 16 weeks','Do night buyers spend less by day?','Compare eight weeks before and after launch. Cohorts use post-launch night purchases.')+
 kpis([['Night buyers',num(a.users)],['Also buy by day',num(a.day_buyers)],['Combined CM / night buyer',money(a.combined_unit)],['Gap vs no night',money(a.combined_unit-b.combined_unit)]])+
 card('Daytime behaviour','Week since 3 Aug 2026 · Dotted line marks launch at week 9',select('field','Weekly amount per customer including zeros',Object.values(fields),fields[field])+chart(range(1,16),groups.map(g=>({name:g.label,y:B.weekly.filter(v=>v.cohort===g.label).map(v=>v[field])})),{marker:8,digits:field==='frequency'?3:2})+'<p>Relative change in daytime orders '+num(c.difference,3)+' per buyer (95% CI '+num(c.low95,3)+' to '+num(c.high95,3)+'). The interval includes zero. Self-selection prevents a causal claim about displacement.</p>')+
 card('Post-launch totals per customer','28 Sep – 22 Nov · Combined CM includes existing daytime business.',table(['Group','Customers','Day orders','Day GMV','Day CM','Night CM','Combined CM'],groups.map(g=>[g.label,num(g.users),num(g.frequency,3),...[g.spend,g.day_unit,g.night_unit,g.combined_unit].map(money)])))
}
function scenario(){
 const t=B.outlook.at(-1),rate=t.unit_cm+delta
 return kpis([['Before fixed costs / order',money(rate)],['Scenario CM',money(volume*rate-t.fixed_cost)],['Required deliveries',rate>0?num(Math.ceil(t.fixed_cost/rate)):'Unreachable']])
}
function forecast(){
 const h=B.history,w=B.outlook.slice(0,-1),t=B.outlook.at(-1)
 const pad=k=>[...h.map(()=>null),...w.map(v=>v[k])]
 const labels=[...dates,'23 Nov','30 Nov','07 Dec','14 Dec']
 return hero('Planning / 23 Nov – 20 Dec 2026','Can demand cover night costs?','Network forecast as of 22 Nov. The winning model repeats the last observed week.')+
 kpis([['Deliveries',num(t.orders)],['95% prediction range',num(t.low95)+' – '+num(t.high95)],['Projected CM',money(t.cm)],['Break-even orders',num(t.break_even_orders)]])+
 card('Weekly night deliveries','Bars show weekly prediction intervals. The four-week range above is estimated separately. Only two overlapping full backtests were possible.',select('level','Prediction interval',['95%','80%'],level+'%')+chart(labels,[{name:'Observed',y:h.map(v=>v.orders).concat([null,null,null,null])},{name:'Projected',y:pad('orders')}],{low:pad('low'+level),high:pad('high'+level),forecast:true,digits:0}))+
 card('Stress test the four-week plan','Fixed cost '+money(t.fixed_cost)+' · Constant mix and capacity · Scenarios leave the forecast unchanged.','<div class="lineup"><label>Night deliveries <output id="vol">'+num(volume)+'</output><input id="volume" type="range" min="0" max="30000" value="'+volume+'"></label><label>Change per delivery <output id="diff">'+money(delta)+'</output><input id="delta" type="range" min="-60" max="60" value="'+delta+'"></label></div><div id="scenario">'+scenario()+'</div>')+
 detail('Compare models and inspect city allocations','<p>Balanced MAE weights all horizons equally. Smaller errors are better.</p>'+grid(B.models,['model','balanced_mae','rmse','wape_pct','next_four_total'])+'<p>Base forecast allocated by recent city shares.</p>'+grid(B.cities,['city','projected_orders','fixed_cost','contribution']))
}
