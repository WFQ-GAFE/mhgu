"""Generate offline monster and quest views from versioned numerical tables."""
import html
import json
import re
from pathlib import Path
from collections import defaultdict

here = Path(__file__).parent
def load(name):
    return json.loads((here / (name + '.json')).read_text('utf8'))

mon = load('mon')
events = set(load('events'))
arts = load('arts')
motions = []
for line in (here/'motions.txt').read_text('utf8').splitlines():
    name,*values=line.split('|')
    motions.append([name,[v.rsplit(' ',1) for v in values]])
assert len(motions)==14 and len(arts)==15 and len(events)==15
by_quest = defaultdict(list)
for mid,(_,_,_,entries) in mon.items():
    for q,*stats in entries:
        by_quest[q].append((mid,stats))
css = """<style>
.gu34{background:#f3f7f4;color:#193f38;margin:12px 0;padding:12px;border-left:4px solid #24766b;text-align:left;line-height:1.6;font-size:14px}
.gu34 a{color:#165f5d;text-decoration:underline}.gu34 summary{cursor:pointer;font-weight:bold;padding:6px 0}
.gu34 small{display:block;color:#535c55;font-size:12px}.gu34 p{margin:4px 0}.gu34 .entry{padding:7px 0;border-top:1px solid #cddbd5}
.gu34.warn{border-color:#af511b;background:#fff1db;color:#75360f}
td.phys34,td.elem34{font-weight:bold!important;color:#562610!important;background:#ffdda1!important}
td.elem34{color:#104745!important;background:#a9e9dd!important}
</style>"""
heat="""<script>
(function(){
 for(const table of document.querySelectorAll('table')){
  const h=Array.from(table.rows).find(r=>r.cells.length>=9&&r.cells[0].textContent.trim()==='部位'&&r.cells[4].textContent.trim()==='火');
  if(!h)continue;
  const note=document.createElement('div');note.className='gu34';
  note.innerHTML='<b>肉质速读</b>　<span style="background:#ffdda1">物理 ≥45</span>　<span style="background:#a9e9dd">属性 ≥20</span><small>数值越高越有效。颜色按第一组数值标注，括号内的状态请另看。</small>';
  table.parentNode.insertBefore(note,table);
  for(const row of Array.from(table.rows).slice(h.rowIndex+1)){
   if(row.cells.length<9)continue;
   for(let i=1;i<=8;i++){
    const td=row.cells[i],v=parseInt(td.textContent.trim(),10);
    if(v>=(i<=3?45:20))td.classList.add(i<=3?'phys34':'elem34')
   }
  }
 }
})();
</script>"""
def status(values):
    lo,hi,atk,defense=values
    if not atk:return f'旧版参考血量 {lo:,}　防御率 {defense}%（攻击倍率未核对）'
    hp=f'{lo:,}' if lo==hi else f'{lo:,}～{hi:,}'
    return f'血量 {hp}　攻击 ×{atk[1:]}　防御率 {defense}%'
def card(s,content,alert=False):
    box=css+'<div class="gu34'+(' warn' if alert else '')+'">'+content+'</div>'
    return re.sub(r'</h2>',lambda m:m[0]+box,s,count=1)
def pages(root,catalog):
    names={url:html.escape(name) for url,name,_ in catalog}
    def link(path):return f'<a href="../{path}">{names[path]}</a>'
    def patch(path,markup,alert=False,paint=False):
        file=root/path
        s=card(file.read_text('utf8'),markup,alert)
        assert 'class="gu34' in s,path
        if paint:s=s.replace('</body>',heat+'</body>')
        file.write_text(s,encoding='utf8')
    for q,rows in by_quest.items():
        if q in events:continue
        body='<b>出场数据</b><small>含可能乱入的个体。防御率越低，猎人造成的伤害越少。</small>'
        for mid,v in rows:
            body+='<div class="entry">'+link('data/'+mid+'.html')+'<br>'+status(v)+'</div>'
        patch('ida/'+q+'.html',body+'<small>数值按资料匹配，具体个体以游戏为准。</small>')
    for q in events:
        patch('ida/'+q+'.html','<b>仅限日版 MHXX</b><p>原版 GU 未收录这项活动。以下内容仅供对照，不要把它当作 GU 的素材来源。</p>',True)
    for mid,(eng,code,size,entries) in mon.items():
        body='<b>'+html.escape(eng)+'</b>'
        if size:body+='<p>小金 '+size[0]+'　基准 '+size[1]+'　大金 '+size[2]+'</p><small>参考记录尺寸，并非金冠判定分界线。</small>'
        relevant=[(q,v) for q,*v in entries if q not in events]
        if relevant:
            body+=f'<details><summary>任务血量与倍率 · {len(relevant)} 条</summary>'
            for q,v in relevant:
                body+='<div class="entry">'+link('ida/'+q+'.html')+'<br>'+status(v)+'</div>'
            body+='</details>'
        patch('data/'+mid+'.html',body,paint=True)
    for i,(name,moves) in enumerate(motions):
        number=1950+(i if i<11 else [12,13,11][i-11])
        body='<details open><summary>'+name+' · 常用动作值</summary>'
        body+=''.join(f'<p>{n}　<b>{v}</b></p>' for n,v in moves)
        body+='<small>物理动作值，不是实际伤害。多段按全部命中列出，风格与状态可能改变数值。</small></details>'
        patch('data/'+str(number)+'.html',body)
    return dict(monsters={k:v[:3] for k,v in mon.items()},events=sorted(events),titles=load('titles'),medals=load('medals'),arts=arts,motions=motions)
