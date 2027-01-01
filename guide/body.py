"""Translate visible text after page-name normalization. Do not touch links or control IDs."""
from pathlib import Path
import html
import json
import re
from localize import KANA

TRANSLATIONS = json.loads(Path(__file__).with_name('body.json').read_text('utf8'))
JP = str.maketrans(dict(zip(
    '値価圧増軽抜総猟払収焼満読辺沢拠縄効訳氷円険営関単両竜装児発砲巻狭覚妃仮険戸鉄続涙戦闘弾薬属変闇巣撃対斉銭歯桜歩歴体砕穂姫黒塩広斎専鱗亜',
    '值价压增轻拔总猎扫收烧满读边泽据绳效译冰圆险营关单两龙装儿发炮卷狭觉妃假险户铁续泪战斗弹药属变暗巢击对齐钱齿樱步历体碎穗姬黑盐广斋专鳞亚',
    strict=True)))
FIXES = {
    '稀有度度':'稀有度', '防御力力':'防御力', '冰属性属性':'冰属性',
    '回复药グレート':'回复药G','鬼鲛鲨':'鬼鲛','狩人的魂':'猎人之魂',
    '猎人们们':'猎人们','天慧龙':'天彗龙','剥取取':'剥取',
    '女仆Ｘス裙':'女仆Ｘ裙','集★6的关键任务完成至少两个':'完成至少两个集会所★6关键任务',
    '集★6的狞猛化任务完成至少两个':'完成至少两个集会所★6狞猛化任务',
}
FIX = re.compile('|'.join(map(re.escape,FIXES)))
TOKENS = re.compile(r'<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>|<[^>]*>|[^<]+',re.I|re.S)
META = re.compile(r'(<meta\b[^>]*?content=")[^"]*[ぁ-んァ-ヺ][^"]*(".*?>)',re.I)
def normalize(s):
    return FIX.sub(lambda m:FIXES[m[0]],s.translate(JP))

def translate_page(s,label,path):
    def render(m):
        part=m[0]
        if part.startswith('<'):
            if part.startswith('<!--') and KANA.search(part):
                return ''  # Obsolete advertising slots in upstream HTML.
            if part[:5].lower()=='<meta' and KANA.search(part):
                return META.sub(lambda t:t[1]+html.escape(label+' · MHGU 中文攻略')+t[2],part)
            return part
        if part.isspace():
            return part
        if KANA.search(part):
            key=' '.join(html.unescape(part).split())
            try:
                value=TRANSLATIONS[key]
            except KeyError:
                raise ValueError(f'Untranslated text in {path}: {key}')
            if not value or KANA.search(value):
                raise ValueError(f'Invalid translation in {path}: {key}')
            start=len(part)-len(part.lstrip())
            part=part[:start]+html.escape(value,quote=False)+part[len(part.rstrip()):]
        return normalize(part)
    result = TOKENS.sub(render,s)
    if KANA.search(result):
        raise ValueError(f'Untranslated HTML in {path}')
    return result
