"""Community names and quest reward index for the offline guide."""
import csv
import html
import re
from collections import defaultdict
from pathlib import Path

KANA = re.compile('[ぁ-んァ-ヺ]')
RANK = re.compile(r'^(?:村|集|上位|下位|配信|委托|G)★[0-9]?')
ALIASES = {}
NAMES = {}
by_kana = defaultdict(dict)
with Path(__file__).with_name('review.csv').open(encoding='utf-8-sig', newline='') as f:
    for url, old, _, new in list(csv.reader(f))[1:]:
        assert new and not KANA.search(new), (url, new)
        ALIASES[url] = old
        NAMES[url] = new
        for a,b in zip(RANK.sub('',old).split(' ～ '), RANK.sub('',new).split(' ～ ')):
            if a != b:
                by_kana[KANA.search(a)[0]][a] = html.escape(b)
for c, entries in by_kana.items():
    by_kana[c] = sorted(entries.items(),key=lambda pair: -len(pair[0]))

def replace_names(match):
    text = match[0]
    candidates = [pair for c in set(KANA.findall(text)) for pair in by_kana.get(c,())
                  if pair[0] in text]
    for old,new in sorted(candidates,key=lambda pair: -len(pair[0])):
        text = text.replace(old,new)
    return text

def localize(s):
    if not KANA.search(s):
        return s
    return re.sub(r'[^<>\n]+',replace_names,s)

def text(s):
    return ' '.join(html.unescape(re.sub('<[^>]*>',' ',s)).split())

def index_rewards(page, markup, index):
    if '主任务报酬' not in markup:
        return
    condition = re.search(r'前置任务\s*</div>\s*<div[^>]*>(.*?)</div>', markup,re.S)
    unlock = text(condition[1]) if condition else ''
    sections = re.split(r'(主任务报酬|副任务报酬)</span>',markup)
    for kind,block in zip(sections[1::2],sections[2::2]):
        block = block.split('</td>',1)[0]
        group=re.search(r'\[(\d+)段目\]',block)
        slot=int(group[1]) if group else None
        for line in re.split(r'<br\s*/?>',block):
            item = re.search(r'href="../(ida/\d+\.html)">([^<]+)</a>',line)
            chance = re.search(r'(\d{1,3})\s*%',text(line))
            if not item or not chance:
                continue
            qty = re.search(r'[x×]\s*(\d+)',item[2])
            entry = [page,kind[0],int(qty[1]) if qty else 1,int(chance[1]),unlock,slot]
            if entry not in index[item[1]]:
                index[item[1]].append(entry)
