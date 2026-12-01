// 화장실 '있어요/없어요' 투표와 사진 인증
// 데이터는 Firebase 프로젝트 tokyo-toilet 의 Firestore 에 저장한다.
//   places/{pid}                 { y, n, t }          있어요 수, 없어요 수, 마지막 확인 시각
//   places/{pid}/votes/{uid}     { v: 'y'|'n', t }    기기(익명 로그인)마다 한 표
//   places/{pid}/thumbs/{id}     { d, uid, t, rep }   사진 작은 그림, 신고 수 (3 이상이면 숨김)
//   places/{pid}/full/{id}       { d, uid, t }        사진 큰 그림
//   places/{pid}/thumbs/{id}/reports/{uid} { t }      신고 (한 기기에 한 번)
const FB_CONFIG = window.TOILET_FB || null;
const FB_SDK = 'https://www.gstatic.com/firebasejs/10.12.2/';
const HIDE_AT = 3;               // 신고가 이만큼 쌓이면 사진을 숨긴다
const BADGE_MIN = 3;             // 이만큼 눌러야 목록에 표시가 붙는다
const VOTES = {};                // pid -> {y, n, t}
// 관리자가 '실제로 없음'으로 없앤 핀. 오프라인에서도 쓰도록 폰에 저장해 둔다
window.REMOVED = new Set(JSON.parse(localStorage.getItem('toilet.removed') || '[]'));
let fbP = null, fb = null;

const pid = it => 'tcmsg'[it.k] + '_' + it.lat.toFixed(5) + '_' + it.lon.toFixed(5);
function fbLoad() {
  if (!FB_CONFIG) return Promise.reject(new Error('no config'));
  if (fbP) return fbP;
  fbP = (async () => {
    const [a, au, fs] = await Promise.all([import(FB_SDK + 'firebase-app.js'), import(FB_SDK + 'firebase-auth.js'), import(FB_SDK + 'firebase-firestore.js')]);
    const app = a.getApps().length ? a.getApp() : a.initializeApp(FB_CONFIG);
    fb = {au, fs, auth: au.getAuth(app), db: fs.getFirestore(app)};
    return fb;
  })();
  fbP.catch(() => { fbP = null; });
  return fbP;
}
async function fbUser() {
  const f = await fbLoad();
  await f.auth.authStateReady();
  if (!f.auth.currentUser) await f.au.signInAnonymously(f.auth);
  return f.auth.currentUser;
}
const myVotes = JSON.parse(localStorage.getItem('toilet.myv') || '{}');
const hiddenUids = JSON.parse(localStorage.getItem('toilet.hide') || '[]');   // '이 사람 사진 안 보기'
const TOS_KEY = 'toilet.tos.20261201';

// 처음 사진을 올릴 때 한 번 보여주는 규칙
function askTos(then) {
  $('#modalBox').innerHTML = `<h3>${t('tosH')}</h3>
    <p>${t('tosP')}</p>
    <div class="group">
      <div class="li"><div class="sq" style="background:var(--green)"><i class="ti ti-check"></i></div><div>${t('tosOk')}</div></div>
      <div class="li"><div class="sq" style="background:var(--red)"><i class="ti ti-x"></i></div><div>${t('tosNo1')}</div></div>
      <div class="li"><div class="sq" style="background:var(--red)"><i class="ti ti-x"></i></div><div>${t('tosNo2')}</div></div>
    </div>
    <p>${t('tosP2')}<br><a href="terms${LANG === 'ko' ? '' : '.' + LANG}.html" target="_blank" rel="noopener">${t('tosFull')}</a></p>
    <div class="fixbtns"><button class="fb2" id="tosNo">${t('cancel')}</button><button class="fb1" id="tosOk">${t('agreeUpload')}</button></div>`;
  $('#modal').classList.add('show');
  $('#tosNo').onclick = () => $('#modal').classList.remove('show');
  $('#tosOk').onclick = () => { localStorage.setItem(TOS_KEY, '1'); $('#modal').classList.remove('show'); then(); };
}
const tsMs = t => t && t.toMillis ? t.toMillis() : 0;
function ago(ms) {
  if (!ms) return '';
  const m = Math.max(0, Math.round((Date.now() - ms) / 60000));
  if (m < 60) return m <= 1 ? t('justNow') : t('minAgo', {n: m});
  const h = Math.round(m / 60); if (h < 24) return t('hAgo', {n: h});
  const d = Math.round(h / 24); if (d < 31) return t('dAgo', {n: d});
  return t('moAgo', {n: Math.round(d / 30)});
}

// 앱을 열 때 모든 곳의 투표 수를 한 번 받아 온다 (목록 표시용)
async function loadVotes() {
  try {
    const {fs, db} = await fbLoad();
    const [snap, rm, pk] = await Promise.all([fs.getDocs(fs.collection(db, 'places')), fs.getDocs(fs.collection(db, 'removed')), fs.getDocs(fs.collection(db, 'perks')).catch(() => null)]);
    snap.forEach(d => { VOTES[d.id] = d.data(); });
    if (pk) { PERKS = []; pk.forEach(d => { const x = d.data(); if (x.on) PERKS.push(x); });
    localStorage.setItem('toilet.perks', JSON.stringify(PERKS)); }
    const ids = []; rm.forEach(d => ids.push(d.id));
    REMOVED = new Set(ids); localStorage.setItem('toilet.removed', JSON.stringify(ids));
    drawMarkers();
    refresh();
    if (cur && $('#cm')) cmRender(cur);
  } catch (e) { /* 오프라인이면 표시 없이 그대로 */ }
}

// 목록 한 줄 끝에 붙는 표시
function cmBadge(it) {
  const v = VOTES[pid(it)];
  if (!v || v.y + v.n < BADGE_MIN) return '';
  const r = Math.round(v.y / (v.y + v.n) * 100);
  return r >= 50 ? ` · <span class="open"><i class="ti ti-circle-check"></i> ${t('badgeY', {r})}</span>`
                 : ` · <span class="closed"><i class="ti ti-alert-triangle"></i> ${t('badgeN', {r: 100 - r})}</span>`;
}

// 상세 화면 안의 확인 칸 + 사진 칸
function cmRender(it) {
  const box = $('#cm'); if (!box || !FB_CONFIG) return;
  const id = pid(it), v = VOTES[id] || {y: 0, n: 0}, tot = v.y + v.n, mine = myVotes[id];
  const r = tot ? Math.round(v.y / tot * 100) : 0;
  box.innerHTML = `
    <div class="lbl">${t('voteQ')}</div>
    <div class="group mb cmv">
      <div class="vbtns">
        <button class="vb ${mine === 'y' ? 'on y' : ''}" data-v="y"><i class="ti ti-check"></i>${t('yes')}</button>
        <button class="vb ${mine === 'n' ? 'on n' : ''}" data-v="n"><i class="ti ti-x"></i>${t('no')}</button>
      </div>
      ${tot ? `<div class="vbar"><div style="width:${r}%"></div></div>
        <div class="vcnt"><span>${t('cntY', {n: v.y, r})}</span><span>${t('cntN', {n: v.n})}</span></div>
        ${v.t ? `<div class="vlast">${t('lastCheck', {t: ago(tsMs(v.t))})}</div>` : ''}`
      : `<div class="vlast">${t('noVotes')}</div>`}
    </div>
    <div class="lbl">${t('photos')} <span id="phn"></span></div>
    <div class="group cmp"><div class="phs" id="phs">
      <label class="addph"><input type="file" accept="image/*" id="phIn" hidden><i class="ti ti-camera-plus"></i><span>${t('upload')}</span></label>
    </div></div>
    <div class="phnote">${t('phNote')}</div>`;
  box.querySelectorAll('.vb').forEach(b => b.onclick = () => vote(it, b.dataset.v));
  $('#phIn').onchange = e => { const f = e.target.files[0]; e.target.value = ''; if (f) upload(it, f); };
  box.querySelector('.addph').addEventListener('click', e => {
    if (localStorage.getItem(TOS_KEY)) return;          // 이미 동의했으면 바로 사진 고르기
    e.preventDefault(); askTos(() => $('#phIn') && $('#phIn').click());
  });
  loadPhotos(it);
  fixRender(it);
  perkRender(it);
}

// '이 가게에서' 칸: 관리자 페이지에서 적은 행사·쿠폰·보조배터리 안내
//   perks/{id} { b: 가게 종류, ic: 아이콘, ti: 제목, tx: 설명, url, go: 버튼 글자, tag: ''|'제휴'|'광고', on, o: 순서 }
//   b: cvs 모든 편의점 / seven / lawson / family / mart 모든 대형 마트 / donki
let PERKS = JSON.parse(localStorage.getItem('toilet.perks') || '[]');
const PERK_IC = {'ti-discount-2': '#FF3B30', 'ti-ticket': '#FF9500', 'ti-battery-charging': '#34C759', 'ti-gift': '#AF52DE', 'ti-info-circle': '#007AFF'};
const BRAND_OF = [[/세븐일레븐/, 'seven'], [/로손/, 'lawson'], [/패밀리마트/, 'family'], [/돈키호테/, 'donki']];
function perkRender(it) {
  const box = $('#perk'); if (!box) return;
  const bs = it.k === 1 ? ['cvs'] : it.k === 2 ? ['mart'] : [];
  for (const [re, b] of BRAND_OF) if (re.test(it.ko || '')) bs.push(b);
  const list = PERKS.filter(p => bs.includes(p.b) && (p.lang || 'ko') === LANG).sort((x, y) => (x.o || 0) - (y.o || 0));
  if (!list.length) { box.innerHTML = ''; return; }
  const safe = u => /^https:\/\//.test(u || '') ? u : '';
  box.innerHTML = `<div class="lbl">${t('atStore')}</div><div class="group mb perk">${list.map(p => {
    const u = safe(p.url), tag = p.tag ? `<span class="ptag">${esc(p.tag)}</span>` : '';
    const inner = `<div class="sq" style="background:${PERK_IC[p.ic] || '#8E8E93'}"><i class="ti ${PERK_IC[p.ic] ? p.ic : 'ti-info-circle'}"></i></div>
      <div><div class="pt">${esc(p.ti || '')}${tag}</div>${p.tx ? `<div class="ps">${esc(p.tx).replace(/\n/g, '<br>')}</div>` : ''}</div>
      ${u ? `<span class="pgo">${esc(p.go || t('view'))}<i class="ti ti-chevron-right"></i></span>` : ''}`;
    return u ? `<a class="li" href="${esc(u)}" target="_blank" rel="noopener sponsored">${inner}</a>` : `<div class="li">${inner}</div>`;
  }).join('')}</div>`;
}

async function vote(it, v) {
  const id = pid(it);
  if (myVotes[id] === v) { toast(t('already')); return; }
  document.querySelectorAll('.vb').forEach(b => b.disabled = true);
  try {
    const u = await fbUser(), {fs, db} = fb;
    const pref = fs.doc(db, 'places', id), vref = fs.doc(db, 'places', id, 'votes', u.uid);
    const res = await fs.runTransaction(db, async tx => {
      const ps = await tx.get(pref), vs = await tx.get(vref);
      const before = vs.exists() ? vs.data().v : 'x';
      if (before === v) return ps.exists() ? ps.data() : null;
      const y = (ps.exists() ? ps.data().y : 0) + (v === 'y') - (before === 'y');
      const n = (ps.exists() ? ps.data().n : 0) + (v === 'n') - (before === 'n');
      tx.set(pref, {y, n, t: fs.serverTimestamp()});
      tx.set(vref, {v, t: fs.serverTimestamp()});
      return {y, n, t: {toMillis: () => Date.now()}};
    });
    if (res) VOTES[id] = res;
    myVotes[id] = v; localStorage.setItem('toilet.myv', JSON.stringify(myVotes));
    if (window.buzz) buzz();
    toast(v === 'y' ? t('thanksY') : t('thanksN'));
    refresh();
  } catch (e) {
    console.error(e); toast(t('saveFail'));
  }
  if (cur === it) cmRender(it);
}

let phCache = {};
async function loadPhotos(it) {
  const id = pid(it), wrap = $('#phs'); if (!wrap) return;
  try {
    const {fs, db} = await fbLoad();
    const q = fs.query(fs.collection(db, 'places', id, 'thumbs'), fs.orderBy('t', 'desc'), fs.limit(24));
    const snap = await fs.getDocs(q);
    if (cur !== it || !$('#phs')) return;
    const list = []; snap.forEach(d => { const x = d.data(); if ((x.rep || 0) < HIDE_AT && !hiddenUids.includes(x.uid)) list.push({id: d.id, ...x}); });
    phCache[id] = list;
    $('#phn').textContent = list.length ? t('photoCnt', {n: list.length}) : '';
    wrap.querySelectorAll('.ph').forEach(e => e.remove());
    const add = wrap.querySelector('.addph');
    list.forEach((p, i) => {
      const b = document.createElement('button'); b.className = 'ph';
      b.innerHTML = `<img src="${p.d}" alt="${t('photoN', {n: i + 1})}">`;
      b.onclick = () => viewPhoto(it, p);
      wrap.insertBefore(b, add);
    });
  } catch (e) { /* 오프라인 */ }
}

function loadImg(file) {
  return new Promise((ok, no) => { const u = URL.createObjectURL(file), im = new Image(); im.onload = () => { ok(im); URL.revokeObjectURL(u); }; im.onerror = no; im.src = u; });
}
function shrink(im, max, q, limit) {
  const s = Math.min(1, max / Math.max(im.naturalWidth, im.naturalHeight));
  const c = document.createElement('canvas'); c.width = Math.round(im.naturalWidth * s); c.height = Math.round(im.naturalHeight * s);
  c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
  let d = c.toDataURL('image/jpeg', q);
  while (d.length > limit && q > 0.25) { q -= 0.1; d = c.toDataURL('image/jpeg', q); }
  return d;
}
async function upload(it, file) {
  const add = document.querySelector('.addph');
  if (add) { add.classList.add('busy'); add.querySelector('span').textContent = t('uploading'); }
  try {
    const im = await loadImg(file);
    const full = shrink(im, 1280, 0.72, 480000), th = shrink(im, 240, 0.65, 45000);
    const u = await fbUser(), {fs, db} = fb, id = pid(it);
    const tref = fs.doc(fs.collection(db, 'places', id, 'thumbs'));
    const b = fs.writeBatch(db);
    b.set(tref, {d: th, uid: u.uid, t: fs.serverTimestamp(), rep: 0});
    b.set(fs.doc(db, 'places', id, 'full', tref.id), {d: full, uid: u.uid, t: fs.serverTimestamp()});
    await b.commit();
    toast(t('uploaded'));
  } catch (e) {
    console.error(e); toast(t('uploadFail'));
  }
  if (cur === it) cmRender(it);
}

// 사진 크게 보기 + 신고 / 내 사진 지우기
async function viewPhoto(it, p) {
  const v = $('#viewer');
  v.innerHTML = `<img src="${p.d}" alt=""><div class="vtools">
    <button id="vClose"><i class="ti ti-x"></i>${t('close')}</button><button id="vAct"></button><button id="vHide" hidden><i class="ti ti-eye-off"></i>${t('hideUser')}</button></div>`;
  v.classList.add('show');
  $('#vClose').onclick = () => v.classList.remove('show');
  v.onclick = e => { if (e.target === v) v.classList.remove('show'); };
  const act = $('#vAct');
  let me = null;
  try { me = (await fbLoad()).auth.currentUser; } catch (e) {}
  const mine = me && me.uid === p.uid;
  act.innerHTML = mine ? '<i class="ti ti-trash"></i>' + t('del') : '<i class="ti ti-flag"></i>' + t('report');
  if (!mine) {
    const h = $('#vHide'); h.hidden = false;
    h.onclick = () => {
      hiddenUids.push(p.uid); localStorage.setItem('toilet.hide', JSON.stringify(hiddenUids));
      v.classList.remove('show'); toast(t('userHidden'));
      if (cur === it) loadPhotos(it);
    };
  }
  let armed = false;
  act.onclick = async () => {
    if (!armed) { armed = true; act.innerHTML = mine ? t('delAgain') : t('repAgain'); return; }
    act.disabled = true;
    try { mine ? await delPhoto(it, p) : await report(it, p); v.classList.remove('show'); }
    catch (e) { console.error(e); toast(t('actFail')); act.disabled = false; }
  };
  try {   // 큰 그림 받아서 바꿔 끼우기
    const {fs, db} = await fbLoad();
    const s = await fs.getDoc(fs.doc(db, 'places', pid(it), 'full', p.id));
    if (s.exists() && v.classList.contains('show')) v.querySelector('img').src = s.data().d;
  } catch (e) {}
}
async function report(it, p) {
  const u = await fbUser(), {fs, db} = fb, id = pid(it);
  const tref = fs.doc(db, 'places', id, 'thumbs', p.id), rref = fs.doc(db, 'places', id, 'thumbs', p.id, 'reports', u.uid);
  const done = await fs.runTransaction(db, async tx => {
    const r = await tx.get(rref); if (r.exists()) return false;
    const t = await tx.get(tref); if (!t.exists()) return false;
    tx.update(tref, {rep: (t.data().rep || 0) + 1});
    tx.set(rref, {t: fs.serverTimestamp()});
    return true;
  });
  toast(done ? t('reported') : t('alreadyRep'));
  if (cur === it) loadPhotos(it);
}
async function delPhoto(it, p) {
  const {fs, db} = fb, id = pid(it);
  const b = fs.writeBatch(db);
  b.delete(fs.doc(db, 'places', id, 'thumbs', p.id));
  b.delete(fs.doc(db, 'places', id, 'full', p.id));
  await b.commit();
  toast(t('photoDeleted'));
  if (cur === it) loadPhotos(it);
}

// '정보가 틀렸나요?' -> 앱 안에서 바로 알려주기 (관리자 페이지 '수정 요청'에 쌓임)
//   places/{pid}/fixes/{id}  { k: 'none'|'closed'|'place'|'etc', msg, uid, t }
const FIX_KINDS = [['none', t('fixNone')], ['closed', t('fixClosed')], ['place', t('fixPlace')], ['etc', t('fixEtc')]];
function fixRender(it) {
  const box = $('#fix'); if (!box || !FB_CONFIG) return;
  box.innerHTML = `<button class="report" id="fixBtn">${t('fixLink')}</button>`;
  $('#fixBtn').onclick = () => fixForm(it);
}
function fixForm(it) {
  const box = $('#fix');
  box.innerHTML = `
    <div class="lbl">${t('fixQ')}</div>
    <div class="group fixf">
      ${FIX_KINDS.map(([k, t]) => `<label class="fo"><input type="radio" name="fk" value="${k}"><span>${t}</span></label>`).join('')}
      <textarea id="fixMsg" maxlength="200" rows="3" placeholder="${t('fixPh')}"></textarea>
    </div>
    <div class="fixerr" id="fixErr"></div>
    <div class="fixbtns"><button class="fb2" id="fixCancel">${t('cancel')}</button><button class="fb1" id="fixSend">${t('send')}</button></div>`;
  box.querySelectorAll('input[name=fk]').forEach(r => r.onchange = () => { $('#fixErr').textContent = ''; });
  $('#fixCancel').onclick = () => fixRender(it);
  $('#fixSend').onclick = async () => {
    const k = (box.querySelector('input[name=fk]:checked') || {}).value;
    if (!k) { $('#fixErr').textContent = t('fixPick'); return; }
    const msg = $('#fixMsg').value.trim().slice(0, 200);
    $('#fixSend').disabled = true; $('#fixSend').textContent = t('sending');
    try {
      const u = await fbUser(), {fs, db} = fb;
      await fs.addDoc(fs.collection(db, 'places', pid(it), 'fixes'), {k, msg, uid: u.uid, t: fs.serverTimestamp()});
      box.innerHTML = `<div class="fixdone">${t('fixDone')}</div>`;
    } catch (e) {
      console.error(e);
      $('#fixErr').textContent = t('fixFail');
      $('#fixSend').disabled = false; $('#fixSend').textContent = t('send');
    }
  };
  box.scrollIntoView({block: 'nearest', behavior: 'smooth'});
}

if (FB_CONFIG) loadVotes();
