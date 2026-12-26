"""Run from repository root after Phases 2 and 4. Windows Segoe UI fonts."""
from pathlib import Path
import csv, duckdb
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from pypdf import PdfReader

with open('reports/summary.csv') as f:
    rows={r['market']:r for r in csv.DictReader(f) if r['band']=='Night'}
with open('reports/experiment/effects.csv') as f:
    effects={r['metric']:r for r in csv.DictReader(f)}
assert round(float(rows['All']['cm_sheet']),2)==-631513.43
assert round(float(effects['all_cm']['difference']),2)==-7.47
stats=duckdb.sql("""with by_store as (
 select city,store_id,count(*) n,sum(cm_sheet) cm,sum(variable_cm) v
 from 'data/processed/economics.parquet' where band='Night' and since_launch group by all
), grid as (select city,count(*) slots,sum(fixed_cost) AS expense from 'data/processed/nights.parquet' group by city)
select city,sum(n)/slots actual,expense*sum(n)/sum(v)/slots needed,
 (expense/sum(v)-1)*100 growth,countif(cm>0) positive,sum(cm) total
 from by_store join grid using(city) group by city,slots,expense""").fetchall()
cities={r[0]:r[1:] for r in stats}
assert sum(r[3] for r in cities.values())==1
for city,r in cities.items():
    assert abs(float(r[-1])-float(rows[city]['cm_sheet']))<.001
assert round(sum(float(cities[k][-1]) for k in ('Gurugram','Hyderabad'))/float(rows['All']['cm_sheet'])*100)==84
for key,file in [('R','segoeui'),('B','segoeuib')]:
    fm.registerFont(TTFont(key,'C:/Windows/Fonts/'+file+'.ttf'))
dest='reports/Zippto_CFO_memo.pdf'
p=canvas.Canvas(dest,pagesize=A4,invariant=1)
p.setTitle('Zippto Night Owl | CFO decision memo')
p.setAuthor('Zippto | Analytics')
W,H=A4
navy='#122C43'; teal='#006F67'; grey='#455D70'; red='#AC392D'; light='#D7E3E6'
def box(x,y,w,h,c):
    p.setFillColor(HexColor(c));p.rect(x,H-y-h,w,h,fill=1,stroke=0)
def line(x,y,s,size=10,font='R',color=navy,right=False):
    width=fm.stringWidth(s,font,size)
    assert (x-width if right else x)>15 and (x if right else x+width)<W-15,(s,width)
    p.setFillColor(HexColor(color));p.setFont(font,size)
    (p.drawRightString if right else p.drawString)(x,H-y,s)
def para(y,s,size=10.8,lead=15,x=36,w=523):
    buf=''
    for token in s.split():
        if fm.stringWidth((buf+' '+token).strip(),'R',size)>w:
            line(x,y,buf,size);buf='';y+=lead
        buf=(buf+' '+token).strip()
    line(x,y,buf,size)
    return y
def rule(y): box(36,y,523,.7,light)
box(0,0,W,6,teal)
line(36,35,'ZIPPTO    /    NIGHT OWL                                     CFO DECISION MEMO',9,'B',teal)
line(559,35,'28 Sep – 22 Nov 2026   ·   IST',9,'R',grey,True)
rule(47)
line(36,82,'Keep the ₹25 fee and pause night expansion',22,'B')
assert para(108,'Approve a four-week coverage pilot in Gurugram and Hyderabad. Together they account for 84% of the night loss. Keep Bengaluru and Mumbai at their current footprint while testing ways to improve contribution.')<149
box(36,157,523,75,navy)
for x,label,val in [(50,'NIGHT DELIVERIES','29,343'),(210,'NIGHT CONTRIBUTION','−₹6.32 lakh'),(396,'PER DELIVERY','−₹21.52')]:
    line(x,180,label,8.4,'B','#98E1D4');line(x,212,val,20,'B','#FFFFFF')
line(36,261,'Why night delivery loses money',14,'B')
assert para(282,'Each night delivery contributed ₹48.71 after rider and packaging costs. Keeping 16 stores open for 56 nights cost ₹20.61 lakh, or ₹70.23 per delivery. Only one store covered its night costs over eight weeks. Day deliveries contributed ₹97.17 each under the supplied cost model.')<320
line(36,347,'Where to act first',14,'B')
box(36,359,523,24,'#E9F2F1')
for x,s in [(42,'City'),(181,'Loss / order'),(253,'Loss, ₹'),(325,'Now / BE'),(340,'Recommended action')]:
    line(x,375,s,9,'B',teal,181<=x<=325)
actions={'Gurugram':('Test routing to a nearby store.','Verify that a shift can be saved.'),
'Hyderabad':('Test alternating store closures','where delivery areas overlap.'),
'Bengaluru':('Retain coverage. Test reminders','for repeat buyers at full fee.'),
'Mumbai':('Test larger baskets before adding','capacity or subsidising delivery.')}
for i,(city,action) in enumerate(actions.items()):
    y=400+39*i
    a,b,_,_,cm=cities[city]
    line(42,y+3,city,10,'B')
    line(181,y+3,'₹'+format(-float(rows[city]['sheet_per_order']),'.2f'),10,'R',red,True)
    line(253,y+3,f'{-cm:,.0f}',10,'R',navy,True)
    line(325,y+3,f'{a:.1f} / {b:.1f}',9.6,'R',navy,True)
    for j,s in enumerate(action):line(340,y-2+12*j,s,9.3)
    rule(y+19)
line(36,551,'Now / BE = actual and break-even orders per store per night, holding mix and unit costs constant.',9,'R',grey)
line(36,581,'Free delivery increased orders but cut contribution',14,'B')
assert para(602,'Across 42,000 assigned customers, free delivery lifted night orders by 14.85% (95% CI 10.09% to 19.83%). Lift fell from 31.90% in weeks 1–2 to 9.37% in weeks 3–8. Lost fees and extra fulfilment outweighed merchandise gains. Including daytime purchases, contribution fell ₹7.47 per assigned customer (95% CI ₹1.16 to ₹13.77 lower).')<660
line(36,685,'Conditions for approving savings',14,'B')
assert para(706,'Finance should verify how much of the ₹2,300 nightly store cost can be avoided. Operations should compare pilot stores with unchanged coverage. Expand the pilot only if savings exceed lost contribution and rerouting costs without worsening on-time delivery or refunds.')<750
assert para(763,'Refund liability remains open. Deducting 22% of refunds raises the night loss to ₹7.15 lakh. Absorbing the full amount raises it to ₹10.11 lakh. Finance should confirm who funds refunds.',10.2,14)<797
rule(803)
line(36,820,'Source   Zippto v1.1  /  Delivered orders, cost sheet and fee experiment  /  Contribution excludes unlisted overhead.',8,'R',grey)
line(559,820,'Dashboard',8,'B',teal,True)
p.linkURL('https://zippto-nightowl-intelligence.vercel.app/explore.html',(510,H-825,560,H-809))
p.showPage();p.save()
doc=PdfReader(dest)
assert len(doc.pages)==1
for text in ['₹21.52','Gurugram','14.85%','₹10.11 lakh']:
    assert text in doc.pages[0].extract_text()


assert any(a.get_object().get('/A',{}).get('/URI')=='https://zippto-nightowl-intelligence.vercel.app/explore.html' for a in doc.pages[0]['/Annots'])
