"""Build offline search and render legacy dynamic reward cells without networking."""
from pathlib import Path
import csv, html, json, re, shutil, unicodedata
import opencc

here = Path(__file__).resolve().parent
app = here.parent / 'app'
source = app / 'src/main/assets'
dest = app / 'build/guideAssets'
root = dest / 'mhxx'
table = Path(opencc.__file__).parent / 'dictionary/TSCharacters.txt'
chars = {ord(k):v.split()[0] for k,v in (row.split('\t') for row in table.read_text('utf8').splitlines() if '\t' in row)}
chars.update(str.maketrans('亜竜撃鉄剣弾装強黒発図闘変転気実対単広戦応楽帰険覚獣栄弓鱗','亚龙击铁剑弹装强黑发图斗变转气实对单广战应乐归险觉兽荣弓鳞'))
terms = {'天慧龙':'天彗龙','天廻龙':'天回龙','ネコ':'猫','オトモ':'随从','スロット':'插槽','シリーズ':'系列','レベル':'等级','アイテム':'道具','ダメージ':'伤害','モンスター':'怪物','エリア':'区域','クエスト':'任务','メイン':'主要','サブ':'副','ランク':'等级','クリア':'完成','ハンター':'猎人','スキル':'技能','ポイント':'点数','マップ':'地图','の':'的','を2つ以上完成之后':'完成至少两个','2つ以上完成之后':'完成至少两个','狞猛与化した鬼蛙':'狞猛化鬼蛙','女王、降临す':'女王降临','転んで跳ねて七転八倒':'连滚带跳','转んで跳ねて七转八倒':'连滚带跳','暑い热い沙漠':'酷热沙漠','磷粉':'鳞粉','乗り':'骑乘','之后开放':'后开放'}
terms.update(json.loads((here/'zh.json').read_text('utf8')))
with (here/'review.csv').open(encoding='utf-8-sig',newline='') as f:
    for row in csv.DictReader(f):
        translated=row['GU 中文名'].strip()
        if translated:
            terms[row['现有名称']]=html.escape(translated)
words = re.compile('|'.join(map(re.escape,sorted(terms,key=len,reverse=True))))
def zh(s):
    return words.sub(lambda m:terms[m[0]],s.translate(chars))
def plain(s):
    return ' '.join(html.unescape(re.sub('<[^>]*>',' ',s)).split())

route = {}
for line in (here/'route.txt').read_text('utf8').splitlines():
    rank,*quests=line.split('|')
    route[rank]=[q.split(' ',1) for q in quests]
keys={i:t.lstrip('!') for group in route.values() for i,t in group}
assert len(keys)==73 and len(route)==11
if dest.exists():
    shutil.rmtree(dest)
shutil.copytree(source,dest,ignore=shutil.ignore_patterns('*.html'))
import posixpath
targets=set()
catalog=[]
cells=0
for f in sorted((source/'mhxx').rglob('*.html')):
    rel=f.relative_to(source/'mhxx')
    s=f.read_text('utf-8-sig')
    for name,value in re.findall(r"""\$\('\.(\w+)'\)\.html\('(.*?)'\);""",s):
        tag='<span class="'+name+'"></span>'
        if tag in s:
            s=s.replace(tag,value)
            cells+=1
    s=re.sub(r'<script(?! src="../assets/)\b.*?</script>', '',s,flags=re.S|re.I)
    s=zh(s).replace('lang="ja"', 'lang="zh-CN"')
    # The original archive omitted this detail page. The area's reward row survives.
    s=s.replace('../ida/265231.html', '../data/2821.html#id265231')
    title=re.search('<title>(.*?)</title>',s,re.S|re.I)
    if title:
        label=plain(title[1]).split('|')[0].strip()
        goal=re.search(r'主任务 (.*?) (?:副任务|怪物 )',plain(s)) if '主任务' in s else None
        info=keys.get(f.stem,goal[1][:70] if goal else '')
        if f.stem in keys:
            assert goal,rel
        if label:
            catalog.append([rel.as_posix(),label,info])
    for link in re.findall(r'href="([^"]+?\.html)(?:#[^"]*)?"',s):
        if ':' not in link:
            targets.add(posixpath.normpath(posixpath.join(rel.parent.as_posix(),link)))
    (root/rel).write_text(s,'utf8')
for i in [*keys,'229742','229740','227573','229856','229862','229869','229878']:
    assert (root/'ida'/f'{i}.html').exists()
missing=[u for u in targets if not (root/u).is_file()]
assert not missing,missing
assert len(catalog)>8000 and cells>1000
shutil.copy(here/'home.html',root/'home.html')
(root/'catalog.js').write_text('const catalog='+json.dumps(catalog,ensure_ascii=False)+';\nconst route='+json.dumps(route,ensure_ascii=False)+';','utf8')
print(len(catalog),'indexed;',cells,'reward cells restored')
