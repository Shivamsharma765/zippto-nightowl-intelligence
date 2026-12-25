let messages=[],busy=false
function chat(){
 return hero('Ask the data / Local TF-IDF','What would you like to check?','Ask about economics, the fee experiment, daytime behaviour or demand. Q1–Q12 include the verified SQL. Questions stay in this tab.')+
 card('Ask Zippto','28 Sep – 22 Nov 2026 IST unless stated. One city and week (1–8) per question. Margin and break-even default to Night. Try “And Mumbai?” to follow up.',
 '<details '+(!messages.length?'open':'')+'><summary>Suggested questions and supported filters</summary><p>Bengaluru, Hyderabad, Mumbai, Gurugram · Day or Night · Rider cost changes of ₹1 to ₹58 per night delivery.</p><div class="lineup">'+D.choices.map((s,i)=>'<button class="ctl" onclick="send(D.choices['+i+'])">'+s+'</button>').join('')+'</div></details><button class="ctl" onclick="messages=[];render()">Clear conversation</button><div id="messages">'+messages.map(([q,r])=>'<section><b>'+escapeHTML(q)+'</b><p>'+escapeHTML([r.kind,r.scope].filter(Boolean).join(' · '))+'</p><p>'+escapeHTML(r.answer)+'</p>'+(r.source?detail('Evidence and calculation','<p>'+escapeHTML(r.evidence)+'</p><p>Source · '+escapeHTML(r.source)+'</p>'+(r.sql?'<pre>'+escapeHTML(r.sql)+'</pre>':'')):'')+'</section>').join('')+'</div><form id="chat"><input id="question" aria-label="Ask one question" maxlength="350" required placeholder="Hyderabad night CM per order"><button class="ctl">Send ↗</button></form>')
}
async function send(q){
 if(busy||!q.trim())return
 busy=true
 try{
  const r=await ask(q,messages.at(-1)?.[1].context)
  messages.push([q,r]);messages=messages.slice(-12)
  if(page===5){render();$('#question').focus();$('#messages section:last-child').scrollIntoView({block:'center'})}
 }finally{busy=false}
}
function render(){
 charts=[]
 all('#tabs button').forEach((b,i)=>b.setAttribute('aria-pressed',page===i))
 filters()
 $('#view').innerHTML=[operations,operations,experiment,daytime,forecast,chat][page]()
 if($('#ranks')){
  rankTable()
  $('#search').oninput=e=>{search=e.target.value;rankTable()}
  $('#rank').onchange=e=>{rank=e.target.selectedIndex+1;desc=false;rankTable()}
 }
 if(page===3)$('#field').onchange=e=>{field=['frequency','spend','contribution'][e.target.selectedIndex];render()}
 if(page===4){
  $('#level').onchange=e=>{level=parseInt(e.target.value);render()}
  $('#volume').oninput=$('#delta').oninput=()=>{
   volume=+$('#volume').value;delta=+$('#delta').value
   $('#vol').textContent=num(volume);$('#diff').textContent=money(delta);$('#scenario').innerHTML=scenario()
  }
 }
 if(page===5)$('#chat').onsubmit=e=>{e.preventDefault();send($('#question').value)}
}
$('#tabs').innerHTML=pages.map(name=>'<button>'+name+'</button>').join('')
all('#tabs button').forEach((b,i)=>b.onclick=()=>{page=i;search='';render()})
render()
