import json,datetime as dt
src=open('make.py').read(); exec(src[:src.index("with sync_playwright")])
T['emerald']=('#0F4D3A','#fff','#F4C76A','#FFF8E7','#0F4D3A','#F4C76A','#0F4D3A',"Poppins",800,76)
TH=['navy','white','pastel','yellow','studio','neon','blueprint','aqua','retro','emerald']
base={q['id']:q for q in json.load(open('queue_week.json'))}
# 9 rounds; each round posts every product once, each time in a theme it has not had
prod=[]
for r in range(1,10):
    for pid,t,*rest in P: prod.append((pid,TH[(TH.index(t)+r)%10]))
start=dt.date(2027,1,1); Q=[]; n=0; k=0; i=0
while i<len(prod):
    d=start+dt.timedelta(n); n+=1
    for tm in ['10:00','14:00','18:00']:
        if tm=='14:00':
            if d.weekday()==6: continue
            info=I[k%6]; t=TH[(TH.index(info[1])+1+k//6)%10]; k+=1; Q.append(dict(date=str(d),time=tm,id=info[0],theme=t))
        elif i<len(prod): Q.append(dict(date=str(d),time=tm,id=prod[i][0],theme=prod[i][1])); i+=1
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1080,'height':1350})
    PM={x[0]:x for x in P}; IM={x[0]:x for x in I}; C={}
    for q in Q:
        key=(q['id'],q['theme']); f=f"out2/{q['date']}-w-{q['id']}.jpg"; q['file']=f
        if q['id'] in PM:
            pid,_,name,kk,title,c=PM[q['id']]; C.setdefault(pid,cut(pid))
            h=page(q['theme'],kk+' • Bulk supply',title,f'<div class=stage><img src="{C[pid]}"></div>'+chips(c))
        else:
            nm,_,kk,title,items,num=IM[q['id']]; h=page(q['theme'],kk,title,rows(items,num))
        pg.set_content(h,wait_until='load');pg.evaluate('document.fonts.ready')
        o=pg.evaluate("""()=>{const f=document.querySelector('footer').getBoundingClientRect(),s=document.querySelector('.stage').getBoundingClientRect(),h=document.querySelector('h1');return [Math.round(f.bottom),Math.round(s.height),h.scrollWidth>h.clientWidth]}""")
        if o[0]>1350 or o[1]<450 or o[2]: print('CHECK',key,o)
        pg.screenshot(path=f,type='jpeg',quality=90)
    b.close()
for q in Q:
    old=base[q['id']]; q.update(caption=old['caption'],status='pending')
json.dump(Q,open('queue_more.json','w'),ensure_ascii=False,indent=1)
files=[q['file'] for q in Q if q['id'] in PM]
def sheet(fs,name,cols=11):
    rows_=(len(fs)+cols-1)//cols; S=Image.new('RGB',(cols*220,rows_*275),'#888')
    for j,f in enumerate(fs): S.paste(Image.open(f).resize((216,270)),(j%cols*220,j//cols*275))
    S.save(name,quality=85)
sheet(files[:55],'Themes sheet 1.jpg'); sheet(files[55:],'Themes sheet 2.jpg')
print(len(Q),len(files),Q[0]['date'],Q[-1]['date'],len({(q['id'],q['theme']) for q in Q if q['id'] in PM}))
