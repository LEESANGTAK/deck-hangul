#!/bin/bash
set -eu
root=$(dirname "$(realpath "$0")")
echo '설치 도구 확인 중'
if [ ! -x ./uv ]; then
  curl -fsSL --retry 3 https://github.com/astral-sh/uv/releases/download/0.8.22/uv-x86_64-unknown-linux-gnu.tar.gz -o uv.tar.gz
  echo '741ff1f5742c5a4a25d2f829e8395355e43f7a5ae2ebc6368e9ae2df0efb69cf  uv.tar.gz' | sha256sum -c -
  tar xzf uv.tar.gz --strip-components=1 uv-x86_64-unknown-linux-gnu/uv
fi
echo 'Python 3.12 준비 중'
./uv venv --python 3.12 --allow-existing .venv
echo '문자 인식 엔진 설치 중'
./uv pip install --python .venv/bin/python -r "$root/requirements.txt"
echo '번역 모델 설치 중'
.venv/bin/python "$root/setup_model.py"
echo '엔진 검사 중'
.venv/bin/python "$root/worker.py" --test
