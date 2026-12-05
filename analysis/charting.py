"""Publication-friendly PNG charts using Pillow; no online services required."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math

BG = '#F7F9FC'; INK = '#16324A'; MUTED = '#63788A'; TEAL = '#087F8C'; BLUE = '#2864B4'; ORANGE = '#D17822'; RED = '#B74953'; GRID = '#DDE5EE'
COLORS = [TEAL, BLUE, '#6796A9', ORANGE, '#859B56']
W,H=1600,960

def font(size=28, bold=False):
    names = [('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'), ('/usr/share/fonts/truetype/msttcorefonts/arialbd.ttf' if bold else '/usr/share/fonts/truetype/msttcorefonts/arial.ttf')]
    for name in names:
        if Path(name).exists(): return ImageFont.truetype(name,size)
    try: return ImageFont.truetype('DejaVuSans.ttf',size)
    except OSError: return ImageFont.load_default()

def text(d,xy,s,size=28,color=INK,bold=False,anchor=None): d.text(xy,str(s),font=font(size,bold),fill=color,anchor=anchor)

def base(title,subtitle,footer):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    d.rounded_rectangle((35,35,W-35,H-35),radius=25,fill='white')
    d.rectangle((65,64,75,126),fill=TEAL)
    text(d,(96,59),title,44,bold=True)
    text(d,(96,119),subtitle,25,MUTED)
    d.line((80,872,1520,872),fill=GRID,width=2)
    text(d,(86,894),footer,22,MUTED)
    return im,d

def money(v): return f'{v/1e6:,.2f}M'

def bars(g,key,out,title,subtitle,footer,metric='revenue',kind='money'):
    im,d=base(title,subtitle,footer); n=len(g); top,bottom,left,right=213,806,285,1450
    maxv=max(float(x[metric]) for x in g)*1.17; rh=(bottom-top)/n
    for i in range(6):
        v=maxv*i/5; x=left+(right-left)*i/5
        d.line((x,top-20,x,bottom+3),fill=GRID,width=1)
        label=f'{v/1e6:.0f}M' if kind=='money' else f'{v:.0f}%'
        text(d,(x,bottom+20),label,22,MUTED,anchor='mt')
    for i,row in enumerate(g):
        y=top+i*rh+rh*.18; bh=rh*.55; v=float(row[metric]); x=left+v/maxv*(right-left)
        col=COLORS[i%len(COLORS)]
        if kind=='pct': col=TEAL if v>=100 else RED
        d.rounded_rectangle((left,y,x,y+bh),radius=8,fill=col)
        text(d,(left-20,y+bh/2),row[key],29,INK,anchor='rm')
        s=money(v) if kind=='money' else f'{v:.2f}%'
        text(d,(x+14,y+bh/2),s,26,INK,bold=True,anchor='lm')
    if kind=='pct':
        x=left+100/maxv*(right-left)
        for y in range(top-30,bottom,18): d.line((x,y,x,y+9),fill=ORANGE,width=3)
        text(d,(x,top-55),'100% target',22,ORANGE,anchor='mt')
    im.save(out)

def monthly(g,out):
    im,d=base('Revenue and target by month','Amounts in million currency units (CU) • April contains only 1–9 April','Source: supplied dataset • Compare April using matched dates, not full prior months.')
    left,right,top,bottom=175,1480,245,800; maxv=max(max(x['revenue'],x['target']) for x in g)*1.2
    for i in range(5):
        v=maxv*i/4; y=bottom-(bottom-top)*i/4
        d.line((left,y,right,y),fill=GRID,width=2); text(d,(left-20,y),f'{v/1e6:.0f}M',23,MUTED,anchor='rm')
    for i,row in enumerate(g):
        cx=left+(i+.5)*(right-left)/len(g); bw=100
        for j,(k,col) in enumerate([('revenue',TEAL),('target',BLUE)]):
            x=cx-120+j*130; y=bottom-row[k]/maxv*(bottom-top)
            d.rounded_rectangle((x,y,x+bw,bottom),radius=6,fill=col)
            text(d,(x+bw/2,y-14),money(row[k]),24,INK,True,'mb')
        text(d,(cx,bottom+17),row['month'],27,INK,anchor='mt')
        if row['partial_month']: text(d,(cx,bottom+50),'partial',22,ORANGE,anchor='mt')
    for x,c,s in [(1040,TEAL,'Revenue'),(1270,BLUE,'Target')]:
        d.rectangle((x,180,x+25,205),fill=c); text(d,(x+37,176),s,25)
    im.save(out)

def rep_attainment(g,out):
    g=sorted(g,key=lambda x:x['attainment_pct'],reverse=True)
    im,d=base('Sales representative target attainment','Ratio of summed revenue to summed row-level target • all representatives shown','Source: supplied dataset • REP codes are anonymised; volume and sales mix differ by rep.')
    left,right,top,bottom=150,1470,240,800; minv,maxv=95,105
    for p in range(95,106,2):
        x=left+(p-minv)/(maxv-minv)*(right-left);d.line((x,top-20,x,bottom),fill=GRID,width=1);text(d,(x,bottom+20),f'{p}%',23,MUTED,anchor='mt')
    tx=left+.5*(right-left);d.line((tx,top-30,tx,bottom),fill=ORANGE,width=3)
    for i,r in enumerate(g):
        y=top+i*(bottom-top)/(len(g)-1); x=left+(r['attainment_pct']-minv)/(maxv-minv)*(right-left); c=TEAL if r['attainment_pct']>=100 else RED
        text(d,(left-18,y),r['sales_rep'],22,INK,anchor='rm');d.line((tx,y,x,y),fill=c,width=4);d.ellipse((x-8,y-8,x+8,y+8),fill=c);text(d,((x+14) if r['attainment_pct']>=100 else (x-14),y),f"{r['attainment_pct']:.2f}%",20,c,anchor=('lm' if r['attainment_pct']>=100 else 'rm'))
    im.save(out)

def discount_scatter(df,out):
    corr=float(df.discount_pct.corr(df.units_sold))
    im,d=base('Discount and units sold','Observed association only • discount is not reapplied to reported revenue',f'Source: supplied dataset • Pearson r = {corr:.3f} • Correlation does not establish causation.')
    left,right,top,bottom=170,1470,225,775
    for v in range(0,71,10):
        y=bottom-v/70*(bottom-top);d.line((left,y,right,y),fill=GRID,width=1);text(d,(left-20,y),v,24,MUTED,anchor='rm')
    for v in range(0,26,5):
        x=left+v/25*(right-left);d.line((x,top,x,bottom),fill=GRID,width=1);text(d,(x,bottom+18),f'{v}%',24,MUTED,anchor='mt')
    text(d,(left,top-45),'Units sold per record',26,INK);text(d,((left+right)/2,bottom+65),'Discount percentage points',26,INK,anchor='mt')
    # Small, opaque marks make repeated observations legible without encoding extra variables.
    for r in df.itertuples():
        x=left+r.discount_pct/25*(right-left);y=bottom-r.units_sold/70*(bottom-top)
        d.ellipse((x-5,y-5,x+5,y+5),fill=TEAL)
    im.save(out)

def daily(g,out):
    im,d=base('Daily revenue and trailing 7-day mean','Million currency units (CU) • first rolling mean appears after seven observations','Source: supplied dataset • One observation per calendar day after daily aggregation.')
    left,right,top,bottom=175,1480,235,790; maxv=max(x['revenue'] for x in g)*1.12
    for i in range(5):
        y=bottom-(bottom-top)*i/4;v=maxv*i/4;d.line((left,y,right,y),fill=GRID,width=1);text(d,(left-20,y),f'{v/1e6:.1f}M',23,MUTED,anchor='rm')
    pts=[(left+i/(len(g)-1)*(right-left),bottom-r['revenue']/maxv*(bottom-top)) for i,r in enumerate(g)]
    d.line(pts,fill='#AAC3D4',width=4)
    means=[]
    for i in range(6,len(g)):
        v=sum(x['revenue'] for x in g[i-6:i+1])/7;means.append((left+i/(len(g)-1)*(right-left),bottom-v/maxv*(bottom-top)))
    if len(means)>1:d.line(means,fill=TEAL,width=6)
    for i in [0,31,60,91,len(g)-1]:
        x=left+i/(len(g)-1)*(right-left);text(d,(x,bottom+25),g[i]['date'][5:],22,MUTED,anchor='mt')
    d.line((950,185,1010,185),fill='#AAC3D4',width=4);text(d,(1022,168),'Daily',24)
    d.line((1170,185,1230,185),fill=TEAL,width=6);text(d,(1242,168),'7-day mean',24)
    im.save(out)

def create_charts(df,summaries,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    monthly(summaries['monthly'],out/'01_monthly_revenue_target.png')
    bars(summaries['region'],'region',out/'02_region_revenue.png','Revenue by region','Total recorded revenue • million currency units (CU)','Source: supplied dataset • Regional rankings describe this 100-day sample only.')
    bars(summaries['category'],'category',out/'03_category_mix.png','Revenue contribution by category','Category belongs to each sales record; product IDs span categories','Source: supplied dataset • Product/category mapping requires business validation.')
    rep_attainment(summaries['sales_rep'],out/'04_rep_attainment.png')
    discount_scatter(df,out/'05_discount_units.png')
    daily(summaries['daily'],out/'06_daily_revenue.png')
