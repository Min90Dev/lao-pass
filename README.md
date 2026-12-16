# 라오 패스

라오어를 발음부터 기초, 중급, 고급, 심화까지 단계별로 배우는 학습 앱이에요. 같은 학습 화면 11개를 여러 형태로 묶었어요.

| 폴더 | 내용 |
|---|---|
| `web/` | 온라인 라오 패스 앱 원본(홈 `index.html`과 학습 화면 11개). claude.ai 안에서는 진도가 기기 사이에 이어지고, 다른 곳에서 열면 그 기기에만 저장돼요. |
| `offline/` | 인터넷 없이 여는 HTML 파일 하나(`lao-pass-offline.html`). |
| `docs/` | 아이폰·아이패드용 웹 앱(GitHub Pages로 게시). https://min90dev.github.io/lao-pass/ 를 Safari로 열고 홈 화면에 추가하면, 그 뒤로는 인터넷 없이 열려요. |
| `android/` | 안드로이드 설치용 앱 소스(WebView, 휴대폰 음성 엔진 연결, 홈 화면 복습 위젯). |
| `dist/` | 만들어 둔 안드로이드 설치 파일 `lao-pass.apk` (1.1). |
| `tools/` | `web/`에서 오프라인 파일, 웹 앱, 안드로이드 화면을 만드는 스크립트. |

## 진도
진도는 형태마다 따로 저장돼요. 홈의 **전체 진도 코드**로 온라인 앱, 오프라인 파일, 웹 앱, 안드로이드 앱 사이에서 한 번에 옮길 수 있어요. 화면 하나만 옮길 때는 각 화면 아래쪽 **진도 백업**을 써요.

## 다시 만들기
```
python3 tools/build_offline.py                                  # offline/lao-pass-offline.html
python3 tools/build_offline.py docs/index.html --pwa            # 아이폰·아이패드용 웹 앱
python3 tools/build_offline.py android/assets/index.html --apk  # 안드로이드 앱 화면
android/build.sh <서명 키 폴더>                                  # 안드로이드 설치 파일
```
안드로이드 빌드에는 우분투 패키지 `aapt`, `dalvik-exchange`, `zipalign`, `apksigner`, `android-sdk-platform-23`과 JDK가 필요해요. 서명 키(`laopass-release.jks`)는 이 저장소에 없어요. 같은 키로 서명해야 이미 설치한 앱 위에 덮어 설치할 수 있어요.

`docs/sw.js`의 `CACHE` 이름을 바꾸면 설치된 웹 앱이 새 버전을 받아요.
