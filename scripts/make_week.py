import json,base64,io,sys,os,html
import numpy as np, cv2
from PIL import Image
from playwright.sync_api import sync_playwright
R='/home/claude/src/repo/'; F='/home/claude/src/week/fonts/node_modules/@fontsource/'
def uri(b,m): return f'data:{m};base64,'+base64.b64encode(b).decode()
def cut(pid):
    fn={'penguin-toothbrush-holder':'penguin-holder'}.get(pid,pid)
    im=Image.open(R+f'products/cutouts/{fn}.png').convert('RGBA')
    if pid=='steel-lunch-box':  # remove unverified "ON TESTED" sticker
        a=np.array(im);m=np.zeros(a.shape[:2],np.uint8);cv2.circle(m,(475,383),40,255,-1)
        a[...,:3]=cv2.inpaint(a[...,:3].copy(),m,7,cv2.INPAINT_TELEA);im=Image.fromarray(a)
    im=im.crop(im.getbbox());b=io.BytesIO();im.save(b,'PNG');return uri(b.getvalue(),'image/png')
LOGO=uri(open(R+'brand/hellow-export-logo.jpg','rb').read(),'image/jpeg')
FONTS=[('Inter','inter',[500,700,800]),('Playfair Display','playfair-display',[800]),('Baloo 2','baloo-2',[600,800]),('Anton','anton',[400]),('Cormorant Garamond','cormorant-garamond',[600]),('Space Grotesk','space-grotesk',[500,700]),('IBM Plex Mono','ibm-plex-mono',[500,700]),('Poppins','poppins',[500,700,800]),('Bangers','bangers',[400])]
FC=''.join(f"@font-face{{font-family:'{n}';font-weight:{w};src:url({uri(open(F+d+f'/files/{d}-latin-{w}-normal.woff2','rb').read(),'font/woff2')})}}" for n,d,ws in FONTS for w in ws)
# bg, ink, accent, stage, stageink, footbg, footink, headfont, headweight, size
T={'navy':('#0E2A47','#fff','#FFC928','#fff','#0E2A47','#FFC928','#0E2A47',"Playfair Display",800,80),
'white':('#fff','#0E2A47','#1A5EA5','#F1F5F9','#0E2A47','#0E2A47','#fff',"Inter",800,78),
'pastel':('#FFE1E8','#3B2350','#3B2350','transparent','#3B2350','#3B2350','#fff',"Baloo 2",800,90),
'yellow':('#FFC928','#111','#111','transparent','#111','#111','#fff',"Anton",400,100),
'studio':('linear-gradient(#EDE6DA 68%,#D9CDBA 68%)','#2F2A24','#2F2A24','transparent','#2F2A24','#2F2A24','#EDE6DA',"Cormorant Garamond",600,98),
'neon':('#0B0B14','#fff','#FF5FB7','radial-gradient(circle,#fff 45%,#ffd3ea 75%,#FF5FB7 100%)','#0B0B14','#171726','#3DF5E0',"Space Grotesk",700,82),
'blueprint':('#0A4870','#fff','#8CCFEE','#fff','#0E2A47','#FFC928','#0E2A47',"IBM Plex Mono",700,62),
'aqua':('#BDEBE8','#073B44','#073B44','transparent','#073B44','#073B44','#fff',"Poppins",800,76),
'retro':('#F25C2A','#FFF4D6','#FFF4D6','radial-gradient(circle,#FFF4D6 62%,#FFB000 63%)','#1B1B1B','#1B1B1B','#FFF4D6',"Bangers",400,108)}
def page(t,kicker,title,body):
    bg,ink,ac,st,si,fb,fi,hf,hw,hs=T[t]
    extra=''
    if t=='blueprint': extra="body:before{content:'';position:absolute;inset:0;background-image:linear-gradient(#ffffff22 2px,transparent 2px),linear-gradient(90deg,#ffffff22 2px,transparent 2px);background-size:54px 54px}"
    if t=='pastel': extra="body:before{content:'';position:absolute;left:-220px;top:470px;width:620px;height:620px;border-radius:50%;background:#CDEBFF}body:after{content:'';position:absolute;right:-180px;top:-180px;width:460px;height:460px;border-radius:50%;background:#FFF3C4;z-index:-1}"
    return f"""<meta charset=utf-8><style>{FC}
*{{box-sizing:border-box;margin:0}} body{{width:1080px;height:1350px;overflow:hidden;position:relative;background:{bg};color:{ink};font-family:Inter;display:flex;flex-direction:column}} {extra}
body>*{{position:relative}}
header{{display:flex;justify-content:space-between;align-items:center;padding:38px 56px 0}} .logo{{background:#fff;border-radius:18px;padding:8px 14px;height:128px}} .logo img{{height:112px;display:block}}
.k{{font-weight:800;font-size:23px;letter-spacing:4px;text-align:right;text-transform:uppercase;max-width:700px}}
h1{{font-family:'{hf}';font-weight:{hw};font-size:{hs}px;line-height:1.08;padding:20px 56px 0;text-align:center;color:{ink};{'text-shadow:6px 6px 0 #1B1B1B;' if t=='retro' else ''}{'text-shadow:0 0 26px #FF5FB7;' if t=='neon' else ''}}}
.stage{{flex:1;min-height:0;margin:24px 56px 0;background:{st};border-radius:36px;display:flex;align-items:center;justify-content:center;padding:30px;color:{si}}} .stage img{{width:100%;height:100%;object-fit:contain}}
.chips{{display:flex;gap:16px;padding:22px 56px;justify-content:center}} .chips div{{flex:1;background:#fff;color:#111;border:2px solid #0E2A4733;border-radius:18px;padding:16px 10px;font-size:25px;font-weight:700;text-align:center;display:flex;align-items:center;justify-content:center}}
footer{{background:{fb};color:{fi};padding:22px 56px}} .r{{display:flex;justify-content:space-between;align-items:center}} .ph{{font-size:44px;font-weight:800}} .web{{font-size:36px;font-weight:800;margin-top:8px;border-top:2px solid;padding-top:10px;text-align:center}} .h{{font-size:23px;font-weight:700;text-align:right}}
</style><header><div class=logo><img src="{LOGO}"></div><div class=k>{kicker}</div></header><h1>{title}</h1>{body}
<footer><div class=r><div class=ph>+91 90332 62666</div><div class=h>@hellow_export<br>Surat, Gujarat</div></div><div class=web>www.hellowexport.com</div></footer>"""
P=[# id, theme, name, kicker, title, chips
('penguin-toothbrush-holder','white','Penguin Toothbrush Holder','Bathroom','Penguin<br>Toothbrush Holder',['Self-draining','No drilling','Black, blue, pink']),
('steel-lunch-box','navy','Stainless Steel Lunch Box','Kitchen','Stainless Steel<br>Lunch Box',['3 compartments','Clear lid, clip locks','School & office']),
('jaysuing-super-glue','yellow','Jaysuing Universal Super Glue','Hardware','UNIVERSAL<br>SUPER GLUE',['20g bottle','Multipurpose','Glass, metal, plastic']),
('portable-bidet','aqua','Portable Bidet 500 ML','Personal care','Portable<br>Bidet',['500 ML','Spare nozzle cap','Travel pouch']),
('whale-soap-holder','pastel','Whale Soap Holder','Bathroom','Whale Shape<br>Soap Holder',['Wall mounted','Drain holes','4 colours']),
('puzzle-ball-toy','retro','Colourful Puzzle Ball Toy','Toys','COLOURFUL<br>PUZZLE BALL!',['Toy shops','Gift shops','3 colour combos']),
('kawai-water-bottle','neon','Kawai Water Bottle','Drinkware','Kawai<br>Water Bottle',['Black','White, pink','MOQ 2 CTN']),
('bathroom-shelf-soap-dish','studio','Bathroom Wall Shelf + Soap Dish','Bathroom','Wall Shelf<br>& Soap Dish',['Slotted base','Adhesive soap dish','White finish']),
('lotus-soap-dish','white','Lotus Dual Layer Soap Dish','Bathroom','Lotus<br>Soap Dish',['Dual layer','Drainage','Easy to fit']),
('clear-cup-with-bulb','blueprint','Clear Cup with Squeeze Bulb','Kitchen','CLEAR CUP<br>SQUEEZE BULB',['Clear body','Light-blue rim','Side bulb']),
('sprouting-jar','aqua','Sprouting Jar','Kitchen','Sprouting<br>Jar',['Clear jar','Green mesh lid','Handle'])]
def chips(c): return '<div class=chips>'+''.join(f'<div>{x}</div>' for x in c)+'</div>'
def rows(items,num=True):
    return '<div class=stage style="flex-direction:column;align-items:stretch;justify-content:space-evenly;background:#fff;color:#0E2A47;margin-bottom:28px">'+''.join(f'<div style="display:flex;gap:24px;align-items:center"><b style="flex:none;width:64px;height:64px;border-radius:50%;background:#FFC928;display:flex;align-items:center;justify-content:center;font-size:30px">{i+1 if num else "✓"}</b><span style="font-size:33px;font-weight:700;line-height:1.3">{x}</span></div>' for i,x in enumerate(items))+'</div>'
I=[('info-about','navy','About us','Hellow Export<br>kaun hai?',['Surat, Gujarat mein, 2017 se','Apni factory mein plastic moulding','Roz ke products ka import','Wholesale aur bulk supply'],False),
('info-moulding','blueprint','Factory process','PLASTIC KAISE<br>BANTA HAI?',['Granules hopper se aate hain, mould band hota hai','Plastic pighla kar mould mein inject','Thanda hokar shape set','Part nikaal kar packing'],True),
('info-order','white','How to order','Order kaise<br>karein?',['Products aur colours choose karein','List WhatsApp ya email karein','Har item ka MOQ aur rate milega','Confirm karein, cartons Surat se dispatch'],True),
('info-custom','neon','Custom development','Apna product<br>banwana hai?',['Product design','Prototype development','Mould development','Mass production','Packaging solutions'],True),
('info-buyers','studio','Who we supply','Hum kise<br>supply karte hain?',['Importers aur wholesalers','E-commerce brands aur online sellers','Gift aur toy shops','Stationery aur corporate buyers','Home, kitchen aur household buyers'],False),
('info-contact','yellow','Contact us','HUMSE BAAT<br>KAREIN',['Call / WhatsApp: +91 90332 62666','hellow.export@gmail.com','www.hellowexport.com','12-14, Ridhum Industries, New Ring Road, Near Bharthana Gam, Kosad Road, Surat 394107'],False)]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome');pg=b.new_page(viewport={'width':1080,'height':1350})
    def shot(n,h):
        pg.set_content(h,wait_until='load');pg.evaluate('document.fonts.ready')
        over=pg.evaluate('[document.body.scrollHeight,document.body.scrollWidth]')
        if over[0]>1350 or over[1]>1080: print('OVERFLOW',n,over)
        pg.screenshot(path=f'out/{n}.jpg',type='jpeg',quality=92)
    for pid,t,name,k,title,c in P:
        shot(pid,page(t,k+' • Bulk supply',title,f'<div class=stage><img src="{cut(pid)}"></div>'+chips(c)))
    for n,t,k,title,items,num in I: shot(n,page(t,k,title,rows(items,num)))
    b.close()
ims=[Image.open(f'out/{x[0]}.jpg').resize((360,450)) for x in P+I]
S=Image.new('RGB',(6*370,3*460),'#888')
for i,im in enumerate(ims): S.paste(im,(i%6*370,i//6*460))
S.save('sheet.jpg',quality=92)
