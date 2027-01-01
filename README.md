# MHGU 中文攻略 · Android 3.4.0

这是以 [jestar719/mhgu](https://github.com/jestar719/mhgu) 为基础的社区维护版，面向 Switch《怪物猎人 Generations Ultimate》玩家。原版说明保存在 [上游说明](UPSTREAM.md)。

## 安装与使用

**[从 GitHub Releases 下载最新正式版 APK](https://github.com/WFQ-GAFE/mhgu/releases/latest)**

请点击 Assets 下的 APK 文件，无需下载源代码。正式版包名为 `cn.jestar.mhgu.zh.guide`，与旧测试版和上游版本可并存。使用较新的 Android System WebView。3.1 可通过「备份」复制进度和收藏，在正式版合并导入。3.0 无备份功能，配装不会迁移。验证数据已保存后再考虑删除旧版。

### 3.4 图鉴与收集

任务详情增加出场数据，怪物页增加肉质高亮和任务对照。进入「图鉴」可以筛选金冠、查看武器和狩技、按获取条件搜索勋章和称号、核对日版限定任务。图鉴勾选记录包含在备份中，仍可导入旧版数据。参见[资料来源与匹配规则](guide/SOURCES.md)。

### 3.3 中文名称和村任务

- 「任务」内可以切换集会所与村任务。村任务共 90 项，含 12 项三村前置任务以及上位后续紧急任务，按地区和星级整理。两个清单独立统计，共用备份。旧版备份仍可导入。
- 任务名参考[巴哈姆特 MHGU 中文任务记录](https://home.gamer.com.tw/artwork.php?sn=4229428)，详见 [集会所](guide/quests.json) 和 [村任务](guide/village.txt)。本项目没有获得卡普空官方完整翻译表。与游戏不同的名称欢迎附截图和任务星级反馈。
- 205 个技能页面以配装器内置名称为准，支持按发动技能检索。部分怪物和地图也可用旧译名查找。原版装备和素材的固有名词保留，避免把「盾蟹」等素材名一律替换为大型怪物名称。
- 参考 [Viscaria233 的版本记录](https://github.com/Viscaria233/mhgu/tree/release/2.2.2)，修正搜索关闭和配装菜单的空对象处理。

### 3.2 中文化

在原始页面和名称词典处理后，按文本节点翻译装备介绍、道具说明、技能、表格和任务条件。可见正文用简体中文，素材读音使用拼音，部分旧版分组仍按日文罗马音排列。支持原始名称搜索。旧名仅作隐藏搜索别名。构建时检查每个生成页面的假名残留和资料库文本，发现未匹配的新条目会中止构建。

正文采用本地机器辅助翻译和人工校对，参考[卡普空中文武器手册](https://game.capcom.com/manual/MHRISE/zh-hans/switch/page/11/1)统一通用武器类别。此参考只涉及共用术语，不用于推断 GU 任务和数值。GU 独有名词仍有社区暂译，自动检查不能验证语义或官方名称一致性。

- 在「任务 → 集会所」查看 1 星至 G4 的 73 个目标。红字表示紧急任务，勾选记录进度，点击目标查看地图与报酬。
- 在「狞猛化」查看 HR6 开放条件、两项入门任务及常用材料。证Ⅰ与证Ⅱ等是不同道具。
- 搜索框匹配页面标题和任务目标，支持部分简繁写法。点星标收藏，点「全目录」进入旧版资料，点工具栏「手册」返回。
- 从侧栏进入配装。进度、收藏和配装保存在设备上，无需登录。

## 3.1 使用示例

- 搜「狞猛证1」或「獰猛化鬼蛙鱗」，展开「任务来源」可查任务、前置要求、主副报酬和数量。狞猛化页的六个编号可直接打开对应证书的来源。不同报酬栏的概率不能相加，也不等于整场狩猎获得某件素材的概率。
- 来源表由上游离线页面中的明确百分比生成，收录 1,818 种素材、35,639 条报酬记录。剥取、采集、部位破坏和没有标明概率的记录需进入对应详情查看。标为日版配信的任务可能无法在 GU 中接取。
- 备份页支持复制进度和收藏文本。在另一台设备粘贴后点「合并导入」，已有记录会保留。备份不包括配装。请在卸载旧版前保留备份。
- 旧版的混合语言标题也能搜索。例如「ソフォス剑」与「索菲斯剑」可定位同一条派生。

## 数据范围

路线按 [GU 关键任务表](https://www.rpgsite.net/feature/7710-monster-hunter-generations-ultimate-key-quests-all-quests-guide-for-low-high-and-g-rank) 整理，另参考 [狞猛鬼蛙前置条件](https://monsterhunterwiki.org/wiki/The_Frog_of_War_%28MHGU_Quest%29) 和 [任务报酬](https://mhgu.kiranico.com/quest/3b333)。路线使用中文目标简称，不能当作游戏任务原名检索表。

底层数据库、图标和详情继承自上游 MHXX 项目。当前索引包含 9,043 页，并非所有页面都已核对 GU 中文版。尤其是日版联动任务、武器、随从装备与村民委托。已为 946 条残留假名的标题补充社区暂译，保留旧名作为搜索别名，参见 [review.csv](guide/review.csv)。正文译文维护在 [body.json](guide/body.json)，键是基础词汇和名称替换后的文本。

## 本地构建

准备 JDK 17、Android SDK 35、Python 3.10 以上版本、Node.js 20 以上版本。在项目根目录运行以下命令，Windows 可将 ./gradlew 换成 .\gradlew.bat。

```sh
python -m pip install opencc-python-reimplemented==0.1.7
./gradlew :app:assembleDebug
npm install --no-save jsdom@26.1.0
node guide/check.cjs
```

调试包在 app/build/outputs/apk/debug/ 下。正式版使用 :app:assembleRelease 生成未签名 APK，签名凭据不在仓库中。构建时 guide/build.py 从上游资源生成简体页面和搜索索引，保留原始文件。guide/route.txt 维护任务顺序，guide/zh.json 维护显示词汇。review.csv 的最后一列是当前显示译名，核对后可修订，保留原始名称列以支持旧名查询。修改后重新构建并检查相关详情和搜索结果。CI 还会在 Android 14 模拟器上检查首页能否显示。
