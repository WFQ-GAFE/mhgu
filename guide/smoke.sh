#!/usr/bin/env bash
set -euo pipefail
# Only sign the test copy. No publishing credentials in CI.
tools="$ANDROID_HOME/build-tools/35.0.0"
if [ ! -x "$tools/apksigner" ]; then
  tools=$(find "$ANDROID_HOME/build-tools" -name apksigner | sort -V | tail -1 | xargs dirname)
fi
keytool -genkeypair -keystore "$RUNNER_TEMP/test.p12" -alias test -keyalg RSA -keysize 2048 -dname CN=Ephemeral -storepass testonly -validity 3
"$tools/apksigner" sign --ks "$RUNNER_TEMP/test.p12" --ks-pass pass:testonly --out "$RUNNER_TEMP/check.apk" app/build/outputs/apk/release/*-unsigned.apk
"$tools/apksigner" verify "$RUNNER_TEMP/check.apk"
adb install "$RUNNER_TEMP/check.apk"
adb shell am start -W -n cn.jestar.mhgu.zh.guide/cn.jestar.mhgu.splash.SplashActivity
for i in {1..12}; do
  sleep 2
  adb shell uiautomator dump /sdcard/ui.xml || continue
  adb exec-out cat /sdcard/ui.xml > ui.xml
  if grep -q '猎人手册\|集会所\|狞猛化' ui.xml; then
    echo "Release guide visible"
    exit 0
  fi
done
adb logcat -b crash -d
head -c 3000 ui.xml
exit 1
