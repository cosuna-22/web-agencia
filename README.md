# Web de la agencia

Una página principal corta, una página «Cómo trabajo» y un apartado de consejos semanales con el newsletter. Está en pruebas: todas las páginas llevan `noindex`.

- `docs/`: la web ya montada. Es lo que sirve GitHub Pages. No se edita a mano.
- `fuente/`: de aquí sale todo. `marca.json` tiene el nombre, el logo, el contacto y el orden de los apartados.

## Añadir un consejo

1. Crear `fuente/consejos/04-nombre-corto.md` con esta cabecera, sin comillas:

   ```
   ---
   titulo: El título del consejo
   descripcion: Una frase de menos de 150 caracteres.
   fecha: 2026-12-29
   ---
   ```

2. Escribir debajo el texto: párrafos separados por una línea en blanco, `## Título`, `> mensaje de ejemplo`, listas con `-` o `1.`, `**negrita**` y `[enlaces](https://…)`. Si hay `## Tu tarea de esta semana`, va al final.
3. Ejecutar `python3 fuente/construir.py` y subir los cambios.

La dirección sale del nombre del archivo sin el número: `consejos/nombre-corto/`. Un consejo con fecha futura no aparece hasta que se vuelve a montar la web ese día o después.

## Abrir la web a los buscadores

En `fuente/marca.json`, poner `"publicada": true`, revisar `"dominio"` y volver a montar.
