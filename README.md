# MHGU 中文攻略 · Android 3.1.0 测试版

这是以 [jestar719/mhgu](https://github.com/jestar719/mhgu) 为基础的社区维护版，面向 Switch《怪物猎人 Generations Ultimate》玩家。原版说明保存在 [上游说明](UPSTREAM.md)。

## 安装与使用

从 [Android 构建记录](https://github.com/WFQ-GAFE/mhgu/actions/workflows/android.yml) 打开成功的构建，在 Artifacts 下载 MHGU-ZH，解压后安装 APK。最低 Android 5.0，手册需要支持现代 JavaScript 的 Android System WebView。

测试包使用独立包名 cn.jestar.mhgu.zh，可与旧版并存。旧版配装不会自动迁移。每次云端构建使用临时调试签名，跨构建可能需要卸载旧测试版。卸载会清除本地记录。

- 在「集会所」查看 1 星至 G4 的 73 个目标。红字表示紧急任务，勾选记录进度，点击目标查看地图与报酬。
- 在「狞猛化」查看 HR6 开放条件、两项入门任务及常用材料。证Ⅰ与证Ⅱ等是不同道具。
- 搜索框匹配页面标题和任务目标，支持部分简繁写法。点星标收藏，点「全目录」进入旧版资料，点工具栏「手册」返回。
- 从侧栏进入配装。进度、收藏和配装保存在设备上，无需登录。

## 3.1 使用示例

- 搜「狞猛证1」或「獰猛化鬼蛙鱗」，展开「任务来源」可查任务、前置要求、主副报酬和数量。狞猛化页的六个编号可直接打开对应证书的来源。不同报酬栏的概率不能相加，也不等于整场狩猎获得某件素材的概率。
- 来源表由上游离线页面中的明确百分比生成，收录 1,818 种素材、35,639 条报酬记录。剥取、采集、部位破坏和没有标明概率的记录需进入对应详情查看。标为日版配信的任务可能无法在 GU 中接取。
- 备份页支持复制进度和收藏文本。在另一台设备粘贴后点「合并导入」，已有记录会保留。备份不包括配装。3.0 版没有导出入口，若系统提示签名不一致，请在卸载前自行记录旧进度和配装。
- 旧版的混合语言标题也能搜索。例如「ソフォス剑」与「索菲斯剑」可定位同一条派生。

## 数据范围

路线按 [GU 关键任务表](https://www.rpgsite.net/feature/7710-monster-hunter-generations-ultimate-key-quests-all-quests-guide-for-low-high-and-g-rank) 整理，另参考 [狞猛鬼蛙前置条件](https://monsterhunterwiki.org/wiki/The_Frog_of_War_%28MHGU_Quest%29) 和 [任务报酬](https://mhgu.kiranico.com/quest/3b333)。路线使用中文目标简称，不能当作游戏任务原名检索表。

底层数据库、图标和详情继承自上游 MHXX 项目。当前索引包含 9,043 页，并非所有页面都已核对 GU 中文版。尤其是日版联动任务、武器、随从装备与村民委托。已为 946 条残留假名的标题补充社区暂译，保留旧名作为搜索别名，参见 [review.csv](guide/review.csv)。标题检查不覆盖全部正文，译名不保证与游戏官方文本一致，原始配装数据库暂未同步所有显示名。

## 本地构建

准备 JDK 17、Android SDK 35、Python 3.10 以上版本、Node.js 20 以上版本。在项目根目录运行以下命令，Windows 可将 ./gradlew 换成 .\gradlew.bat。

```sh
python -m pip install opencc-python-reimplemented==0.1.7
./gradlew :app:assembleDebug
npm install --no-save jsdom@26.1.0
node guide/check.cjs
```

APK 在 app/build/outputs/apk/debug/ 下。构建时 guide/build.py 从上游资源生成简体页面和搜索索引，保留原始文件。guide/route.txt 维护任务顺序，guide/zh.json 维护显示词汇。review.csv 的最后一列是当前显示译名，核对后可修订，保留原始名称列以支持旧名查询。修改后重新构建并检查相关详情和搜索结果。CI 还会在 Android 14 模拟器上检查首页能否显示。
