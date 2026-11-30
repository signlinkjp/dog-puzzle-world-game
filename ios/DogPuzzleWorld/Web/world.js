'use strict';
const coatLabels={
  'solid-black':['黒','Solid black'],
  'sable-gray':['灰色','Gray'],
  'white-black':['白と黒','White and black'],
  chocolate:['チョコレート','Chocolate'],
  black:['黒褐色','Black and tan'],sesame:['胡麻','Sesame'],cream:['クリーム','Cream'],
  classic:['標準イラスト','Classic']
};
const classicCoats=[['赤','Red'],['赤','Red'],['フォーン','Fawn'],['茶','Brown'],['オレンジ','Orange'],['黒褐色','Black and tan'],['赤と白','Red and white'],['フォーン','Fawn'],['グレーと白','Gray and white'],['ゴールド','Golden'],['黒斑','Black spots'],['トライカラー','Tricolor'],['イエロー','Yellow'],['黒と白','Black and white'],['フォーン','Fawn'],['白','White'],['白と茶','White and brown'],['白','White'],['黒褐色','Black and tan']];
function coatName(stage){
  const label = stage.coat === 'classic' ? classicCoats[stage.dog] : coatLabels[stage.coat];
  return l(label || coatLabels.classic);
}
function pieceInk(stage,i,j){
  if(!stage.ink){
    const cells=new Map(stage.pixels.map(([x,y,pattern])=>[key(x,y),pattern]));
    stage.ink=stage.solution.map(([,points])=>[...points].sort((a,b)=>a[0]-b[0]||a[1]-b[1]).map(([x,y])=>cells.get(key(x,y))));
  }
  return stage.ink[i][j]||stage.ink[i][0];
}
function pieceCoat(stage,i){
  const ink=pieceInk(stage,i,0);
  const counts=new Map();
  for(const symbol of stage.ink[i].join('')) counts.set(symbol,(counts.get(symbol)||0)+1);
  return stage.palette[parseInt([...counts].sort((a,b)=>b[1]-a[1])[0]?.[0]||ink[0],16)];
}
function trayEntries(){
  const filter=game.tray;
  const found=game.pieces.map((p,i)=>[i,p]).filter(([i,p])=>
    (!filter.unused||!p.at)&&(!filter.shape||p.label===filter.shape)&&
    (!filter.color||(!game.stage.challenge&&pieceCoat(game.stage,i)===filter.color)));
  if(filter.sort==='size')found.sort((a,b)=>b[1].cells.length-a[1].cells.length||a[0]-b[0]);
  return found;
}
function makeTrayTools(parent,tray){
  const bar=document.createElement('div');bar.className='traybar';parent.append(bar);
  const swatch=document.createElement('canvas');swatch.id='selection-preview';swatch.width=144;swatch.height=88;
  swatch.setAttribute('role','img');swatch.setAttribute('aria-label',tr('選択中のピース','Selected piece'));
  const summary=document.createElement('strong');summary.id='pieces-left';
  const toggle=button(tr('一覧を広げる','Expand tray'),()=>{
    const expanded=game.tray.expanded=!game.tray.expanded;
    tray.classList.toggle('expanded',expanded);
    toggle.setAttribute('aria-expanded',expanded);
    toggle.textContent=expanded?tr('たたむ','Collapse tray'):tr('一覧を広げる','Expand tray');
    if(scroll)scroll.hidden=!expanded;
  },bar,'secondary');
  toggle.id='tray-expand';toggle.setAttribute('aria-expanded','false');toggle.setAttribute('aria-controls','tray');
  // Explicit up/down controls guarantee the expanded tray scrolls even where a
  // finger lands on a piece (pieces keep touch-action:none so dragging stays exact).
  const scroll=document.createElement('div');scroll.className='trayscroll';scroll.hidden=true;
  const step=direction=>()=>tray.scrollBy({top:direction*tray.clientHeight*.8,behavior:'smooth'});
  const up=button('▲',step(-1),scroll,'flat'),down=button('▼',step(1),scroll,'flat');
  up.setAttribute('aria-label',tr('ピース一覧を上へスクロール','Scroll piece list up'));
  down.setAttribute('aria-label',tr('ピース一覧を下へスクロール','Scroll piece list down'));
  scroll.append(up,down);bar.append(scroll);
  bar.prepend(swatch,summary);
  const filters=document.createElement('details');filters.className='trayfilters';
  filters.innerHTML='<summary>'+tr('ピースを絞り込む','Sort and filter pieces')+'</summary>';
  const fields=document.createElement('div');filters.append(fields);parent.append(filters);
  const options=[
    ['sort',tr('並べ方','Sort'),[['original',tr('初期順','Original')],['size',tr('大きい順','Largest first')]]],
    ['shape',tr('形','Shape'),[['',tr('すべて','All')],...[...new Set(game.pieces.map(p=>p.label))].sort().map(label=>[label,label==='+'?tr('補助','Support'):label])]]
  ];
  if(!game.stage.challenge&&!neutralDifficulty(game.stage)){
    const pigments=[...new Set(game.pieces.map((_,i)=>pieceCoat(game.stage,i)))];
    options.push(['color',tr('毛色','Coat'),[['',tr('すべて','All')],...pigments.map((color,i)=>[color,tr('毛色 ','Coat ')+(i+1)])]]);
    const chips=document.createElement('div');chips.className='chips';
    pigments.forEach((color,i)=>{
      const chip=button(String(i+1),()=>{fields.querySelector('[data-filter=color]').value=color;game.tray.color=color;renderTray();},chips);
      chip.style.setProperty('--pigment',color);
      chip.setAttribute('aria-label',tr('毛色 ','Coat ')+(i+1));
    });
    filters.append(chips);
  }
  for(const [key,label,choices] of options){
    const row=document.createElement('label');row.textContent=label+' ';
    const select=document.createElement('select');select.dataset.filter=key;
    choices.forEach(([value,text])=>select.add(new Option(text,value)));
    select.onchange=()=>{game.tray[key]=select.value;renderTray();};row.append(select);fields.append(row);
  }
  const label=document.createElement('label'),toggleUnused=document.createElement('input');
  toggleUnused.type='checkbox';toggleUnused.checked=true;
  toggleUnused.onchange=()=>{game.tray.unused=toggleUnused.checked;renderTray();};
  label.append(toggleUnused,tr(' 未使用のみ',' Unused only'));fields.append(label);
}
function previewPiece(){
  const canvas=$('selection-preview'), label=$('pieces-left');
  if(!canvas||!label)return;
  label.textContent=tr('残り ','Remaining ')+game.pieces.filter(p=>!p.at).length;
  const ctx=canvas.getContext('2d');ctx.clearRect(0,0,canvas.width,canvas.height);
  const p=game.pieces[game.selected];
  if(!p){ctx.fillStyle='#736280';ctx.font='36px system-ui';ctx.fillText('◆',55,58);return;}
  const w=Math.max(...p.cells.map(c=>c[0]))+1,h=Math.max(...p.cells.map(c=>c[1]))+1;
  const unit=Math.min(120/w,78/h);drawPiece(ctx,p,unit,(144-w*unit)/2,(88-h*unit)/2);
}
function recordSolution(stage,pieces){
  const signature=canonicalSolution(pieces,stage.w,stage.h,stage.dogChallenge?new Set(stage.pixels.map(([x,y])=>key(x,y))):undefined);
  const album=save.solutions[stage.id] ||= [];
  const added=!album.includes(signature);
  if(added)album.push(signature);
  return added;
}
function renderChallenge(){
  header(tr('ペントミノ・チャレンジ','Pentomino Challenge'));
  const intro=document.createElement('p');intro.className='sheet';
  intro.textContent=tr('12種類を1つずつ使って長方形を埋めよう。鏡写しや180度回した同じ解答は1件になります。','Fill each rectangle with one of every piece. Reflections and 180° rotations count as one solution.');
  app.append(intro);
  const list=document.createElement('div');list.className='list';app.append(list);
  for(const [index,stage] of challenges.entries()){
    const count=save.solutions[stage.id]?.length||0;
    const title=stage.dogChallenge?tr('犬型ペントミノ','Dog pentomino')+' · '+name(stage.dog):stage.challenge;
    const actions=document.createElement('div');actions.className='row challenge-row';list.append(actions);
    button(stageTitle(stage)+title+'　'+tr('発見した解答 ','Solutions found ')+count+(stage.id==='pent-6x10'?' / 2339':''),()=>start(stage),actions,'secondary');
    button(tr('解答一覧','Solution album'),()=>show('pent-album',index),actions,'back');
  }
}
function finishAnimation(stage,first,newPose,saved){
  const current=game;
  if(save.settings.motion||matchMedia('(prefers-reduced-motion: reduce)').matches){
    game.completing=0;drawBoard();celebrate(stage,first,newPose,saved);return;
  }
  const board=$('board').parentElement;
  board.classList.add('board-glow');
  const skip=button(tr('演出をスキップ','Skip animation'),finish,board,'skip');
  const photo=portraitImage(stage,'full');
  if(photo){photo.classList.add('reward-reveal');photo.alt='';board.append(photo);}
  const startTime=performance.now();
  let frame=0;
  current.completing=.001;
  function finish(){
    if(game!==current||!current.completing)return;
    cancelAnimationFrame(frame);current.completing=0;board.classList.remove('board-glow');skip.remove();photo?.remove();drawBoard();celebrate(stage,first,newPose,saved);
  }
  function animate(now){
    if(game!==current)return;
    const progress=(now-startTime)/(photo?950:680);
    if(progress>=1){finish();return;}
    current.completing=Math.min(1,Math.max(.001,progress*(photo?1.55:1)));
    if(photo?.naturalWidth)photo.style.opacity=String(Math.max(0,(progress-.58)/.42));
    drawBoard();frame=requestAnimationFrame(animate);
  }
  frame=requestAnimationFrame(animate);
}
function celebrate(stage,first,newPose,saved){
  const dialog=$('celebrate');dialog.replaceChildren();
  dialog.classList.toggle('first-find',first&&!stage.challenge);
  const title=document.createElement('h2');
  title.textContent=stage.dogChallenge?tr('パズル完成！','Puzzle complete!'):stage.challenge?tr('長方形完成！','Rectangle complete!'):first?tr('新しい犬を発見！','New dog discovered!'):newPose?tr('コレクションに追加！','Added to your collection!'):tr('パズル完成！','Puzzle complete!');
  dialog.append(title);
  if((!stage.challenge||stage.dogChallenge)&&!portraitFeature(dialog,stage)){
    const visual=document.createElement('canvas');visual.setAttribute('aria-hidden','true');art(visual,stage);dialog.append(visual);
  }
  const info=document.createElement('p');
  info.textContent=stage.challenge?stage.challenge+' · '+tr('発見した解答 ','Solutions found ')+(save.solutions[stage.id]?.length||0):
    name(stage.dog)+' · '+breeds[stage.dog].flag+' '+l(breeds[stage.dog].country)+' · '+pose(stage.pose)+' · '+coatName(stage);
  if(!saved)info.append(tr('（保存できませんでした）',' (could not save)'));
  dialog.append(info);
  const buttons=document.createElement('div');buttons.className='row';dialog.append(buttons);
  button(tr('結果をシェア','Share result'),()=>shareResult(stage),buttons,'secondary share-result');
  if(!stage.challenge)button(tr('犬図鑑を見る','Open Dog Book'),()=>{dialog.close();show('book-dog',stage.dog);},buttons,'primary');
  button(tr('ステージ選択','Choose a stage'),()=>{dialog.close();show(stage.challenge?'pent':'play-dog',stage.dog??0);},buttons,stage.challenge?'primary':'secondary');
  dialog.showModal();
}
function parkName(id){const value=save.park['name-'+id];return typeof value==='string'&&value.trim()?value.trim().slice(0,28):name(id);}
function renderPark(){
  header(tr('わんこパーク','My Dog Park'));
  const dogs=breeds.map((_,i)=>i).filter(unlocked);
  if(!dogs.length){
    const box=document.createElement('div');box.className='sheet park-empty';
    const info=document.createElement('p');info.textContent=tr('クリアした犬がここに遊びにきます。','Dogs you discover come here to play.');
    box.append(info);app.append(box);
    button(tr('柴犬であそぶ','Play Shiba Inu'),()=>start(stageFor(0,0)),box,'primary');return;
  }
  const parkBar=document.createElement('div');parkBar.className='row park-bar';app.append(parkBar);
  const lawn=document.createElement('div');lawn.className='lawn';app.append(lawn);
  let favoritesOnly=false;
  const favoriteFilter=button(tr('お気に入りのみ','Favorites only'),()=>{
    favoritesOnly=!favoritesOnly;favoriteFilter.setAttribute('aria-pressed',String(favoritesOnly));redraw();
  },parkBar,'secondary');
  favoriteFilter.setAttribute('aria-pressed','false');
  const runTogether=button(tr('一緒に走る','Run together'),()=>{
    for(const tile of lawn.querySelectorAll('.park-dog')){const id=Number(tile.dataset.park);clearPreview(id);state.set(id,2);}
    redraw();
    interaction.textContent=tr('みんなで走ろう！','Let’s run together!');
  },parkBar,'secondary');
  const decorations=[
    ['flower','✿',['花壇','Flower bed'],unlocked(0)],
    ['tree','🌳',['木','Tree'],dogs.length>=2],
    ['bench','▰',['ベンチ','Bench'],dogs.length>=4],
    ['pond','◉',['池','Pond'],Object.values(save.solutions).some(list=>Array.isArray(list)&&list.length)],
    ['house','⌂',['ドッグハウス','Doghouse'],dogs.length>=6],
    ['fence','▤',['フェンス','Fence'],dogs.length>=2],
    ['playset','⛛',['遊具','Play equipment'],dogs.length>=3]
  ];
  const picks=document.createElement('details');picks.className='sheet';app.append(picks);
  const summary=document.createElement('summary');summary.textContent=tr('公園に出す犬を選ぶ','Choose dogs to show');picks.append(summary);
  const interaction=document.createElement('div');interaction.className='sheet park-interaction';interaction.setAttribute('aria-live','polite');app.append(interaction);
  const state=new Map();
  const featuredPose=new Map();
  const posePickers=new Map();
  function clearPreview(id){featuredPose.delete(id);posePickers.get(id).value='';}
  const activities=[[0,['おすわり','Sitting']],[3,['おさんぽ','Walking']],[4,['走る','Run']],[2,['おひるね','Napping']]];
  function redraw(){
    lawn.replaceChildren();
    const shown=dogs.filter(i=>save.park[i]!==false&&(!favoritesOnly||save.park['fav-'+i])).sort((a,b)=>Number(Boolean(save.park['fav-'+b]))-Number(Boolean(save.park['fav-'+a]))).slice(0,8);
    runTogether.disabled=shown.length<2;
    const scenery=document.createElement('div');scenery.className='park-scenery';lawn.append(scenery);
    for(const [id,icon,title,earned] of decorations){
      const position=save.park['decor-'+id]??(id==='flower'?'right':'off');
      if(!earned||!['left','right','center'].includes(position))continue;
      const mark=document.createElement('span');mark.className='park-'+position;mark.title=l(title);mark.setAttribute('aria-label',l(title));mark.textContent=icon;scenery.append(mark);
    }
    for(const i of shown){
      const index=state.get(i)||0;
      const [activityId,action]=activities[index];
      const preview=featuredPose.get(i);
      const poseId=preview??activityId;
      const tile=button('',()=>{
        clearPreview(i);state.set(i,(index+1)%activities.length);redraw();
        const updated=activities[state.get(i)][1];
        interaction.replaceChildren(document.createTextNode(parkName(i)+' · '+l(updated)+' '));
        button(tr('図鑑で見る','View in Dog Book'),()=>show('book-dog',i),interaction,'secondary');
        button(tr('獲得ポーズを鑑賞','View collected poses'),()=>show('collection-dog',i),interaction,'secondary');
        lawn.querySelector('[data-park="'+i+'"]')?.focus({preventScroll:true});
      },lawn,'park-dog park-'+poseId);
      tile.dataset.park=i;
      tile.style.setProperty('--delay',String(i*.35)+'s');
      const canvas=document.createElement('canvas');canvas.setAttribute('aria-hidden','true');
      const caption=document.createElement('span');caption.textContent=(save.park['fav-'+i]?'★ ':'')+parkName(i)+' · '+(preview!==undefined?pose(preview):l(action));
      const available=stages.filter(s=>s.dog===i&&save.clears[s.id]);
      const picked=available.find(s=>s.coat===save.park['coat-'+i])||available[0];
      const display=stageFor(i,poseId);
      const tinted=picked.coat!=='classic'?{...display,imagePalette:display.imagePalette.map(color=>{
        const canonical=stages.find(s=>s.dog===i&&s.pose===picked.pose&&s.coat==='classic');
        const mapped=canonical?.imagePalette.indexOf(color);
        return mapped>=0?(picked.imagePalette[mapped]||color):color;
      })}:display;
      const size=breeds[i].size[1];
      canvas.className=size==='Toy'?'park-small':size==='Large'||size==='Medium to large'?'park-large':'';
      art(canvas,tinted);tile.append(canvas,caption);
    }
    if(!shown.length)lawn.textContent=favoritesOnly?tr('わんこパークからお気に入りを登録できます。','Mark favorites in My Dog Park.'):tr('表示する犬を選んでね。','Choose a dog to show in the park.');
  }
  for(const i of dogs){
    const label=document.createElement('label'), box=document.createElement('input');
    box.type='checkbox';box.checked=save.park[i]!==false;
    box.onchange=()=>{save.park[i]=box.checked;persist();redraw();};
    label.append(name(i),box);picks.append(label);
    const details=document.createElement('div');details.className='pet-controls';picks.append(details);
    const nickname=document.createElement('input');nickname.type='text';nickname.maxLength=28;
    nickname.placeholder=tr('名前をつける','Name your dog');nickname.setAttribute('aria-label',name(i)+' · '+nickname.placeholder);
    nickname.value=typeof save.park['name-'+i]==='string'?save.park['name-'+i]:'';
    nickname.onchange=()=>{save.park['name-'+i]=nickname.value.trim();persist();redraw();};
    const favorite=button('',()=>{save.park['fav-'+i]=!save.park['fav-'+i];writeFavorite();persist();redraw();},details,'secondary');
    function writeFavorite(){const marked=Boolean(save.park['fav-'+i]);favorite.setAttribute('aria-pressed',String(marked));favorite.textContent=(marked?'★ ':'☆ ')+tr('お気に入り','Favorite');}
    writeFavorite();details.prepend(nickname);
    const posePicker=document.createElement('select');
    posePicker.setAttribute('aria-label',name(i)+' '+tr('獲得ポーズを鑑賞','View collected poses'));
    posePicker.add(new Option(tr('いつもの動き','Park activities'),''));
    const collected=new Set(stages.filter(s=>s.dog===i&&save.clears[s.id]).map(s=>s.pose));
    for(const id of collected)posePicker.add(new Option(pose(id),String(id)));
    posePicker.onchange=()=>{if(posePicker.value==='')featuredPose.delete(i);else featuredPose.set(i,Number(posePicker.value));redraw();};
    posePickers.set(i,posePicker);details.append(posePicker);
    const coats=[...new Map(stages.filter(s=>s.dog===i&&save.clears[s.id]).map(s=>[s.coat,coatName(s)]))];
    if(coats.length>1){
      const select=document.createElement('select');select.setAttribute('aria-label',name(i)+' '+tr('毛色','Coat'));
      coats.forEach(([value,title])=>select.add(new Option(title,value)));
      select.value=save.park['coat-'+i]||coats[0][0];
      select.onchange=()=>{save.park['coat-'+i]=select.value;persist();redraw();};details.append(select);
    }
  }
  const decorPanel=document.createElement('details');decorPanel.className='sheet';app.append(decorPanel);
  const decorSummary=document.createElement('summary');decorSummary.textContent=tr('パークの装飾','Park decorations');decorPanel.append(decorSummary);
  for(const [id,icon,title,earned] of decorations){
    const row=document.createElement('label');row.textContent=icon+' '+l(title);
    const select=document.createElement('select');select.setAttribute('aria-label',l(title));
    const values=earned?[['off',tr('しまう','Store away')],['left',tr('左','Left')],['center',tr('中央','Center')],['right',tr('右','Right')]]:[['off',tr('未獲得','Locked')]];
    values.forEach(([value,label])=>select.add(new Option(label,value)));
    select.disabled=!earned;select.value=earned?(save.park['decor-'+id]??(id==='flower'?'right':'off')):'off';
    select.onchange=()=>{save.park['decor-'+id]=select.value;persist();redraw();};row.append(select);decorPanel.append(row);
  }
  interaction.textContent=tr('犬をタップすると動きが変わります。','Tap a dog to change its activity.');
  redraw();
}
function renderTransfer(parent){
  const panel=document.createElement('details');panel.className='sheet';
  const summary=document.createElement('summary');summary.textContent=tr('セーブデータの移行','Move saved progress');panel.append(summary);
  const area=document.createElement('textarea');
  area.rows=4;area.setAttribute('aria-label',tr('セーブデータ（JSON）','Save data (JSON)'));panel.append(area);
  button(tr('データを書き出す','Export data'),()=>{area.value=JSON.stringify(save);area.select();},panel,'secondary');
  button(tr('データを読み込む','Import data'),()=>{
    try{
      const data=JSON.parse(area.value);
      if(!data||!data.clears||typeof data.clears!=='object'||!data.boards||typeof data.boards!=='object')throw Error();
      applyImportedSave(data);
      if(!persist())throw Error();
      settingsStyle();
      note.textContent=tr('進捗を取り込みました。','Progress imported.');
    } catch {note.textContent=tr('セーブデータを読み込めませんでした。','Could not import the save data.');}
  },panel,'secondary');
  if(window.DOG_NATIVE){
    button(tr('ファイルを共有','Share save file'),()=>nativeMessage('share',{json:JSON.stringify(save)}),panel,'secondary');
    button(tr('ファイルから読み込む','Import save file'),()=>nativeMessage('import'),panel,'secondary');
  }
  const note=document.createElement('p');note.setAttribute('role','status');panel.append(note);parent.append(panel);
}
function applyImportedSave(data){
  if(data.park&&typeof data.park==='object'){
    for(let i=0;i<breeds.length;i++){
      for(const key of ['fav-'+i,String(i)])if(typeof data.park[key]==='boolean')save.park[key]=data.park[key];
      for(const key of ['name-'+i,'coat-'+i])if(typeof data.park[key]==='string')save.park[key]=data.park[key].slice(0,28);
    }
    for(const id of ['flower','tree','bench','pond','house','fence','playset']){
      const key='decor-'+id;
      if(['off','left','center','right'].includes(data.park[key]))save.park[key]=data.park[key];
    }
  }
  const settings=data.settings;
  if(settings&&typeof settings==='object'){
    if(Number.isInteger(settings.lang)&&settings.lang>=0&&settings.lang<languageCodes.length)save.settings.lang=settings.lang;
    if(Number.isInteger(settings.size)&&settings.size>=0&&settings.size<=2)save.settings.size=settings.size;
    fixHandlingSettings();
    for(const id of ['motion','sound','music','vibration','hints'])if(typeof settings[id]==='boolean')save.settings[id]=settings[id];
  }
  for(const stage of [...stages,...challenges]){
    if(data.clears[stage.id]===true)save.clears[stage.id]=true;
    const moves=data.records?.[stage.id];
    if(Number.isSafeInteger(moves)&&moves>0){
      save.records ||= {};
      save.records[stage.id]=Math.min(save.records[stage.id]??Infinity,moves);
    }
    if(!save.boards[stage.id]&&data.boards[stage.id]!==undefined){
      const mask=new Set(stage.pixels.map(([x,y])=>key(x,y)));
      const imported=restoreBoard(stage,mask,data.boards[stage.id]);
      if(imported.restored)save.boards[stage.id]=encodeBoard(imported.stage,imported.pieces);
    }
  }
  for(const stage of challenges){
    const matches=Array.isArray(data.solutions?.[stage.id])?data.solutions[stage.id]:[];
    const existing=save.solutions[stage.id]||[];
    save.solutions[stage.id]=[...new Set([...existing,...matches.filter(value=>isCanonicalBoard(value,stage))])];
  }
  for(let i=0;i<breeds.length;i++)if(typeof data.park?.[i]==='boolean')save.park[i]=data.park[i];
}
function isCanonicalBoard(text,stage){
  if(typeof text!=='string'||text.length!==stage.w*stage.h||!/^[.FILNPTUVWXYZ]+$/.test(text))return false;
  const mask=new Set(stage.pixels.map(([x,y])=>key(x,y)));
  if(Array.from(text).some((label,i)=>(label!=='.')!==mask.has(key(i%stage.w,Math.floor(i/stage.w)))))return false;
  const pieces=stage.solution.map(([label,base])=>{
    const points=Array.from(text.matchAll(new RegExp(label,'g')),m=>[m.index%stage.w,Math.floor(m.index/stage.w)]);
    if(points.length!==5)return null;
    const goal=JSON.stringify(normalize(points));
    const shape=normalize(base);
    for(let cells of [shape,flip(shape,false)]){
      for(let i=0;i<4;i++,cells=rotate(cells)){
        if(JSON.stringify(cells)===goal)return {label,cells,at:[Math.min(...points.map(p=>p[0])),Math.min(...points.map(p=>p[1]))]};
      }
    }
    return null;
  });
  return pieces.every(Boolean)&&canonicalSolution(pieces,stage.w,stage.h,stage.dogChallenge?mask:undefined)===text;
}

classicCoats.push(...[["黒褐色", "Black and tan"], ["白と茶", "White and brown"], ["灰色", "Gray"], ["白", "White"], ["白と茶", "White and brown"], ["黒と白", "Black and white"], ["白と茶", "White and brown"], ["白", "White"], ["黒", "Solid black"], ["ゴールド", "Golden"], ["クリーム", "Cream"], ["黒褐色", "Black and tan"], ["黒褐色", "Black and tan"], ["フォーン", "Fawn"], ["トライカラー", "Tricolor"], ["白と茶", "White and brown"], ["フォーン", "Fawn"], ["黒", "Solid black"], ["赤", "Red"], ["フォーン", "Fawn"], ["赤と白", "Red and white"]]);

classicCoats[29] = coatLabels['solid-black'];

// The breed table also supplies quiz distractors for the expanded catalog.
for (let dog = classicCoats.length; dog < window.BREEDS.length; dog++) {
  classicCoats.push(window.BREEDS[dog].coat);
}
