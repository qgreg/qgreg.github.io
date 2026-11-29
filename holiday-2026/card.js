'use strict';

const preview = new URLSearchParams(location.search).get('preview') !== '0';
const key = 'holiday-post-2026.';
const status = document.querySelector('#status');
let noticeTimer;

function notify(message) {
  clearTimeout(noticeTimer);
  status.textContent = message;
  noticeTimer = setTimeout(() => { status.textContent = ''; }, 6000);
}

function recall(name) {
  try { return localStorage.getItem(key + name); } catch { return null; }
}

function remember(name, value) {
  try { localStorage.setItem(key + name, value); return true; } catch { return false; }
}

const root = document.documentElement;
const motion = matchMedia('(prefers-reduced-motion: reduce)');
const album = document.querySelector('.prints');
const mix = document.querySelector('.mix');
const pieces = [...document.querySelectorAll('.letter,.postcard,.prints')];
const toggleMotion = document.querySelector('#toggle-motion');
const reelControl = document.querySelector('#reel-control');
const replayPhotos = document.querySelector('#replay-photos');
let reelsOn = !motion.matches;

function renderReels() {
  mix.classList.toggle('reels-on', reelsOn);
  reelControl.textContent = reelsOn ? 'Pause reels' : 'Spin reels';
}
function pausePage(paused) {
  root.classList.toggle('motion-paused', paused);
  toggleMotion.textContent = paused ? 'Play animation' : 'Pause animation';
  album.classList.remove('manual-replay');
  reelsOn = !paused;
  renderReels();
}
function visible(element) {
  const rect = element.getBoundingClientRect();
  return rect.top < innerHeight && rect.bottom > 0;
}
function replayPieces(items) {
  for (const item of items) item.classList.remove('arrived');
  // Force a fresh CSS timeline before the same animation is attached again.
  root.getBoundingClientRect();
  for (const item of items) item.classList.add('arrived');
}
function canAnimate() {
  return !motion.matches || root.classList.contains('motion-requested');
}
function beginPage() {
  root.classList.add('motion-requested');
  pausePage(false);
  pieces.filter(visible).forEach(piece => piece.classList.add('arrived'));
}

pausePage(motion.matches);
document.querySelector('.postcard-tools').hidden = false;
reelControl.hidden = replayPhotos.hidden = false;
replayPhotos.addEventListener('click', () => {
  album.classList.add('manual-replay');
  replayPieces([album]);
});
reelControl.addEventListener('click', () => {
  reelsOn = !reelsOn;
  renderReels();
});
toggleMotion.addEventListener('click', () => {
  if (root.classList.contains('motion-paused')) beginPage();
  else pausePage(true);
});
document.querySelector('#replay').addEventListener('click', () => {
  beginPage();
  replayPieces(pieces.filter(visible));
});
motion.addEventListener('change', () => {
  root.classList.remove('motion-requested');
  pieces.forEach(piece => piece.classList.remove('arrived'));
  pausePage(motion.matches);
  if (canAnimate()) replayPieces(pieces.filter(visible));
});

mix.classList.add('reels-touched');
if ('IntersectionObserver' in window) {
  const watch = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.target === mix) {
        mix.classList.toggle('in-view', entry.isIntersecting);
      } else if (entry.isIntersecting && canAnimate()) {
        entry.target.classList.add('arrived');
      }
    }
  }, { threshold: .25 });
  [...pieces, mix].forEach(piece => watch.observe(piece));
} else {
  mix.classList.add('in-view');
  if (canAnimate()) pieces.forEach(piece => piece.classList.add('arrived'));
}

const picker = document.querySelector('#picker');
let selectedPrint;

function updateAlbumNote() {
  const note = document.querySelector('#photo-note');
  const samples = document.querySelectorAll('.print:not([data-custom])').length;
  note.hidden = !preview && samples === 0;
  if (preview) {
    note.textContent = 'Tap a print to try a family photo on this device.';
  } else {
    note.textContent = samples === 4 ? 'Sample photos for this edition.' : 'Some prints are sample photos.';
  }
}

function displayPhoto(print, url) {
  const img = print.querySelector('img');
  img.alt = print.querySelector('.person').textContent;
  print.dataset.custom = 'true';
  img.src = url;
  updateAlbumNote();
}

document.querySelectorAll('button.print').forEach(button => {
  let print = button;
  if (!preview) {
    print = document.createElement('figure');
    print.className = 'print';
    print.dataset.person = button.dataset.person;
    print.append(...button.childNodes);
    button.replaceWith(print);
  }
  const img = print.querySelector('img');
  const fallback = img.src;
  const sampleAlt = img.alt;
  img.addEventListener('error', () => {
    if (img.src === fallback) return;
    delete print.dataset.custom;
    img.alt = sampleAlt;
    img.src = fallback;
    updateAlbumNote();
  });
  const saved = preview && recall('photo.' + print.dataset.person);
  const photo = saved || FAMILY_CARD.photos[print.dataset.person];
  if (photo) displayPhoto(print, photo);
  if (preview) print.addEventListener('click', () => {
    selectedPrint = print;
    picker.value = '';
    picker.click();
  });
});
updateAlbumNote();

picker.addEventListener('change', async () => {
  const file = picker.files[0];
  const print = selectedPrint;
  if (!file || !print) return;
  const url = URL.createObjectURL(file);
  try {
    const img = new Image();
    img.src = url;
    await img.decode();
    const scale = Math.min(1, 900 / Math.max(img.width, img.height));
    const canvas = document.createElement('canvas');
    canvas.width = Math.max(1, Math.round(img.width * scale));
    canvas.height = Math.max(1, Math.round(img.height * scale));
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#fffaf0';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    const data = canvas.toDataURL('image/jpeg', 0.84);
    const saved = remember('photo.' + print.dataset.person, data);
    displayPhoto(print, data);
    notify(saved ? 'Photo saved on this device.' : 'Photo added for this visit. Device storage is unavailable.');
  } catch {
    notify('This photo could not be opened. Try a JPEG, PNG, or WebP image.');
  } finally {
    URL.revokeObjectURL(url);
  }
});

function spotifyPlaylist(value) {
  try {
    const url = new URL(value);
    if (url.protocol !== 'https:' || url.hostname !== 'open.spotify.com') return null;
    const match = url.pathname.match(/^\/(?:intl-[a-z-]+\/)?playlist\/([a-zA-Z0-9]{22})\/?$/);
    return match ? 'https://open.spotify.com/playlist/' + match[1] : null;
  } catch { return null; }
}
const dialog = document.querySelector('#playlist-dialog');
const address = document.querySelector('#playlist-url');
const errorNote = document.querySelector('#playlist-error');
const addMix = document.querySelector('#add-mix');
const editMix = document.querySelector('#edit-mix');
const listen = document.querySelector('#listen');
let playlist = (preview && spotifyPlaylist(recall('playlist'))) || spotifyPlaylist(FAMILY_CARD.spotifyPlaylist);

function renderPlaylist() {
  addMix.hidden = !preview || Boolean(playlist);
  editMix.hidden = !preview || !playlist;
  listen.hidden = !playlist;
  document.querySelector('#pending-mix').hidden = preview || Boolean(playlist);
  if (playlist) listen.href = playlist;
}
renderPlaylist();
function editPlaylist() {
  address.value = playlist || '';
  errorNote.textContent = '';
  dialog.showModal();
  address.focus();
}
addMix.addEventListener('click', editPlaylist);
editMix.addEventListener('click', editPlaylist);
document.querySelector('#cancel').addEventListener('click', () => dialog.close());
document.querySelector('#playlist-form').addEventListener('submit', event => {
  event.preventDefault();
  const next = spotifyPlaylist(address.value.trim());
  if (!next) {
    errorNote.textContent = 'Use the open.spotify.com/playlist link from Spotify’s Share menu.';
    address.focus();
    return;
  }
  playlist = next;
  const saved = remember('playlist', playlist);
  renderPlaylist();
  dialog.close();
  listen.focus();
  notify(saved ? 'Playlist saved on this device.' : 'Playlist added for this visit. Device storage is unavailable.');
});

