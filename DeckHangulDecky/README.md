# Deck Hangul 0.5.0 • Steam Deck OLED 게임 모드 실험판

Decky Loader가 설치된 SteamOS 게임 모드에서 사용합니다. 1280×800 내장 화면 기준입니다.
실제 기기에서 설치, 화면 획득, 오버레이 표시 및 성능은 검증되지 않았습니다.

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

## 설치와 사용
1. DeckHangul-Decky-0.5.0.zip을 스팀덱에 복사합니다. 압축을 풀지 마세요.
2. 게임 모드에서 ··· → Decky → 톱니바퀴 → General → Developer Mode를 켭니다.
3. Developer → Install Plugin from ZIP file 또는 ZIP file에서 파일을 선택합니다.
4. Deck Hangul → 무료 엔진 설치를 누르고 설치 완료를 기다리세요. 인터넷이 필요합니다. 여유 공간은 4GB 이상을 권장합니다. uv, Python 3.12, 라이브러리, 약 633MB의 NLLB 모델을 받습니다. 설치 중에는 절전 모드를 피하세요. 실패하면 표시된 문구를 확인하고 재시도할 수 있습니다.
5. 게임에서 글자가 고정된 메뉴나 대화창을 열고 ··· → Deck Hangul로 들어갑니다. 언어, 범위, 갱신 대기 버튼을 눌러 값을 변경하고 번역 시작을 누른 뒤 ···로 메뉴를 닫습니다.
6. 다시 열어 번역 중지를 누르면 화면 표시를 지우고 모델 메모리를 해제합니다. 설정 변경은 정지 상태에서 합니다. 게임을 바꾸면 자동으로 정지합니다.

## 한계와 진단
- 영어, 일본어와 중국어 간체를 지원합니다. 최대 24줄을 한 줄씩 처리합니다. 긴 문장은 잘리거나 주변과 겹칠 수 있습니다. 짧은 메뉴에는 내장 번역도 사용합니다.
- 스팀의 한글 표시가 가능한 환경을 권장합니다. 화면은 RAM에서만 처리하며 외부 번역 서비스로 보내지 않습니다. 설치 후 번역 시 네트워크가 필요 없습니다.
- 캡처할 때 이전 번역이 잠시 사라집니다. 실제 간격은 처리 시간에 1, 2, 4초의 대기가 추가됩니다. 자막 위주라면 하단 40%를 권장합니다.
- Gamescope PipeWire 영상 소스와 GStreamer pipewiresrc가 필요합니다. gst-launch-1.0이 없으면 시스템 Python의 gi와 Gst를 시도합니다. 캡처 실패 시 게임 모드인지 확인하세요. 오버레이 연동 실패는 Steam UI 변경으로 발생할 수 있습니다.
- 안티치트 등 외부 화면 표시를 제한하는 게임은 피하세요. 외부 디스플레이와 다른 화면 비율은 대상에서 제외했습니다.
- Decky 설정의 플러그인 관리에서 제거할 수 있습니다. 모델과 가상환경은 Decky가 제공하는 DECKY_PLUGIN_RUNTIME_DIR에 저장되므로 제거 후 남을 수 있습니다.

## 소스 및 라이선스
GPL-3.0-or-later. LICENSE 및 동봉된 소스 참조. Node.js 환경에서 npm ci 후 npm run build로 프런트엔드를 빌드합니다.
LiveTranslate Decky (neatsorg, GPLv3) 커밋 7739656b0364c21b3bf3e51b460aed7c27bbfad5에서 src/Composition.tsx 및 빌드 설정을 재사용했습니다. 한국어 UI, 백엔드, 로컬 추론과 설치 절차를 새로 구성했습니다.
https://github.com/neatsorg/livetranslate-decky
@decky/api 및 react-icons 라이선스는 별도 파일에 포함합니다. Language 아이콘은 Font Awesome Free, Fonticons Inc., CC BY 4.0 https://fontawesome.com/license/free
별도로 받는 Meta NLLB-200 distilled 600M (mijuanlo INT8 변환)은 CC BY-NC 4.0으로 개인 비상업용으로 사용하세요. 모델은 이 ZIP에 포함되지 않습니다.
https://huggingface.co/mijuanlo/nllb-200-distilled-600M-ct2-int8
https://creativecommons.org/licenses/by-nc/4.0/
