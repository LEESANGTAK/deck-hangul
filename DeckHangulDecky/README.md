# Deck Hangul 0.2.0 • Steam Deck OLED 게임 모드 실험판

Decky Loader가 설치된 SteamOS 게임 모드에서 사용합니다. 1280×800 내장 화면 기준입니다.
실제 기기에서 설치, 화면 획득, 오버레이 표시 및 성능은 검증되지 않았습니다.

## 설치와 사용
1. DeckHangul-Decky-0.2.0.zip을 스팀덱에 복사합니다. 압축을 풀지 마세요.
2. 게임 모드에서 ··· → Decky → 톱니바퀴 → General → Developer Mode를 켭니다.
3. Developer → Install Plugin from ZIP file 또는 ZIP file에서 파일을 선택합니다.
4. Deck Hangul → 무료 엔진 설치를 누르고 설치 완료를 기다리세요. 인터넷이 필요합니다. 여유 공간은 4GB 이상을 권장합니다. uv, Python 3.12, 라이브러리, 약 633MB의 NLLB 모델을 받습니다. 설치 중에는 절전 모드를 피하세요. 실패하면 표시된 문구를 확인하고 재시도할 수 있습니다.
5. 게임에서 글자가 고정된 메뉴나 대화창을 열고 ··· → Deck Hangul로 들어갑니다. 언어, 범위, 갱신 대기 버튼을 눌러 값을 변경하고 번역 시작을 누른 뒤 ···로 메뉴를 닫습니다.
6. 다시 열어 번역 중지를 누르면 화면 표시를 지우고 모델 메모리를 해제합니다. 설정 변경은 정지 상태에서 합니다. 게임을 바꾸면 자동으로 정지합니다.

## 한계와 진단
- 영어와 중국어 간체에 한정됩니다. 최대 24줄을 한 줄씩 처리합니다. 긴 문장은 잘리거나 주변과 겹칠 수 있습니다. 짧은 메뉴에는 내장 번역도 사용합니다.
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
