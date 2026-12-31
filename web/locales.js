// Apply a complete translation before the map or workbook captures room references.
(() => {
  const selector = document.getElementById('worksheet-language');
  const key = 'primrose.worksheet.language';
  const url = new URL(location.href);
  let lang = url.searchParams.get('lang');
  try { lang ??= localStorage.getItem(key); } catch {}
  if (!['es','vi'].includes(lang)) lang = 'en';
  if (selector) {
    if (url.searchParams.has('lang')) {
      try { localStorage.setItem(key,lang); } catch {}
    }
    selector.value = lang;
    selector.onchange = () => {
      try { localStorage.setItem(key,selector.value); } catch {}
      url.searchParams.set('lang',selector.value);
      location.replace(url);
    };
  }
  if (lang === 'en') return;
  const es = lang === 'es';
  const translations = worksheetTranslations[lang];
  const ui = window.worksheetLocale = {
    lang, translations,
    try: es ? 'Probar hoja' : 'Làm thử',
    preview: es ? 'Vista previa' : 'Xem trước',
    example: es ? 'Ejemplo' : 'Ví dụ',
    start: es ? 'Empezar' : 'Bắt đầu',
    resume: es ? 'Continuar' : 'Tiếp tục',
    read: es ? 'Leer' : 'Đọc',
    saved: es ? 'Guardado en este navegador' : 'Đã lưu trong trình duyệt này',
    warning: es ? 'Vista previa · Los cambios se pierden al salir o recargar.' :
      'Xem trước · Thay đổi sẽ mất khi rời hoặc tải lại trang.',
    map: es ? 'Mapa de salas' : 'Sơ đồ phòng'
  };
  function apply(book, translated) {
    book.title = translated.title;
    book.level = translated.level;
    for (const [key, fields] of Object.entries(translated.rooms)) {
      const {questions, ...text} = fields;
      const room = book.rooms[key];
      Object.assign(room,text);
      room.sheets.forEach((items,i) => items.forEach((item,j) => {
        item[0] = questions[i][j];
      }));
    }
  }
  if (selector) {
    const list = document.getElementById('translated-courses');
    list.hidden = false;
    list.lang = lang;
    list.append(es ? 'Cursos en español' : 'Các khóa học bằng tiếng Việt');
    for (const [id, translated] of Object.entries(translations)) {
      apply(practiceBooks[id], translated);
      const a = document.createElement('a');
      a.href = '#'+(location.hash.match(/^#(teacher|parent)/)?.[1] || 'learner')+'/'+id+'/'+translated.entry;
      a.textContent = translated.title;
      list.append(' · ',a);
      for (const branch of document.querySelectorAll('[data-course="'+id+'"]')) {
        branch.querySelector('summary b').textContent = translated.title;
        for (const el of branch.querySelectorAll('.room')) {
          el.querySelector('summary').firstChild.data = translated.rooms[el.dataset.key].title;
        }
      }
    }
    list.append(es ? '. Los demás cursos están en inglés.' : '. Các khóa học khác bằng tiếng Anh.');
    const subjects = es ? ['Matemáticas','Estudios sociales','Ciencias'] : ['Toán học','Khoa học xã hội','Khoa học tự nhiên'];
    ['math','social','science'].forEach((id,i) => {
      document.querySelector('#'+id+' > summary').textContent = subjects[i];
    });
  } else {
    apply(compiled,translations[compiled.id]);
    document.title = 'Primer · '+compiled.title+' · '+compiled.level;
    document.querySelector('section').lang = lang;
    document.querySelector('header .map-link').textContent = ui.map;
    document.querySelector('header .map-link').href = 'map.html?lang='+lang;
    document.querySelector('#print').textContent = es ? 'Guardar PDF' : 'Lưu PDF';
    document.querySelector('#eraser').textContent = es ? 'Borrador' : 'Tẩy';
    document.querySelector('#tools label').firstChild.data = es ? 'Abrir PDF calificado' : 'Mở PDF đã chấm';
    const grading = document.createElement('p');
    grading.textContent = 'Give learner feedback in '+(es?'Spanish':'Vietnamese')+
      '. Accept equivalent answers across languages. Keep the machine-readable grading line unchanged.';
    document.querySelector('article h2').after(grading);
  }
  const roles = es ? ['Estudiante','Docente','Familia'] : ['Học sinh','Giáo viên','Gia đình'];
  document.querySelectorAll('header nav a').forEach((a,i) => a.textContent=roles[i]);
})();
