"""Build offline search and render legacy dynamic reward cells without networking."""
from pathlib import Path
import html, json, re, shutil, sqlite3
from body import translate_page, normalize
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
from collections import defaultdict
from localize import ALIASES, NAMES, KANA, localize, index_rewards
rewards=defaultdict(list)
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
quest_names=json.loads((here/'quests.json').read_text('utf8'))
assert set(quest_names)==set(keys)
village={}
for line in (here/'village.txt').read_text('utf8').splitlines():
    group,*entries=line.split('|')
    village[group]=[]
    for entry in entries:
        ident,name=entry.split(' ',1)
        assert ident not in quest_names
        quest_names[ident]=name.lstrip('!')
        village[group].append([ident,name.startswith('!')])
assert sum(map(len,village.values()))==90
# GU large-monster names apply to targets, not every material with a similar name.
localized={'1851':'冰鲛鲨','1852':'将军蟹','1854':'大名蟹','1983':'痹猛龙王',
           '1984':'迅猛龙王','2989':'冰猛龙王','1879':'迅猛龙','1868':'冰猛龙',
           '2400':'古代森林','2968':'无人山岭'}
terms_gu={'鬼鲛':'冰鲛鲨','盾蟹':'大名蟹','镰蟹':'将军蟹','黄速龙王':'痹猛龙王',
          '蓝速龙':'迅猛龙','白速龙':'冰猛龙','遗群岭':'无人山岭','古代林':'古代森林',
          '小盾蟹':'盾蟹','土沙龙':'土砂龙','溶岩龙':'熔岩龙'}
gu_pattern=re.compile('|'.join(sorted(terms_gu,key=len,reverse=True)))
def target_name(s):
    return gu_pattern.sub(lambda m:terms_gu[m[0]],s)
def goal_text(s):
    s=target_name(s).translate(str.maketrans('０１２３４５６７８９','0123456789'))
    m=re.fullmatch(r'(.+?)(\d+)?(头|只|个)?的(狩猎|捕获|讨伐|纳品)',s)
    if not m:return s
    body,num,unit,action=m.groups()
    return action.replace('纳品','交纳')+(num or '')+(unit or '')+body
quest_link=re.compile(r'(<a [^>]*href="../ida/(\d+)\.html"[^>]*>)([^<]+)(</a>)')
def name_link(m):
    name=quest_names.get(m[2])
    if not name:return m[0]
    rank=re.match(r'(?:集|村|G)★\d+',m[3])
    return m[1]+(rank[0]+' ' if rank else '')+name+m[4]
# Resolve skill titles by stable ID rather than replacing words in prose.
with sqlite3.connect(source/'mhgu.db') as lookup:
    skill_names={url:normalize(n) for n,url in lookup.execute('SELECT name,url FROM Skill')}
    effects=defaultdict(list)
    for skill,name in lookup.execute('SELECT skillName,name FROM SkillEffect ORDER BY id'):
        effects[normalize(skill)].append(normalize(name))
lookup.close()
skill_link=re.compile(r'(<a [^>]*href="../(ida/\d+\.html)"[^>]*>)([^<]+)(</a>)')
def skill_anchor(m):
    name=skill_names.get(m[2])
    if not name or not m[3].strip():return m[0]
    if m[3].strip() in effects[name] or re.search(r'[+-]\d',m[3]):return m[0]
    return m[1]+name+m[4]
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
    s=localize(zh(s)).replace('lang="ja"', 'lang="zh-CN"')
    # The original archive omitted this detail page. The area's reward row survives.
    s=s.replace('../ida/265231.html', '../data/2821.html#id265231')
    heading = re.search('<title>(.*?)</title>',s,re.S|re.I)
    s=translate_page(s,plain(heading[1]).split('|')[0].strip() if heading else '猎人手册',rel)
    if f.stem in quest_names and rel.parent.name=='ida':
        old=plain(re.search('<title>(.*?)</title>',s,re.S|re.I)[1]).split('|')[0].strip()
        rank=re.match(r'(?:集|村|G)★\d+',old)[0]
        ALIASES[rel.as_posix()]=old
        s=s.replace(old,rank+' '+quest_names[f.stem])
    if rel.parent.name=='data' and f.stem in localized:
        old=plain(re.search('<title>(.*?)</title>',s,re.S|re.I)[1]).split('|')[0].strip()
        ALIASES[rel.as_posix()]=old
        s=s.replace('>'+old+'<','>'+localized[f.stem]+'<')
        s=re.sub(r'(<title>\s*|<h2[^>]*>\s*)'+re.escape(old),lambda m:m[1]+localized[f.stem],s)
    s=quest_link.sub(name_link,s)
    s=re.sub(r'(<a [^>]*href="../data/(\d+)\.html"[^>]*>)([^<]+)(</a>)',
             lambda m:m[1]+localized[m[2]]+m[4] if m[2] in localized and m[3].strip() in terms_gu else m[0],s)
    if rel.as_posix() in skill_names:
        name=skill_names[rel.as_posix()]
        old=plain(re.search('<title>(.*?)</title>',s,re.S|re.I)[1]).split('|')[0].strip()
        if old!=name:
            ALIASES[rel.as_posix()]=' '.join([old,ALIASES.get(rel.as_posix(),'')]).strip()
            s=s.replace('>'+old+'<','>'+name+'<')
            s=re.sub(r'(<title>\s*|<h2[^>]*>\s*)'+re.escape(old),lambda m:m[1]+name,s)
    s=skill_link.sub(skill_anchor,s)
    index_rewards(rel.as_posix(),s,rewards)
    title=re.search('<title>(.*?)</title>',s,re.S|re.I)
    if title:
        label=plain(title[1]).split('|')[0].strip()
        if rel.as_posix() not in skill_names and rel.as_posix() in NAMES and label != normalize(NAMES[rel.as_posix()]):
            raise ValueError((rel,label,NAMES[rel.as_posix()]))
        goal=re.search(r'主任务 (.*?) (?:副任务|怪物 )',plain(s)) if '主任务' in s else None
        info=keys.get(f.stem,goal[1][:70] if goal else '')
        if f.stem in quest_names:
            assert goal,rel
        if f.stem in quest_names and f.stem not in keys:
            info=goal_text(info)
            if f.stem=='219313':info='讨伐5头原角龙'
            if f.stem=='219133':info='交纳8个特产紫茸'
        if rel.as_posix() in skill_names:
            assert skill_names[rel.as_posix()]==label,rel
            info='发动技能 · '+'、'.join(effects[label]) if effects[label] else '技能'
        if f.stem in keys:info=target_name(info)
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
for group in route.values():
    for pair in group:pair[1]=target_name(pair[1])
home=(here/'home.html').read_text('utf8').replace('/*VILLAGE*/{}',json.dumps(village,ensure_ascii=False))
from reference import pages
field=pages(root,catalog)
script=(here/'field.js').read_text('utf8').replace('/*FIELD_DATA*/{}',json.dumps(field,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
home=home.replace('/*FIELD_SCRIPT*/',script)
assert not KANA.search(home)
(root/'home.html').write_text(home,encoding='utf8')
(root/'catalog.js').write_text('const catalog='+json.dumps(catalog,ensure_ascii=False)+';\nconst route='+json.dumps(route,ensure_ascii=False)+';','utf8')
print(len(catalog),'indexed;',cells,'reward cells restored')

known={url for url,name,_ in catalog}
assert set(NAMES)<=known
assert all('ida/'+i+'.html' in known for i in quest_names)
assert all(any(u=='data/'+i+'.html' and name==n for u,name,_ in catalog) for i,n in localized.items())
rewards={item:[r for r in entries if r[0] in known] for item,entries in rewards.items() if item in known}
print('rewards',len(rewards),'remaining kana',sum(bool(KANA.search(n)) for u,n,g in catalog))
with (root/'catalog.js').open('a',encoding='utf8') as f:
    for name,obj in [('aliases',ALIASES),('rewards',rewards)]:
        f.write('\nconst '+name+'='+json.dumps(obj,ensure_ascii=False,separators=(',',':'))+';')

assert not any(KANA.search(n) for u,n,g in catalog)
assert len(rewards)>1800
assert any(row[:4]==['ida/229742.html','主',1,100] for row in rewards['ida/227573.html'])
assert all(0 < row[3] <= 100 for entries in rewards.values() for row in entries)
# Keep the lookup small by limiting it to characters appearing in the search index.
alphabet=set(''.join(n+g for _,n,g in catalog))
chars={k:chr(v) if isinstance(v,int) else v for k,v in chars.items()}
mapping={chr(k):v for k,v in chars.items() if v in alphabet and chr(k)!=v}
with (root/'catalog.js').open('a',encoding='utf8') as f:
    f.write('\nconst simplified='+json.dumps(mapping,ensure_ascii=False)+';')

# Keep Room schema, primary keys and skill relations unchanged.
with sqlite3.connect(dest/'mhgu.db') as db:
    for table in ('Equip','SingleSkillEquip'):
        db.execute(f"UPDATE {table} SET name=? WHERE name=?",('女仆Ｘ裙','女仆Ｘス裙'))
    assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    for table, in db.execute("SELECT name FROM sqlite_master WHERE type='table'"):
        for row in db.execute(f'SELECT * FROM "{table}"'):
            assert not any(isinstance(v,str) and KANA.search(v) for v in row),table
db.close()
