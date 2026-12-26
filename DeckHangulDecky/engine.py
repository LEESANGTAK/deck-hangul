import os
from setup_model import JAPANESE, JA_SHA, valid
import numpy as np
import ctranslate2
import sentencepiece as sp
from rapidocr_onnxruntime import RapidOCR
for k in ('QT_QPA_PLATFORM_PLUGIN_PATH','QT_QPA_FONTDIR'):
    if 'cv2' in os.getenv(k,''): os.environ.pop(k)

menus=dict(zip('play|new game|continue|settings|options|quit|exit|load game|save game|back|accept|decline|cancel|confirm|inventory|resume|start game|main menu|return to menu'.split('|'),
               '플레이|새 게임|이어하기|설정|옵션|종료|나가기|불러오기|저장하기|뒤로|수락|거절|취소|확인|소지품|계속하기|게임 시작|메인 메뉴|메뉴로 돌아가기'.split('|')))

ja_menus = {
    "はじめから":"새 게임", "最初から":"새 게임", "ニューゲーム":"새 게임",
    "つづきから":"이어하기", "続きから":"이어하기", "設定":"설정",
    "オプション":"옵션", "セーブ":"저장", "ロード":"불러오기", "戻る":"뒤로",
    "決定":"결정", "キャンセル":"취소", "はい":"예", "いいえ":"아니요",
    "ゲーム終了":"게임 종료", "装備":"장비", "所持品":"소지품"
}

class Engine:
    def __init__(self):
        self.ocr=None
        self.japanese=None
        self.sp=sp.SentencePieceProcessor(model_file='model/sentencepiece.bpe.model')
        self.model=ctranslate2.Translator('model',device='cpu',compute_type='int8',intra_threads=3)
        self.cache={}

    def process(self,frame,lang):
        japanese = lang == "jpn_Jpan"
        if self.japanese != japanese:
            options = {}
            if japanese:
                if not valid(JAPANESE, JA_SHA):
                    JAPANESE.unlink(missing_ok=True)
                    raise ValueError("일본어 인식 모델을 다시 받아 주세요")
                options["rec_model_path"] = str(JAPANESE.resolve())
            self.ocr=RapidOCR(intra_op_num_threads=2,inter_op_num_threads=1,use_cls=False,
                              det_limit_type="max",det_limit_side_len=1440,**options)
            self.japanese=japanese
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
            if japanese:
                text=text.replace(" ", "").replace("?", "？").replace("!", "！")
                if text.endswith("."): text=text[:-1]+"。"
                key=(lang,text)
                if text in ja_menus: self.cache[key]=ja_menus[text]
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
