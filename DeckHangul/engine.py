import os, re
import numpy as np
import ctranslate2
import sentencepiece as sp
from rapidocr_onnxruntime import RapidOCR
for k in ('QT_QPA_PLATFORM_PLUGIN_PATH','QT_QPA_FONTDIR'):
    if 'cv2' in os.getenv(k,''): os.environ.pop(k)

menus=dict(zip('play|new game|continue|settings|options|quit|exit|load game|save game|back|accept|decline|cancel|confirm|inventory|resume|start game|main menu|return to menu'.split('|'),
               '플레이|새 게임|이어하기|설정|옵션|종료|나가기|불러오기|저장하기|뒤로|수락|거절|취소|확인|소지품|계속하기|게임 시작|메인 메뉴|메뉴로 돌아가기'.split('|')))

class Engine:
    def __init__(self):
        self.ocr=RapidOCR(intra_op_num_threads=2,inter_op_num_threads=1,use_cls=False,
                          det_limit_type='max',det_limit_side_len=1440)
        self.sp=sp.SentencePieceProcessor(model_file='model/sentencepiece.bpe.model')
        self.model=ctranslate2.Translator('model',device='cpu',compute_type='int8',intra_threads=3)
        self.cache={}

    def process(self,frame,lang):
        lines,_=self.ocr(frame)
        boxes=[]
        pending={}
        for points,raw,score in lines or []:
            text=raw.strip()
            if float(score)<0.65 or not any(c.isalpha() for c in text): continue
            a=np.asarray(points)
            x,y=a.min(axis=0)
            w,h=a.max(axis=0)-[x,y]
            key=(lang,text)
            if lang=='eng_Latn' and text.lower() in menus:
                self.cache[key]=menus[text.lower()]
            if key not in self.cache:
                pending[key]=[lang]+self.sp.encode(text,out_type=str)[:180]+['</s>']
            boxes.append(((float(x),float(y),float(w),float(h)),key))
            if len(boxes)>=24: break
        if pending:
            outputs=self.model.translate_batch(list(pending.values()),target_prefix=[['kor_Hang'] for _ in pending],
                beam_size=1,max_batch_size=6,max_decoding_length=96,no_repeat_ngram_size=4)
            for key,out in zip(pending,outputs):
                self.cache[key]=self.sp.decode(out.hypotheses[0][1:]).strip()
        result=[(box,self.cache[key]) for box,key in boxes if self.cache[key]]
        if len(self.cache)>2500: self.cache.clear()
        return result
