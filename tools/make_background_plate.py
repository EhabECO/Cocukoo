"""Remove the original robot from the stage render so the animated cutout can float over it.
Usage: python tools/make_background_plate.py source-assets/stage-render.jpg fullmask.png
Output: stage-background-plate.jpg (then convert to app/stage.webp at 1800 px wide)
"""
import sys,cv2,numpy as np
src=cv2.imread(sys.argv[1]);H,W=src.shape[:2]
m=cv2.dilate(cv2.imread(sys.argv[2],0),np.ones((45,45),np.uint8))
sc=0.4
s2=cv2.resize(src,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA);m2=cv2.resize(m,(s2.shape[1],s2.shape[0]),interpolation=cv2.INTER_NEAREST)
f2=cv2.GaussianBlur(cv2.inpaint(s2,m2,15,cv2.INPAINT_TELEA),(0,0),6)
fill=cv2.resize(f2,(W,H),interpolation=cv2.INTER_CUBIC)
soft=cv2.GaussianBlur(m,(0,0),20)[...,None]/255.0
cv2.imwrite('stage-background-plate.jpg',(src*(1-soft)+fill*soft).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,84])
