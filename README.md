# Deck Hangul

Decky에서 영어, 일본어와 중국어 간체를 인식하고 원문 위치에 한국어 번역을 표시하는 실험용 프로젝트입니다. 초기 설치 후에는 RapidOCR과 NLLB 모델이 기기에서 실행됩니다.

## 설치

### Decky URL로 설치하기

게임 모드에서 **··· → Decky → 설정 → General → Developer Mode**를 켜고 **Developer → Install Plugin from URL**을 선택하세요. 아래 주소를 붙여 넣고 설치를 확인합니다.

```text
https://is.gd/deckko
```

설치 후 **Deck Hangul → 무료 엔진 설치**를 누르세요. 첫 설치에는 인터넷 연결이 필요합니다. v0.3.0부터 자동 업데이트가 기본으로 켜져 있습니다.


| 환경 | 사용 안내 |
| --- | --- |
| Steam Deck OLED 게임 모드 | [Decky 플러그인 설치법](DeckHangulDecky/README.md) · [설치용 ZIP](https://is.gd/deckko) |
| Windows 또는 SteamOS 데스크톱 X11 | [데스크톱 앱 설치법](DeckHangul/README.md) |

단축 주소가 열리지 않으면 [GitHub 고정 ZIP 주소](https://raw.githubusercontent.com/LEESANGTAK/deck-hangul/install/deck.zip)를 사용하세요. GitHub의 자동 생성 소스 압축 파일에는 빌드 결과물이 없습니다.

## 일본어 → 한국어

Decky 플러그인 v0.4.0부터 가로쓰기 일본어 대사와 메뉴를 지원합니다. 번역을 중지하고 언어 버튼을 눌러 **일본어 → 한국어**를 선택하세요. 영어, 일본어, 중국어 간체 순서로 전환됩니다. 일본어 최초 선택 시 ModelScope에서 [RapidOCR 일본어 PP-OCRv4 모델](https://www.modelscope.cn/models/RapidAI/RapidOCR)을 약 9.8MB 내려받고 SHA-256을 확인합니다. 이후에는 인터넷 연결 없이 번역할 수 있습니다. 실패하면 **일본어 모델 받기**로 재시도하세요. 세로쓰기, 후리가나, 장식 글꼴은 인식이 불안정할 수 있습니다.

## 자동 업데이트

**v0.3.0과 v0.4.0에서 처음 전환할 때** 게임을 종료하고 설치 완료 메시지가 뜨면 **Decky 설정 → 플러그인 → Deck Hangul → ··· → 다시 로드**를 한 번 선택하세요. 이전 버전의 재시작 안내가 보여도 기기를 재부팅할 필요는 없습니다. Deck Hangul 메뉴에서 v0.5.0 이상인지 확인하세요.

자동 다시 로드는 Decky의 내부 기능을 사용합니다. 지원하지 않는 버전이거나 요청 후 20초가 지나도 다시 로드되지 않으면 같은 메뉴에서 수동으로 다시 로드하세요.

v0.2.0 사용자는 게임을 종료하고 Decky의 **Install Plugin from URL**에 https://is.gd/deckko 를 한 번 다시 입력하세요. 설치 후 Deck Hangul 메뉴에 v0.3.0 이상이 표시되는지 확인하세요.

- 기본값은 켜짐입니다. 시작 10초 후부터 게임이 없는 동안 한 시간마다 GitHub의 새 릴리스를 확인합니다. 게임이나 엔진 설치가 진행 중이면 다음 확인으로 미룹니다.
- 시험판을 포함해 vX.Y.Z 형식의 더 높은 버전을 받습니다. v0.5.0부터 설치 성공 후 Deck Hangul만 한 번 자동으로 다시 로드합니다. 게임이 실행 중이면 종료 후 적용합니다. 스팀덱과 다른 플러그인은 재시작하지 않습니다.
- 메뉴에서 **자동 업데이트**를 끄거나 게임을 종료한 뒤 **지금 업데이트 확인**을 누를 수 있습니다. 오프라인에서도 설치된 번역 엔진은 계속 사용할 수 있습니다. 업데이트 확인 시 GitHub에 화면이나 번역 내용을 전송하지 않습니다.
- 실제 실행 버전은 Deck Hangul 메뉴에서 확인하세요. Decky 관리 목록은 처음 설치한 패키지 버전을 표시할 수 있습니다.
- GitHub 릴리스의 SHA-256, 패키지 이름과 버전을 검사합니다. 파일 쓰기 실패 시 기존 실행 파일 복구를 시도합니다. 설치 권한이 없거나 기본 로더 또는 plugin.json이 바뀌면 같은 URL로 다시 설치하세요.
- 실기기 검증 전입니다. 자동 업데이트는 Deck Hangul에만 적용됩니다.

## 검증 범위

1280×800 합성 화면에서 문자 인식, 한국어 번역, 하단 영역의 좌표 복원을 시험했습니다. Steam Deck 실기기에서 설치, 게임 화면 캡처, 오버레이와 성능은 아직 확인하지 못했습니다.

## 플러그인 빌드

Node.js와 Python 3.12를 설치한 뒤 저장소 루트에서 실행합니다.

```sh
cd DeckHangulDecky
npm ci
npm run build
python package_decky.py
python test_update.py
```

ZIP은 저장소 루트에 생성됩니다. 모델, 가상 환경, 빌드 산출물은 Git에서 제외합니다.

## 새 버전 배포

패키지 버전을 올리고 빌드한 DeckHangul-Decky-X.Y.Z.zip을 GitHub 릴리스 vX.Y.Z에 첨부한 뒤 게시하세요. 시험판을 포함해 버전 번호가 가장 높은 릴리스의 ZIP을 GitHub Actions가 검증하고 install 브랜치의 deck.zip에 반영합니다. ZIP을 게시 후에 첨부한 경우 Actions에서 Refresh Decky installer를 수동 실행하세요. 캐시로 인해 반영에 몇 분 걸릴 수 있습니다.

## 라이선스

Decky 플러그인은 [GPL-3.0-or-later](DeckHangulDecky/LICENSE)를 따릅니다. [기반 프로젝트와 구성 요소별 라이선스](DeckHangulDecky/README.md)를 확인하세요. 별도로 내려받는 NLLB 모델은 개인 비상업용입니다.
