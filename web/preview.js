// A map preview runs the normal worksheet and grade reader with an in-memory state.
function roomPreview(course, keys) {
  const params = new URLSearchParams(location.search);
  const room = params.get('preview');
  if (!keys.includes(room)) return null;
  const role = ['learner','teacher','parent'].find(r=>r===params.get('from')) || 'learner';
  const banner = document.createElement('aside');
  banner.className = 'preview';
  const back = document.createElement('a');
  back.href = 'map.html'+(window.worksheetLocale?'?lang='+window.worksheetLocale.lang:'')+'#'+role+'/'+course+'/'+room;
  if (params.has('seed')) back.href += '/'+encodeURIComponent(params.get('seed'));
  back.textContent = '← '+(window.worksheetLocale?.map || 'Room map');
  banner.append(back,window.worksheetLocale?.warning || 'Preview · Changes last until you leave or reload.');
  document.body.prepend(banner);
  document.querySelector('header nav')?.remove();
  document.querySelector('header .map-link').hidden = true;
  return room;
}

// An earlier edition may have ended before new required rooms were appended.
function resumeRoom(book, state) {
  if (state?.room !== 'done' || !book.required) return state?.room;
  return book.required.find(key => !state.passed.includes(key) &&
    book.rooms[key].prerequisites.every(dep => state.passed.includes(dep))) || 'done';
}
