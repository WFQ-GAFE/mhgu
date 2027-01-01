const field=/*FIELD_DATA*/{};
const excluded=new Set(field.events.map(id=>'ida/'+id+'.html'));
const logbook=read('logbook');
const categories=['怪物与金冠','武器与狩技','勋章','称号','版本差异'];
const logIDs=new Set();
for(const id of Object.keys(field.monsters))for(const side of ['s','l'])logIDs.add(side+id);
for(const [id] of field.medals)logIDs.add('m'+id);
for(const [id] of field.titles)logIDs.add('t'+id);
let group=Number(sessionStorage.section||0),weapon=Number(sessionStorage.weapon||0),onlyLeft=false;
function mark(id,label){
 return '<label class="mark"><input type="checkbox" data-log="'+id+'" '+(logbook[id]?'checked':'')+'>'+label+'</label>';
}
function showField(){
 const term=normalize(q.value);
 const has=s=>normalize(s).includes(term);
 let head='<div class="sections">'+categories.map((c,i)=>'<button data-group="'+i+'" class="'+(i===group?'active':'')+'">'+c+'</button>').join('')+'</div>';
 let rows=[],tip='',extra='';
 if(group===0){
  tip='点怪物名查看任务血量、攻击倍率和肉质。金冠列出资料记录的参考尺寸，不是判定阈值。';
  for(const [id,[en,code,size]] of Object.entries(field.monsters)){
   const path='data/'+id+'.html',n=pages.get(path)[1];
   if(!has(n+en))continue;
   if(onlyLeft&&(!size.length||(logbook['s'+id]&&logbook['l'+id])))continue;
   rows.push('<section><a href="'+path+'"><strong>'+escapeText(n)+'</strong>　›<em>'+escapeText(en)+'</em></a>'+
    (size.length?'<p>基准 '+size[1]+'</p><div class="marks">'+mark('s'+id,'小金 '+size[0])+mark('l'+id,'大金 '+size[2])+'</div>':'<em>未列金冠尺寸</em>')+'</section>');
  }
 }else if(group===1){
  tip='动作值表示物理威力，不是扣血量。加号表示多段，斜线表示不同条件。狩技所需积蓄按普通／SP 列出。';
  extra='<select id="weapons" aria-label="选择武器">'+['通用狩技',...field.motions.map(m=>m[0])].map((n,i)=>'<option value="'+i+'" '+(i===weapon?'selected':'')+'>'+n+'</option>').join('')+'</select>';
  field.arts.forEach((skills,i)=>{
   if(!term&&i!==weapon)return;
   const name=i?field.motions[i-1][0]:'通用狩技';
   if(i){
    const moves=field.motions[i-1][1].filter(([n])=>has(name+n));
    const id=1950+(i<=11?i-1:[12,13,11][i-12]);
    if(moves.length)rows.push('<section><a href="data/'+id+'.html">'+name+' · 操作表 ›</a>'+moves.map(([n,v])=>'<p>'+n+'　<b>'+v+'</b></p>').join('')+'</section>');
   }
   for(const [title,levels,effect] of skills){
    if(!has(name+title+effect))continue;
    rows.push('<section><strong>'+title+'</strong><em>'+name+'</em><p>'+effect+'</p>'+levels.map(([lv,base,sp,mv])=>'<div class="level">'+lv+'　积蓄 '+base+' / '+sp+(mv?'<br><b>动作值 '+mv+'</b>':'')+'</div>').join('')+'</section>');
   }
  });
  extra+='<p><a href="data/1847.html">狩技解锁条件 ›</a></p>';
 }else if(group===4){
  tip='下列 15 项为日版 MHXX 活动，原版 GU 未收录。已从素材推荐中排除。其余配信内容仍以你的游戏版本为准。';
  for(const url of excluded){
   const [,n,g]=pages.get(url);
   if(has(n+g))rows.push('<section><a href="'+url+'">'+escapeText(n)+'</a><em>'+escapeText(g)+'</em></section>');
  }
 }else{
  const medal=group===2,prefix=medal?'m':'t';
  tip='按 MHXX 资料整理，含配信和继承条目。计数仅表示手册中的勾选记录，不代表 GU 全成就。';
  const seen=new Set();
  for(const [id,n,condition] of medal?field.medals:field.titles){
   if(seen.has(id))continue;
   seen.add(id);
   const alt=medal&&id===86;
   const name=alt?'老猎人之证／新猎人之证':n;
   const rule=alt?'存档继承与新建的互斥记录，同一格只记一次。':condition;
   if(!has(id+name+rule)||(onlyLeft&&logbook[prefix+id]))continue;
   rows.push('<div class="record">'+mark(prefix+id,'<strong>'+escapeText(name)+'</strong>　#'+id)+'<em>'+escapeText(rule)+'</em></div>');
  }
 }
 if([0,2,3].includes(group)){
  const prefix=['sl','','m','t'][group];
  const ids=Array.from(logIDs).filter(id=>prefix.includes(id[0])&&(group!==0||field.monsters[id.slice(1)][2].length));
  extra='<div class="counts"><strong id="tracked">'+ids.filter(id=>logbook[id]).length+' / '+ids.length+' 已记录</strong><button id="left">'+(onlyLeft?'显示全部':'只看未完成')+'</button></div>';
 }
 main.innerHTML=head+'<section><p>'+tip+'</p>'+extra+'<em>共 '+rows.length+' 条</em></section>'+
   rows.slice(0,limit).join('')+(rows.length>limit?'<button id="more">继续显示 50 条</button>':'');
}
