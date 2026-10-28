import cv2,numpy as np
from pathlib import Path
D=Path('video-logo-cleanup/batch2-review');f=cv2.imread(str(D/'22-source-first.png'));roi=f[580:620,218:400];b,g,r=cv2.split(roi);m=((np.minimum(np.minimum(b,g),r)>185)&((np.maximum(np.maximum(b,g),r).astype(int)-np.minimum(np.minimum(b,g),r))<45)).astype('uint8')*255
m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)));cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE);cv2.drawContours(m,cs,-1,255,-1);m=cv2.dilate(m,np.ones((3,3),np.uint8));mask=np.zeros(f.shape[:2],np.uint8);mask[580:620,218:400]=m
fixed=cv2.inpaint(f,mask,3,cv2.INPAINT_TELEA);cv2.imwrite(str(D/'22-tight-mask.png'),mask);cv2.imwrite(str(D/'22-caption-test.png'),np.concatenate([f[520:680,130:590],fixed[520:680,130:590]],axis=0))
