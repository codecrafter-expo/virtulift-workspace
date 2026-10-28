import json,subprocess,hashlib,cv2,ast,numpy as np
from pathlib import Path
D=Path('video-logo-cleanup/batch2-review');O=Path(json.loads((D/'paths.json').read_text())['output']);p=O/'23_7636036148225264910_quality_v8.mp4'
def info(p):
 audio=subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-c','copy','-f','adts','-'])
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,nb_frames,duration,r_frame_rate','-of','json',str(p)]))
 return {'file':str(p),'audio_sha256':hashlib.sha256(audio).hexdigest(),'video':probe}
r=[info(D/'23-input-frozen.mp4'),info(p)];assert r[0]['audio_sha256']==r[1]['audio_sha256'];assert r[0]['video']==r[1]['video']
a=cv2.VideoCapture(str(O/'23_7636036148225264910_quality_v7.mp4'));b=cv2.VideoCapture(str(p));changed=[];n=0
while True:
 oka,fa=a.read();okb,fb=b.read();assert oka==okb
 if not oka:break
 if not np.array_equal(fa,fb):changed.append([n,float(np.abs(fa.astype(float)-fb).astype(float).mean())])
 n+=1
assert n==967
result={'files':r,'decoded_frames':n,'v7_to_v8_changed_frames':changed,'review':{'v8_detail_frames':625,'v7_context_frames':342,'residual_candidates':29,'residual_visual_result':'shirt plaid and edges, no remaining identified logo','credits_used':0}}
(D/'23-verification.json').write_text(json.dumps(result,indent=2));print(json.dumps({'frames':n,'audio_equal':True,'video_metadata_equal':True,'changed_range':[changed[0],changed[-1]] if changed else [],'max_frame_mae':max([x[1] for x in changed],default=0)}))
