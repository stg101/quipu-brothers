# Presentación histórica independiente

Importada selectivamente de `presentacion-historia`, commit `2dae5b9fd9ad10a0455ba8969530cb96f2ab8d22`.

Los cuatro archivos de la presentación se conservan idénticos a esa revisión:

- `index.html`: historia animada.
- `personajes.js`: ilustraciones SVG.
- `evidencia.html`: cuadro de evidencia de esa presentación.
- `evidencia-datos.js`: resultados derivados que consume ese cuadro.

No se importaron `analisis/jp30`–`jp34`, `analisis/resultados/` ni las referencias nuevas de la rama. No se modificaron los scripts, hallazgos, datos, conclusiones ni páginas existentes del proyecto.

Las cifras y dictámenes de esta presentación se conservan como llegaron de la rama; esta integración no los recalcula ni los reaudita. Sus universos y criterios son propios y no sustituyen los resultados auditados de Reto o Recorrido. La procedencia del archivo de datos sigue indicada en `generado_por`; los scripts referidos se pueden consultar en el commit de origen, pero no forman parte de esta importación.

## Ver en local

Desde la raíz del repositorio:

```sh
python3 -m http.server 5175 --bind 127.0.0.1 --directory historia
```

Abrir <http://127.0.0.1:5175/>. Se sirve únicamente esta carpeta. Las tipografías se solicitan a Google Fonts y tienen fuentes de respaldo si no hay conexión.

La presentación permanece separada del build y del despliegue actuales. No cambia la navegación de las páginas existentes.

## Autoría y uso de IA

La rama original declara Claude Code (Anthropic) para el guion, ilustraciones, programación y cuadros de evidencia. Codex (OpenAI) realizó únicamente la integración selectiva, verificó la identidad de los cuatro archivos y sus dependencias locales, y documentó el alcance.
