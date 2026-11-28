"""洗練小工具（安裝零件畫面用）。
rf.py roll R C   點盤面 (R,C)（0 起算）的零件 → 開洗練對話框 → 按一次洗練；輸出 screenshots/rf.png（左＝洗前，右＝洗後）
rf.py peek R C   只打開對話框截圖，不洗
rf.py again      對話框還開著時再洗一次
rf.py rep        按「替換」（對話框會關閉）
rf.py close      不替換，點對話框外關閉
"""
import sys, time, os, io, subprocess
import numpy as np
from PIL import Image
ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT=os.path.join(ROOT,'screenshots','rf.png')
os.environ['ANDROID_SERIAL']='R52W906MJYP'
def sh(*a): subprocess.run(['adb','shell','input',*map(str,a)],check=True)
def cap():
    b=subprocess.run(['adb','exec-out','screencap','-p'],capture_output=True,check=True).stdout
    return Image.open(io.BytesIO(b)).convert('RGB')
def crop(im): return im.crop((230,740,1370,1900)).resize((456,464))
def save(*ims):
    w=sum(i.width for i in ims); h=max(i.height for i in ims)
    o=Image.new('RGB',(w,h))
    x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width
    o.save(OUT)
def dialog_open(im):
    r,g,b=im.getpixel((1037,1810)); return r>180 and 120<g<230 and b<80
def open_dialog(R,C):
    for _ in range(3):
        sh('tap',230+104*C,474+104*R); time.sleep(1.2)
        a=np.asarray(cap()).astype(int)
        if a[2100,800].sum()<250: break   # 背景變暗＝浮動提示有出現
        time.sleep(0.8)
    else: sys.exit('浮動提示沒出現')
    r,g,b=a[...,0],a[...,1],a[...,2]
    m=(abs(r-168)<8)&(abs(g-172)<8)&(abs(b-211)<8)
    rows=np.where(m.sum(axis=1)>150)[0]
    if len(rows)==0: sys.exit('找不到浮動提示')
    y0,y1=rows.min(),rows.max(); cols=np.where(m[y0:y1+1].sum(axis=0)>30)[0]
    x0,x1=cols.min(),cols.max()
    yb=(r>240)&(g>190)&(g<230)&(b<50); yb[:y0]=False; yb[y1:]=False; yb[:,:x0]=False; yb[:,x1:]=False
    ys,xs=np.where(yb)
    if len(ys)<500: sys.exit('提示裡找不到洗練按鈕')
    bx=int(xs.mean()); by=int(ys.mean())
    print('tooltip button',bx,by)
    sh('tap',bx,by); time.sleep(1.5)
    im=cap()
    if not dialog_open(im):
        im.resize((500,800)).save(OUT); sys.exit('對話框沒開，見 rf.png')
    return im
def ensure_skip(im):
    r,g,b=im.getpixel((689,1559))
    if not (g>120 and g>r+30):
        sh('tap',689,1559); time.sleep(0.5); print('勾選跳過動畫')
def roll():
    sh('tap',1037,1810); time.sleep(1.6); return cap()
c=sys.argv[1]
if c in('roll','peek'):
    im=open_dialog(int(sys.argv[2]),int(sys.argv[3]))
    if c=='peek': save(crop(im))
    else:
        ensure_skip(im); save(crop(im),crop(roll()))
elif c=='again':
    im=cap()
    if not dialog_open(im): sys.exit('對話框沒開')
    save(crop(roll()))
elif c=='rep':
    sh('tap',566,1810); time.sleep(1.2)
elif c=='close':
    sh('tap',800,2350); time.sleep(1.0)
