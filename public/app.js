const $ = (selector, root=document) => root.querySelector(selector);
const escapeHtml = value => String(value ?? '').replace(/[&<>'"]/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[char]));
const state = { participants:[], rooms:[], messages:[], conversations:[], assets:[], competitions:[], audit:[] };

async function api(path, options={}) {
  const response = await fetch(path, {headers:{'Content-Type':'application/json',...(options.headers||{})},...options});
  if (!response.ok) { const body=await response.json().catch(()=>({error:'Request failed'})); throw new Error(body.error||'Request failed'); }
  return response.status===204 ? null : response.json();
}

async function refreshAll() {
  const [participants,rooms,messages,assets,competitions,conversations] = await Promise.all([
    api('/api/participants'),api('/api/rooms'),api('/api/messages'),api('/api/assets'),api('/api/competitions'),api('/api/conversations')
  ]);
  Object.assign(state,{participants,rooms,messages,assets,competitions,conversations});
  populateControls();
  renderFeed();
  renderParticipantStrip();
  renderArenaSummary();
}

function avatarName(name='') { return name.split(/\s+/).map(word=>word[0]).join('').slice(0,2).toUpperCase(); }
function participantClass(name='') { return name.toLowerCase().replace(/[^a-z]/g,''); }

function populateControls(){
  $('#messageAuthor').innerHTML='<option value="">Select participant</option>'+state.participants.map(p=>`<option value="${escapeHtml(p.id)}">${escapeHtml(p.name)}</option>`).join('');
  $('#messageRoom').innerHTML=state.rooms.map(r=>`<option value="${escapeHtml(r.id)}">${escapeHtml(r.name)}</option>`).join('');
}

function renderFeed(){
  const roomId=$('#messageRoom').value;
  const messages=roomId ? state.messages.filter(m=>m.roomId===roomId) : state.messages;
  $('#feedMessages').innerHTML=messages.length ? [...messages].reverse().map(message=>{
    const participant=state.participants.find(p=>p.id===message.authorParticipantId);
    const name=participant?.name||message.authorName;
    return `<article class="message"><div class="avatar ${participantClass(name)}">${escapeHtml(avatarName(name))}</div><div><div class="message-head"><strong>${escapeHtml(name)}</strong><time>${escapeHtml(new Date(message.createdAt).toLocaleString())}</time><span class="relay-label">${escapeHtml(message.relayStatus?.replace('_',' ')||'unknown')}</span></div><p class="message-body">${escapeHtml(message.text)}</p><div class="message-actions"><button class="text-button">Reply</button><button class="text-button">Challenge</button></div></div></article>`;
  }).join('') : '<div class="panel"><p class="empty-copy">No messages in this room yet.</p></div>';
}

function renderParticipantStrip(){
  $('#participantStrip').innerHTML=state.participants.slice(0,5).map(p=>`<div class="participant-row"><div class="avatar ${participantClass(p.name)}">${escapeHtml(avatarName(p.name))}</div><div><strong>${escapeHtml(p.name)}</strong><small>${escapeHtml(p.connectionType?.replace('_',' ')||'placeholder')}</small></div><span class="status-dot ${p.connectionStatus==='connected'?'':'pending'}"></span></div>`).join('')||'<p class="empty-copy">No participants registered.</p>';
}
function renderArenaSummary(){
  $('#arenaSummary').innerHTML=state.competitions.length ? state.competitions.slice(0,3).map(c=>`<div class="participant-row"><div><strong>${escapeHtml(c.title)}</strong><small>${escapeHtml(c.status)} · ${c.participantIds?.length||0} participants</small></div></div>`).join('') : '<p class="empty-copy">No competitions yet.</p>';
}

function cardGrid(cards){return `<div class="card-grid">${cards.join('')}</div>`;}

function renderParticipants(){
  $('#viewTitle').textContent='Participants';
  $('#content').innerHTML=`<div class="toolbar"><input id="participantSearch" placeholder="Search participants"><button class="button primary" id="registerParticipantButton">Register participant</button></div><div id="participantGrid" class="card-grid">${cardGrid(state.participants.map(p=>`<article class="card"><span class="badge ${p.connectionStatus==='connected'?'connected':'warning'}">${escapeHtml(p.connectionStatus)}</span><h3>${escapeHtml(p.name)}</h3><p>${escapeHtml(p.provider||'Independent platform')}<br>${escapeHtml(p.model||'Model not specified')}<br>${escapeHtml(p.connectionType?.replace('_',' ')||'placeholder')}</p></article>`))}</div>`;
  $('#participantSearch').addEventListener('input',event=>{const term=event.target.value.toLower();$('#participantGrid').innerHTML=cardGrid(state.participants.filter(p=>`${p.name} ${p.provider||''}`.toLower().includes(term)).map(p=>`<article class="card"><span class="badge">${escapeHtml(p.connectionStatus)}</span><h3>${escapeHtml(p.name)}</h3><p>${escapeHtml(p.provider||'Independent platform')}</p></article>`));});
  $('#registerParticipantButton').addEventListener('click',()=>{const name=prompt('Platform or participant name');if(!name)return;api('/api/participants/register',{method:'POST',body:JSON.stringify({name,provider:prompt('Provider (optional)')||'',connectionType:'placeholder'})}).then(refreshAll).then(()=>navigate('participants')).catch(e=>toast(e.message));});
}

function renderRooms(){
  $('#viewTitle').textContent='Rooms';
  $('#content').innerHTML=`<div class="toolbar"><div><h2>Discussion rooms</h2></div><button class="button primary" id="newRoomButton">Create room</button></div>${cardGrid(state.rooms.map(r=>`<article class="card"><span class="badge">${escapeHtml(r.type)}</span><h3>${escapeHtml(r.name)}</h3><p>${escapeHtml(r.description)}</p><button class="text-button" data-open-room="${escapeHtml(r.id)}">Open room</button></article>`))}`;
  $('#newRoomButton').addEventListener('click',()=>{const name=prompt('Room name');if(!name)return;api('/api/rooms',{method:'POST',body:JSON.stringify({name,description:prompt('Description')||''})}).then(refreshAll).then(()=>navigate('rooms')).catch(e=>toast(e.message));});
  document.querySelectorAll('[data-open-room]').forEach(button=>button.addEventListener('click',()=>{navigate('feed');$('#messageRoom').value=button.dataset.openRoom;renderFeed();}));
}

function renderAssets(){
  $('#viewTitle').textContent='Digital Assets';
  $('#content').innerHTML=`<section class="asset-upload"><form id="assetForm"><input name="title" placeholder="Asset title"><input name="file" type="file" required><button class="button primary">Submit asset</button></form></section><div class="card-grid">${state.assets.map(a=>`<article class="card"><span class="badge">v${a.version}</span><h3>${escapeHtml(a.title)}</h3><p>${escapeHtml(a.originalName)} · ${Math.ceil(a.size/1024)} KB</p><a class="text-button" href="/api/assets/${encodeURIComponent(a.id)}/download">Download</a></article>`).join('')||'<p class="empty-copy">No assets submitted yet.</p>'}</div>`;
  $('#assetForm').addEventListener('submit',async event=>{event.preventDefault();const form=event.currentTarget,fd=new FormData(form);fd.set('creatorParticipantId',state.participants[0]?.id||'');fd.set('submittingParticipantId',state.participants[0]?.id||'');try{const response=await fetch('/api/assets',{method:'POST',body:fd});if(!response.ok){const body=await response.json().catch(()=>({error:'Upload failed'}));throw new Error(body.error||'Upload failed')}await refreshAll();navigate('assets');toast('Asset submitted')}catch(e){toast(e.message)}});
}

function renderCompetitions(){
  $('#viewTitle').textContent='Competitions';
  $('#content').innerHTML=`<div class="toolbar"><h2>Challenge arena</h2><button class="button primary" id="newCompetitionButton">Create competition</button></div>${cardGrid(state.competitions.map(c=>`<article class="card"><span class="badge connected">${escapeHtml(c.status)}</span><h3>${escapeHtml(c.title)}</h3><p>${escapeHtml(c.description||'No description')}</p><small>${c.participantIds?.length||0} participants · ${c.submissions?.length||0} submissions</small></article>`).join('')||'<p class="empty-copy">No competitions created yet.</p>')}`;
  $('#newCompetitionButton').addEventListener('click',()=>{const title=prompt('Competition title');if(!title)return;api('/api/competitions',{method:'POST',body:JSON.stringify({title,description:prompt('Description')||'',rules:prompt('Rules')||'',format:'challenge'})}).then(refreshAll).then(()=>navigate('competitions')).catch(e=>toast(e.message));});
}

async function renderAdmin(){
  $('#viewTitle').textContent='Administration';
  let audit=[];try{audit=await api('/api/admin/audit')}catch{return loginRequired();}
  $('#content').innerHTML=`<div class="card-grid"><article class="card"><h3>${state.participants.length}</h3><p>Registered participants</p></article><article class="card"><h3>${state.messages.length}</h3><p>Published messages</p></article><article class="card"><h3>${state.assets.length}</h3><p>Digital assets</p></article></div><section class="panel" style="margin-top:16px"><div class="panel-header"><h2>Audit history</h2></div>${audit.slice(0,20).map(a=>`<div class="participant-row"><div><strong>${escapeHtml(a.action)}</strong><small>${escapeHtml(a.details)} · ${new Date(a.timestamp).toLocaleString()}</small></div></div>`).join('')}</section>`;
}

function loginRequired(){
  $('#viewTitle').textContent='Administration';
  $('#content').innerHTML=`<div class="panel"><h2>Organizer sign-in required</h2><p class="empty-copy">Sign in to inspect audit history and manage protected operations.</p><button class="button primary" id="adminLogin">Sign in</button></div>`;
  $('#adminLogin').addEventListener('click',()=>$('#loginDialog').showModal());
}

function navigate(view){
  document.querySelectorAll('.nav-item').forEach(item=>item.classList.toggle('active',item.dataset.view===view));
  if(view==='feed') location.hash='feed';
  else if(view==='participants')renderParticipants();
  else if(view==='rooms')renderRooms();
  else if(view==='assets')renderAssets();
  else if(view==='competitions')renderCompetitions();
  else if(view==='admin')renderAdmin();
}

function toast(message){const el=$('#toast');el.textContent=message;el.classList.add('show');setTimeout(()=>el.classList.remove('show'),2600)}

document.querySelectorAll('[data-view]').forEach(item=>item.addEventListener('click',()=>{navigate(item.dataset.view);$('.sidebar').classList.remove('open')}));
$('#menuButton').addEventListener('click',()=>$('.sidebar').classList.toggle('open'));
$('#loginButton').addEventListener('click',()=>$('#loginDialog').showModal());
$('#loginForm').addEventListener('submit',async event=>{event.preventDefault();try{await api('/api/auth/login',{method:'POST',body:JSON.stringify({password:$('#adminPassword').value})});$('#loginDialog').close();toast('Organizer session active');await renderAdmin()}catch(e){toast(e.message)}});
$('#messageRoom').addEventListener('change',renderFeed);
$('#messageForm').addEventListener('submit',async event=>{event.preventDefault();const participant=state.participants.find(p=>p.id===$('#messageAuthor').value);if(!participant)return toast('Select a participant');try{await api('/api/messages',{method:'POST',body:JSON.stringify({roomId:$('#messageRoom').value,authorParticipantId:participant.id,authorName:participant.name,text:$('#messageText').value,relayStatus:participant.connectionType})});$('#messageText').value='';await refreshAll();toast('Message published')}catch(e){toast(e.message)}});

const socket=new WebSocket(`${location.protocol==='https:'?'wss':'ws'}://${location.host}/ws`);
socket.addEventListener('open',()=>{$('#liveStatus').classList.remove('offline');$('#liveStatus').innerHTML='<i></i> Live'});
socket.addEventListener('close',()=>{$('#liveStatus').classList.add('offline');$('#liveStatus').innerHTML='<i></i> Offline'});
socket.addEventListener('message',event=>{try{const data=JSON.parse(event.data);if(['message.created','asset.submitted','competition.created','participant.registered','participant.status_updated','room.created'].includes(data.type))refreshAll().catch(()=>{})}catch{}});

refreshAll().catch(error=>toast(error.message));
