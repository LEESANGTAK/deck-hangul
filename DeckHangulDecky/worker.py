import json, sys, subprocess, shutil
from pathlib import Path
from engine import Engine, np

def capture():

    cmd=['gst-launch-1.0','-q','pipewiresrc','target-object=gamescope',
         'num-buffers=1','do-timestamp=true','!','videoconvert','!','videoscale',
         '!','video/x-raw,format=BGRx,width=1280,height=800,pixel-aspect-ratio=1/1',
         '!','fdsink','fd=1','sync=false']
    if not shutil.which("gst-launch-1.0"):
        cmd=["/usr/bin/python3",str(Path(__file__).with_name("host_capture.py"))]
    try:
        r=subprocess.run(cmd,timeout=6,capture_output=True)
    except subprocess.TimeoutExpired:
        raise RuntimeError('Gamescope 응답 없음 · 게임 모드에서 게임 실행 후 재시도')
    if r.returncode or len(r.stdout)!=1280*800*4:
        raise RuntimeError('캡처 실패 '+r.stderr.decode(errors='replace')[:180])
    return np.frombuffer(r.stdout,np.uint8).reshape(800,1280,4)[:,:,:3].copy()

def recognize(e,frame,lang,bottom):
    y=480 if bottom else 0
    return [[x,y+b,w,h,t] for (x,b,w,h),t in e.process(frame[y:],lang)]

if __name__=='__main__':
    e=Engine()
    if '--test' in sys.argv:
        import cv2
        f=np.zeros((800,1280,3),np.uint8)
        cv2.putText(f,'Where is the nearest town?',(100,650),0,1.2,(255,255,255),2)
        if not recognize(e,f,'eng_Latn',True): raise RuntimeError('OCR test failed')
        sys.exit()
    for line in sys.stdin:
        try:
            lang,bottom=json.loads(line)
            frame=capture()
            print('DH:captured',flush=True)
            data={'boxes':recognize(e,frame,lang,bottom)}
        except Exception as err:
            data={'error':str(err)[:250]}
        print('DH:'+json.dumps(data),flush=True)

