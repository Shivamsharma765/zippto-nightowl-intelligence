const $=q=>document.querySelector(q),all=q=>[...document.querySelectorAll(q)]
const palette=['#ff476a','#CDCBCA','#ffa1b4']
let charts=[],loader
function chart(labels,series,options={}){
 const id=charts.push({labels,series,options})-1
 const {low=[],high=[],water=false,marker}=options
 let totals=[0]
 if(water)series[0].y.slice(0,-1).forEach(n=>totals.push(totals.at(-1)+n))
 const values=[...series.flatMap(s=>s.y),...low,...high,...(water?totals:[]),...(options.zero?[0]:[])].filter(n=>n!=null)
 const min=Math.min(...values),max=Math.max(...values),pad=(max-min)*.12||1
 const x=i=>58+(i+.5)*510/labels.length,y=n=>20+190*(max+pad-n)/(max-min+2*pad)
 const points=a=>a.map((v,i)=>v==null?'':x(i)+','+y(v)).join(' ')
 const fmt=n=>num(n,options.digits??2)+(options.suffix||'')
 let svg=''
 for(let i=0;i<=4;i++){
   const val=max-(max-min)*i/4,Y=y(val)
   if(max===min&&i)break
   svg+='<path d="M54 '+Y+'H575" stroke="#383838"/><text x="49" y="'+(Y+4)+'" text-anchor="end">'+num(val,Math.abs(max-min)<5?2:0)+'</text>'
 }
 if(marker)svg+='<path stroke="#aaa" stroke-dasharray="4" d="M'+(58+510*marker/labels.length)+' 14v200"/>'
 if(low.length&&!options.forecast)svg+='<polygon fill="#ff17492b" points="'+points(high)+' '+points(low).split(' ').reverse().join(' ')+'"/>'
 if(water){
  series[0].y.forEach((n,i)=>{
    const start=i===labels.length-1?0:totals[i],end=start+n
    svg+='<rect x="'+(x(i)-25)+'" y="'+y(Math.max(start,end))+'" width="50" height="'+Math.max(1,Math.abs(y(end)-y(start)))+'" rx="3" fill="'+(n<0?palette[0]:palette[1])+'"/><text text-anchor="middle" x="'+x(i)+'" y="'+(y(Math.max(start,end))-7)+'">'+fmt(n)+'</text>'
    if(i<labels.length-1)svg+='<path stroke="#999" stroke-dasharray="3" d="M'+(x(i)+25)+' '+y(end)+'h35"/>'
  })
 }else series.forEach(({y:a},j)=>{
   svg+='<polyline fill="none" stroke="'+palette[j]+'" stroke-width="'+(options.focus===j?4:2.5)+'" points="'+points(a)+'"/>'
   a.forEach((v,i)=>{
    if(v==null)return
    if(options.forecast&&high[i]!=null)svg+='<path stroke="'+palette[j]+'" d="M'+x(i)+' '+y(high[i])+'V'+y(low[i])+'m-6 0h12M'+(x(i)-6)+' '+y(high[i])+'h12"/>'
    svg+='<circle cx="'+x(i)+'" cy="'+y(v)+'" r="4" fill="'+palette[j]+'"/>'
   })
 })
 const tips=labels.map((label,i)=>label+' · '+series.filter(s=>s.y[i]!=null).map(s=>s.name+' '+fmt(s.y[i])).join(' · ')+(low[i]!=null?' · '+fmt(low[i])+' to '+fmt(high[i]):''))
 labels.forEach((label,i)=>{
  if(labels.length<=10||i%2===0)svg+='<text text-anchor="middle" x="'+x(i)+'" y="237">'+label+'</text>'
  svg+='<rect tabindex="0" class="hit" aria-label="'+tips[i]+'" x="'+(58+510*i/labels.length)+'" y="0" width="'+510/labels.length+'" height="240"><title>'+tips[i]+'</title></rect>'
 })
 return '<div class="chart"><div class="legend">'+series.map((s,i)=>'<span style="color:'+palette[i]+'">● '+s.name+'</span>').join('')+'<button class="ctl" data-plot="'+id+'">Expand ↗</button></div><svg viewBox="0 0 590 250">'+svg+'</svg><div class="readout">'+tips.at(-1)+'</div></div>'
}
async function expand(i){
 const {series,labels,options:o}=charts[i],p=$('#plot')
 $('dialog').showModal();p.textContent='Opening interactive Plotly chart…'
 try{
  if(!loader)loader=new Promise((ok,no)=>{
   const script=document.createElement('script')
   script.src='https://cdn.plot.ly/plotly-3.2.0.min.js'
   script.onload=ok;script.onerror=no;document.head.append(script)
  })
  await loader
  const traces=series.map((s,j)=>({type:'scatter',mode:'lines+markers',name:s.name,x:labels,y:s.y,line:{color:palette[j]}}))
  if(o.water)Object.assign(traces[0],{type:'waterfall',measure:['absolute','relative','relative','relative','relative','total'],increasing:{marker:{color:palette[1]}},decreasing:{marker:{color:palette[0]}},totals:{marker:{color:palette[2]}}})
  if(o.forecast)traces[1].error_y={type:'data',symmetric:false,array:o.high.map((n,i)=>n-series[1].y[i]),arrayminus:o.low.map((n,i)=>series[1].y[i]-n)}
  else if(o.low)traces.unshift({x:labels,y:o.high,name:'Upper',mode:'lines',line:{width:0}},{x:labels,y:o.low,name:'Lower',fill:'tonexty',fillcolor:'#ff17492b',mode:'lines',line:{width:0}})
  p.replaceChildren()
  await Plotly.newPlot(p,traces,{paper_bgcolor:'#111',plot_bgcolor:'#111',font:{color:'#eee'},height:innerHeight*.68,margin:{l:58,r:18,t:35,b:75},legend:{orientation:'h'},xaxis:{type:'category'},yaxis:{gridcolor:'#333'},hovermode:'x unified',shapes:o.marker?[{type:'line',xref:'x',yref:'paper',x0:o.marker-.5,x1:o.marker-.5,y0:0,y1:1,line:{color:'#aaa',dash:'dot'}}]:[]},{responsive:true,displaylogo:false})
 }catch{loader=null;p.textContent='Plotly could not load. Close this window to use the built-in chart.'}
}
function hover(e){if(e.target.matches('.hit'))e.target.closest('.chart').querySelector('.readout').textContent=e.target.getAttribute('aria-label')}
for(const ev of ['pointerover','pointerdown','focusin'])document.addEventListener(ev,hover)
document.addEventListener('click',e=>{if(e.target.hasAttribute('data-plot'))expand(+e.target.dataset.plot)})
