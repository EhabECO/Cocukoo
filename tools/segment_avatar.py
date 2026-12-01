"""Cut Mindvidia out of the stage render, remove the helmet logo and NVIDIA badge,
put the Mindware symbol on the chest and erase the painted mouth (the page animates it).
Usage: python tools/segment_avatar.py source-assets/stage-render.jpg  (run from a folder containing mindware-symbol.png)
Outputs: mindvidia-cutout.png (RGBA), fullmask.png, prev.jpg, head.jpg
Requires: pip install opencv-python numpy
"""
import cv2, numpy as np, sys
im=cv2.imread(sys.argv[1]); H,W=im.shape[:2]
x0,y0,x1,y1=700,390,1700,1330
c=im[y0:y1,x0:x1].copy(); h,w=c.shape[:2]
A=lambda X,Y:(X-x0,Y-y0)
# remove logos first
m=np.zeros((h,w),np.uint8)
cv2.rectangle(m,A(1135,440),A(1210,490),255,-1)
cv2.rectangle(m,A(1112,795),A(1238,910),255,-1)
c=cv2.inpaint(c,m,9,cv2.INPAINT_TELEA)
cx,cy=A(1175,852)
ov=c.copy()
cv2.rectangle(ov,(cx-62,cy-56),(cx+62,cy+56),(38,20,8),-1)
c=cv2.addWeighted(ov,0.9,c,0.1,0)
sym=cv2.imread('mindware-symbol.png',cv2.IMREAD_UNCHANGED)
sw=92;sh=int(sym.shape[0]*sw/sym.shape[1]);sym=cv2.resize(sym,(sw,sh),interpolation=cv2.INTER_AREA)
x0s,y0s=cx-sw//2,cy-sh//2
al=sym[...,3:4]/255.0
glow=np.zeros_like(c);glow[y0s:y0s+sh,x0s:x0s+sw]=(sym[...,:3]*al).astype(np.uint8)
glow=cv2.GaussianBlur(glow,(0,0),9);c=cv2.addWeighted(c,1,glow,1.6,0)
roi=c[y0s:y0s+sh,x0s:x0s+sw].astype(float)
c[y0s:y0s+sh,x0s:x0s+sw]=(roi*(1-al)+sym[...,:3]*al).astype(np.uint8)
cv2.rectangle(c,(cx-62,cy-56),(cx+62,cy+56),(238,211,34),2,cv2.LINE_AA)
mm=np.zeros((h,w),np.uint8);cv2.rectangle(mm,A(1136,600),A(1220,648),255,-1)
c=cv2.inpaint(c,mm,7,cv2.INPAINT_TELEA)
mask=np.full((h,w),cv2.GC_PR_BGD,np.uint8)
# probable fg body silhouette
poly=np.array([A(1030,420),A(1330,420),A(1340,680),A(1420,800),A(1560,950),A(1650,1060),A(1640,1180),A(1530,1100),A(1380,1000),A(1330,1200),A(1260,1300),A(1110,1300),A(1040,1200),A(980,1000),A(850,1060),A(760,1190),A(740,1130),A(820,1000),A(930,830),A(1010,720)],np.int32)
cv2.fillPoly(mask,[poly],cv2.GC_PR_FGD)
for (a,b) in [((1060,450),(1300,690)),((1100,800),(1260,1150)),((960,800),(1010,900)),((1350,800),(1400,900)),((1150,680),(1215,790))]:
  cv2.rectangle(mask,A(*a),A(*b),cv2.GC_FGD,-1)
cv2.rectangle(mask,A(700,390),A(1000,640),cv2.GC_BGD,-1)
cv2.rectangle(mask,A(1350,390),A(1700,700),cv2.GC_BGD,-1)
cv2.rectangle(mask,A(1668,1000),A(1700,1330),cv2.GC_BGD,-1)
cv2.rectangle(mask,A(700,640),A(860,900),cv2.GC_BGD,-1)
bg=np.zeros((1,65),np.float64);fg=np.zeros((1,65),np.float64)
cv2.grabCut(c,mask,None,bg,fg,6,cv2.GC_INIT_WITH_MASK)
fgm=np.where((mask==1)|(mask==3),255,0).astype(np.uint8)
fgm=cv2.morphologyEx(fgm,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(fgm)
keep=np.zeros_like(fgm)
for i in range(1,n):
  if st[i,4]>3000 and st[i,0]+st[i,2]/2>220: keep[lab==i]=255
nk=np.zeros_like(keep);cv2.rectangle(nk,A(1148,680),A(1205,775),255,-1);keep=cv2.max(keep,nk)
b,g,r=[c[:,:,i].astype(int) for i in range(3)]
keep[(r>b+25)&(r>g+25)]=0
alpha=cv2.GaussianBlur(keep,(0,0),4)
# fade bottom (robot dissolves into light beam)
fade=np.ones((h,w),np.float32); yy=np.arange(h)[:,None]; fade=np.clip((h-yy)/220.0,0,1)
alpha=(alpha.astype(np.float32)*fade).astype(np.uint8)
full=np.zeros((H,W),np.uint8);full[y0:y1,x0:x1]=keep;cv2.imwrite('fullmask.png',full)
rgba=cv2.cvtColor(c,cv2.COLOR_BGR2BGRA); rgba[:,:,3]=alpha
cv2.imwrite('mindvidia-cutout.png',rgba)
# preview on navy
bgc=np.zeros_like(c); bgc[:]=(40,20,8)
a=alpha[...,None]/255.0; prev=(c*a+bgc*(1-a)).astype(np.uint8)
cv2.imwrite('prev.jpg',cv2.resize(prev,(w//2,h//2)));cv2.imwrite('head.jpg',prev[100:420,300:660])
print(w,h)
