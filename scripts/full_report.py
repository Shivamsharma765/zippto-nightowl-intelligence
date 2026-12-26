"""Run after answers.py and cfo.py. Keep the original one-page memo intact."""
import io, re, csv
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader, PdfWriter

root=Path("reports")
md=(root/"answers.md").read_text(encoding="utf8")
parts=re.split(r"^## Q\d+ \| ",md,flags=re.M)
blocks=re.findall(r"```sql\n(.*?)\n```",md,re.S)
questions=[s.replace("**","") for s in re.findall(r"^\d+\. (.*)",Path("data/raw/questions.md").read_text(encoding="utf8"),re.M)]
records=list(csv.DictReader((root/"answers.csv").open(encoding="utf-8-sig")))
assert len(questions)==len(records)==12 and len(blocks)==len(parts)==13
for name,file in [('R','segoeui'),('B','segoeuib'),('M','consola')]:
    fm.registerFont(TTFont(name,'C:/Windows/Fonts/'+file+'.ttf'))
buf=io.BytesIO()
c=Canvas(buf,pagesize=A4,invariant=1)
W,H=A4
navy,teal,grey,light='#122C43','#006F67','#455D70','#EDF4F5'
def box(x,y,w,h,color):
    c.setFillColor(HexColor(color)); c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def text(x,y,s,size=10,font='R',color=navy):
    assert x+fm.stringWidth(s,font,size)<W-22,(x,s)
    c.setFont(font,size); c.setFillColor(HexColor(color)); c.drawString(x,H-y,s)
def para(y,s,size=10,font='R',x=36,width=523,color=grey):
    line=''
    for word in s.split():
        if fm.stringWidth(line+' '+word,font,size)>width:
            text(x,y,line,size,font,color); y+=size*1.34; line=''
        line=(line+' '+word).strip()
    text(x,y,line,size,font,color)
    return y+size*1.34
def page(n,title):
    box(36,29,28,4,teal)
    text(36,50,'ZIPPTO   /   NIGHT OWL                                      INDIA AI OPEN    •    ROUND 2',9,'B',teal)
    text(36,81,title,22,'B')
    box(36,798,523,1,'#D7E3E6')
    text(36,818,'Zippto v1.1    /    Placement time in IST    /    Money in INR',9,'R',grey)
    text(516,818,f'{n:02}   /   08',9,'B',teal)
def code(y,sql):
    lines=sql.splitlines()
    size=min(9.3,500/max(fm.stringWidth(l,'M',1) for l in lines))
    assert size>=8
    height=15+len(lines)*size*1.24
    box(36,y,523,height,light); box(36,y,2,height,teal)
    for i,line in enumerate(lines):
        text(46,y+6+size+i*size*1.24,line,size,'M')
    return y+height
def table(y,rows,size=9.4):
    widths=[max(fm.stringWidth(v,'B',size) for v in col)+14 for col in zip(*rows)]
    assert sum(widths)<=523
    extra=(523-sum(widths))/len(widths)
    for j,row in enumerate(rows):
        box(36,y,523,18,navy if j==0 else (light if j%2 else '#F8FAFB'))
        x=43
        for v,w in zip(row,widths):
            text(x,y+12.5,v,size,'R' if j else 'B',navy if j else '#ffffff')
            x+=w+extra
        y+=18
    return y
page(2,'What supports the decision?')
y=112
for title,paragraphs in [
 ('M1    Data quality and cleaning',[
 'Of 340,249 raw events, 3,702 were extra copies. Removing those first left 336,547 events. Separating 900 test events, 8,661 cancellations and 10,005 refund events left 316,981 distinct deliveries over 16 weeks. The original files remain unchanged.',
 'Convert the 102,224 UTC timestamps to IST before classifying orders. Map 13 city labels to four cities using the store register. A total of 102,359 raw city labels differ from their store label. These checks overlap the event counts above.',
 'Link negative refund events to the original order and express their value as a positive deduction from GMV. Count each delivery once. The cost sheet does not establish refund liability, so the memo tests both a 22% margin reversal and full platform loss.']),
 ('M4    Free delivery raised demand and reduced contribution',[
 'Keep all 42,000 assigned customers, including 33,032 with no night order. Assuming equal allocation, the split is plausible (chi-square p = 0.339). Prior activity differed after Holm adjustment (p = 0.0156). Adjustment gave a similar demand result. The assignment algorithm is undocumented.',
 'Night orders per assigned user rose 14.85% (95% interval 10.09% to 19.83%, two-sided Welch p < 0.001 for the difference). Night contribution fell ₹12.48 per assigned user (95% interval −₹14.16 to −₹10.80). Combined day and night contribution fell ₹7.47 at unchanged capacity.',
 'Lift declined from 31.90% in weeks 1–2 to 9.37% in weeks 3–8. The weekly gap shrank by 0.01756 orders per assigned user (95% interval for the change −0.02227 to −0.01284). This exploratory split supports fading. It cannot isolate novelty from other changes.']),
 ('M7    AI judgment and independent checks',[
 'The participant supplied the brief, constraints and review feedback. OpenAI Codex wrote SQL and Python, built the dashboards, tested calculations and drafted this report. Automated checks are separate from personal review.',
 'An early experiment calculation omitted 1,666 assigned users because missing order counts were excluded from the mean. Treating those counts as zero restored the full denominators and changed lift from 14.32% to 14.85%. Q12 counts matched IDs to preserve zero buyers. Independent raw CSV checks matched all twelve answers.',
 'The local chatbot retrieves verified results and uses scoped arithmetic. Check the displayed scope and evidence before relying on an answer. A matching result cannot resolve missing accounting rules.'])]:
    text(36,y,title,13,'B',teal); y+=21
    for s in paragraphs:y=para(y,s,10.3)+6
    y+=14
assert y<788,y
for x,label,url in [(36,'Dashboard and Streamlit','https://zippto-nightowl-intelligence.vercel.app/'),(380,'Source and verification','https://github.com/Shivamsharma765/zippto-nightowl-intelligence')]:
    text(x,778,label,10,'B',teal);c.linkURL(url,(x,H-783,x+132,H-765))
c.showPage()
page(3,'Twelve answers at a glance')
y=para(108,'Night covers 00:00–03:59 IST. Day covers all other hours. The launch period runs from 28 September through 22 November 2026. Q01 spans all 16 weeks. Q10 and Q11 count raw events.')
answers=[
 ('Clean deliveries','316,981'),('Net GMV leader','Bengaluru · ₹32,123,771.74'),('Night share','16.89% of 173,726 deliveries'),
 ('Average order value','Night ₹475.08    /    Day ₹575.30'),('On time','Night 80.31%    /    Day 66.58%'),
 ('Contribution per order','Night −₹21.52    /    Day ₹97.17'),('Lowest night CM per order','Hyderabad · −₹52.14'),
 ('Night repeat rate','7,687 of 8,968 buyers · 85.72%'),('Refund rate by value','Night 2.72%    /    Day 1.81%'),
 ('Duplicate rows removed','3,702'),('UTC timestamps','102,224'),('Night orders per user','Free 0.746706    /    Control 0.650129    /    +14.85%')]
y=table(y+7,[['ID','Measure','Result','Page']]+[[f'Q{i+1:02}',a,b,str(4+i//3)] for i,(a,b) in enumerate(answers)])+31
text(36,y,'Shared DuckDB setup',14,'B',teal)
y=para(y+21,'Run scripts/build.py with the authorized archive, then execute these views once from the project root. The following four pages pair each question with its full result and SQL. The fixed-cost calendar includes enabled store-nights with no orders.')
assert code(y+5,blocks[0])<790
c.showPage()
for group,title in enumerate(['Order volume and net sales','Basket size, service and margin','City losses, loyalty and refunds','Audit counts and fee experiment']):
    page(4+group,title)
    y=108
    for i in range(group*3+1,group*3+4):
        text(36,y,f'Q{i:02}',11,'B',teal)
        y=para(y,questions[i-1],10.7,'B',70,487,navy)+4
        rows=[[v.strip() for v in line.strip('|').split('|')] for line in parts[i].splitlines() if line.startswith('|') and '---' not in line]
        y=table(y,rows,9.1)
        method=records[i-1]['method'].replace('See the Phase 2 sensitivity analysis.', 'See page 1 for refund sensitivity.').replace('Statistical inference belongs to Phase 4.','See page 2 for inference.')
        y=para(y+14,method,9.4)+3
        y=code(y,blocks[i])+25
    assert y-25<790,(group,y)
    c.showPage()
import csv, duckdb
page(8,'Where the margin goes')
y=para(108,'Since launch • INR per order, except order counts. Revenue is 22% of discounted GMV plus delivery fees. Subtract rider, packaging and allocated store costs for contribution (CM).')
detail=duckdb.sql(Path('scripts/hour_city.sql').read_text(encoding='utf8')).fetchall()
assert sum(r[2] for r in detail)==173726
assert abs(sum(r[2]*r[-1] for r in detail if r[1]=='00–03')+631513.43)<.01
with (root/'hour_city.csv').open('w',newline='',encoding='utf8') as f:
    out=csv.writer(f)
    out.writerow('city hours_ist orders gmv discount fee revenue rider packaging store cm'.split())
    out.writerows(detail)
rows=[['City','IST','Orders','GMV','Disc.','Fee','Rev.','Rider','Pack','Store','CM']]
for city,h,n,*values in detail:
    rows.append([city,h,f'{n:,}',*[f'{v:.2f}' for v in values]])
y=table(y+6,rows,7.6)
y=para(y+16,'Night means 00–03 IST. The 22–23 band belongs to daytime under the brief. No orders occurred at 04–05, so margin per order there is undefined. Values are rounded independently.',9)
text(36,y+18,'Free delivery versus control',13,'B',teal)
effects={r['metric']:r for r in csv.DictReader((root/'experiment/effects.csv').open())}
rows=[['Outcome','Control','Free','Change','95% CI for change','p']]
for key,label in [('buyer','Night buyers (%)'),('orders','Night orders / user'),('aov','Night AOV'),('night_cm','Night CM / user'),('all_cm','All-hours CM / user')]:
    r=effects[key]
    a,b,d,l,h=[float(r[k])*(100 if key=='buyer' else 1) for k in ['control','free_delivery','difference','low95','high95']]
    pv=float(r['p'])
    digits=4 if key=='orders' else 2
    rows.append([label,f'{a:.{digits}f}',f'{b:.{digits}f}',f'{d:+.{digits}f}',f'{l:.{digits}f} to {h:.{digits}f}','<0.001' if pv<.001 else f'{pv:.3f}'])
y=table(y+29,rows,8.6)
y=para(y+17,'Conversion change is in percentage points. Per-user measures include all assigned customers, even those with no purchases. Incremental CM excludes shared fixed store costs. Intervals are pointwise.',9)
y=para(y+5,'AOV divides night GMV by night orders. The delta method groups orders by customer to account for repeat purchases. Buyer mix can change. Neither conversion nor AOV shows a clear lift at 5%.',9)
assert y<790,y
c.showPage()
c.save()
memo=PdfReader(root/'Zippto_CFO_memo.pdf')
writer=PdfWriter()
writer.append(memo); writer.append(PdfReader(buf))
writer.add_metadata({'/Title':'Zippto Night Owl | CFO memo and 12 business questions','/Author':'Zippto analytics'})
for i,title in enumerate(['CFO decision memo','M1, M4 and M7','Answer index and SQL setup','Q01 – Q03','Q04 – Q06','Q07 – Q09','Q10 – Q12','Margin and experiment detail']):
    writer.add_outline_item(title=title,page_number=i)
dest=root/'Zippto_Full_Report.pdf'
writer.write(dest)
doc=PdfReader(dest)
assert len(doc.pages)==8 and doc.pages[0].extract_text()==memo.pages[0].extract_text()
compact=lambda s:''.join(s.split())
for i,sql in enumerate(blocks):
    content=compact(doc.pages[2 if i==0 else 3+(i-1)//3].extract_text())
    assert compact(sql) in content,i
    if i:
        assert compact(questions[i-1]) in content,i
        for cell in re.split(r' / |, (?=[a-z_]+=)',records[i-1]['answer']):
            assert compact(cell.split('=',1)[-1]) in content,cell
print('Validated eight pages, original memo, 12 questions, result values and 13 SQL blocks.')
