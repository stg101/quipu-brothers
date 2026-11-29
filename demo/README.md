# Demo Interactiva — Quipu Brothers (Hackatón Global del Quipu 2026)

Aplicación web estática autocontenida (sin dependencias externas ni backend obligatorio) para explorar en vivo las evidencias verificadas del pipeline `analisis/01`–`18` y los hallazgos `H-001`–`H-012`.

## Cumplimiento de bases (sección 8)

- **No redistribuye el dataset crudo de Open Quipu.**
- Todos los datos visuales provienen de [`demo/data/quipu_demo_bundle.json`](./data/quipu_demo_bundle.json) (y su envoltorio `quipu_demo_bundle.js`), generados de forma 100% reproducible por [`analisis/18_exportar_datos_demo.py`](../analisis/18_exportar_datos_demo.py) únicamente con métricas estadísticas derivadas, agregados de red y 10 especímenes de caso de estudio.

## Cómo abrirla en vivo

### Opción 1 — Directo en el navegador (cero servidor)

Abre [`demo/index.html`](./index.html) directamente en Chrome, Firefox o Edge.

### Opción 2 — Servidor local (recomendado para compartir / grabar demo)

```bash
python3 -m http.server 8080 --directory demo
# Abrir http://localhost:8080
```

### Regenerar el paquete de datos derivados (requiere corpus local)

```bash
python3 analisis/18_exportar_datos_demo.py
```

## Vistas incluidas (navegables con clic o teclas `1`–`5`)

1. **Auditor Anti-Espejismos (Pregunta 3):** switch en vivo *Sin auditoría Large* vs *Con auditoría Large + Nulos FWER*, embudo `600 → 356 → 153`, tabla forense de los 9 artefactos expulsados y duelo interactivo de 6 espejismos descartados.
2. **Espectro Benford y Top 5 (Preguntas 1 y 2):** scatter plot interactivo de 282 quipus limpios + `QU1001` (percentil 99.6) con toggle de los 9 artefactos y tarjetas clicables del Top 5 (`QU0552`, `QU0184`, `QU0242`, `QU0051`, `QU0032`).
3. **Visualizador de Quipus (cuerda por cuerda):** renderizado SVG con colores textiles, patrones *barber-pole* (`:`), cuerdas vacías (`no_knots`), gaps físicos, anclajes `R/V`, dirección `S/Z`, subsidiarias `L2`, resaltado de pruebas matemáticas y comparador con Huánuco (`QU1001`).
4. **Redes Contables y 24 Pares:** Puruchuco (3 niveles, `14/14` columnas), Incahuasi (2 cadenas paralelas `QU0492` + `QU0502→QU0487/QU0499 -47` e impuestos fijos), red de 24 pares duplicados y anatomía de las 42 plantillas repetidas.
5. **Gramática Imperial del Color y Sierra vs. Costa:** separación de reglas pan-imperiales vs. costeñas, contraste binario Sierra vs. Costa (`R/V`, `L2/L1`, `L3+`) y asimetría mecánica de nudos `L` vs `S` (`16.13×`).
