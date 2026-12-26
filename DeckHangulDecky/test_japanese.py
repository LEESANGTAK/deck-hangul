"""Run in the engine data directory with the path to a Japanese font as argument."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from worker import Engine, recognize
from setup_model import prepare_japanese

prepare_japanese()
image = Image.new("RGB", (1280, 800), (28, 35, 47))
draw = ImageDraw.Draw(image)
font = ImageFont.truetype(sys.argv[1], 32)
for y, text in [(90, "はじめから"), (180, "つづきから"), (270, "設定"),
                (580, "一番近い町はどこですか？"), (670, "この扉を開けるには鍵が必要です。")]:
    draw.text((90, y), text, font=font, fill="white")
frame = np.asarray(image)[:, :, ::-1].copy()
engine = Engine()
full = recognize(engine, frame, "jpn_Jpan", False)
bottom = recognize(engine, frame, "jpn_Jpan", True)
assert [row[-1] for row in full[:3]] == ["새 게임", "이어하기", "설정"]
assert len(bottom) == 2 and len(full) == 5
assert all(row[1] >= 480 for row in bottom)
assert "가까운" in bottom[0][-1] and "열쇠" in bottom[1][-1]
assert [row[-1] for row in full[3:]] == [row[-1] for row in bottom]
print([row[-1] for row in full])
