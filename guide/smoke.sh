set -eu
adb install app/build/outputs/apk/debug/app-debug.apk
adb shell am start -W -n cn.jestar.mhgu.zh/cn.jestar.mhgu.splash.SplashActivity
for i in {1..12}; do
  sleep 2
  adb shell uiautomator dump /sdcard/ui.xml || continue
  adb exec-out cat /sdcard/ui.xml > ui.xml
  if grep -q '猎人手册\|集会所\|狞猛化' ui.xml; then
    echo "Guide visible"
    exit 0
  fi
done
adb logcat -b crash -d
head -c 3000 ui.xml
exit 1
