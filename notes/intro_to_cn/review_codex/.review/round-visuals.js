function practiceStem(it){
  if (!/^r[CD]\d$/.test(it.id)) return body(it,'stem');
  var lines=it.stem.split('\n');
  function table(header,rows,cls){
    function row(r,c){return '<tr>'+r.map(function(v){return '<'+c+'>'+esc(v)+'</'+c+'>';}).join('')+'</tr>';}
    return '<table class="'+(cls||'')+'">'+(header?'<thead>'+row(header,'th')+'</thead>':'')+'<tbody>'+rows.map(function(r){return row(r,'td');}).join('')+'</tbody></table>';
  }
  function frame(n,art,cap){
    return rich(lines[0])+'<figure class="mixfig">'+art+(cap?'<figcaption>'+esc(cap)+'</figcaption>':'')+'</figure>'+rich(lines.slice(1+n).join('\n'));
  }
  function graph(h,label,fig){
    return '<svg viewBox="0 0 302 '+h+'" role="img" aria-label="'+esc(label)+'">'+fig+'</svg>';
  }
  function label(x,y,t){return '<text x="'+x+'" y="'+y+'" fill="currentColor">'+esc(t)+'</text>';}
  function node(x,y,t){
    return '<circle cx="'+x+'" cy="'+y+'" r="18" stroke="currentColor" fill="var(--surface)" stroke-width="1.7"/>'+label(x,y+5,t);
  }
  function edges(ds){return '<path d="'+ds+'" stroke="var(--accent)" fill="none" stroke-width="2.4" stroke-linecap="round"/>';}
  function values(n){return lines.slice(1,n+1).map(function(row){return row.trim().split(/\s+/);});}
  if(it.id==='rC2'){
    return frame(1,graph(91,lines[1],edges('M25 48H277')+node(25,48,'A')+node(151,48,'R')+node(277,48,'B')+
      label(53,42,'①')+label(121,42,'②')+label(181,42,'③')+label(249,42,'④')+label(87,19,'LAN 1')+label(215,19,'LAN 2')+label(151,85,'A → B')),'');
  }
  if(it.id==='rC4')return frame(4,table(null,values(4),'mix-grid'),'Received block · parity on bottom and right');
  if(it.id==='rC5')return frame(2,table(['Trace','Before','After'],values(2).map(function(v){return [v[1],v[2],v[4]];})),'cwnd in MSS');
  if(it.id==='rC8')return frame(3,table(['Route','Local pref.','AS hops','Cost'],values(3)),'');
  if(it.id==='rD1'){
    return frame(2,graph(174,lines.slice(1,3).join(' '),edges('M62 37H240L151 119ZM62 37V74M240 37V74M151 119V146')+
      node(62,37,'R1')+node(240,37,'R2')+node(151,119,'R3')+label(62,94,'LAN A')+label(240,94,'LAN B')+label(151,165,'LAN C')),'Original topology');
  }
  if(it.id==='rD3')return frame(2,table(['Input','Front','Next'],values(2).map(function(v){return [v[1],v[2],v[3]||'–'];})),'');
  if(it.id==='rD8')return frame(3,table(['Router','In (port, VC)','Out (port, VC)'],lines.slice(1,4).map(function(l){var parts=l.split(/\s{2,}| → /);return parts;})),'');
  return body(it,'stem');
}
