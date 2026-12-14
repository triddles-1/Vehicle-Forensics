import re

with open('HIVE DFIR.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. New CSS for Auth Page & Clean Topbar
css_additions = '''
    /* Auth Page & Clean Topbar Styles */
    .auth-overlay { position: fixed; inset: 0; z-index: 9999; background: radial-gradient(circle at top right, rgba(16,185,129,.15), transparent 30rem), #052e16; display: flex; align-items: center; justify-content: center; padding: 20px; color: #ffffff; }
    .auth-card { width: min(480px, 100%); background: #ffffff; color: #10231a; border-radius: 20px; overflow: hidden; box-shadow: 0 25px 70px rgba(0,0,0,.5); border: 1px solid #b7ead3; }
    .auth-header { padding: 26px; background: linear-gradient(100deg, #052e16, #065f46); color: #ffffff; text-align: center; }
    .auth-header h1 { font-size: 1.6rem; letter-spacing: -0.02em; margin-top: 6px; }
    .auth-header p { color: #a7f3d0; font-size: 0.85rem; margin-top: 4px; }
    .auth-tabs { display: flex; background: #ecfdf5; border-bottom: 1px solid #ccebdd; }
    .auth-tab { flex: 1; padding: 14px 10px; text-align: center; font-size: 0.86rem; font-weight: 800; color: #065f46; cursor: pointer; border: 0; background: transparent; transition: background .2s ease, color .2s ease; }
    .auth-tab.active { background: #ffffff; color: #047857; border-bottom: 3px solid #047857; }
    .auth-body { padding: 26px; }
    .auth-form { display: flex; flex-direction: column; gap: 14px; }
    .auth-form label { font-size: 0.84rem; font-weight: 700; color: #065f46; margin-bottom: -6px; }
    .auth-form input, .auth-form select { height: 45px; padding: 0 14px; border: 1px solid #bcdccb; border-radius: 10px; font-size: 0.92rem; outline: none; }
    .auth-form input:focus { border-color: #10b981; box-shadow: 0 0 0 3px rgba(16,185,129,.15); }
    .auth-submit { height: 46px; background: #047857; color: #ffffff; font-weight: 850; border: 0; border-radius: 10px; cursor: pointer; font-size: 0.95rem; margin-top: 6px; transition: background .2s ease; }
    .auth-submit:hover { background: #064e3b; }
    .auth-feedback { font-size: 0.85rem; font-weight: 750; color: #dc2626; min-height: 20px; margin-top: 6px; text-align: center; }
'''

if '/* Auth Page & Clean Topbar Styles */' not in content and '</style>' in content:
    content = content.replace('</style>', css_additions + '\n</style>', 1)

# 2. Update Header Topbar
old_topbar = '<header class="topbar"><div class="nav-container"><a class="brand" href="#"><div class="brand-mark">CTF</div><div class="brand-copy"><span>HIVE CONSULT · DIGITAL FORENSICS CTF</span></div></a><nav class="row" aria-label="Main navigation"><button data-page="board" class="nav active">⚑ Challenges</button><button data-page="scoreboard" class="nav">Scoreboard</button><button data-page="competitions" class="nav">Competitions</button><button data-page="teams" class="nav">Teams</button><button data-page="setup" class="nav">Lab guide</button></nav><div class="row" style="gap:10px; align-items:center;"><span id="roleIndicator" class="role-badge normal">👤 Normal User</span><button id="switchRoleBtn" class="nav" style="background:rgba(255,255,255,0.15); border:1px solid rgba(255,255,255,0.3); border-radius:8px; padding:6px 12px; font-weight:700;">Switch Role</button></div></div></header>'

new_topbar = '<header class="topbar" id="appHeader" hidden><div class="nav-container"><a class="brand" href="#"><div class="brand-mark">CTF</div><div class="brand-copy"><span>HIVE CONSULT · DIGITAL FORENSICS CTF</span></div></a><nav class="row" aria-label="Main navigation"><button data-page="board" class="nav active">⚑ Challenges</button><button data-page="scoreboard" class="nav">Scoreboard</button><button data-page="competitions" class="nav">Competitions</button><button data-page="teams" class="nav">Teams</button><button data-page="setup" class="nav">Lab guide</button></nav><div class="row" style="gap:12px; align-items:center;"><span id="userProfileTag" style="color:#a7f3d0; font-weight:800; font-size:0.9rem;">👤 User</span><button id="logoutBtn" class="nav" style="background:rgba(255,255,255,0.15); border:1px solid rgba(255,255,255,0.3); border-radius:8px; padding:6px 12px; font-weight:700;">Log Out</button></div></div></header>'

if old_topbar in content:
    content = content.replace(old_topbar, new_topbar, 1)

# 3. Add Auth Landing Screen HTML
auth_screen_html = '''<div id="authScreen" class="auth-overlay">
  <div class="auth-card">
    <div class="auth-header">
      <div style="font-weight:900; letter-spacing:0.05em; font-size:0.8rem; text-transform:uppercase; color:#a7f3d0;">HIVE CONSULT · CTF PLATFORM</div>
      <h1>Operation Silent Evidence</h1>
      <p>Sign in or register to join the Digital Forensics CTF</p>
    </div>
    <div class="auth-tabs">
      <button class="auth-tab active" data-authtab="login">Participant Login</button>
      <button class="auth-tab" data-authtab="signup">Register / Join</button>
      <button class="auth-tab" data-authtab="super">Superuser Login</button>
    </div>
    <div class="auth-body">
      <!-- Participant Login Form -->
      <form id="formParticipantLogin" class="auth-form">
        <label for="loginUsername">Username / Participant Name</label>
        <input id="loginUsername" required placeholder="e.g. Analyst_Jane">
        <label for="loginPassword">Password</label>
        <input id="loginPassword" type="password" required placeholder="Enter your password">
        <button type="submit" class="auth-submit">Log In to CTF</button>
      </form>

      <!-- Participant Signup Form -->
      <form id="formParticipantSignup" class="auth-form" hidden>
        <label for="signupUsername">Choose Username</label>
        <input id="signupUsername" required placeholder="e.g. Analyst_Jane">
        <label for="signupPassword">Choose Password</label>
        <input id="signupPassword" type="password" required placeholder="Create a password">
        <label for="signupTeam">Team Name</label>
        <input id="signupTeam" required placeholder="e.g. HIVE Alpha">
        <p class="muted" style="font-size:0.78rem; margin:0;">Note: CTF competitions allow a maximum capacity of 60 participants.</p>
        <button type="submit" class="auth-submit">Register & Join CTF</button>
      </form>

      <!-- Superuser Login Form -->
      <form id="formSuperuserLogin" class="auth-form" hidden>
        <label for="superUsername">Superuser Admin Account</label>
        <input id="superUsername" required value="admin" placeholder="admin">
        <label for="superPassword">Superuser Passkey</label>
        <input id="superPassword" type="password" required placeholder="Default passkey: admin123">
        <button type="submit" class="auth-submit" style="background:#92400e;">Log In as Superuser</button>
      </form>

      <p id="authFeedback" class="auth-feedback" aria-live="polite"></p>
    </div>
  </div>
</div>'''

if '<main class="page">' in content and 'id="authScreen"' not in content:
    content = content.replace('<main class="page">', auth_screen_html + '\n<main class="page" id="mainPage" hidden>', 1)

# 4. Replace JS Logic
js_start_idx = content.find("const $=id=>document.getElementById(id)")
js_end_idx = content.rfind("</script>")

new_js = '''const $=id=>document.getElementById(id), KEY='hive-silent-evidence-v1', API_BASE='http://127.0.0.1:8888/api';
const byId=Object.fromEntries(CHALLENGES.map(c=>[c.id,c]));
const uid=()=>Date.now().toString(36)+'-'+Math.random().toString(36).slice(2,10);
const newTeam=name=>({id:uid(),name,solved:{},hints:{},notes:{},created:new Date().toISOString()});

let session=null; // { id, username, role, team_id, team_name }
let dbScores=[];
let current=null;
let localTeam=newTeam('HIVE Alpha');

try{
  const savedSess=localStorage.getItem('hive_session');
  if(savedSess)session=JSON.parse(savedSess);
}catch(e){}

// SSE Event Stream for Database Real-time Sync
let sseSource=null;
function initSSE(){
  if(sseSource)return;
  try{
    sseSource=new EventSource(API_BASE+'/stream');
    sseSource.onmessage=()=>{
      fetchScoresFromDB();
    };
  }catch(e){}
}
initSSE();

async function fetchScoresFromDB(){
  try{
    const res=await fetch(API_BASE+'/scores');
    if(res.ok){
      const data=await res.json();
      if(Array.isArray(data.scores)){
        dbScores=data.scores;
        renderScores();
      }
    }
  }catch(e){}
}
fetchScoresFromDB();
setInterval(fetchScoresFromDB, 5000);

function text(tag,value,cls){const e=document.createElement(tag);e.textContent=value;if(cls)e.className=cls;return e;}

function download(b64,name){const bytes=Uint8Array.from(atob(b64),c=>c.charCodeAt(0));saveBlob(new Blob([bytes],{type:'application/zip'}),name);}
function saveBlob(blob,name){const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),5000);}

function hash(message){const data=new TextEncoder().encode(message),len=data.length,bytes=new Uint8Array(((len+9+63)>>6)<<6);bytes.set(data);bytes[len]=128;const dv=new DataView(bytes.buffer);dv.setUint32(bytes.length-4,len*8);const H=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19],K=[0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];const rr=(x,n)=>(x>>>n)|(x<<(32-n)),w=new Int32Array(64);for(let off=0;off<bytes.length;off+=64){for(let i=0;i<16;i++)w[i]=dv.getInt32(off+i*4);for(let i=16;i<64;i++){const a=w[i-15],b=w[i-2];w[i]=(w[i-16]+(rr(a,7)^rr(a,18)^(a>>>3))+w[i-7]+(rr(b,17)^rr(b,19)^(b>>>10)))|0;}let [a,b,c,d,e,f,g,h]=H;for(let i=0;i<64;i++){const t1=(h+(rr(e,6)^rr(e,11)^rr(e,25))+((e&f)^(~e&g))+K[i]+w[i])|0,t2=((rr(a,2)^rr(a,13)^rr(a,22))+((a&b)^(a&c)^(b&c)))|0;h=g;g=f;f=e;e=(d+t1)|0;d=c;c=b;b=a;a=(t1+t2)|0;}[a,b,c,d,e,f,g,h].forEach((v,i)=>H[i]=(H[i]+v)|0);}return H.map(v=>(v>>>0).toString(16).padStart(8,'0')).join('');}

// Auth Tab Switcher
document.querySelectorAll('.auth-tab').forEach(btn=>{
  btn.onclick=()=>{
    document.querySelectorAll('.auth-tab').forEach(b=>b.classList.remove('active'));
    btn.classList.add('active');
    const target=btn.dataset.authtab;
    $('formParticipantLogin').hidden=target!=='login';
    $('formParticipantSignup').hidden=target!=='signup';
    $('formSuperuserLogin').hidden=target!=='super';
    $('authFeedback').textContent='';
  };
});

// Auth Handlers
$('formParticipantLogin').onsubmit=async e=>{
  e.preventDefault();
  const u=$('loginUsername').value.trim(), p=$('loginPassword').value.trim();
  try{
    const res=await fetch(API_BASE+'/auth/login',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({username:u, password:p})
    });
    const data=await res.json();
    if(res.ok&&data.user){
      setSession(data.user);
    }else{
      $('authFeedback').textContent=data.error||'Invalid credentials.';
    }
  }catch(err){
    // Standalone fallback
    setSession({id:uid(), username:u, role:'normal', team_id:'team-alpha', team_name:'HIVE Alpha'});
  }
};

$('formParticipantSignup').onsubmit=async e=>{
  e.preventDefault();
  const u=$('signupUsername').value.trim(), p=$('signupPassword').value.trim(), t=$('signupTeam').value.trim();
  try{
    const res=await fetch(API_BASE+'/auth/signup',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({username:u, password:p, team_name:t})
    });
    const data=await res.json();
    if(res.ok&&data.user){
      setSession(data.user);
    }else{
      $('authFeedback').textContent=data.error||'Signup failed.';
    }
  }catch(err){
    setSession({id:uid(), username:u, role:'normal', team_id:'team-alpha', team_name:t||'HIVE Alpha'});
  }
};

$('formSuperuserLogin').onsubmit=async e=>{
  e.preventDefault();
  const u=$('superUsername').value.trim(), p=$('superPassword').value.trim();
  try{
    const res=await fetch(API_BASE+'/auth/login',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({username:u, password:p})
    });
    const data=await res.json();
    if(res.ok&&data.user){
      setSession(data.user);
    }else{
      $('authFeedback').textContent=data.error||'Superuser login failed.';
    }
  }catch(err){
    if(p==='admin123'||p==='admin'){
      setSession({id:'usr-super', username:u||'admin', role:'superuser', team_id:'team-admin', team_name:'Admin Core'});
    }else{
      $('authFeedback').textContent='Incorrect passkey. Default is admin123.';
    }
  }
};

function setSession(uData){
  session=uData;
  try{localStorage.setItem('hive_session', JSON.stringify(session));}catch(e){}
  renderAppState();
}

$('logoutBtn').onclick=()=>{
  session=null;
  try{localStorage.removeItem('hive_session');}catch(e){}
  renderAppState();
};

function renderAppState(){
  if(!session){
    $('authScreen').hidden=false;
    $('appHeader').hidden=true;
    $('mainPage').hidden=true;
  }else{
    $('authScreen').hidden=true;
    $('appHeader').hidden=false;
    $('mainPage').hidden=false;
    
    const profileTag=$('userProfileTag');
    if(profileTag){
      profileTag.textContent=(session.role==='superuser'?'👑 ':'👤 ')+session.username+(session.team_name?' ('+session.team_name+')':'');
    }
    renderRolePermissions();
    render();
  }
}

function renderRolePermissions(){
  const isSuper=session?.role==='superuser';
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

function score(t){return Object.keys(t.solved).reduce((s,id)=>s+Math.max(0,byId[id].points-(t.hints[id]||0)*25),0);}

function render(){
  $('done').textContent=Object.keys(localTeam.solved).length+' / 80';
  $('points').textContent=score(localTeam).toLocaleString();
  renderBoard();
  renderTeams();
  renderScores();
  renderCompetitions();
}

function renderBoard(){
  const catWrap=$('categories');catWrap.replaceChildren();
  const search=$('search').value.toLowerCase().trim(),diff=$('difficulty').value,status=$('status').value;
  const cats=[...new Set(CHALLENGES.map(c=>c.category))];
  let matches=0;
  for(const cat of cats){
    const items=CHALLENGES.filter(c=>c.category===cat&&(!search||c.title.toLowerCase().includes(search)||c.description.toLowerCase().includes(search)||c.tools.toLowerCase().includes(search))&&(!diff||c.difficulty===diff)&&(!status||(status==='solved'===Boolean(localTeam.solved[c.id]))));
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
      const solved=Boolean(localTeam.solved[c.id]);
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
  current=byId[id];
  $('challengeMeta').textContent=id+' / '+current.category+' · '+current.points+' pts · '+current.difficulty;
  $('challengeTitle').textContent=current.title;
  $('challengeDescription').textContent=current.description;
  $('challengeTools').textContent=current.tools;
  $('downloadPack').onclick=()=>download(current.pack,id+'.zip');
  $('packSize').textContent='('+(current.size?Math.round(current.size/1024)+' KB':'pack')+')';
  $('flagInput').value='';
  $('flagFeedback').textContent='';
  $('notes').value=localTeam.notes[id]||'';
  renderHints();
  $('challengeDialog').showModal();
}

function renderHints(){
  const n=localTeam.hints[current.id]||0;
  $('hintButtons').replaceChildren();$('hints').replaceChildren();
  current.hints.forEach((h,i)=>{
    if(i<n){
      $('hints').appendChild(text('p','Hint '+(i+1)+': '+h,'hint'));
    }else if(i===n){
      const b=document.createElement('button');b.className='action';
      b.textContent='Unlock hint '+(i+1)+' (-25 pts)';
      b.onclick=async ()=>{
        localTeam.hints[current.id]=n+1;
        try{
          await fetch(API_BASE+'/hint',{
            method:'POST',
            headers:{'Content-Type':'application/json'},
            body:JSON.stringify({team_id:session?.team_id||'team-alpha', challenge_id:current.id, count:n+1})
          });
        }catch(e){}
        render();renderHints();fetchScoresFromDB();
      };
      $('hintButtons').appendChild(b);
    }
  });
}

$('flagForm').onsubmit=async e=>{
  e.preventDefault();
  if(!current||localTeam.solved[current.id])return;
  const val=$('flagInput').value.trim();
  if(hash(val)===current.answerHash){
    localTeam.solved[current.id]={proof:current.answerHash,at:new Date().toISOString()};
    try{
      await fetch(API_BASE+'/solve',{
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({team_id:session?.team_id||'team-alpha', challenge_id:current.id, points:current.points})
      });
    }catch(e){}
    render();openChallenge(current.id);
    $('flagFeedback').textContent='Correct flag captured!';
    fetchScoresFromDB();
  }else{
    $('flagFeedback').textContent='Incorrect flag. Check formatting and evidence again.';
  }
};

$('notes').oninput=()=>{if(current){localTeam.notes[current.id]=$('notes').value;}};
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
  const teamSel=$('teamSelect');
  if(!teamSel)return;
  teamSel.replaceChildren();
  const o=text('option',session?.team_name||'HIVE Alpha');
  o.value='active';
  teamSel.appendChild(o);
}

function renderScores(){
  const body=$('scoreRows');
  if(!body)return;
  body.replaceChildren();

  const rows=[...dbScores];
  rows.sort((a,b)=>b.score-a.score||b.solved-a.solved||a.name.localeCompare(b.name));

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
    const isUserTeam=r.id===(session?.team_id);
    teamTd.textContent=r.name+(isUserTeam?' (Your Team)':'');
    if(isUserTeam)teamTd.style.fontWeight='bold';
    tr.appendChild(teamTd);

    tr.appendChild(text('td',r.solved+' / 80'));
    tr.appendChild(text('td',r.score.toLocaleString()));
    tr.appendChild(text('td',r.source||'Database Server'));

    body.appendChild(tr);
  });
}

async function renderCompetitions(){
  const compList=$('compList');
  if(!compList)return;
  compList.replaceChildren();

  try{
    const res=await fetch(API_BASE+'/competitions');
    if(res.ok){
      const data=await res.json();
      (data.competitions||[]).forEach(c=>{
        const card=document.createElement('div');
        card.className='comp-card active';
        card.appendChild(text('h4',c.name,''));
        card.appendChild(text('p','Max Capacity: 60 Participants','muted'));
        compList.appendChild(card);
      });
    }
  }catch(e){}
}

// Score Import (Restricted to Superusers Only)
$('importFile').onchange=async()=>{
  if(session?.role!=='superuser'){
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

    const res=await fetch(API_BASE+'/import',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({role:session.role, team:data.team})
    });
    const resData=await res.json();
    if(res.ok){
      $('importFeedback').textContent='Imported team '+data.team.name+' into database scoreboard.';
      fetchScoresFromDB();
    }else{
      $('importFeedback').textContent=resData.error||'Import failed.';
    }
  }catch(err){
    $('importFeedback').textContent='Import failed: '+(err.message||'Check file format.');
  }
  $('importFile').value='';
};

renderAppState();
'''

content = content[:js_start_idx] + new_js + content[js_end_idx:]

with open('HIVE DFIR.html', 'w', encoding='utf-8') as f:
    f.write(content)

print('HIVE DFIR.html updated with Login/Signup landing page and Database API integration!')
