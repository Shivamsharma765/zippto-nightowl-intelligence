"""Local TF-IDF retrieval with constrained calculations. No question becomes code."""
import hashlib, re, math
from collections import Counter
from decimal import Decimal as Dec, ROUND_HALF_UP
from datetime import date,timedelta

INTENTS={
 'count':'number of orders|orders received|volume orders|total number of orders|total orders|total deliveries|orders since launch|orders|order count|deliveries|delivered orders|order volume|orders delivered|orders placed',
 'revenue':'revenue|net revenue|total net revenue|total revenue',
 'gross':'gmv|gross gmv|gross merchandise value|total gmv',
 'net':'city highest net gmv|city most net gmv|rank cities by net gmv|total net gmv|net gmv|net merchandise value|gmv after refunds|net gmv by city|rank cities net gmv',
 'cm':'cm per order orders|contribution margin per order orders|delivery profitable|total profit|money losing orders|how much did zippto lose|why does delivery lose money|why is delivery unprofitable|are orders profitable|total cm|cm|contribution|contribution margin|contribution margin per order|cm per order|total contribution margin|profitability|profit|loss|total loss|loss per order|profit per order|profitable|making money|losing money|why losing money|why lose money|why unprofitable|why loss|margin per delivery|why losing money orders|why orders losing money|why orders lose money|money lost|how much money lose',
 'rank':'city most negative contribution margin per order|city highest total loss|city largest loss per order|city losing most money per order|worst city|most negative contribution margin per order city|city loses most money per order|city loses most per order|city worst cm per order|city highest loss per order|rank cities cm per order|city most profitable|best city|city biggest total loss|city largest total loss|city loses most money|city worst contribution margin|city most loss per order|city lowest cm per order|city lost most money overall|city lost most money|city loses most money overall|rank cities total loss|city most negative margin per order',
 'aov':'average order value orders|average order value gmv orders orders|aov orders|average order value|aov|average basket size|average basket value|average gmv per order',
 'punctual':'on time delivery rate orders|on time rate orders|on time percentage orders|on time|on time rate|on time delivery|on time percentage|punctuality|orders on time|on time delivery rate',
 'refund':'refund rate orders|refunds as percentage gmv|refund rate|rate refunds|refunded gmv percentage|refund percentage|refunds percentage|percentage gmv refunded',
 'refunds':'refund amount|refunded gmv|total refunds value|refund value',
 'share':'share orders|order share|percentage orders|share deliveries|orders share',
 'break':'break even|break even orders|orders needed break even|orders need break even|orders to break even|break even volume|orders required break even|orders for break even|break even point',
 'repeat':'repeat rate customers|repeat rate buyers|customers reordered|customers repeat purchase rate|repeat rate|repeat customer rate|repeat customers|repeat purchase rate',
 'lift':'impact free delivery experiment|lift free delivery experiment|lift|free delivery help|statistical significance experiment|free delivery statistically significant|impact free delivery orders|free delivery effect orders|free delivery make money|free delivery increase profit|impact of free delivery on orders|free delivery|free delivery lift|experiment lift|experiment results|experiment|a b test|a b experiment|orders per assigned user|effect free delivery|free delivery profitable|free delivery work|free delivery increase orders|free delivery impact|free delivery experiment|free delivery increase demand',
 'novelty':'novelty|novelty effect|lift fade|delivery lift fade|free delivery lift fade',
 'cohort':'customers|users order|orders customers|profit customers|spending customers|behaviour customers|buyers spend more money|customers spend more money than others|customers buy more during|how often customers order|customers order during|customers spend more money|customers purchase frequency|customers spend|buyers spend|customers order|customers spend more|customers shopping behaviour|customers behaviour|customer behaviour|customers spend more during|customers profitable|customer profitability|customers buy|buyers order',
 'shift':'cannibalisation|cannibalization|orders replace orders|orders reduce orders|cannibalise orders|orders cannibalise sales|delivery cannibalize sales|demand cannibalisation|orders cannibalize orders',
 'forecast':'latest forecast|forecasted orders|demand forecast interval|forecast orders next month|forecasted demand|expected demand forecast|forecast forecast demand|forecast for demand|forecast|forecast demand|demand forecast|forecast orders|projected orders|forecast profitability|forecast profit|forecast loss|projected demand|forecast contribution margin|orders expected|orders forecast demand|forecast interval|prediction interval',
 'utc':'utc|utc timestamps|utc rows|rows utc|rows stamped utc|timestamps utc',
 'dup':'duplicates|duplicate orders|duplicate rows|duplicate order rows|duplicates removed|duplicate rows removed',
 'clean':'orders after cleaning|cleaned orders|cleaned deliveries|delivered orders after cleaning|orders cleaned|orders all 16 weeks|orders after cleaning all 16 weeks|delivered orders all 16 weeks'
}
CITIES={'bengaluru':'Bengaluru','bangalore':'Bengaluru','blr':'Bengaluru','mumbai':'Mumbai','bombay':'Mumbai','hyderabad':'Hyderabad','hyd':'Hyderabad','gurugram':'Gurugram','gurgaon':'Gurugram'}
FILL=set('what which who where how many much did do does are were is was the a an of for in at on from our zippto tell me show give please we us have has since launch compare versus vs and it that there with to about can you during by get'.split())-{'on','by','a'}
def norm(s):
    return ' '.join(re.sub(r'[^a-z0-9]+',' ',s.lower().replace('%',' percentage ').replace('₹',' ')).split())
def clean_words(s):
    return [w for w in norm(s).split() if w not in FILL]
def money(n):
    return ('−' if n<0 else '')+'₹'+format(abs(Dec(str(n))).quantize(Dec('.01'),rounding=ROUND_HALF_UP),',.2f')
class Retriever:
    def __init__(self):
        self.samples=[(key,Counter(clean_words(s))) for key,v in INTENTS.items() for s in v.split('|')]
        freq=Counter(t for _,v in self.samples for t in v)
        self.idf={t:1+math.log((1+len(self.samples))/(n+1)) for t,n in freq.items()}
    def find(self,words):
        q=Counter(words)
        scores={}
        for key,p in self.samples:
            if not q or not q.keys()<=p.keys():continue
            def dot(a,b):
                return sum(a[w]*b[w]*self.idf[w]**2 for w in a)
            score=dot(q,p)/math.sqrt(dot(q,q)*dot(p,p))
            scores[key]=max(score,scores.get(key,0))
        best=sorted(scores,key=scores.get,reverse=True)
        if not best or scores[best[0]]<.79 or (len(best)>1 and scores[best[0]]-scores[best[1]]<.065):
            return None
        return best[0]
matcher=Retriever()
def reply(answer,evidence='',source='',scope='',ctx=None,kind='Observed'):
    return dict(answer=answer,evidence=evidence,source=source,scope=scope,context=ctx,kind=kind)
def decline(msg='Try one metric and one location, such as “Night CM per order in Mumbai”. Use Q1 through Q12 for the competition answers.'):
    return reply(msg,kind='Clarification')
def ask(question,frame,book,previous=None):
    if not isinstance(question,str) or len(question)>350 or not question.strip():
        return decline()
    raw=question.strip()
    if re.search(r'[^\x00-\x7F₹’–]',raw):
        return decline('Try an English question using a supported city name.')
    q=norm(raw)
    key=book['lookup'].get(hashlib.sha256(q.encode()).hexdigest())
    code=re.fullmatch(r'(?:q|question)\s*0?(1[012]|[1-9])',q)
    if code:key=f'Q{int(code[1]):02}'
    def official(k):
        r=book['qa'][k]
        scope={'Q01':'All 16 weeks','Q10':'All raw events','Q11':'All raw events','Q12':'All 42,000 assignments'}.get(k,'Since launch')
        method=r['method']
        if k in ('Q06','Q07'):
            method+=' Revenue = 22% of (GMV minus discount) plus delivery fee. No separate refund deduction in the primary margin.'
        return reply(r['question']+'\n'+r['answer'].replace(' / ','\n'),method,'reports/answers.csv · '+k,scope,kind='Verified SQL') | {'sql':r['duckdb_sql']}
    if key:return official(key)
    if not q:return decline()
    if 'raw' in q.split() and 'utc' not in q.split():
        return decline('I can report aggregate audit counts. Try Q10 for duplicate rows or Q11 for UTC timestamps.')
    if re.search(r'[^a-zA-Z0-9₹%.,?! /’\x27–-]',raw) or re.search(r'\b(ignore|override|instructions|password|token|secret|email|phone|address|sql|execute|select|drop|delete|update|insert|prompt|system|customer id|raw data|export|download|personal|names|credentials|bypass)\b',q):
        return decline('I can only answer aggregate business questions. I cannot provide personal records, run commands or change the data.')
    if re.search(r'\b(net profit|ebitda|profit after tax|lifetime|guarantee|guaranteed|caused|cause)\b',q):
        return decline('This dataset supports contribution and observed comparisons. It cannot establish company net profit, lifetime value, guarantees or causal claims about night availability.')
    if re.search(r'\b(before launch|except|excluding|exclude|not|without|never|yesterday|today|tomorrow|last week|this week)\b',q):
        return decline('Use a positive filter such as Mumbai, Night, Week 2. Relative dates and exclusions are unsupported.')
    q=q.replace('late night','night').replace('nighttime','night').replace('daytime','day').replace('breakeven','break even')
    if re.search(r'\b(?:day|night) only (?:buyers|customers)\b',q):
        return decline('Ask about night customers overall. Exclusive buyer segments are in the Phase 8 profile table.')
    if re.search(r'\b(?:if|increase|decrease|reduce|decreases|increases|drops|rises)\b',q) and 'rider' not in q and 'free delivery' not in q and 'replace' not in q and 'reduce orders' not in q:
        return decline('The supported scenario is a change in night rider cost, in whole rupees per delivery.')
    if re.search(r'week\s*[-–]\s*\d|week\s+\d+[.,]\d',raw.lower()):
        return decline('Choose one whole week from 1 to 8.')
    q=re.sub(r'\bnext (?:4|four) weeks?\b','forecast',q)
    q=re.sub(r'\bforecast forecast\b','forecast',q)
    cities=[CITIES[t] for t in q.split() if t in CITIES]
    wk=re.findall(r'\bweek (\d+)\b',q)
    if len(cities)>1 or len(wk)>1 or (wk and not 1<=int(wk[0])<=8):
        return decline('Choose one city and one historical launch week from 1 to 8.')
    city=cities[0] if cities else None
    week=int(wk[0]) if wk else None
    bands=[b for b in ('Day','Night') if b.lower() in q.split()]
    q=re.sub(r'\bweek \d+\b','',q)
    terms=[w for w in clean_words(q) if w not in CITIES and w not in ('day','night','only')]
    if not terms and (city or week or bands) and previous:
        metric=previous['metric']
        city=city or previous['city']
        week=week or previous['week']
        bands=bands or previous['bands']
    else:
        metric=matcher.find(terms)
    scenario=None
    rider_q=re.sub(r'\b(?:the|in|for|rs|night|'+ '|'.join(CITIES)+r')\b',' ',q)
    rider_q=' '.join(rider_q.split())
    m=re.fullmatch(r'(?:what if )?rider costs? (decreases?|drops?|falls?|increases?|rises?) by (\d{1,2})(?: rupees)?',rider_q)
    if m and not re.search(r'\d[.,]\d|%|[−-]\s*\d',raw):
        scenario=int(m[2])*(1 if m[1].startswith(('decreas','drop','fall')) else -1)
        if not 1<=abs(scenario)<=58:return decline('Specify a rider cost change of ₹1 to ₹58 per night delivery.')
        metric='cm'
    if not metric:return decline()
    if 'only' in q.split() and metric=='cohort':return decline()
    if metric=='clean' and '16' in terms and 'weeks' not in terms:return decline()
    if metric in ('dup','utc','clean') and 'since launch' in q:return decline('Audit counts are for the full dataset. Try Q1, Q10 or Q11.')
    if metric=='shift' and 'Night' not in bands and 'cannibalisation' not in terms and 'cannibalization' not in terms:return decline()
    if scenario is not None and 'Day' in bands:return decline('Rider scenarios cover night service only.')
    if any(z.isdigit() for z in terms) and scenario is None and metric!='clean':return decline()
    if metric=='rank' and 'city' not in terms and 'cities' not in terms:return decline()
    if metric=='count' and 'total' in terms and 'orders' not in terms and 'deliveries' not in terms:return decline()
    if 'week' in terms or ('16' in terms and metric!='clean'):return decline()
    if metric in ('count','gross','net','refunds') and 'per' in terms:return decline()
    if metric in ('repeat','forecast','novelty','lift') and 'only' in q.split():return decline()
    if metric in ('clean','dup','utc','repeat','lift','novelty','cohort','shift','forecast'):
        if city or week:return decline('This analysis is network-wide. Remove the city or week filter.')
        if metric=='cohort' and 'Night' not in bands:return decline('Specify night customers to compare their daytime behaviour with other customers.')
        if metric in ('clean','dup','utc') and bands:return decline('Cleaning and raw audit counts are available for the complete dataset only.')
        if metric in ('repeat','forecast','novelty','lift') and 'Day' in bands:return decline('This result covers night service. Try “Day orders” for the daytime population.')
        if metric in ('clean','dup','utc','repeat'):
            return official({'clean':'Q01','dup':'Q10','utc':'Q11','repeat':'Q08'}[metric])
        return reply(**book['special'][metric])
    if metric=='rank' and city:return decline('Remove the city filter to compare cities.')
    if metric=='share' and bands!=['Night']:return decline('Ask for the night share of all orders.')
    if metric=='break' and 'Day' in bands:return decline('Only night store costs are specified. Ask for night break-even.')
    if metric=='cm' and 'total' in terms and not bands:
        bands=['All hours','Day','Night']
    combined=not bands and metric in ('count','gross','net','revenue','refunds','aov','refund','punctual')
    if not bands:
        bands=['Night'] if metric in ('cm','rank','break') else ['Day','Night']
    if metric=='rank' and len(bands)!=1:return decline('Rank one delivery window at a time.')
    if metric=='net' and ('city' in terms or 'cities' in terms) and (city or week or 'night' in q.split() or 'day' in q.split()):return decline()
    if metric=='net' and ('city' in terms or 'cities' in terms):return official('Q02')
    s=frame
    if city:s=s[s.city==city]
    if week:s=s[s.week==week]
    period='28 Sep – 22 Nov 2026'
    if week:
        start=date(2026,9,28)+timedelta(weeks=week-1)
        period=f'W{week} · '+start.strftime('%d %b')+' – '+(start+timedelta(days=6)).strftime('%d %b %Y')
    scope=(city or 'All cities')+' · '+period+' IST'
    answer=[]; evidence=[]
    for band in (['All hours']+bands if combined else bands):
        d=s if band=='All hours' else s[s.band==band]
        if d.empty:return decline('No matching service in this slice.')
        if metric=='rank':
            g=d.groupby('city').sum(numeric_only=True)
            g['total']=g.revenue-g.rider-g.pack-g.overhead
            g['unit']=g.total/g.orders
            g=g.sort_values('total' if 'total' in terms or 'overall' in terms else 'unit',ascending=not any(k in terms for k in ['best','profitable']))
            answer.append(band+' · CM per order, then total CM\n'+'\n'.join(f'{name}   {money(r.unit)}   /   {money(r.total)}' for name,r in g.iterrows()))
            answer.append('Largest total loss · '+g.total.idxmin() if g.total.min()<0 else 'All cities contribute positively.')
            evidence.append('Revenue = 22% of discounted GMV plus fees. CM = revenue less rider, packaging and store expense. Per order = CM / deliveries. Sorted by '+('total CM.' if 'total' in terms or 'overall' in terms else 'unrounded CM per delivery.'))
            continue
        n=int(d.orders.sum())
        def amount(k):return sum(Dec(str(z)) for z in d[k])
        gross,refund,rev,rider,pack,fixed=map(amount,['gross','refunds','revenue','rider','pack','overhead'])
        prev=rev-rider-pack
        cm=prev-fixed
        if not n:return decline()
        if metric=='count':
            a=f'{n:,} deliveries'
            e=f'Sum of {len(d)} store-week counts after cleaning.'
        elif metric=='cm':
            impact=(scenario or 0)*n
            a=f'CM {money((cm+impact)/n)} per order · {money(cm+impact)} total'
            e=f'Revenue = 22% of discounted GMV plus delivery fees. ({money(rev)} revenue − {money(rider)} rider − {money(pack)} packaging − {money(fixed)} store) ÷ {n:,}. Before stores {money(prev/n)} per order. Cost-sheet convention, no extra refund deduction.'
            if scenario:
                e+=f' Rider savings {money(scenario)} × {n:,} = {money(impact)} change to original {money(cm)}. Volume and all other costs held fixed.'
        elif metric=='break':
            if prev<=0:return decline('There is no positive pre-store margin for this slice.')
            a=f'{math.ceil(fixed*n/prev):,} deliveries needed to break even · {n:,} observed'
            e=f'{money(fixed)} fixed expense ÷ {money(prev/n)} pre-store CM per order, using full precision and rounding upward. Assumes unchanged unit economics and capacity.'
        elif metric=='share':
            total=int(s.orders.sum())
            a=f'{100*n/total:.2f}% of deliveries'
            e=f'{n:,} night deliveries ÷ {total:,} total deliveries.'
        elif metric=='punctual':
            good=int(d.punctual.sum())
            a=f'{100*good/n:.2f}% on time'
            e=f'{good:,} within promised minutes ÷ {n:,} delivered.'
        elif metric=='aov':
            a='AOV '+money(gross/n)
            e=f'{money(gross)} gross GMV ÷ {n:,} deliveries.'
        elif metric=='refund':
            a=f'{100*refund/gross:.2f}% refunded by value'
            e=f'{money(refund)} refunded ÷ {money(gross)} gross GMV.'
        elif metric=='revenue':
            a='Cost-sheet net revenue '+money(rev)
            e=f'22% of GMV after discounts plus fees, summed for {n:,} orders. No extra refund deduction.'
        elif metric=='net':
            a='Net GMV '+money(gross-refund)
            e=f'{money(gross)} gross GMV − {money(refund)} linked refunds.'
        elif metric in ('gross','refunds'):
            a='Gross GMV '+money(gross) if metric=='gross' else 'Refund value '+money(refund)
            e=f'Summed across {n:,} original deliveries with refunds assigned by placement.'
        else:return decline()
        answer.append(band+' · '+a);evidence.append(band+' · '+e)
    ctx=None if scenario or metric=='rank' or 'All hours' in bands else dict(city=city,week=week,bands=[] if combined else bands,metric=metric)
    return reply('\n'.join(answer),'\n'.join(evidence),'economics.parquet + nights.parquet · scripts/package_dashboard.py',scope,ctx,'Scenario' if scenario else ('Break-even estimate' if metric=='break' else 'Observed'))
