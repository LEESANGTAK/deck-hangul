from pathlib import Path
import hashlib, urllib.request, shutil

base = 'https://huggingface.co/mijuanlo/nllb-200-distilled-600M-ct2-int8/resolve/16bc5ff0482f9f1c0d35bdef950721ce58640789/'
files = {
    'config.json':'b68f534191ebc23c89dbc07de9732c2495366bb1',
    'shared_vocabulary.json':'af6771314c673db7660640e91062e5fee96eeb2a',
    'sentencepiece.bpe.model':'14bb8dfb35c0ffdea7bc01e56cea38b9e3d5efcdcb9c251d6b40538e1aab555a',
    'model.bin':'398726640cc2a02cc6a35277fa3cf2159ce8a1a66b48aa1b6c8837a47e3dd00c'
}
def valid(p, digest):
    if not p.exists(): return False
    with p.open('rb') as f:
        if len(digest)==40:
            return hashlib.sha1(f'blob {p.stat().st_size}\0'.encode()+f.read()).hexdigest()==digest
        return hashlib.file_digest(f,'sha256').hexdigest()==digest

JAPANESE = Path("model/japan_PP-OCRv4_rec_mobile.onnx")
JA_SHA = "e1075a67dba758ecfc7ebc78a10ae61c95ac8fb66a9c86fab5541e33f085cb7a"
JA_URL = "https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.10.0/onnx/PP-OCRv4/rec/" + JAPANESE.name

def prepare_japanese():
    if valid(JAPANESE, JA_SHA):
        return
    JAPANESE.parent.mkdir(exist_ok=True)
    tmp = JAPANESE.with_suffix(".part")
    try:
        with urllib.request.urlopen(JA_URL, timeout=60) as response, tmp.open("wb") as out:
            out.write(response.read(9753336))
        if not valid(tmp, JA_SHA):
            raise ValueError("Japanese OCR checksum mismatch")
        tmp.replace(JAPANESE)
    finally:
        tmp.unlink(missing_ok=True)

if __name__=='__main__':
    import sys
    if sys.argv[1:] == ["--japanese"]:
        prepare_japanese()
        sys.exit(0)
    Path('model').mkdir(exist_ok=True)
    for name,digest in files.items():
        p=Path('model')/name
        if valid(p,digest): continue
        print('Downloading',name,flush=True)
        tmp=p.with_suffix('.part')
        with urllib.request.urlopen(base+name,timeout=120) as r, tmp.open('wb') as f:
            shutil.copyfileobj(r,f)
        if not valid(tmp,digest): raise ValueError('Download incomplete: '+name)
        tmp.replace(p)
