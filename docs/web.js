{
const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];

/* Cabecera y menú */
const cab = $('.cabecera'), abrir = $('.abrir');
/* El cristal se aclara o se oscurece según lo que tenga detrás: se mira el fondo en tres puntos */
const oscuro = (x, y) => {
  for (const el of document.elementsFromPoint(x, y)) {
    if (cab.contains(el)) continue;
    const [r, g, b, a = 1] = getComputedStyle(el).backgroundColor.match(/[\d.]+/g).map(Number);
    if (a > .5) return r * .3 + g * .59 + b * .11 < 110;
  }
  return false;
};
let mirado = 0;
const mirar = () => {
  mirado = 0;
  const y = cab.querySelector('.ancho').getBoundingClientRect(), medio = y.top + y.height / 2;
  cab.classList.toggle('oscura', [.15, .5, .85].filter(p => oscuro(innerWidth * p, medio)).length > 1);
};
const pedir = () => { mirado ||= setTimeout(mirar, 80); };
let antes = scrollY;
addEventListener('scroll', () => {  // al bajar estorba menos; al subir, vuelve entero
  if (Math.abs(scrollY - antes) < 8) return;
  cab.classList.toggle('corta', scrollY > antes && scrollY > innerHeight * .5); antes = scrollY;
}, { passive: true });
addEventListener('scroll', pedir, { passive: true }); addEventListener('resize', pedir); mirar();
const menu = si => { cab.classList.toggle('abierta', si); abrir.setAttribute('aria-expanded', si); abrir.textContent = si ? 'Cerrar' : 'Menú'; };
abrir.onclick = () => menu(!cab.classList.contains('abierta'));
cab.addEventListener('click', e => { if (e.target.closest('a')) menu(false); });
/* Lente: en Chrome y Edge el borde del cristal dobla lo que pasa por detrás. Safari y Firefox no saben hacerlo y se quedan con el desenfoque */
if (navigator.userAgentData?.brands.some(b => b.brand === 'Chromium') && matchMedia('(min-width:861px) and (pointer:fine) and (prefers-reduced-transparency:no-preference)').matches) {
  const barra = cab.querySelector('.ancho');
  document.body.insertAdjacentHTML('beforeend', '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><filter id="lente" color-interpolation-filters="sRGB" primitiveUnits="userSpaceOnUse"><feImage preserveAspectRatio="none" result="mapa"/><feDisplacementMap in="SourceGraphic" in2="mapa" xChannelSelector="R" yChannelSelector="G"/></filter></svg>');
  const imagen = $('#lente feImage'), doblar = $('#lente feDisplacementMap'), lienzo = document.createElement('canvas'), c = lienzo.getContext('2d');
  const tallar = () => {  // cada punto del borde mira hacia dentro; en el centro no cambia nada
    const w = Math.round(barra.offsetWidth), h = Math.round(barra.offsetHeight), r = h / 2, banda = h * .42;
    if (!w || (lienzo.width === w && lienzo.height === h)) return;
    lienzo.width = w; lienzo.height = h;
    const m = c.createImageData(w, h);
    for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i += 4) {
      const dx = x + .5 - Math.min(Math.max(x + .5, r), w - r), dy = y + .5 - r, d = Math.hypot(dx, dy) || 1;
      const k = Math.min(1, Math.max(0, 1 - (r - d) / banda)) ** 2 * 127;
      m.data[i] = 128 - dx / d * k; m.data[i + 1] = 128 - dy / d * k; m.data[i + 2] = 128; m.data[i + 3] = 255;
    }
    c.putImageData(m, 0, 0);
    imagen.setAttribute('href', lienzo.toDataURL());
    for (const [n, v] of [['x', 0], ['y', 0], ['width', w], ['height', h]]) imagen.setAttribute(n, v);
    doblar.setAttribute('scale', h * .9);
    document.documentElement.classList.add('lente');
  };
  new ResizeObserver(tallar).observe(barra);
}
addEventListener('keydown', e => { if (e.key === 'Escape' && cab.classList.contains('abierta')) { menu(false); abrir.focus(); } });

/* Al llegar con un enlace a un apartado, la letra puede cargar después y mover la página: se vuelve a colocar, salvo que ya se haya tocado algo */
let tocado = !location.hash;
document.addEventListener('touchstart', () => {}, { passive: true });  // sin esto, Safari en iPhone no enseña el botón hundido
['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(t => addEventListener(t, () => { tocado = true; }, { once: true, passive: true }));
document.fonts.ready.then(() => requestAnimationFrame(() => requestAnimationFrame(() => { if (!tocado) document.getElementById(location.hash.slice(1))?.scrollIntoView({ behavior: 'instant' }); })));

/* Marca en el menú el apartado que se está viendo */
const vista = new IntersectionObserver(es => es.forEach(e => {
  const a = $('#menu a[href="#' + e.target.id + '"]');
  if (!a) return;
  if (e.isIntersecting) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
}), { rootMargin: '-45% 0px -54% 0px' });
$$('main section').forEach(s => vista.observe(s));

/* Traductor: sin JavaScript se ven todas las palabras; con él, una cada vez */
const pal = $('#palabras');
if (pal) {
  const bs = [...pal.children], ds = [...$('#definiciones').children];
  const decir = i => { bs.forEach((b, k) => b.setAttribute('aria-pressed', k === i)); ds.forEach((d, k) => d.classList.toggle('sale', k === i)); };
  bs.forEach((b, i) => { b.onclick = () => decir(i); });
  $('.origen').hidden = false; $('#definiciones').classList.add('una'); decir(0);
}

/* Informe: sin JavaScript se ven los tres porqués; con él, el del número que se toca */
const nums = $('#numeros');
if (nums) {
  const bs = [...nums.querySelectorAll('button')], ps = [...nums.querySelectorAll('.porque')];
  const abre = i => { bs.forEach((b, k) => b.setAttribute('aria-expanded', k === i)); ps.forEach((d, k) => d.classList.toggle('sale', k === i)); };
  bs.forEach((b, i) => { b.onclick = () => abre(i); });
  nums.classList.add('uno'); abre(0);
}

/* Formularios de prueba: avisan de los errores, pero no envían ni guardan nada */
const revisar = c => {
  const mal = !c.checkValidity() || (c.type !== 'checkbox' && !c.value.trim()), p = $('#' + c.id + '-error');
  p.textContent = mal ? c.dataset.error : ''; p.hidden = !mal;
  if (mal) c.setAttribute('aria-invalid', 'true'); else c.removeAttribute('aria-invalid');
  return mal;
};
$$('form').forEach(f => {
  const campos = [...f.querySelectorAll('[data-error]')], aviso = f.querySelector('output');
  campos.forEach(c => c.addEventListener('input', () => { if (c.hasAttribute('aria-invalid')) revisar(c); }));
  f.addEventListener('submit', e => {
    e.preventDefault(); aviso.textContent = '';
    const mal = campos.filter(revisar);
    if (mal.length) { mal[0].focus(); return; }
    aviso.textContent = 'Todo correcto, pero la web está en pruebas: el formulario todavía no envía ni guarda nada.';
  });
});

/* ===== Efectos ===== */
const raiz = document.documentElement, hay = () => raiz.classList.contains('efectos');
const menos = matchMedia('(prefers-reduced-motion:reduce)');

/* Entrada: las franjas se apartan (CSS) y las filas llegan corriendo */
const entrar = () => {
  $$('.portada .fila').forEach((f, i) => f.animate({ translate: [(i % 2 ? -38 : 38) + 'vw 0', '0 0'] }, { duration: 1500, delay: 330, easing: 'cubic-bezier(.12,.8,.2,1)', fill: 'backwards' }));
  setTimeout(() => raiz.classList.remove('entrar'), 1300);
};
if (raiz.classList.contains('entrar')) entrar();

/* Al verse por primera vez: se dibuja el trazo y las barras pasan del mes anterior a este */
const primera = new IntersectionObserver(es => es.forEach(e => {
  if (!e.isIntersecting) return;
  primera.unobserve(e.target); e.target.classList.add('visto');
}), { threshold: .6 });
const estrenar = () => $$('h2:has(.clave),.numero').forEach(e => { e.classList.remove('visto'); primera.unobserve(e); primera.observe(e); });
estrenar();

/* El ticket se imprime una vez, al verse por primera vez. Después, solo si se pide */
const impresora = $('.impresora');
if (impresora) {
  const imprimir = () => { impresora.classList.remove('cae', 'imprime'); void impresora.offsetWidth; impresora.classList.add('imprime'); };
  const llega = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { llega.disconnect(); imprimir(); } }, { rootMargin: '0px 0px -35% 0px' });
  llega.observe(impresora);
  $('#imprimir').addEventListener('click', () => {
    if (innerWidth <= 860) impresora.scrollIntoView({ block: 'start' });
    impresora.classList.add('cae'); setTimeout(imprimir, hay() ? 700 : 0);
  });
}

/* Ratón: el cursor dice qué va a pasar, los botones se acercan y las filas se mueven */
const cur = $('#cursor'), dice = $('#cursor span'), cerca = new Set();
const ver = new IntersectionObserver(es => es.forEach(e => cerca[e.isIntersecting ? 'add' : 'delete'](e.target)));
$$('main .boton').forEach(b => ver.observe(b));
const mensaje = el => {
  if (el.closest('a[href$="#contacto"]')) return 'Es gratis';
  const p = el.closest('#palabras button'); if (p) return p.getAttribute('aria-pressed') === 'true' ? '' : 'Traducir';
  const n = el.closest('.numero'); if (n) return n.getAttribute('aria-expanded') === 'true' ? '' : 'Ver por qué';
  const s = el.closest('summary'); if (s) return s.parentElement.open ? 'Cerrar' : 'Abrir';
  if (el.closest('a[href*="consejos/"],.titulares a,.siguiente')) return 'Leer';
  if (el.closest('.logo')) return $('.portada') ? 'Arriba' : 'Inicio';
  return '';
};
const mirarBajo = el => {
  if (!(el instanceof Element)) return;
  const m = mensaje(el), accion = el.closest('a,button,summary,label');
  if (m) dice.textContent = m;
  cur.classList.toggle('dice', !!m);
  cur.classList.toggle('sobre', !m && !!accion);
  cur.classList.toggle('texto', !m && !accion && !!el.closest('p,dd,.incluye li,td'));
  cur.classList.toggle('fuera', !!el.closest('input:not([type=checkbox]),textarea'));
};
let x = 0, y = 0, espera = 0;
const mover = () => {
  espera = 0;
  cur.style.transform = `translate(${x}px,${y}px)`;
  cur.classList.toggle('izquierda', x > innerWidth - 170);
  if (scrollY < innerHeight) $('.portada .fija')?.style.setProperty('--raton', (x / innerWidth * 2 - 1).toFixed(2));
  cerca.forEach(b => {
    const c = b.getBoundingClientRect(), ix = parseFloat(b.style.getPropertyValue('--ix')) || 0, iy = parseFloat(b.style.getPropertyValue('--iy')) || 0;
    const dx = x - (c.left + c.width / 2 - ix), dy = y - (c.top + c.height / 2 - iy);
    const si = Math.abs(dx) < c.width / 2 + 50 && Math.abs(dy) < c.height / 2 + 50;
    b.style.setProperty('--ix', si ? Math.max(-9, Math.min(9, dx * .09)).toFixed(1) + 'px' : '0px');
    b.style.setProperty('--iy', si ? Math.max(-7, Math.min(7, dy * .16)).toFixed(1) + 'px' : '0px');
  });
};
addEventListener('pointermove', e => {
  const raton = e.pointerType === 'mouse';
  raiz.classList.toggle('con-raton', raton);
  if (!raton || !hay()) return;
  if (cur.classList.contains('fuera')) mirarBajo(e.target);
  x = e.clientX; y = e.clientY; if (!espera) espera = requestAnimationFrame(mover);
}, { passive: true });
addEventListener('pointerover', e => { if (e.pointerType === 'mouse' && hay()) mirarBajo(e.target); }, { passive: true });
addEventListener('scrollend', () => { if (hay() && raiz.classList.contains('con-raton')) mirarBajo(document.elementFromPoint(x, y)); });
addEventListener('click', e => { if (hay() && raiz.classList.contains('con-raton')) requestAnimationFrame(() => mirarBajo(e.target)); });
raiz.addEventListener('pointerleave', () => cur.classList.add('fuera'));

/* Lo que se mueve solo tiene que poder pararse */
$('#parar').addEventListener('click', e => { e.target.textContent = raiz.classList.toggle('quieto') ? 'Poner en marcha las letras' : 'Parar las letras que se mueven'; });

/* Interruptor del prototipo */
const inter = $('#interruptor');
const poner = si => {
  raiz.classList.toggle('efectos', si && !menos.matches);
  if (inter) { inter.setAttribute('aria-checked', hay()); inter.disabled = menos.matches; inter.textContent = menos.matches ? 'Efectos apagados por tu dispositivo' : 'Efectos'; }
  if (!hay()) $$('main .boton').forEach(b => { b.style.removeProperty('--ix'); b.style.removeProperty('--iy'); });
};
poner(hay()); menos.addEventListener('change', () => poner(false));
if (inter) inter.onclick = () => {
  poner(!hay()); estrenar();
  if (hay() && scrollY < innerHeight) { raiz.classList.add('entrar'); entrar(); }
};

/* Web en pruebas: el navegador guarda cada página unos minutos. Si ya hay una versión más nueva, se recarga sola */
const montaje = document.documentElement.dataset.montaje;
if (montaje) {
  const alDia = async () => {
    if (document.hidden || $$('form input:not([type=checkbox]), form textarea').some(c => c.value)) return;
    const nueva = (await fetch(location.pathname, { cache: 'reload' }).then(r => r.ok ? r.text() : '', () => '')).match(/data-montaje="(\w+)"/)?.[1];
    if (nueva && nueva !== montaje && Date.now() - (sessionStorage.recarga || 0) > 30000) { sessionStorage.recarga = Date.now(); location.reload(); }
  };
  alDia();
  document.addEventListener('visibilitychange', alDia);
}
}
