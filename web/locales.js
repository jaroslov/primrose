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
    text: source=>interfaceTranslations[source]?.[lang] || source,
    graphLabel(text){
      const terms={
        'Not to scale':['Sin escala','Không theo tỉ lệ'], 'bar chart':['Barras','Biểu đồ cột'],
        'blank grid':['Cuadrícula','Lưới trống'], circle:['Circunferencia','Đường tròn'],
        first:['Primera','Thứ nhất'], 'fit and data':['Ajuste y datos','Đường khớp và dữ liệu'],
        given:['Datos','Đã cho'], 'given points':['Puntos dados','Các điểm đã cho'],
        image:['Imagen','Ảnh'], 'image grid':['Cuadrícula imagen','Lưới vẽ ảnh'],
        line:['Recta','Đường thẳng'], observations:['Observaciones','Quan sát'],
        perpendicular:['Perpendicular','Vuông góc'], 'point P':['Punto P','Điểm P'],
        points:['Puntos','Các điểm'], preimage:['Preimagen','Hình ban đầu'],
        'proportional graph':['Proporcionalidad','Đồ thị tỉ lệ thuận'],
        'proposed image':['Imagen propuesta','Ảnh đề xuất'], rectangle:['Rectángulo','Hình chữ nhật'],
        second:['Segunda','Thứ hai'], sequence:['Sucesión','Dãy số'],
        table:['Tabla','Bảng'], triangle:['Triángulo','Tam giác'], vertices:['Vértices','Các đỉnh']
      };
      return terms[text]?.[es?0:1] || text;
    },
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
      const {questions, prompts, ...text} = fields;
      const room = book.rooms[key];
      Object.assign(room,text);
      if(prompts) room.items.forEach((item,i)=>item[0]=prompts[i]);
      if(room.drawing) room.drawing=room.drawing.replace('Red',es?'Rojo':'Đỏ').replace('Blue',es?'Azul':'Xanh');
      if(questions) room.sheets.forEach((items,i) => items.forEach((item,j) => {
        item[0] = questions[i][j];
      }));
    }
  }
  if (selector) {
    const list = document.getElementById('translated-courses');
    list.hidden = false;
    list.lang = lang;
    list.append(es ? 'Matemáticas, ciencias y estudios sociales en español. Prueba una hoja' :
      'Toán, khoa học tự nhiên và khoa học xã hội bằng tiếng Việt. Làm thử');
    for (const [id, translated] of Object.entries(translations)) {
      const book = {addition:additionBook, ratios:ratioBook, equations:equationBook}[id] || practiceBooks[id];
      apply(book, translated);
      if (['integers','matter','texaseras'].includes(id)) {
        const a = document.createElement('a');
        a.href = '#'+(location.hash.match(/^#(teacher|parent)/)?.[1] || 'learner')+'/'+id+'/'+translated.entry;
        a.textContent = translated.title;
        list.append(' · ',a);
      }
      for (const branch of document.querySelectorAll('[data-course="'+id+'"]')) {
        for(const link of branch.querySelectorAll('.line a')) link.textContent=ui.text(link.textContent);
        branch.querySelector('summary b').textContent = translated.title;
        if(branch.closest('#science,#social')){
          branch.querySelector('summary small').textContent=translated.level;
          branch.closest('.level').querySelector('summary').firstChild.data=translated.level+' ';
        }
        for (const el of branch.querySelectorAll('.room')) {
          el.querySelector('summary').firstChild.data = translated.rooms[el.dataset.key].title;
        }
      }
    }
    const labels = {
      Foundations: es?'Fundamentos':'Kiến thức nền tảng',
      Geometry: es?'Geometría':'Hình học',
      Precalculus: es?'Precálculo':'Tiền giải tích',
      Calculus: es?'Cálculo':'Giải tích'
    };
    ui.level = text => labels[text] || text.replace('Grade ',es?'Grado ':'Lớp ')
      .replace('Algebra ',es?'Álgebra ':'Đại số ').replace('Topic ',es?'Tema ':'Chủ đề ')
      .replace('Module ',es?'Módulo ':'Mô-đun ');
    for(const el of document.querySelectorAll('#math .level>summary,#math .module>summary,#math .branch>summary small')){
      el.firstChild.data = ui.level(el.firstChild.data.trim())+' ';
    }
    document.querySelector('#math .tools label').firstChild.data=es?'Grado ':'Lớp ';
    document.querySelector('#grade option').textContent=es?'Todos los grados':'Tất cả các lớp';
    document.querySelector('#overview').textContent=es?'Contraer todo':'Thu gọn tất cả';
    document.querySelector('.root small').textContent=ui.map;
    const subjects = es ? ['Matemáticas','Estudios sociales','Ciencias'] : ['Toán học','Khoa học xã hội','Khoa học tự nhiên'];
    ['math','social','science'].forEach((id,i) => {
      document.querySelector('#'+id+' > summary').textContent = subjects[i];
    });
  } else {
    const workbook = document.currentScript.dataset.workbook;
    if(workbook==='remedy'){
      document.documentElement.lang=lang;
      for(const el of document.querySelectorAll('header a,header button,section small,section h1,section p,summary'))
        el.textContent=ui.text(el.textContent);
      document.title='Primrose · '+document.querySelector('h1').textContent;
      return;
    }
    const book = workbook==='addition'?additionBook:workbook==='ratios'?ratioBook:compiled;
    apply(book,translations[workbook || book.id]);
    if(workbook && workbook!=='equations'){
      document.querySelector('section small').textContent=book.level+' / '+book.title;
      if(workbook==='addition'){
        document.querySelector('[href="equations.html"]').textContent=translations.equations.title+' →';
        document.querySelector('[href="ratios.html"]').textContent=translations.ratios.title+' →';
      } else {
        const labels=document.querySelectorAll('section svg text');
        labels[0].textContent=es?'Azul':'Xanh';
        labels[1].textContent=es?'Rojo':'Đỏ';
      }
    }
    document.title = 'Primer · '+book.title+' · '+book.level;
    document.querySelector('section').lang = lang;
    document.querySelector('header .map-link').textContent = ui.map;
    document.querySelector('header .map-link').href = 'map.html?lang='+lang;
    document.querySelector('#print').textContent = es ? 'Guardar PDF' : 'Lưu PDF';
    document.querySelector('#eraser').textContent = es ? 'Borrador' : 'Tẩy';
    document.querySelector('#tools label, header label').firstChild.data = es ? 'Abrir PDF calificado' : 'Mở PDF đã chấm';
    const grading = document.createElement('p');
    grading.textContent = 'Give learner feedback in '+(es?'Spanish':'Vietnamese')+
      '. Accept equivalent answers across languages. Keep the machine-readable grading line unchanged.';
    document.querySelector('article h2').after(grading);
  }
  const roles = es ? ['Estudiante','Docente','Familia'] : ['Học sinh','Giáo viên','Gia đình'];
  document.querySelectorAll('header nav a').forEach((a,i) => a.textContent=roles[i]);
})();
