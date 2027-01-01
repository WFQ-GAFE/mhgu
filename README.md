# MHGU 中文攻略 · Android 测试版

这是以 [jestar719/mhgu](https://github.com/jestar719/mhgu) 为基础的社区维护版，面向 Switch《怪物猎人 Generations Ultimate》玩家。原版说明保存在 [上游说明](UPSTREAM.md)。

## 安装与使用

从 [Android 构建记录](https://github.com/WFQ-GAFE/mhgu/actions/workflows/android.yml) 打开成功的构建，在 Artifacts 下载 MHGU-ZH，解压后安装 APK。最低 Android 5.0，手册需要支持现代 JavaScript 的 Android System WebView。

测试包使用独立包名 cn.jestar.mhgu.zh，可与旧版并存。旧版配装不会自动迁移。每次云端构建使用临时调试签名，跨构建可能需要卸载旧测试版。卸载会清除本地记录。

- 在「集会所」查看 1 星至 G4 的 73 个目标。红字表示紧急任务，勾选记录进度，点击目标查看地图与报酬。
- 在「狞猛化」查看 HR6 开放条件、两项入门任务及常用材料。证Ⅰ与证Ⅱ等是不同道具。
- 搜索框匹配页面标题和任务目标，支持部分简繁写法。点星标收藏，点「全目录」进入旧版资料，点工具栏「手册」返回。
- 从侧栏进入配装。进度、收藏和配装保存在设备上，无需登录。

## 数据范围

路线按 [GU 关键任务表](https://www.rpgsite.net/feature/7710-monster-hunter-generations-ultimate-key-quests-all-quests-guide-for-low-high-and-g-rank) 整理，另参考 [狞猛鬼蛙前置条件](https://monsterhunterwiki.org/wiki/The_Frog_of_War_%28MHGU_Quest%29) 和 [任务报酬](https://mhgu.kiranico.com/quest/3b333)。路线使用中文目标简称，不能当作游戏任务原名检索表。

底层数据库、图标和详情继承自上游 MHXX 项目。当前索引包含 9,043 页，并非所有页面都已核对 GU 中文版。尤其是日版联动任务、武器、随从装备与村民委托。标题含假名的初筛清单见 [review.csv](guide/review.csv)。清单之外也可能存在错译，原始配装数据库暂未同步所有显示名。

## 本地构建

准备 JDK 17、Android SDK 35、Python 3.10 以上版本、Node.js 20 以上版本。在项目根目录运行以下命令，Windows 可将 ./gradlew 换成 .\gradlew.bat。

```sh
python -m pip install opencc-python-reimplemented==0.1.7
./gradlew :app:assembleDebug
npm install --no-save jsdom@26.1.0
node guide/check.cjs
```

APK 在 app/build/outputs/apk/debug/ 下。构建时 guide/build.py 从上游资源生成简体页面和搜索索引，保留原始文件。guide/route.txt 维护任务顺序，guide/zh.json 维护显示词汇。review.csv 的最后一列用于填入核对过的译名。修改后重新构建并检查相关详情和搜索结果。CI 还会在 Android 14 模拟器上检查首页能否显示。
