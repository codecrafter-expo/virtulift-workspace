import cv2,numpy as np
from pathlib import Path
D=Path('video-logo-cleanup');fs=np.load(D/'opening-6s-roi.npy');out=np.load(D/'opening-6s-v3-roi.npy')
for i,pts in zip(range(55,59),[((197,173),(204,195)),((197,174),(204,196)),((197,175),(204,197)),((198,175),(205,196))]):
 f=fs[i];mask=np.zeros(f.shape[:2],np.uint8);cv2.line(mask,pts[0],pts[1],255,5,cv2.LINE_AA);alpha=cv2.GaussianBlur(mask,(3,3),.5)/255;patch=np.roll(f,9,axis=1);out[i]=(f*(1-alpha[:,:,None])+patch*alpha[:,:,None]).astype('uint8')
np.save(D/'opening-6s-v3-roi.npy',out);cv2.imwrite(str(D/'edge-refined.png'),np.concatenate([cv2.resize(out[i,140:230,170:250],(240,270)) for i in range(55,59)],axis=1))
