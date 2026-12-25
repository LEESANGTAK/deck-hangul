# Deck Hangul

게임 화면에서 영어와 중국어 간체를 인식하고 원문 위치에 한국어 번역을 표시하는 실험용 프로젝트입니다. 초기 설치 후에는 RapidOCR과 NLLB 모델이 기기에서 실행됩니다.

## 설치

### Decky URL로 설치하기

게임 모드에서 **··· → Decky → 설정 → General → Developer Mode**를 켜고 **Developer → Install Plugin from URL**을 선택하세요. 아래 주소를 붙여 넣고 설치를 확인합니다.

```text
https://github.com/LEESANGTAK/deck-hangul/releases/download/v0.2.0/DeckHangul-Decky-0.2.0.zip
```

설치 후 **Deck Hangul → 무료 엔진 설치**를 누르세요. 첫 설치에는 인터넷 연결이 필요합니다. v0.2.0은 스팀덱 실기기 검증 전인 시험판입니다.


| 환경 | 사용 안내 |
| --- | --- |
| Steam Deck OLED 게임 모드 | [Decky 플러그인 설치법](DeckHangulDecky/README.md) · [설치용 ZIP](https://github.com/LEESANGTAK/deck-hangul/releases/download/v0.2.0/DeckHangul-Decky-0.2.0.zip) |
| Windows 또는 SteamOS 데스크톱 X11 | [데스크톱 앱 설치법](DeckHangul/README.md) |

Decky에서는 릴리스의 **DeckHangul-Decky-0.2.0.zip**을 압축 상태로 설치하세요. GitHub의 자동 생성 소스 압축 파일에는 빌드 결과물이 없습니다.

## 검증 범위

1280×800 합성 화면에서 문자 인식, 한국어 번역, 하단 영역의 좌표 복원을 시험했습니다. Steam Deck 실기기에서 설치, 게임 화면 캡처, 오버레이와 성능은 아직 확인하지 못했습니다.

## 플러그인 빌드

Node.js와 Python 3.12를 설치한 뒤 저장소 루트에서 실행합니다.

```sh
cd DeckHangulDecky
npm ci
npm run build
python package_decky.py
```

ZIP은 저장소 루트에 생성됩니다. 모델, 가상 환경, 빌드 산출물은 Git에서 제외합니다.

## 라이선스

Decky 플러그인은 [GPL-3.0-or-later](DeckHangulDecky/LICENSE)를 따릅니다. [기반 프로젝트와 구성 요소별 라이선스](DeckHangulDecky/README.md)를 확인하세요. 별도로 내려받는 NLLB 모델은 개인 비상업용입니다.
