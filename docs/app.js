const $ = s => document.querySelector(s);
let books = [], current = 0, observer;
const saved = (() => { try { return JSON.parse(localStorage.getItem('tiger-reading') || 'null'); } catch { return null; } })();
function remember(page) { try { localStorage.setItem('tiger-reading', JSON.stringify({id: books[current].id, page})); } catch {} }
function openBook(index, page = 1, scroll = true) {
  current = index;
  const book = books[index];
  observer?.disconnect();
  $('#chapter').value = index;
  $('#count').textContent = `${page} / ${book.pages.length} 페이지`;
  document.querySelectorAll('#chapters button').forEach((b, i) => b.setAttribute('aria-current', i === index));
  $('#pages').replaceChildren(...book.pages.map((src, i) => {
    const figure = document.createElement('figure'); figure.id = `page-${i+1}`; figure.dataset.page = i+1;
    const img = document.createElement('img'); img.src = `${src}?v=20261128`; img.alt = `${book.title} 구간, ${i+1}페이지`; img.width = 2064; img.height = 1152; img.loading = i === page-1 ? 'eager' : 'lazy'; img.decoding = 'async';
    const caption = document.createElement('figcaption'); caption.textContent = `${book.title} · ${i+1} / ${book.pages.length}`;
    figure.append(img, caption); return figure;
  }));
  $('#next').hidden = index === books.length-1;
  $('.end p').textContent = index === books.length-1 ? '마지막 구간까지 모두 읽었어요.' : '이 구간을 모두 읽었어요.';
  history.replaceState(null, '', `#${book.id}/${page}`);
  observer = new IntersectionObserver(entries => {
    const visible = entries.filter(e => e.isIntersecting).sort((a,b) => b.intersectionRatio-a.intersectionRatio)[0];
    if (visible) { const p = Number(visible.target.dataset.page); $('#count').textContent = `${p} / ${book.pages.length} 페이지`; remember(p); history.replaceState(null, '', `#${book.id}/${p}`); }
  }, {rootMargin:'-70px 0px -30% 0px', threshold:[0,.25,.5]});
  document.querySelectorAll('figure').forEach(f => observer.observe(f));
  if (scroll) requestAnimationFrame(() => { const target = $(`#page-${page}`); window.scrollTo({top: target.getBoundingClientRect().top + window.scrollY - 76, behavior:'instant'}); });
}
$('#chapter').onchange = e => openBook(Number(e.target.value));
$('#next').onclick = () => openBook(current+1);
$('#top').onclick = () => window.scrollTo({top:0,behavior:'smooth'});
$('#zoom').onclick = () => { const on = document.body.classList.toggle('zoomed'); $('#zoom').setAttribute('aria-pressed', on); $('#zoom').textContent = on ? '기본 크기' : '확대'; };
let readingMode = false;
function syncFullscreen() {
  const active = Boolean(document.fullscreenElement || document.webkitFullscreenElement || readingMode);
  document.body.classList.toggle('reading-mode', active);
  document.querySelectorAll('.fullscreen-toggle').forEach(button => {
    button.textContent = active ? '전체화면 종료' : '전체화면 모드';
    button.setAttribute('aria-pressed', String(active));
  });
}
async function toggleFullscreen() {
  const root = document.documentElement;
  const exit = document.exitFullscreen || document.webkitExitFullscreen;
  const enter = root.requestFullscreen || root.webkitRequestFullscreen;
  if (document.fullscreenElement || document.webkitFullscreenElement) {
    try { await exit.call(document); } catch { /* Keep current native state. */ }
  } else if (readingMode) {
    readingMode = false;
  } else {
    try {
      if (!enter) throw new Error('Fullscreen API unavailable');
      await enter.call(root);
    } catch {
      readingMode = true;
      $('#fullscreen-status').hidden = false;
      $('#fullscreen-status').textContent = '이 브라우저에서는 주소창이 유지되는 읽기 모드로 전환됩니다.';
    }
  }
  syncFullscreen();
  if (!readingMode) $('#fullscreen-status').hidden = true;
}
document.querySelectorAll('.fullscreen-toggle').forEach(button => button.onclick = toggleFullscreen);
document.addEventListener('fullscreenchange', syncFullscreen);
document.addEventListener('webkitfullscreenchange', syncFullscreen);
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && readingMode) { readingMode = false; syncFullscreen(); $('#fullscreen-status').hidden = true; }
});
fetch('library.json').then(r => { if (!r.ok) throw Error(); return r.json(); }).then(data => {
  books = data;
  $('#total').textContent = `${books.length}개 구간 · ${books.reduce((n,b)=>n+b.pages.length,0)}페이지`;
  books.forEach((book,i) => { const opt = new Option(`${book.title} 구간`,i); $('#chapter').add(opt); const button = document.createElement('button'); button.textContent = book.title; button.onclick = () => openBook(i); $('#chapters').append(button); });
  const [id,p] = location.hash.slice(1).split('/'); const index = books.findIndex(b=>b.id===id); const page = index>=0 ? Math.max(1,Math.min(Number(p)||1,books[index].pages.length)) : 1;
  openBook(Math.max(0,index),page,index>=0);
  if (saved && books.some(b=>b.id===saved.id)) { $('#resume').hidden = false; $('#resume').textContent = `이어서 읽기 · ${saved.id} / ${saved.page}p`; $('#resume').onclick = () => {const i=books.findIndex(b=>b.id===saved.id);openBook(i,Math.max(1,Math.min(saved.page,books[i].pages.length)));}; }
}).catch(() => { $('#pages').textContent = '페이지를 불러오지 못했습니다. 새로고침해 주세요.'; });
