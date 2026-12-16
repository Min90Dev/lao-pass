#!/bin/bash
# 라오 패스 앱 빌드: ./build.sh <서명키 폴더>
set -e
cd "$(dirname "$0")"
K="$1"; J=/usr/lib/android-sdk/platforms/android-23/android.jar
rm -rf gen obj bin && mkdir -p gen obj bin
aapt package -f -m -J gen -M AndroidManifest.xml -S res -I $J
javac -source 8 -target 8 -bootclasspath $J -classpath $J -d obj -Xlint:-options $(find src gen -name '*.java') 2>&1 | grep -v -E 'JAVA_TOOL_OPTIONS|deprecat' || true
dalvik-exchange --dex --min-sdk-version=21 --output=bin/classes.dex obj 2>&1 | grep -v JAVA_TOOL_OPTIONS || true
aapt package -f -M AndroidManifest.xml -S res -A assets -I $J -F bin/unsigned.apk -0 arsc
(cd bin && aapt add unsigned.apk classes.dex >/dev/null)
zipalign -f -p 4 bin/unsigned.apk bin/aligned.apk
apksigner sign --ks "$K/laopass-release.jks" --ks-key-alias laopass --ks-pass "file:$K/keystore-pass.txt" --out bin/lao-pass.apk bin/aligned.apk 2>&1 | grep -v JAVA_TOOL_OPTIONS || true
apksigner verify bin/lao-pass.apk >/dev/null 2>&1 && echo SIGNED_OK
