"""Build the pocket sampler. Run python3 build.py, then python3 verify.py."""
from localmaps import *

OSM='https://www.openstreetmap.org/copyright'
ODBL='https://opendatacommons.org/licenses/odbl/1-0/'
GEOfabrik='https://download.geofabrik.de/asia.html'
BRAND='City Atlas'
A='ABCDEFGHI'
def logo(b,x,t,link=None):
    b.mark(x+8,t-4.5,8.55)
    w=b.text(x+21,t,BRAND,SER,14.4,PINE)
    if link:b.link(x,t-14,w+22,19,link,'Cover' if link==1 else 'Index')

def standard(b,right):
    b.region('header',M-1,10,R+1,36)
    logo(b,M,26,1 if b.i==2 else 2)
    b.tag(R,25,right,7.7,RUST,'right',1.03)
    b.line(M,36,R,36,LINE,.68)
    b.context=''

def arrow(b,x,t,side=1,c=RUST):
    b.line(x,t,x+side*8,t,c,.88)
    b.line(x+side*5,t-2.85,x+side*8,t,c,.88)
    b.line(x+side*5,t+2.85,x+side*8,t,c,.88)

def internal(b,x,t,txt,page,side=1,z=8.95,c=LEAF):
    w=measure(txt,MED,z)
    if side==-1:
        arrow(b,x+8,t-z*.33,-1,c)
        b.text(x+13,t,txt,MED,z,c)
    else:
        b.text(x,t,txt,MED,z,c)
        arrow(b,x+w+5,t-z*.33,1,c)
    b.link(x-2,t-10,w+17,15,page,txt)
    return w+13

def footer(b,other=None,extra=None):
    b.region('footer',M-1,557,R+1,586)
    b.line(M,557,R,557,LINE,.65)
    internal(b,M,574,'Cover' if b.i==2 else 'Index',1 if b.i==2 else 2,-1)
    if other:
        internal(b,M+71,574,other[0],other[1])
    if extra:
        internal(b,M+214,574,extra[0],extra[1])
    b.text(R,574.6,f'{b.i:02d}',SER,13,PINE,'right')
    b.context=''

def cover(b):
    b.page('Nine cities, eighteen outings')
    b.region('cover header',M-1,10,R+1,164)
    b.mark(M+11,29.5,11.5)
    b.text(M+28,35,BRAND,SER,18.2,PINE)
    b.tag(R,32.7,'December 2026',8.1,SOFT,'right',1.15)
    b.line(M,47,R,47,LINE,.7)
    b.tag(M,68,'Field guide sampler',8.9,RUST,'left',1.37)
    b.text(M-1.0,108.2,'Nine cities,',COVER,40.9,PINE)
    b.text(M-1.0,146.7,'eighteen outings',COVER,40.9,PINE)
    # A small real map for each city. Each dot corresponds to that city's first outing.
    b.context=''
    for i,c in enumerate(CITIES):
        row,col=divmod(i,3)
        p=PLANS[i*2];first=p.rows[0]
        u=M+FULL*(col+.5)/3;v=204+115.8*row
        offsets=[(.0006,.0003),(.0007,-.0005),(.0015,-.0018),(.0006,-.0041),
                 (-.004,.0025),(.001,.003),(-.0013,-.0023),(.0025,.0007),(.0008,.0014)]
        dy,dx=offsets[i]
        radius=[1200,860,1160,1280,1410,1300,980,890,1150][i]
        rad=38.7
        focus=(first['lat']+dy,first['lon']+dx,radius)
        vmap=View(c,u-rad,v-rad,rad*2,rad*2,[],focus=focus)
        vmap.map(b,circle=True)
        b.circle(u,v,rad,None,'BCC7BD',.6)
        xp,yp=vmap.xy(first['lat'],first['lon'])
        b.circle(xp,yp,4.1,HOT,WHITE,1.3)
        b.circle(xp,yp,1.1,WHITE)
        # Place names below each map act as independent page links.
        name=CITY[c]
        n=NATIVE[c]
        sz=12.4;localz=8.5
        width_pair=measure(name,SER,sz)+5.6+measure(n,lang(c),localz)
        xx=u-width_pair/2
        b.region('cover city '+c,u-FULL/6,v-41,u+FULL/6,v+64)
        nw=b.text(xx,v+55,name,SER,sz,PINE)
        b.text(xx+nw+5.6,v+54.3,n,lang(c),localz,SOFT)
        b.link(u-53,v-41,106,101,IDXM[c][0],name)
        b.context=''
    b.region('cover credits',M-1,505,R+1,586)
    b.text(W/2,513.5,'Maps © OpenStreetMap contributors',MED,7.5,SOFT,'center',link=OSM)
    b.line(M,529,R,529,LINE,.7)
    internal(b,M,550,'Choose an outing',2,z=10.1,c=RUST)
    b.text(R,550,f'{COUNT} stops   /   9 cities   /   5 categories',MED,9.2,PINE,'right')
    b.text(M,573,'Areas    ·    Sights    ·    Food & Drink    ·    Shops    ·    Experiences',MED,9.35,LEAF)
    b.end()

def index(b):
    b.page('Choose an outing')
    standard(b,'Route index')
    b.region('contents heading',M,40,R,107)
    b.text(M,68,'Choose an outing',DISP,27.1,PINE)
    b.text(M,86,'Each city fits on two pages. Print the pair or tap a title to open it.',SANS,10.2,INK)
    b.tag(M,105,'City',7.5,RUST)
    b.tag(M+85,105,'Mapped outings',7.5,RUST)
    b.tag(M+280,105,'Allow',7.5,RUST,'right')
    b.tag(M+319,105,'Page',7.5,RUST,'right')
    b.tag(R,105,'Extra',7.5,RUST,'right')
    b.context=''
    step=40.5
    for j,c in enumerate(CITIES):
        top=112+j*step
        b.region('contents '+c,M,top,R,top+step)
        b.line(M,top,R,top,LINE,.55)
        b.text(M,top+16.9,CITY[c],SER,13.2,PINE)
        b.text(M,top+30.9,NATIVE[c],lang(c),8.65,SOFT)
        b.link(M-1,top+2,79,step-4,IDXM[c][0],CITY[c])
        for q,plan in enumerate(PLANS[2*j:2*j+2]):
            y=top+15.6+q*14.4
            sz=fit(plan.name,MED,9.45,156)
            b.text(M+85,y,plan.name,MED,sz,INK)
            s=plan.time.replace(' hours',' h').replace(' to ','-')
            b.text(M+280,y,s,MED,8.65,SOFT,'right')
            b.text(M+319,y,f'{plan.page:02d}',BOLD,9.4,RUST,'right')
            b.link(M+83,y-10.7,239,14.1,plan.page,plan.name)
        n,x=EXTRA[c]
        b.text(R-13,top+23.6,str(n),MED,10.1,LEAF,'right')
        arrow(b,R-8,top+20.1,1,LEAF)
        b.link(R-40,top+5,41,step-10,n,CITY[c]+' one stop')
    top+=step
    b.region('contents how-to',M,top,R,587)
    b.line(M,top,R,top,LINE,.65)
    b.tag(M,top+18,'In your pocket',7.8,RUST)
    txt='Scan a QR code for the start. Tap Map for a stop or its source for details. Numbers give visit order. Dark squares mark rail stations. The Extra column links to one more idea in each city.'
    b.paragraph(M,top+35,FULL,txt,z=9.75,leading=12.5,limit=4)
    b.context=''
    footer(b,('Sources and printing',24),('One-stop ideas',21))
    b.end()

def outing_header(b,p):
    c=p.city
    b.region('header',M-1,10,R+1,37)
    logo(b,M,26,2)
    # Native script uses the appropriate regional face.
    label=CITY[c];native=NATIVE[c]
    qw=measure(native,lang(c),9.7)
    b.text(R,25.5,native,lang(c),9.7,SOFT,'right')
    b.text(R-qw-7.8,26,label,SER,14.2,PINE,'right')
    b.line(M,36,R,36,LINE,.65)
    b.context=''
    b.region('route heading',M-1,37,R+1,107)
    z=fit(p.name,DISP,27.6,FULL-61)
    b.text(M-.36,66.4,p.name,DISP,z,PINE)
    time='Allow '+p.time if p.time!='Full day' else 'Allow a full day'
    b.circle(M+5.1,82.7,4.8,None,RUST,.75)
    b.line(M+5.1,82.7,M+5.1,79.7,RUST,.75);b.line(M+5.1,82.7,M+7.35,84,RUST,.75)
    w=b.text(M+16,85.8,time,MED,9.65,RUST)
    b.circle(M+23+w,82.9,1.05,SOFT)
    b.text(M+29+w,85.8,p.begin,MED,9.5,LEAF,mw=FULL-w-100)
    b.qr(R-55.8,37.5,57.8,nav(p.rows[0]),'Start '+p.rows[0]['uid'])
    b.tag(R-26.85,100.5,'Start map',6.85,LEAF,'center',.55)
    b.context=''

def locator(b,p):
    # More space for a longer programme on the two-stop pages.
    h=148
    top=106.5
    if len(p.rows)==2:h=162
    w=196.2
    panel(b,p,M,top,w,h)
    b.region('map credit',M,top+h,M+w,top+h+14.4)
    b.text(M,top+h+10.5,'© OpenStreetMap contributors',MED,7.15,SOFT,link=OSM)
    b.text(M+w,top+h+10.5,'Atlas outing '+str(p.atlas_no).zfill(2),MED,7.35,SOFT,'right')
    b.context=''
    x=M+w+14.3
    area=R-x
    b.region('route notes',x,top-2,R+.1,top+h+13.5)
    y=top+8.1
    z=9.75 if h>148 else 9.5
    leading=12.15 if h>148 else 11.82
    for size in (z,z-.1,z-.2,z-.3):
        if sum(len(wrap(a,SANS,size,area,c)) for a,c in [(p.arrival,p.city),(p.advice,p.city)])<=9:break
    z=size
    b.tag(x,y,'Getting there',7.6,RUST,tracking=.85)
    bottom=b.paragraph(x,y+14.4,area,p.arrival,z=z,leading=leading,city=p.city,limit=5)
    y=max(top+h*.5+7,bottom+20)
    href_notice=notice(ROWS[p.city][p.notice]) if p.notice else None
    wl=b.tag(x,y,p.advice_title,7.6,RUST,tracking=.85)
    if href_notice:
        b.ext(x+wl+3,y-.55,5.1,RUST)
        b.link(x-1,y-9,wl+11,13,href_notice,'Notice '+p.notice)
    b.paragraph(x,y+14.4,area,p.advice,z=z,leading=leading,city=p.city,limit=5)
    b.context=''
    return top+h+18.6

def visitrow(b,p,index,r,note,title,top,bottom):
    total=len(p.rows)
    basez={5:9.55,4:9.96,3:10.65,2:10.7}[total]
    pitch={5:11.35,4:12.05,3:13.4,2:13.75}[total]
    headz={5:13.25,4:14.45,3:15.25,2:15.35}[total]
    x=M+22.4
    maxw=R-x
    b.region('stop '+r['uid'],M,top,R+.2,bottom)
    b.line(M,top,R,top,LINE,.55)
    # Tighten the five-stop pages without taking body copy below 9.3 pt.
    z=basez
    maxlines={5:2,4:3,3:4,2:4}[total]
    while z>9.33 and len(wrap(note,SANS,z,maxw,p.city))>maxlines:z-=.07
    ln=len(wrap(note,SANS,z,maxw,p.city))
    topgap={5:14.3,4:16.05,3:20.2,2:19.2}[total]
    nativegap={5:11.8,4:13.4,3:15.2,2:15.7}[total]
    copygap={5:12.55,4:14.0,3:16.25,2:17.2}[total]
    extent=(topgap+nativegap+copygap+(ln-1)*pitch+z*.23)
    pad=bottom-top-extent
    if pad<2.3:
        shift=min(2.3-pad,2)
        topgap-=shift
        pad+=shift
    if pad<1.8:b.flag('crowded row',pad,note)
    y=top+topgap
    # Keep the number used on the map, with category as a separate searchable label.
    b.circle(M+7.9,y-4.3,7.65,RUST)
    b.text(M+7.9,y-1.3,str(index),BOLD,9.05,WHITE,'center')
    catwidth=b.tag(R,y-.75,r['category'],7.18,COLORS[r['group']],'right',.61)
    name=title or r['name']
    hz=fit(name,SER,headz,maxw-catwidth-10)
    if hz<12.4:b.flag('heading too small',hz,name)
    b.text(x,y,name,SER,hz,PINE)
    native=native_line(r)
    y+=nativegap
    ax=R
    sz=8.05 if total==5 else 8.36
    ax-=b.out(ax,y,'Map',nav(r),sz,RUST,'right',r['uid']+' map')+12
    orig=source(r);notice_url=notice(r)
    if notice_url and notice_url!=orig:
        ax-=b.out(ax,y,'Notice',notice_url,sz,LEAF,'right',r['uid']+' notice')+11
    ax-=b.out(ax,y,source_label(r),orig,sz,LEAF,'right',r['uid']+' source')+5
    font=lang(p.city)if r['native']else MED
    nz=fit(native,font,8.55 if total==5 else 9.04,ax-x-3)
    if nz<7.8:b.flag('native too small',r['uid'],nz)
    b.text(x,y,native,font,nz,SOFT)
    b.paragraph(x,y+copygap,maxw,note,z=z,leading=pitch,c=INK,city=p.city,limit=maxlines)
    b.context=''

def short_plan(b,p,top,bottom):
    q=EXTRA[p.city][1];n=EXTRA[p.city][0]
    if p.city=='sz':
        title='Another view in Futian'
        text='Free Sky is a separate trip near Shopping Park station. Check the haze before paying for the 116th-floor view.'
    else:
        title='Keep another day for the palace'
        text='Forbidden City tickets go on sale at 8 pm Beijing time seven days before your visit. Reserve online.'
    b.region('side trip',M,top,R,bottom)
    b.rect(M,top,FULL,bottom-top,MIST,rad=4)
    b.text(M+10,top+16.8,title,SER,13.2,PINE)
    b.paragraph(M+10,top+32,FULL-73,text,z=9.55,leading=11.8,limit=2)
    internal(b,R-44,top+30,'p. '+str(n),n,z=9.1,c=RUST)
    b.context=''

def outing(b,p):
    first=p.page==IDXM[p.city][0]
    name=CITY[p.city]
    if first:
        b.page(name)
        b.bookmark(p.name,1)
    else:b.page(p.name,1)
    assert b.i==p.page
    outing_header(b,p)
    top=locator(b,p)
    total=len(p.rows)
    end=557 if total!=2 else 488
    step=(end-top)/total
    for idx,((key,title,body),r) in enumerate(zip(p.stops,p.rows)):
        visitrow(b,p,idx+1,r,body,title,top+step*idx,top+step*(idx+1))
    if total==2:short_plan(b,p,491,546)
    page=IDXM[p.city][1 if first else 0]
    footer(b,('Also in '+name,page),('One more stop',EXTRA[p.city][0]))
    b.end()

def one_stops(b,item):
    title,deck,stops=item
    b.page(title)
    standard(b,'One-stop ideas')
    b.region('one-stop heading',M,40,R,101)
    b.text(M,68,title,DISP,26.7,PINE)
    b.text(M,87,deck,SANS,10.45,INK)
    b.context=''
    for ix,st in enumerate(stops):
        r=st.row
        h=151
        y=104+h*ix
        b.region('extra '+r['uid'],M,y,R+1,y+h)
        b.line(M,y,R,y,LINE,.65)
        cw=b.tag(M,y+17.2,CITY[st.city],8.3,RUST,tracking=.85)
        b.circle(M+7.3+cw,y+14.4,.85,SOFT)
        b.tag(M+cw+14.6,y+17.2,r['category'],7.7,COLORS[r['group']],tracking=.62)
        b.text(M,y+40,r['name'],SER,fit(r['name'],SER,18,FULL-74),PINE)
        b.text(M,y+55.8,native_line(r),lang(st.city),9.45,SOFT)
        b.qr(R-58.8,y+5.1,60.4,nav(r),'Start '+r['uid'])
        b.tag(R-28.65,y+72,'Start map',6.9,LEAF,'center',.55)
        b.text(M,y+74.4,st.lead,MED,10.18,INK,mw=FULL-69)
        b.paragraph(M,y+90.3,FULL,st.note,SANS,10.05,12.55,INK,st.city,3)
        sx=M
        sx+=b.out(sx,y+136,'Map',nav(r),8.85,RUST,label=r['uid']+' map')+14
        sx+=b.out(sx,y+136,source_label(r),source(r),8.85,LEAF,label=r['uid']+' source')+14
        if notice(r)and notice(r)!=source(r):b.out(sx,y+136,'Notice',notice(r),8.85,LEAF,label=r['uid']+' notice')
        label=CITY[st.city]+' outings'
        internal(b,R-measure(label,MED,8.85)-13,y+136,label,IDXM[st.city][0],z=8.85)
        b.context=''
    footer(b,('More one-stop ideas',21 if b.i==23 else b.i+1),('Sources',24))
    b.end()

def back(b):
    b.page('Sources and printing')
    standard(b,'Guide notes')
    b.region('notes',M,40,R,553)
    b.text(M,70,'Before you go',DISP,28,PINE)
    def block(y,title,text):
        b.text(M,y,title,SER,15,PINE)
        return b.paragraph(M,y+17,FULL,text,SANS,10.2,13.45,INK)
    y=block(102,'Choose a sensible pace',
      'The suggested times are estimates for each separate outing. Add time for queues, journeys to the starting point and any return trip. Check opening hours, accessibility and ticket rules for your date. Follow posted signs, especially at street crossings and in places of worship.')
    y=block(y+31,'On paper and on your phone',
      'Print a city’s two pages back to back, flipping on the long edge. The pages are A5. Choose Fit on larger paper. The maps show approximate locations. Use the outing number under each map to find its route in City Atlas. Follow local signs for turns, entrances and safe crossings. Links and QR codes open online. Save the addresses before heading out.')
    y=block(y+31,'Where these stops came from',
      f'All {COUNT} stops come from the December 2026 City Atlas. Each outing explores an interest, from playing pinball to brewing tea. Choices draw on public listings, visitor reviews and travel guides. No field visits were made. See the atlas for category tests and evidence.')
    y=block(y+31,'Sources and navigation',
      'Each stop links to visitor information or a supporting listing. A Notice link opens a separate access source where available. The QR codes and Map links use AMap for Shanghai, Shenzhen and Beijing, and Google Maps for the other six cities. A pin can mark a gate, pier or meeting point.')
    y+=25
    b.line(M,y,R,y,LINE,.6)
    b.tag(M,y+17,'Maps and type',7.9,RUST)
    y=b.paragraph(M,y+33,FULL,'Map data © OpenStreetMap contributors, December 2026 extracts via Geofabrik, licensed under ODbL 1.0. Simplified map layers are available in City Atlas. Newsreader, DM Sans and Noto Sans SC, TC and JP are used under the SIL Open Font License.',SANS,9.1,11.55,SOFT)
    x=M
    for label,url in [('openstreetmap.org/copyright',OSM),('ODbL 1.0',ODBL),('Geofabrik',GEOfabrik)]:
        x+=b.out(x,y+21,label,url,8.65,LEAF)+15
    b.context=''
    footer(b,('First outing',3),('One-stop ideas',21))
    b.end()

def make():
    if not __debug__: raise SystemExit('Run python3 build.py with assertions enabled.')
    check_access()
    b=Book(BOOK)
    cover(b);index(b)
    for p in PLANS:outing(b,p)
    for item in EXTRAS:one_stops(b,item)
    back(b)
    assert b.i==24
    b.save()
    if b.bad:raise SystemExit('Layout flags need review')
if __name__=='__main__':make()

