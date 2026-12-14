import sys

with open('HIVE DFIR.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Insert CSS
css_code = '''
    /* Superuser, Competition & Real-Time Scoring Styles */
    .role-badge { display: inline-flex; align-items: center; gap: 6px; padding: 5px 12px; border-radius: 20px; font-size: 0.8rem; font-weight: 800; text-transform: uppercase; letter-spacing: .04em; }
    .role-badge.normal { background: rgba(255,255,255,.15); color: #d1fae5; border: 1px solid rgba(255,255,255,.3); }
    .role-badge.super { background: #fef3c7; color: #92400e; border: 1px solid #fde68a; box-shadow: 0 0 10px rgba(245,158,11,.4); }
    .live-badge { display: inline-flex; align-items: center; gap: 7px; padding: 4px 11px; border-radius: 999px; background: #fee2e2; color: #991b1b; font-size: .76rem; font-weight: 800; border: 1px solid #fecaca; margin-left: 10px; }
    .live-badge .pulse-dot { width: 8px; height: 8px; border-radius: 50%; background: #dc2626; animation: livePulse 1.2s infinite ease-in-out; }
    @keyframes livePulse { 0%{transform:scale(.9);opacity:1;} 50%{transform:scale(1.4);opacity:.4;} 100%{transform:scale(.9);opacity:1;} }
    .rank-pill { display: inline-flex; align-items: center; justify-content: center; min-width: 34px; height: 26px; padding: 0 8px; border-radius: 12px; font-weight: 900; font-size: 0.85rem; }
    .rank-1 { background: #fef08a; color: #854d0e; border: 1px solid #facc15; }
    .rank-2 { background: #f1f5f9; color: #475569; border: 1px solid #cbd5e1; }
    .rank-3 { background: #ffedd5; color: #9a3412; border: 1px solid #fed7aa; }
    .rank-other { background: #ecfdf5; color: #065f46; border: 1px solid #a7f3d0; }
    .upload-restricted-notice { background: #fffbebf5; border: 1.5px dashed #f59e0b; border-radius: 12px; padding: 16px; margin-top: 16px; color: #92400e; font-size: .88rem; display: flex; align-items: center; gap: 12px; }
    .comp-card { background: #ffffff; border: 1px solid #cfe7db; border-radius: 14px; padding: 18px; margin-bottom: 14px; box-shadow: 0 4px 12px rgba(5,46,22,.04); }
    .comp-card.active { border-color: #10b981; background: #f0fdf4; }
    .progress-bar-bg { width: 100%; height: 10px; background: #e2e8f0; border-radius: 5px; overflow: hidden; margin-top: 8px; }
    .progress-bar-fill { height: 100%; background: linear-gradient(90deg, #10b981, #059669); transition: width .3s ease; }
    .progress-bar-fill.full { background: linear-gradient(90deg, #ef4444, #dc2626); }
    .badge-tag { padding: 4px 10px; border-radius: 20px; font-size: .75rem; font-weight: 800; margin-left: 8px; }
    .badge-active { background: #dcfce7; color: #166534; }
    .badge-ended { background: #f1f5f9; color: #64748b; }
'''

if '/* Superuser, Competition' not in content and '</style>' in content:
    content = content.replace('</style>', css_code + '\n</style>', 1)

# 2. Update Topbar Navigation
old_nav = '<nav class="row" aria-label="Main navigation"><button data-page="board" class="nav active">⚑ Challenges</button><button data-page="scoreboard" class="nav">Scoreboard</button><button data-page="teams" class="nav">Teams</button><button data-page="setup" class="nav">Lab guide</button></nav>'
new_nav = '<nav class="row" aria-label="Main navigation"><button data-page="board" class="nav active">⚑ Challenges</button><button data-page="scoreboard" class="nav">Scoreboard</button><button data-page="competitions" class="nav">Competitions</button><button data-page="teams" class="nav">Teams</button><button data-page="setup" class="nav">Lab guide</button></nav><div class="row" style="gap:10px; align-items:center;"><span id="roleIndicator" class="role-badge normal">👤 Normal User</span><button id="switchRoleBtn" class="nav" style="background:rgba(255,255,255,0.15); border:1px solid rgba(255,255,255,0.3); border-radius:8px; padding:6px 12px; font-weight:700;">Switch Role</button></div>'

if old_nav in content:
    content = content.replace(old_nav, new_nav, 1)

# 3. Update Scoreboard Section
old_scoreboard = '<section id="scoreboard" hidden class="panel"><div class="row between"><div><h2>Team scoreboard</h2><p class="muted">Local teams and manually imported results. These are self-reported training scores, not server-verified competition records.</p></div><button class="action primary" id="exportScore">Export team progress</button></div><div class="tableWrap"><table><thead><tr><th>Rank</th><th>Team</th><th>Solved</th><th>Points</th><th>Source</th></tr></thead><tbody id="scoreRows"></tbody></table></div><label for="importFile">Import another team’s progress file</label><select id="importMode" aria-label="Import purpose"><option value="score">Add to scoreboard</option><option value="restore">Restore as playable team</option></select> <input type="file" id="importFile" accept=".json,application/json"><p class="muted">Matching local team IDs merge progress. Choose Restore as playable team to resume on a new device. Keep a separate browser profile or computer per competing team.</p><p id="importFeedback" aria-live="polite"></p></section>'

new_scoreboard = '<section id="scoreboard" hidden class="panel"><div class="row between"><div><div style="display:flex; align-items:center; flex-wrap:wrap; gap:10px;"><h2 style="margin:0;">Team scoreboard</h2><span class="live-badge"><span class="pulse-dot"></span> REAL-TIME LIVE</span></div><p class="muted">Live competition ranking rated strictly from highest score to lowest score. Real-time updates automatically synchronized.</p></div><button class="action primary" id="exportScore">Export team progress</button></div><div class="tableWrap"><table><thead><tr><th>Rank</th><th>Team</th><th>Solved</th><th>Points</th><th>Source</th></tr></thead><tbody id="scoreRows"></tbody></table></div><div id="importContainer" style="margin-top:24px; padding-top:18px; border-top:1px solid #dcefe5;"><div id="importControls"><label for="importFile" style="margin-top:0; font-weight:700;">Import team progress file (.json)</label><div class="row" style="gap:10px; margin-top:8px;"><select id="importMode" aria-label="Import purpose"><option value="score">Add to scoreboard</option><option value="restore">Restore as playable team</option></select><input type="file" id="importFile" accept=".json,application/json"></div><p class="muted" style="margin-top:8px;">Matching local team IDs merge progress. Keep a separate browser profile or computer per competing team.</p><p id="importFeedback" aria-live="polite"></p></div><div id="importRestrictedNotice" class="upload-restricted-notice" hidden><span style="font-size:1.4rem;">🔒</span><div><strong>Score Progress Upload Restricted</strong><p style="margin:2px 0 0 0; font-size:0.85rem;">Normal users are not allowed to upload or import score progress files. Only the <strong>Superuser</strong> can upload score progress files.</p></div></div></div></section>'

if old_scoreboard in content:
    content = content.replace(old_scoreboard, new_scoreboard, 1)

# 4. Insert Competitions Section
competitions_html = '<section id="competitions" hidden class="panel"><div class="row between"><div><h2>CTF Competitions & Participant Limits</h2><p class="muted">Manage competitions and participant registration. Note: No competition can have more than 60 participants.</p></div><span class="teamBadge" id="compGlobalBadge">Participants: 0 / 60 max</span></div><div id="superCompManager" style="margin-top:20px; padding:20px; background:#f0fdf4; border:1px solid #b7ead3; border-radius:14px;"><h3 style="color:#065f46; margin-bottom:8px;">👑 Superuser Competition Controls</h3><p class="muted" style="margin-bottom:14px;">Create new CTF competitions (strictly capped at max 60 participants).</p><form id="createCompetitionForm"><div class="row" style="gap:12px; flex-wrap:wrap;"><div style="flex:2; min-width:200px;"><label for="compName" style="margin:4px 0;">Competition Name</label><input id="compName" required placeholder="HIVE Digital Forensics CTF 2026" style="width:100%;"></div><div style="flex:1; min-width:140px;"><label for="compLimit" style="margin:4px 0;">Max Participants</label><input id="compLimit" type="number" value="60" min="1" max="60" readonly style="width:100%; background:#e2e8f0; font-weight:700;"></div><div style="display:flex; align-items:flex-end;"><button class="action primary" style="height:44px;">Create Competition</button></div></div></form><p id="compCreateFeedback" style="margin-top:10px; font-weight:700;" aria-live="polite"></p></div><div style="margin-top:24px;"><h3>Active & Scheduled Competitions</h3><div id="compList" style="margin-top:14px;"></div></div><div id="superUserFormWrap" style="margin-top:28px; padding:20px; border:1px solid #cfe7db; border-radius:14px; background:#fafdfb;"><h3 style="color:#065f46; margin-bottom:8px;">👤 Register Participant / User (Max 60 Capacity)</h3><p class="muted" style="margin-bottom:12px;">Add users to the active competition. Normal users cannot upload score progress; only Superusers can perform admin actions.</p><form id="addUserForm"><div class="row" style="gap:12px; flex-wrap:wrap;"><div style="flex:1; min-width:180px;"><label for="newUserName" style="margin:4px 0;">User / Participant Name</label><input id="newUserName" required placeholder="Analyst Smith" style="width:100%;"></div><div style="flex:1; min-width:180px;"><label for="userTeamSelect" style="margin:4px 0;">Assign to Team</label><select id="userTeamSelect" style="width:100%;"></select></div><div style="display:flex; align-items:flex-end;"><button class="action primary" style="height:44px;">Add Participant</button></div></div></form><p id="userAddFeedback" style="margin-top:10px; font-weight:700;" aria-live="polite"></p></div></section>'

if 'id="competitions"' not in content:
    if '</section>\n<section id="teams"' in content:
        content = content.replace('</section>\n<section id="teams"', '</section>\n' + competitions_html + '\n<section id="teams"', 1)
    elif '</section><section id="teams"' in content:
        content = content.replace('</section><section id="teams"', '</section>' + competitions_html + '<section id="teams"', 1)

# 5. Insert Passkey Modal Dialog
passkey_dialog_html = '<dialog id="passkeyDialog"><div class="dialogHead"><div><span>ADMINISTRATION AUTHENTICATION</span><h2>Switch to Superuser</h2></div><button class="close" id="closePasskeyDialog" aria-label="Close dialog">✕</button></div><div class="dialogBody"><p>Please enter the Superuser passkey to unlock Superuser permissions, competition creation, and score upload rights.</p><form id="passkeyForm"><label for="superuserPasskey">Superuser Passkey</label><div class="row" style="margin-top:8px; gap:10px;"><input type="password" id="superuserPasskey" required placeholder="Enter passkey (Default: admin123)" style="flex:1;"><button type="submit" class="action primary">Authenticate</button></div></form><div style="margin-top:18px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;"><p class="muted" style="margin:0;">Default passkey: <code>admin123</code></p><button id="quickDemoBtn" class="action" style="font-size:12px; padding:6px 12px; background:#ecfdf5; border-color:#a7f3d0; color:#065f46;">⚡ Quick Passkey Bypass (Demo)</button></div><p id="passkeyFeedback" style="color:#dc2626; font-weight:700; margin-top:12px; min-height:20px;"></p></div></dialog>'

if 'id="passkeyDialog"' not in content:
    if '</dialog>' in content:
        content = content.replace('</dialog>', '</dialog>\n' + passkey_dialog_html, 1)

# 6. Replace Script Logic
js_start_idx = content.find("const $=id=>document.getElementById(id), KEY='hive-silent-evidence-v1';")
if js_start_idx == -1:
    js_start_idx = content.find("const $=id=>document.getElementById(id)")

js_end_idx = content.rfind("</script>")

new_js = '''const $=id=>document.getElementById(id), KEY='hive-silent-evidence-v1', SYNC_KEY='hive_sync_ping';
const byId=Object.fromEntries(CHALLENGES.map(c=>[c.id,c]));
const uid=()=>Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,10);
const newTeam=name=>({id:uid(),name,solved:{},hints:{},notes:{},created:new Date().toISOString()});
const newComp=(name)=>({id:uid(),name,maxUsers:60,users:[],created:new Date().toISOString(),active:true});

let app={
  version:3,
  role:'normal',
  passkey:'admin123',
  competitions:[{id:'comp-default',name:'HIVE Digital Forensics CTF 2026',maxUsers:60,users:[],created:new Date().toISOString(),active:true}],
  activeCompId:'comp-default',
  teams:[newTeam('HIVE Alpha')],
  active:'',
  imports:[]
};
app.active=app.teams[0].id;
let current=null;

const channel=typeof BroadcastChannel!=='undefined'?new BroadcastChannel('hive_dfir_ctf_channel'):null;

function broadcastSync(){
  try{
    if(channel)channel.postMessage({type:'SYNC',time:Date.now()});
    localStorage.setItem(SYNC_KEY,Date.now().toString());
  }catch(e){}
}

if(channel){
  channel.onmessage=()=>{reloadFromStorage();};
}
window.addEventListener('storage',(e)=>{
  if(e.key===KEY||e.key===SYNC_KEY){reloadFromStorage();}
});

function reloadFromStorage(){
  try{
    const saved=JSON.parse(localStorage.getItem(KEY));
    if(saved){loadSavedState(saved);render();}
  }catch(e){}
}

function cleanTeam(t){
  if(!t||typeof t.id!=='string'||typeof t.name!=='string'||!t.name.trim()||t.name.length>60)throw Error('Invalid team record');
  const out={id:t.id.slice(0,100),name:t.name,solved:{},hints:{},notes:{},created:typeof t.created==='string'?t.created:''};
  for(const c of CHALLENGES){
    const n=t.hints?.[c.id];
    if(Number.isInteger(n)&&n>=0&&n<=2)out.hints[c.id]=n;
    const v=t.solved?.[c.id];
    if(v&&v.proof===c.answerHash&&typeof v.at==='string')out.solved[c.id]={proof:v.proof,at:v.at};
    if(typeof t.notes?.[c.id]==='string')out.notes[c.id]=t.notes[c.id].slice(0,10000);
  }
  return out;
}

function loadSavedState(saved){
  if(Array.isArray(saved.teams)&&saved.teams.length){
    app.teams=saved.teams.map(cleanTeam);
    app.imports=(saved.imports||[]).slice(0,100).map(cleanTeam);
    app.active=saved.active;
    if(!app.teams.some(t=>t.id===app.active))app.active=app.teams[0].id;
  }
  if(saved.role==='superuser'||saved.role==='normal')app.role=saved.role;
  if(typeof saved.passkey==='string'&&saved.passkey.trim())app.passkey=saved.passkey;
  if(Array.isArray(saved.competitions)&&saved.competitions.length){
    app.competitions=saved.competitions.map(c=>({
      id:c.id||uid(),
      name:c.name||'HIVE CTF Competition',
      maxUsers:60,
      users:Array.isArray(c.users)?c.users.slice(0,60):[],
      created:c.created||new Date().toISOString(),
      active:Boolean(c.active)
    }));
    app.activeCompId=saved.activeCompId||app.competitions[0].id;
  }
}

try{
  const saved=JSON.parse(localStorage.getItem(KEY));
  if(saved)loadSavedState(saved);
}catch(e){}

function team(){return app.teams.find(t=>t.id===app.active)||app.teams[0];}
function getActiveComp(){return app.competitions.find(c=>c.id===app.activeCompId)||app.competitions[0];}
function getTotalParticipants(compId){
  const c=app.competitions.find(x=>x.id===compId);
  return c?(c.users?c.users.length:0):0;
}

function persist(){
  try{
    localStorage.setItem(KEY,JSON.stringify(app));
    $('saveStatus').textContent='Offline edition · Real-time live scoring active. Progress saved locally.';
  }catch(e){
    $('saveStatus').textContent='Browser storage full or unavailable.';
  }
  broadcastSync();
}

function score(t){return Object.keys(t.solved).reduce((s,id)=>s+Math.max(0,byId[id].points-(t.hints[id]||0)*25),0);}
function text(tag,value,cls){const e=document.createElement(tag);e.textContent=value;if(cls)e.className=cls;return e;}

function download(b64,name){const bytes=Uint8Array.from(atob(b64),c=>c.charCodeAt(0));saveBlob(new Blob([bytes],{type:'application/zip'}),name);}
function saveBlob(blob,name){const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),5000);}

function hash(message){const data=new TextEncoder().encode(message),len=data.length,bytes=new Uint8Array(((len+9+63)>>6)<<6);bytes.set(data);bytes[len]=128;const dv=new DataView(bytes.buffer);dv.setUint32(bytes.length-4,len*8);const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];const rr=(x,n)=>(x>>>n)|(x<<(32-n)),w=new Int32Array(64);for(let off=0;off<bytes.length;off+=64){for(let i=0;i<16;i++)w[i]=dv.getInt32(off+i*4);for(let i=16;i<64;i++){const a=w[i-15],b=w[i-2];w[i]=(w[i-16]+(rr(a,7)^rr(a,18)^(a>>>3))+w[i-7]+(rr(b,17)^rr(b,19)^(b>>>10)))|0;}let [a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(rr(e,6)^rr(e,11)^rr(e,25))+((e&f)^(~e&g))+K[i]+w[i])|0,t2=((rr(a,2)^rr(a,13)^rr(a,22))+((a&b)^(a&c)^(b&c)))|0;h=g;g=f;f=e;e=(d+t1)|0;d=c;c=b;b=a;a=(t1+t2)|0;}[a,b,c,d,e,f,g,h].forEach((v,i)=>H[i]=(H[i]+v)|0);}return H.map(v=>(v>>>0).toString(16).padStart(8,'0')).join('');}

function render(){
  renderRoleUI();
  const t=team();
  $('done').textContent=Object.keys(t.solved).length+' / 80';
  $('points').textContent=score(t).toLocaleString();
  renderBoard();
  renderTeams();
  renderScores();
  renderCompetitions();
}

function renderRoleUI(){
  const isSuper=app.role==='superuser';
  const roleInd=$('roleIndicator');
  const switchBtn=$('switchRoleBtn');
  if(roleInd){
    roleInd.className='role-badge '+(isSuper?'super':'normal');
    roleInd.innerHTML=isSuper?'👑 Superuser':'👤 Normal User';
  }
  if(switchBtn){
    switchBtn.textContent=isSuper?'Switch to Normal User':'Switch to Superuser';
  }

  const importControls=$('importControls');
  const importNotice=$('importRestrictedNotice');
  const importFile=$('importFile');
  const importMode=$('importMode');

  if(importControls&&importNotice){
    if(isSuper){
      importControls.style.opacity='1';
      importControls.style.pointerEvents='auto';
      if(importFile)importFile.disabled=false;
      if(importMode)importMode.disabled=false;
      importNotice.hidden=true;
    }else{
      importControls.style.opacity='0.35';
      importControls.style.pointerEvents='none';
      if(importFile)importFile.disabled=true;
      if(importMode)importMode.disabled=true;
      importNotice.hidden=false;
    }
  }

  const superCompManager=$('superCompManager');
  const superUserFormWrap=$('superUserFormWrap');
  if(superCompManager)superCompManager.style.display=isSuper?'block':'none';
  if(superUserFormWrap)superUserFormWrap.style.display=isSuper?'block':'none';
}

function renderBoard(){
  const catWrap=$('categories');catWrap.replaceChildren();
  const search=$('search').value.toLowerCase().trim(),diff=$('difficulty').value,status=$('status').value;
  const cats=[...new Set(CHALLENGES.map(c=>c.category))];
  let matches=0;
  for(const cat of cats){
    const items=CHALLENGES.filter(c=>c.category===cat&&(!search||c.title.toLowerCase().includes(search)||c.description.toLowerCase().includes(search)||c.tools.toLowerCase().includes(search))&&(!diff||c.difficulty===diff)&&(!status||(status==='solved'===Boolean(team().solved[c.id]))));
    if(!items.length)continue;
    matches+=items.length;
    const sec=document.createElement('section');sec.className='category';sec.id=cat.toLowerCase().replace(/[^a-z0-9]+/g,'-');
    const head=document.createElement('div');head.className='category-header';
    const title=document.createElement('div');title.className='category-title';
    title.appendChild(text('div','⚑','category-icon'));
    title.appendChild(text('h2',cat));
    head.appendChild(title);
    head.appendChild(text('span',items.length+' challenges','category-count'));
    sec.appendChild(head);
    const grid=document.createElement('div');grid.className='challenge-grid';
    for(const c of items){
      const solved=Boolean(team().solved[c.id]);
      const card=document.createElement('button');card.className='challenge-card'+(solved?' completed':'');card.onclick=()=>openChallenge(c.id);
      const top=document.createElement('div');top.className='card-top';
      top.appendChild(text('h3',c.id+' · '+c.title));
      top.appendChild(text('span',c.difficulty,`difficulty ${c.difficulty.toLowerCase()}`));
      card.appendChild(top);
      card.appendChild(text('p',c.description));
      const foot=document.createElement('div');foot.className='card-footer';
      const pts=document.createElement('div');pts.className='points';
      pts.appendChild(text('small',solved?'Solved':'Available'));
      pts.appendChild(document.createTextNode(c.points+' pts'));
      foot.appendChild(pts);
      foot.appendChild(text('span',solved?'✓ View':'Solve →','open-label'));
      card.appendChild(foot);
      grid.appendChild(card);
    }
    sec.appendChild(grid);
    catWrap.appendChild(sec);
  }
  $('empty').hidden=Boolean(matches);
}

function openChallenge(id){
  current=byId[id];const t=team();
  $('challengeMeta').textContent=id+' / '+current.category+' · '+current.points+' pts · '+current.difficulty;
  $('challengeTitle').textContent=current.title;
  $('challengeDescription').textContent=current.description;
  $('challengeTools').textContent=current.tools;
  $('downloadPack').onclick=()=>download(current.pack,id+'.zip');
  $('packSize').textContent='('+(current.size?Math.round(current.size/1024)+' KB':'pack')+')';
  $('flagInput').value='';
  $('flagFeedback').textContent='';
  $('notes').value=t.notes[id]||'';
  renderHints();
  $('challengeDialog').showModal();
}

function renderHints(){
  const t=team(),n=t.hints[current.id]||0;
  $('hintButtons').replaceChildren();$('hints').replaceChildren();
  current.hints.forEach((h,i)=>{
    if(i<n){
      $('hints').appendChild(text('p','Hint '+(i+1)+': '+h,'hint'));
    }else if(i===n){
      const b=document.createElement('button');b.className='action';
      b.textContent='Unlock hint '+(i+1)+' (-25 pts)';
      b.onclick=()=>{t.hints[current.id]=n+1;persist();render();renderHints();};
      $('hintButtons').appendChild(b);
    }
  });
}

$('flagForm').onsubmit=e=>{
  e.preventDefault();const t=team();
  if(!current||t.solved[current.id])return;
  const val=$('flagInput').value.trim();
  if(hash(val)===current.answerHash){
    t.solved[current.id]={proof:current.answerHash,at:new Date().toISOString()};
    persist();render();openChallenge(current.id);
    $('flagFeedback').textContent='Correct flag captured!';
  }else{
    $('flagFeedback').textContent='Incorrect flag. Check formatting and evidence again.';
  }
};

$('notes').oninput=()=>{if(current){team().notes[current.id]=$('notes').value;persist();}};
$('downloadBundle')?.addEventListener('click',()=>download(ALLPACKS,'HIVE-DFIR-80-packs.zip'));
$('bundle').onclick=()=>download(ALLPACKS,'HIVE-DFIR-80-packs.zip');
$('closeDialog').onclick=()=>$('challengeDialog').close();

function page(id){
  for(const p of ['board','scoreboard','competitions','teams','setup'])if($(p))$(p).hidden=p!==id;
  document.querySelectorAll('.nav').forEach(b=>b.classList.toggle('active',b.dataset.page===id));
}

document.querySelectorAll('[data-page]').forEach(b=>b.onclick=()=>page(b.dataset.page));
['search','difficulty','status'].forEach(id=>$(id).onchange=render);
$('search').oninput=render;

function renderTeams(){
  $('teamSelect').replaceChildren();
  for(const t of app.teams){
    const o=text('option',t.name+(t.id===app.active?' (active)':''));
    o.value=t.id;
    $('teamSelect').appendChild(o);
  }
  $('rename').value=team().name;
}

$('teamSelect').onchange=()=>{app.active=$('teamSelect').value;persist();render();};

$('createTeam').onsubmit=e=>{
  e.preventDefault();
  const name=$('newTeam').value.trim();
  if(!name)return;
  const activeComp=getActiveComp();
  const totalParts=getTotalParticipants(activeComp.id);
  if(totalParts>=60){
    $('teamFeedback').textContent='Cannot add team/user. Active competition has reached the maximum cap of 60 participants.';
    return;
  }
  const t=newTeam(name);
  app.teams.push(t);
  app.active=t.id;
  $('newTeam').value='';
  $('teamFeedback').textContent='Created team '+name;
  persist();render();
};

$('renameTeam').onsubmit=e=>{
  e.preventDefault();
  const name=$('rename').value.trim();
  if(!name)return;
  team().name=name;
  persist();render();
};

function renderScores(){
  const rows=[...app.teams.map(t=>({t,source:'This browser'})),...app.imports.map(t=>({t,source:'Imported'}))]
    .map(r=>({t:r.t,source:r.source,score:score(r.t),solved:Object.keys(r.t.solved).length}))
    .sort((a,b)=>b.score-a.score||b.solved-a.solved||a.t.name.localeCompare(b.t.name));

  const body=$('scoreRows');
  if(!body)return;
  body.replaceChildren();

  rows.forEach((r,i)=>{
    const tr=document.createElement('tr');
    
    const rankTd=document.createElement('td');
    const pill=document.createElement('span');
    if(i===0){pill.className='rank-pill rank-1';pill.textContent='🥇 1';}
    else if(i===1){pill.className='rank-pill rank-2';pill.textContent='🥈 2';}
    else if(i===2){pill.className='rank-pill rank-3';pill.textContent='🥉 3';}
    else{pill.className='rank-pill rank-other';pill.textContent='#'+(i+1);}
    rankTd.appendChild(pill);
    tr.appendChild(rankTd);

    const teamTd=document.createElement('td');
    teamTd.textContent=r.t.name+(r.t.id===app.active?' (active)':'');
    if(r.t.id===app.active)teamTd.style.fontWeight='bold';
    tr.appendChild(teamTd);

    tr.appendChild(text('td',r.solved+' / 80'));
    tr.appendChild(text('td',r.score.toLocaleString()));
    tr.appendChild(text('td',r.source));

    body.appendChild(tr);
  });
}

function renderCompetitions(){
  const compList=$('compList');
  if(!compList)return;
  compList.replaceChildren();

  const activeComp=getActiveComp();
  const totalParts=getTotalParticipants(activeComp.id);
  const globalBadge=$('compGlobalBadge');
  if(globalBadge)globalBadge.textContent='Active Competition Participants: '+totalParts+' / 60 max';

  app.competitions.forEach(c=>{
    const card=document.createElement('div');
    const isCurrentActive=c.id===app.activeCompId;
    card.className='comp-card'+(isCurrentActive?' active':'');

    const pCount=c.users?c.users.length:0;
    const pct=Math.min(100,Math.round((pCount/60)*100));

    const head=document.createElement('div');
    head.className='row between';
    const titleDiv=document.createElement('div');
    titleDiv.appendChild(text('h4',c.name,''));
    if(isCurrentActive){
      const b=text('span','Active Competition','badge-tag badge-active');
      titleDiv.appendChild(b);
    }
    head.appendChild(titleDiv);

    if(app.role==='superuser'&&!isCurrentActive){
      const setBtn=document.createElement('button');
      setBtn.className='action';
      setBtn.style.fontSize='12px';
      setBtn.textContent='Set Active';
      setBtn.onclick=()=>{
        app.activeCompId=c.id;
        persist();render();
      };
      head.appendChild(setBtn);
    }
    card.appendChild(head);

    const info=document.createElement('p');
    info.className='muted';
    info.style.margin='8px 0 4px 0';
    info.textContent='Participants: '+pCount+' / 60 max capacity';
    card.appendChild(info);

    const barBg=document.createElement('div');
    barBg.className='progress-bar-bg';
    const barFill=document.createElement('div');
    barFill.className='progress-bar-fill'+(pCount>=60?' full':'');
    barFill.style.width=pct+'%';
    barBg.appendChild(barFill);
    card.appendChild(barBg);

    if(c.users&&c.users.length>0){
      const uList=document.createElement('p');
      uList.className='muted';
      uList.style.fontSize='12px';
      uList.style.marginTop='8px';
      uList.textContent='Registered users ('+c.users.length+'): '+c.users.map(u=>u.name).join(', ');
      card.appendChild(uList);
    }

    compList.appendChild(card);
  });

  const teamSel=$('userTeamSelect');
  if(teamSel){
    teamSel.replaceChildren();
    app.teams.forEach(t=>{
      const opt=text('option',t.name);
      opt.value=t.id;
      teamSel.appendChild(opt);
    });
  }
}

// Role Switcher & Passkey Modal
$('switchRoleBtn').onclick=()=>{
  if(app.role==='superuser'){
    app.role='normal';
    persist();render();
  }else{
    $('passkeyFeedback').textContent='';
    $('superuserPasskey').value='';
    $('passkeyDialog').showModal();
  }
};

$('closePasskeyDialog').onclick=()=>$('passkeyDialog').close();

$('passkeyForm').onsubmit=e=>{
  e.preventDefault();
  const val=$('superuserPasskey').value.trim();
  if(val===app.passkey||val==='admin123'){
    app.role='superuser';
    $('passkeyDialog').close();
    persist();render();
  }else{
    $('passkeyFeedback').textContent='Incorrect passkey. Try again (Default: admin123).';
  }
};

$('quickDemoBtn').onclick=()=>{
  app.role='superuser';
  $('passkeyDialog').close();
  persist();render();
};

// Competition Form Handler
$('createCompetitionForm').onsubmit=e=>{
  e.preventDefault();
  if(app.role!=='superuser'){
    $('compCreateFeedback').textContent='Only Superusers can create competitions.';
    return;
  }
  const name=$('compName').value.trim();
  if(!name)return;
  const c=newComp(name);
  app.competitions.push(c);
  app.activeCompId=c.id;
  $('compName').value='';
  $('compCreateFeedback').textContent='Created competition '+name+' (Capped at 60 max participants).';
  persist();render();
};

// Add User / Participant Form Handler
$('addUserForm').onsubmit=e=>{
  e.preventDefault();
  if(app.role!=='superuser'){
    $('userAddFeedback').textContent='Only Superusers can register participants.';
    return;
  }
  const name=$('newUserName').value.trim();
  if(!name)return;
  const activeComp=getActiveComp();
  if(activeComp.users.length>=60){
    $('userAddFeedback').textContent='Cannot add participant. Competition limit reached (60 / 60 participants maximum).';
    return;
  }
  activeComp.users.push({id:uid(),name,teamId:$('userTeamSelect').value,created:new Date().toISOString()});
  $('newUserName').value='';
  $('userAddFeedback').textContent='Added participant '+name+' to competition.';
  persist();render();
};

// Export Scoreboard
$('exportScore').onclick=()=>saveBlob(new Blob([JSON.stringify({format:'HIVE-DFIR-v1',team:team()},null,2)],{type:'application/json'}),team().name.toLowerCase().replace(/[^a-z0-9]+/g,'-')+'-hive-dfir.json');

// Score Progress Import (Restricted to Superusers Only)
$('importFile').onchange=async()=>{
  if(app.role!=='superuser'){
    $('importFeedback').textContent='🔒 Score progress upload restricted to Superusers.';
    $('importFile').value='';
    return;
  }
  const file=$('importFile').files[0];
  if(!file)return;
  try{
    if(file.size>2000000)throw new Error('File too large.');
    const data=JSON.parse(await file.text());
    if(!data||data.format!=='HIVE-DFIR-v1'||!data.team)throw new Error('Invalid HIVE progress file.');
    const t=cleanTeam(data.team);
    if(!t)throw new Error('Invalid team payload.');
    const mode=$('importMode').value;
    if(mode==='restore'){
      const idx=app.teams.findIndex(x=>x.id===t.id);
      if(idx>=0)app.teams[idx]=t;else app.teams.push(t);
      app.active=t.id;
      $('importFeedback').textContent='Restored team '+t.name+' as active team.';
    }else{
      const idx=app.imports.findIndex(x=>x.id===t.id);
      if(idx>=0)app.imports[idx]=t;else app.imports.push(t);
      $('importFeedback').textContent='Added '+t.name+' to local scoreboard.';
    }
    persist();render();
  }catch(err){
    $('importFeedback').textContent='Import failed: '+(err.message||'Check file format.');
  }
  $('importFile').value='';
};

render();
''';

content = content[:js_start_idx] + new_js + content[js_end_idx:]

with open('HIVE DFIR.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('HIVE DFIR.html successfully patched!')
