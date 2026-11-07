var CN=CN_INDEX,cnStart=null,cnImages=null;
function cnProgress(u){
 return u.list.reduce(function(n,y){return n+(S.g[y.id]&&S.g[y.id].cnDone?1:0)},0);
}
function cnBanner(){
 var u=CN.find(function(v){return cnProgress(v)<v.list.length})||CN[0];
 var done=CN.slice(0,13).reduce(function(n,v){return n+cnProgress(v)},0);
 var resume=CN.find(function(v){return v.key===S.cnLast&&cnProgress(v)<v.list.length});
 if(resume){u=resume;done=done||1}
 return '<section class="cnHero"><div class="cnArt" aria-hidden="true">CN_ART</div><div class="cnText"><b>L1 – L13　／　計算機網路概論</b><h2>從一個封包開始</h2><p>13 講 · 121 個主題練習 · 7 個互動實驗</p><div class="cnBtns"><button data-act="openx" data-id="'+u.key+'">'+I('play')+(done?'繼續 ':'開始 ')+esc(u.tag)+'</button><button data-act="nav" data-to="extras" data-topic="互動課">課程目錄與原頁 '+I('chevR')+'</button></div></div></section>';
}
function cnIndexView(){
 var h=bar('','')+'<div class="pg-h"><h1>計算機網路概論</h1><p>按講次開始，或展開導讀與步驟直接選題。答完後可連播回看，答錯的題目會收進錯題本。</p></div>';
 h+='<p><button class="cnReadBtn" data-act="cnread">逐頁讀講義 · 搜尋 880 頁 ↗</button></p>';
 var groups=['網路基礎','應用層','傳輸層','網路層','鏈路層與無線網路','網路安全','加強實驗'];
 var titles={0:0,2:1,4:2,7:3,10:4,12:5,13:6};
 h+='<div class="cnTabs">'+groups.map(function(n,i){return '<button data-act="cnscroll" data-cn="'+i+'">'+n+'</button>';}).join('')+'</div>';
 CN.forEach(function(u,j){
  if(titles[j]!=null)h+='<h2 id="unit'+titles[j]+'" class="cnHeading">'+groups[titles[j]]+'</h2>';
  var count=cnProgress(u),x=xById[u.key];
  h+='<article class="cnUnit"><button data-act="openx" data-id="'+u.key+'"><span class="cnNo">'+esc(u.tag)+'</span><span class="cnTitle"><b>'+esc(u.title)+'</b><small>'+esc(u.goal)+'</small></span><span class="cnResult">'+count+' / '+u.list.length+'</span>'+I('chevR')+'</button><details><summary>'+(u.overview?'導讀與步驟':'選擇步驟')+' · '+esc(u.files)+'</summary>';
  if(u.overview)h+='<div class="cnIntro"><strong>本講導讀</strong><p>'+esc(u.overview)+'</p><button class="cnReadBtn" data-act="cnread" data-start="'+u.first+'">從 '+u.tag+' 第一頁讀起 →</button></div>';
  h+=u.list.map(function(s,k){
   var st=S.g[s.id];
   return '<div class="cnStep"><button data-act="cnpart" data-id="'+u.key+'" data-pos="'+k+'"><span class="cnN">'+(st&&st.cnDone?'✓':('0'+(k+1)).slice(-2))+'</span>'+esc(s.head)+'</button><a href="materials/'+encodeURIComponent(s.file)+'#page='+s.p+'" target="_blank" rel="noopener">'+esc(s.span)+' ↗</a></div>'
  }).join('')+'</details></article>';
 });
 return h+'<p class="cnInfo">頁碼依 PDF 顯示順序。按頁碼可開啟同資料夾 materials 內的 PDF。每一步的「講義原圖」可離線查看代表頁。封面、提綱、課務與重複頁併入相關主題。練習、圖解和解說為補充，包含標示免考的主題。課程進度計入訂正，供安排複習。</p>';
}
function cnMessage(d){
 var x=tourLesson(),u=x&&CN.find(function(y){return y.key===x.id});
 if(!u||d.lesson!==u.key||!Number.isInteger(d.i)||!u.list[d.i])return;
 var i=d.i,y=u.list[i],it=byId[y.id];
 if(d.action==='init'){
  var solved=[];u.list.forEach(function(t,j){if(S.g[t.id]&&S.g[t.id].cnDone)solved.push(j)});
  var last=S.cn&&S.cn[u.key],at=cnStart&&cnStart.key===u.key?cnStart.i:(Number.isInteger(last)&&u.list[last]?last:0);
  var hint=cnStart&&cnStart.key===u.key&&cnStart.hint;
  cnStart=null;tourPost({cn:'load',key:u.key,solved:solved,at:at,hint:!!hint});return;
 }
 if(d.action==='cursor'){(S.cn||(S.cn={}))[u.key]=i;S.cnLast=u.key;save();return}
 if(d.action==='page'){
  if(!cnImages)cnImages=JSON.parse(document.getElementById('cn-images').textContent);
  var pic=cnImages[y.img];
  if(pic)tourPost({cn:'image',key:u.key,idx:i,src:'data:image/jpeg;base64,'+pic});return;
 }
 if(d.action==='read'){cnReader(y.img);return}
 if(d.action==='menu'){RET=null;go('extras','互動課');return}
 if(d.action==='next'){
  var next=CN[CN.indexOf(u)+1];
  if(next){RET=null;go('open',next.key)}else go('extras','互動課');return;
 }
 if(d.action!=='answer'||!it||it.lesson!==x.id)return;
 var ok=false,choice=!!it.options,ans=d.ans;
 if(choice){
  if(typeof ans!=='string'||!/^[A-H]{1,8}$/.test(ans))return;
  ok=ans===it.answer;
 }else{
  if(!Array.isArray(ans)||ans.length!==y.expect.length||!ans.every(function(n){return typeof n==='string'&&n.length<=24}))return;
  ok=ans.every(function(val,j){return y.bits?val===y.expect[j]:/^(?:\d+\.?\d*|\.\d+)$/.test(val)&&Number(val)===Number(y.expect[j])});
 }
 var g=ok?(d.hint||d.retry?'半懂':'會'):'不會';
 var t=Date.now();
 var attempt={id:newAid(),t0:t,t1:t,dur:0,text:choice?'':ans.map(function(f,j){return y.fields[j]+' = '+f}).join('\n'),imgs:[],rv:t,via:'互動課',done:true,self:g,hint:!!(d.hint||d.retry)};
 if(choice)attempt.pick=ans;
 var history=S.ans[it.id]||(S.ans[it.id]=[]);
 var pos=openAtt(it.id)?history.length-1:history.length;
 history.splice(pos,0,attempt);
 grade(it.id,g,{cnDone:ok,hint:attempt.hint});
 (S.cn||(S.cn={}))[u.key]=i;
 save();
 var dock=$('.view .cdock .dock-in');if(dock)dock.innerHTML=lessonQBtn(x,true);
}
