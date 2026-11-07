var cnBooks=CN_BOOKS;
function cnReader(start){
 if(document.querySelector('.cnReader'))return;
 var el=document.createElement('dialog');
 el.className='cnReader';
 el.setAttribute('aria-label','L1 到 L13 講義');
 el.innerHTML='<div class="crGrid"><div class="crTools"><b>逐頁讀講義</b><button class="crClose">關閉 ×</button><select class="crFile" aria-label="選擇範圍"></select><input class="crFind" type="search" placeholder="搜尋主題、英文或縮寫" aria-label="搜尋講義與主題"></div><div class="crSheet"><div class="crPhoto"><img alt="講義投影片"></div><p class="crEmpty" hidden></p></div><aside><div class="crMeta"></div><h2></h2><p class="crIntro"></p><div class="crLinks"><button class="crJump">看圖後練習 →</button><a target="_blank" rel="noopener">開啟 PDF ↗</a></div><small>依 PDF 頁次排列。投影片文字由系統辨識，搜尋可能漏字。從這裡進入練習算用過提示。</small></aside><div class="crMove"><button class="crPrev">← 上頁</button><select class="crPage" aria-label="跳至頁碼"></select><button class="crNext">下頁 →</button><button class="crZoom">放大</button></div></div>';
 var q=function(s){return el.querySelector(s)},file=q('.crFile'),find=q('.crFind'),pg=q('.crPage'),image=q('img'),box=q('.crPhoto'),msg=q('.crEmpty'),results=[],pos=0;
 var initial=start||S.cnPage;
 file.add(new Option('全部 15 份',''));
 cnBooks.forEach(function(b,j){file.add(new Option(b.title+' · '+b.pages.length+' 頁',String(j)))});
 function draw(){
  var r=results[pos];
  pg.value=String(pos);
  q('.crPrev').disabled=pos<=0;q('.crNext').disabled=pos>=results.length-1;
  q('.crZoom').disabled=!r;
  q('aside').hidden=box.hidden=!r;msg.hidden=!!r;
  if(!r){msg.textContent='找不到符合的頁面，試試縮短關鍵字或切換到全部講義。';return}
  var p=r.info,unit=CN[r.b.unit],s=unit.list[p.i];
  q('.crMeta').textContent=r.b.title+'　p.'+r.num+' / '+r.b.pages.length;
  q('h2').textContent=s.head;
  q('.crIntro').textContent=s.intro;
  q('a').href='materials/'+encodeURIComponent(s.file)+'#page='+r.num;
  q('.crJump').onclick=function(){
   var active=V.name==='open'&&V.topic===unit.key&&lessonReady();
   el.close();
   if(active)tourPost({cn:'goto',key:unit.key,at:p.i});
   else{cnStart={key:unit.key,i:p.i,hint:true};if(V.name==='open'){RET=null;go('open',unit.key)}else openExtra(unit.key)}
  };
  image.alt=r.b.title+' 第 '+r.num+' 頁';
  image.onerror=function(){
   if(cnImages===null)cnImages=JSON.parse(document.getElementById('cn-images').textContent);
   if(cnImages[p.z]&&!image.src.startsWith('data:')){image.src='data:image/jpeg;base64,'+cnImages[p.z];return}
   box.hidden=true;msg.hidden=false;msg.textContent='這張投影片需要複習包旁的「原頁」資料夾。可按「開啟 PDF」讀取 materials 裡的原檔，或直接進入課程。';
   q('.crZoom').disabled=true;
  };
  image.src=p.img;box.scrollTop=0;box.scrollLeft=0;
  if(!find.value.trim()){S.cnPage=p.z;save()}
 }
 function filter(keep){
  var terms=find.value.toLowerCase().split(/\s+/).filter(Boolean);
  results=[];pos=0;
  var choices=[];
  cnBooks.forEach(function(b,j){
   if(file.value!==''&&file.value!==String(j))return;
   b.pages.forEach(function(p,k){
    var s=CN[b.unit].list[p.i];
    if(terms.length){
     var txt=[b.title,p.txt,s.head,s.intro].join(' ').toLowerCase();
     if(!terms.every(function(t){return txt.indexOf(t)>=0}))return;
    }
    if(p.z===keep)pos=results.length;
    choices.push('<option value="'+results.length+'">'+esc(b.title)+' p.'+(k+1)+'　'+esc(s.head)+'</option>');
    results.push({b:b,num:k+1,info:p});
   });
  });
  pg.innerHTML=choices.join('');
  pg.disabled=!results.length;
  q('.crTools b').textContent='講義 · '+results.length+' 頁';
  draw();
 }
 function move(n){if(results[pos+n]){pos+=n;draw()}}
 find.oninput=function(){filter()};file.onchange=function(){filter()};
 q('.crClose').onclick=function(){el.close()};
 pg.onchange=function(){pos=+pg.value;draw()};
 q('.crPrev').onclick=function(){move(-1)};q('.crNext').onclick=function(){move(1)};
 q('.crZoom').onclick=function(){this.textContent=box.classList.toggle('enlarge')?'還原':'放大'};
 el.addEventListener('keydown',function(e){
  e.stopPropagation();
  if(e.target.tagName==='INPUT'||e.target.tagName==='SELECT')return;
  if(e.key==='ArrowRight')move(1);if(e.key==='ArrowLeft')move(-1);
 });
 var clear=function(){el.close()};
 window.addEventListener('hashchange',clear);
 el.onclose=function(){el.remove();window.removeEventListener('hashchange',clear)};
 document.body.appendChild(el);filter(initial);el.showModal();
}
