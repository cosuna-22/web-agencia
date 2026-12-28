"""Genera la web en ../docs a partir de marca.json, las plantillas y los textos de consejos/. Uso: python3 construir.py"""
import datetime, hashlib, html, json, re, shutil, pathlib
AQUI = pathlib.Path(__file__).parent
M = json.loads((AQUI / 'marca.json').read_text())
SALIDA = AQUI.parent / 'docs'
leer = lambda f: (AQUI / f).read_text()
T = leer('portada.html')
e = html.escape
falta = lambda s: f'<span class="falta">{s}</span>'

JERGA = [
  ('Fidelización', 'Que quien ya te compró vuelva a comprarte.', 'Es lo primero. Es la parte principal del pack.'),
  ('CRM', 'Tu lista de clientes, ordenada y en un solo sitio.', 'Sí, aunque para empezar basta con algo sencillo. Va en el pack.'),
  ('SEO local', 'Que salgas tú cuando alguien busca cerca lo que vendes.', 'Sí. Empieza por tu ficha de Google, que va en el pack.'),
  ('GEO', 'Que ChatGPT y otros buscadores con IA te conozcan y te nombren.', 'Todavía es muy nuevo. La base es la misma: datos claros y una buena ficha de Google.'),
  ('Leads', 'Gente que te ha dejado su contacto porque le interesas.', 'Te sirven si luego alguien les responde.'),
  ('KPI', 'Los pocos números que te dicen si la cosa va bien.', 'Sí, pero tres o cuatro. Están en el informe de cada mes.'),
  ('ROI', 'Lo que has ganado por cada euro que has puesto.', 'Sí, sobre todo si pagas anuncios.'),
  ('Engagement', 'Cuánta gente reacciona a lo que publicas.', 'No te obsesiones: un me gusta no es una venta.'),
  ('Funnel', 'El camino desde que te descubren hasta que te compran.', 'La palabra, no. Saber dónde se te van los clientes, sí.'),
  ('Retargeting', 'Enseñar tu anuncio otra vez a quien ya se interesó por ti.', 'Más adelante, si decides hacer anuncios.'),
  ('Buyer persona', 'Cómo es la persona que suele comprarte.', 'Ya la conoces: es quien entra por tu puerta.'),
  ('Omnicanalidad', 'Que te atiendan igual de bien en la tienda, por teléfono y por internet.', 'La idea, sí. Montar un gran proyecto para eso, no.'),
]
# Informe de ejemplo: (medida, mes pasado, este mes, qué ha pasado, ahora toca). Datos inventados.
MEDIDAS = [
  ('Clientes que han vuelto', 9, 14, 'Escribimos a 120 personas que llevaban más de tres meses sin venir. Han vuelto 14.', 'Escribir a quienes todavía no han contestado, con otro motivo para venir.'),
  ('Llamadas desde Google', 31, 38, 'Pusimos al día el horario y los servicios de tu ficha.', 'Añadir los precios, que es lo que más preguntan por teléfono.'),
  ('Reseñas nuevas', 6, 4, 'El código QR estaba en la puerta y casi nadie lo veía.', 'Ponerlo junto a la caja y pedir la reseña al cobrar.'),
]

def svg(ruta):
    s = (AQUI / ruta).read_text()
    s = re.sub(r'<metadata>.*?</metadata>', '', s, flags=re.S)  # datos de origen: siguen en el archivo del logo, aquí solo serían texto basura
    return re.sub(r'(-?\d+\.\d)\d+', r'\1', re.sub(r' xmlns:c2pa="[^"]*"', '', s)).strip()

def medida(k, titulo, antes, ahora, paso, toca):  # la barra negra es este mes y la raya, el mes pasado
    mayor, dif = max(antes, ahora) * 1.08, ahora - antes
    return (f'<button type="button" class="numero" aria-controls="medida-{k}"><span class="que">{titulo}</span><span class="cuanto"><b>{ahora}</b> <span>{abs(dif)} {"más" if dif > 0 else "menos"}. El mes pasado fueron {antes}.</span></span>'
            f'<span class="barra" aria-hidden="true" style="--hoy:{ahora / mayor:.3f};--ayer:{antes / mayor:.3f};--de:{antes / ahora:.3f}"><i></i></span></button>'
            f'<div class="porque" id="medida-{k}"><p><b>Qué ha pasado</b>{paso}</p><p><b>Ahora toca</b>{toca}</p></div>')

def fila(frase, k, orden):  # filas decorativas: el texto va en un atributo para no repetirlo en el contenido
    x, va = -34 - k * 17 % 40, -26 if k % 2 else 26
    return f'<div class="fila" data-t="{e((frase + " ") * 5)}" style="--d:{orden};--k:{k};--x:{x}vw;--va:{va}vw"></div>'

largo = lambda l: max(map(len, l))
lineas = [' '.join(l) for l in M['titular']]
frase = ' '.join(lineas)
sitio = f"https://{M['dominio']}/" if M['dominio'] else ''
logo, simbolo = e(M['nombre']), ''
if M['logo']:  # el dibujo va una sola vez y se reutiliza en la cabecera y el pie
    s = svg(M['logo']); vista = re.search(r'viewBox="[^"]+"', s).group(0)
    simbolo = f'<svg hidden><symbol id="logo" {vista}>' + s[s.index('>') + 1:].replace('</svg>', '') + '</symbol></svg>\n'
    ancho, alto = vista.split('"')[1].split()[2:]
    logo = f'<svg aria-hidden="true" viewBox="0 0 {ancho} {alto}"><use href="#logo"/></svg>'

# Datos para buscadores: solo lo que también se lee en la página
org = {'@type': 'Organization', 'name': M['nombre'], 'description': M['descripcion'], 'founder': {'@type': 'Person', 'name': M['persona'], 'alumniOf': {'@type': 'EducationalOrganization', 'name': 'ESIC'}},
       'audience': {'@type': 'BusinessAudience', 'audienceType': 'Tiendas, peluquerías y centros de estética'}}
for clave, campo in (('telephone', 'telefono'), ('email', 'correo'), ('areaServed', 'zona')):
    if M[campo]: org[clave] = {'@type': 'City', 'name': M[campo]} if clave == 'areaServed' else M[campo]
if sitio: org |= {'@id': sitio + '#marca', 'url': sitio, 'logo': sitio + 'icono.png'}
precio = lambda n: {'@type': 'UnitPriceSpecification', 'price': n, 'priceCurrency': 'EUR', 'unitCode': 'MON', 'valueAddedTaxIncluded': False}
org['makesOffer'] = [
  {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': 'Pack mensual', 'description': 'Lista de clientes, mensaje mensual, reseñas, ficha de Google, búsquedas e informe.'}, 'priceSpecification': precio(180)},
  {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': 'Anuncios'}, 'priceSpecification': precio(100)},
  {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': 'Alta, una sola vez'}, 'priceSpecification': {'@type': 'UnitPriceSpecification', 'price': 150, 'priceCurrency': 'EUR', 'valueAddedTaxIncluded': False}},
  {'@type': 'Offer', 'itemOffered': {'@type': 'Service', 'name': 'Auditoría'}, 'price': 0, 'priceCurrency': 'EUR'}]
grafo = [org] + ([{'@type': 'WebSite', 'name': M['nombre'], 'url': sitio, 'inLanguage': 'es'}] if sitio else [])

# Apartados: se ordenan y se quitan desde marca.json
secciones = {re.search(r'id="([^"]+)"', s).group(1): s for s in re.findall(r'<section class="banda.*?</section>', T, re.S)}
i, j = T.index('<div id="apartados">') + 20, T.index('</div>\n</main>')
T = T[:i] + '\n\n' + '\n\n'.join(secciones[a] for a, *_ in M['apartados']) + '\n\n' + T[j:]

# Efectos: se encienden antes de pintar. La entrada sale una vez por visita y nunca si se llega a un apartado concreto
ARRANQUE = '''<script>if(!matchMedia('(prefers-reduced-motion:reduce)').matches){const c=document.documentElement.classList;c.add('efectos');let v=0;try{v=sessionStorage.entrada;sessionStorage.entrada=1}catch{}if(!v&&!location.hash)c.add('entrar')}</script>
'''
zeta = re.sub(r'<rect[^>]*>', '', svg(M['icono']))
trazo = re.search(r'<path class="trazo"[^>]*? d="([^"]+)"', svg(M['logo'])) if M['logo'] else None
subrayado = ''
if trazo:  # el trazo del logo, estirado al ancho de cada palabra
    xs, ys = zip(*((float(a), float(b)) for a, b in re.findall(r'[ML](-?[\d.]+) (-?[\d.]+)', trazo[1])))
    simbolo += f'<svg hidden><symbol id="trazo" preserveAspectRatio="none" viewBox="{min(xs):.0f} {min(ys):.0f} {max(xs) - min(xs):.0f} {max(ys) - min(ys):.0f}"><path fill="currentColor" d="{trazo[1]}"/></symbol></svg>\n'
    subrayado = '<svg aria-hidden="true"><use href="#trazo"/></svg>'
claves = lambda s: re.sub(r'\[\[(.+?)\]\]', lambda m: f'<span class="clave">{m[1]}{subrayado}</span>', s)
T = claves(T)
paginas = ''.join(f'<a href="{{{{raiz}}}}{r}">{e(t)}</a>' for r, t in M['paginas'])

MONTAJE = hashlib.md5(b''.join(f.read_bytes() for f in sorted(pathlib.Path(__file__).parent.rglob('*')) if f.suffix in ('.html', '.css', '.js', '.json', '.md', '.py', '.svg'))).hexdigest()[:8]
V = {'version': hashlib.md5((leer('estilos.css') + leer('web.js')).encode()).hexdigest()[:8]} | {k: e(v) for k, v in M.items() if isinstance(v, str)} | {
  'en_zona': f" en {e(M['zona'])}" if M['zona'] else '',
  # En pruebas, cada página lleva la marca de su montaje: web.js la compara y recarga si hay una más nueva
  'montaje': '' if M['publicada'] else f' data-montaje="{MONTAJE}"',
  'robots': '' if M['publicada'] else '<meta name="robots" content="noindex,nofollow">',
  'arranque': ARRANQUE if M['efectos'] else '',
  'interruptor': '<aside aria-label="Prueba de efectos"><button id="interruptor" type="button" role="switch" aria-checked="true">Efectos</button></aside>\n' if M['interruptor'] and M['efectos'] else '',
  'logo': logo, 'simbolo': simbolo,
  'pregunta_zona': f"<details><summary>¿En qué zona trabajas?</summary><p><strong>En toda {e(M['zona'])}.</strong> Voy a tu negocio para ver cómo trabajas y contarte los resultados en persona.</p></details>" if M['zona'] else '',
  'menu': ''.join(f'<a href="{{{{inicio}}}}#{a}">{e(t)}</a>' for a, t, *pie in M['apartados'] if t and not pie) + paginas,
  'mapa': ''.join(f'<a href="{{{{inicio}}}}#{a}">{e(t)}</a>' for a, t, *_ in M['apartados'] if t) + paginas,
  'estado': '' if M['publicada'] else 'Web en pruebas.',
  'aviso_pruebas': '' if M['publicada'] else '<p class="ayuda">Web en pruebas: este formulario todavía no envía ni guarda nada.</p>\n    ',
  'titular': ' '.join(f'<span>{e(l)}</span>' for l in lineas),
  'medidas_titular': f'--largo:{len(frase)};--largo-movil:{largo(lineas)}',
  'filas_antes': ''.join(fila(frase, k, 5 - k) for k in range(6)),
  'filas_despues': ''.join(fila(frase, k + 6, k) for k in range(5)),
  'filas_eco': ''.join(fila('Pide tu auditoría gratis.', k + 2, k) for k in range(2)),
  'botones_jerga': ''.join(f'<button type="button">{p}</button>' for p, _, _ in JERGA),
  'definiciones': ''.join(f'<div><dt>{p}</dt><dd class="es">{c}</dd><dd class="falta-o-no"><b>¿Te hace falta?</b> {f}</dd></div>' for p, c, f in JERGA),
  'medidas': ''.join(medida(k, *m) for k, m in enumerate(MEDIDAS)),
  'c_telefono': f'<a href="tel:{e(M["telefono"].replace(" ", ""))}">{e(M["telefono"])}</a>' if M['telefono'] else falta('Falta el teléfono'),
  'c_correo': f'<a href="mailto:{e(M["correo"])}">{e(M["correo"])}</a>' if M['correo'] else falta('Falta el correo'),
  'c_zona': e(M['zona']) or falta('Falta dónde trabajas'),
}

# ---------- Consejos: un archivo .md por consejo. Los que tienen fecha futura no salen hasta ese día ----------
MESES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()
NUMEROS = 'cero un dos tres cuatro cinco seis siete ocho nueve diez'.split()
def enlinea(s):
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html.escape(s, quote=False))
    return re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', r'<a href="\2">\1</a>', s)

def a_html(texto):  # lo justo de Markdown: párrafos, ## títulos, > mensajes, listas, **negrita** y [enlaces](https://)
    sal = []
    for bloque in re.split(r'\n\s*\n', texto.strip()):
        ls = bloque.split('\n')
        if bloque.startswith('## '):
            if ls[0] == '## Tu tarea de esta semana': sal.append('<section class="tarea"><h2>Tu tarea de esta semana</h2>')
            else: sal.append(f'<h2>{enlinea(ls[0][3:])}</h2>')
            if ls[1:]: sal.append(f'<p>{enlinea(" ".join(ls[1:]))}</p>')
        elif bloque.startswith('> '): sal.append('<blockquote>' + enlinea(' '.join(l.lstrip('> ') for l in ls)) + '</blockquote>')
        elif bloque.startswith('- '): sal.append('<ul>' + ''.join(f'<li>{enlinea(l[2:])}</li>' for l in ls) + '</ul>')
        elif re.match(r'\d+\. ', bloque): sal.append('<ol>' + ''.join('<li>' + enlinea(re.sub(r'^\d+\. ', '', l)) + '</li>' for l in ls) + '</ol>')
        else: sal.append(f'<p>{enlinea(" ".join(ls))}</p>')
    if any('class="tarea"' in s for s in sal): sal.append('</section>')  # la tarea siempre cierra el consejo
    return '\n'.join(sal)

hoy = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=1))).date().isoformat()
consejos = []
for f in sorted((AQUI / 'consejos').glob('*.md')):
    _, cab, cuerpo = f.read_text().split('---\n', 2)
    d = dict(l.split(': ', 1) for l in cab.strip().split('\n'))
    faltan = {'titulo', 'descripcion', 'fecha'} - d.keys()
    if faltan: raise SystemExit(f'{f.name}: falta {", ".join(sorted(faltan))}')
    if d['fecha'] > hoy: print('en espera hasta', d['fecha'], f.name); continue
    a, m, dia = map(int, d['fecha'].split('-'))
    minutos = -(-len(cuerpo.split()) // 200)
    consejos.append(d | {'slug': re.sub(r'^\d+-', '', f.stem), 'cuerpo': cuerpo, 'larga': f'{dia} de {MESES[m - 1]} de {a}', 'minutos': NUMEROS[minutos] + (' minuto' if minutos == 1 else ' minutos')})
consejos.sort(key=lambda d: d['fecha'], reverse=True)  # el más nuevo, primero; con la misma fecha, por número

def enlace(d, texto): return f'<a class="siguiente" href="{{{{raiz}}}}consejos/{d["slug"]}/"><span>{texto}</span><b>{e(d["titulo"])}</b></a>'
def titulares(lista, h): return ''.join(f'<li><a href="{{{{raiz}}}}consejos/{d["slug"]}/"><{h}>{e(d["titulo"])}</{h}><span>{e(d["descripcion"])}</span></a></li>' for d in lista)

# ---------- Páginas ----------
BASE, CONSEJO, INDICE = leer('base.html'), leer('consejo.html'), leer('indice-consejos.html')
ENTRADA = '<div class="entrada" aria-hidden="true">' + ''.join(f'<i style="--n:{n}"></i>' for n in range(5)) + zeta + '</div>\n'
def rellenar(s, v):
    for _ in range(3): s = re.sub(r'\{\{(\w+)\}\}', lambda m: v[m.group(1)], s)
    return s

def pagina(ruta, contenido, titulo, descripcion, datos, tipo='website', **mas):
    raiz = '../' * ruta.count('/'); es_portada = not ruta; url = sitio + ruta
    meta = ''
    if sitio:
        meta = (f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n<meta property="og:image" content="{sitio}compartir.png">\n<meta property="og:image:width" content="1200">\n'
                f'<meta property="og:image:height" content="630">\n<meta property="og:image:alt" content="{e(frase)}">\n<meta name="twitter:card" content="summary_large_image">')
    v = V | {'raiz': raiz, 'inicio': '' if es_portada else raiz, 'canonica': meta, 'p_titulo': e(titulo), 'p_descripcion': e(descripcion), 'p_tipo': tipo,
             'menu': V['menu'].replace(f'<a href="{{{{raiz}}}}{ruta}">', f'<a href="{{{{raiz}}}}{ruta}" aria-current="page">'),
             'p_entrada': ENTRADA if es_portada and M['efectos'] else '', 'contenido': contenido,
             'p_datos': json.dumps({'@context': 'https://schema.org', '@graph': datos}, ensure_ascii=False).replace('<', '\\u003c')} | mas
    if not es_portada: v['arranque'] = V['arranque'].replace("let v=0;try{v=sessionStorage.entrada;sessionStorage.entrada=1}catch{}if(!v&&!location.hash)c.add('entrar')", '')
    destino = SALIDA / ruta / 'index.html'
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(rellenar(BASE, v)); print(destino.relative_to(SALIDA.parent))
    return url

urls = [pagina('', T, f"{M['nombre']} | {M['que_es']}" + (f" en {M['zona']}" if M['zona'] else ''), M['descripcion'], grafo, ultimo=enlace(consejos[0], 'El último consejo'))]
migas = lambda *p: {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': n + 1, 'name': t, 'item': sitio + r} for n, (t, r) in enumerate(p)]}
inicio = (M['nombre'], '')
urls.append(pagina('como-trabajo/', claves(leer('como-trabajo.html')), f"Cómo trabajo | {M['nombre']}", f"Quién es {M['persona']}, para qué usa la inteligencia artificial en {M['nombre']} y respuestas sobre precios, anuncios y permisos.",
    [{'@type': 'AboutPage', 'name': 'Cómo trabajo', 'inLanguage': 'es', 'about': {'@type': 'Organization', 'name': M['nombre']}} | ({'url': sitio + 'como-trabajo/'} if sitio else {})] + ([migas(inicio, ('Cómo trabajo', 'como-trabajo/'))] if sitio else [])))
urls.append(pagina('consejos/', INDICE, f"Consejos de marketing para negocios pequeños | {M['nombre']}", 'Un consejo cada semana para tiendas, peluquerías y centros de estética: qué escribir a tus clientes, cómo pedir reseñas y cómo tener al día tu ficha de Google.',
    [migas(inicio, ('Consejos', 'consejos/'))] if sitio else [], todos=titulares(consejos, 'h2')))
for k, d in enumerate(consejos):
    ruta = f"consejos/{d['slug']}/"
    sig = consejos[(k + 1) % len(consejos)]
    siguiente = enlace(sig, 'Sigue leyendo') if len(consejos) > 1 else ''
    art = {'@type': 'BlogPosting', 'headline': d['titulo'], 'description': d['descripcion'], 'datePublished': d['fecha'], 'dateModified': d.get('actualizado', d['fecha']), 'inLanguage': 'es',
           'author': {'@type': 'Person', 'name': M['persona']}, 'publisher': {'@type': 'Organization', 'name': M['nombre']}}
    if sitio: art |= {'mainEntityOfPage': sitio + ruta, 'image': sitio + 'compartir.png'}
    urls.append(pagina(ruta, CONSEJO, d['titulo'] + (f" | {M['nombre']}" if len(d['titulo']) < 55 else ''), d['descripcion'], [art] + ([migas(inicio, ('Consejos', 'consejos/'), (d['titulo'], ruta))] if sitio else []), 'article',
        c_titulo=e(d['titulo']), c_fecha=d['fecha'], c_fecha_larga=d['larga'], c_minutos=d['minutos'], c_texto=a_html(d['cuerpo']), c_siguiente=siguiente))

# ---------- Archivos sueltos ----------
for f in ('estilos.css', 'web.js', 'letra.woff2', 'compartir.png', 'icono.png'): shutil.copy(AQUI / f, SALIDA / f)
(SALIDA / 'icono.svg').write_text(svg(M['icono']))
(SALIDA / '.nojekyll').write_text('')
# Mientras no esté publicada manda el noindex de cada página. No se bloquea en robots.txt: si el buscador no puede entrar, tampoco lee el noindex
if sitio and M['publicada']:
    (SALIDA / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {sitio}sitemap.xml\n')
    (SALIDA / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join(f'<url><loc>{u}</loc></url>' for u in urls) + '</urlset>\n')
