# Quipu Brothers — Hackatón Global del Quipu 2026

Solución del equipo **Quipu Brothers** para la [Hackatón Global del Quipu 2026](https://hackatonquipu.com/bases) (Cusco, 27-29 de noviembre de 2026).

El objetivo del evento es lograr un avance verificable en el desciframiento del quipu a partir de un modelo etnohistórico de referencia y un corpus arqueológico. Las bases completas están en [`BASES.md`](./BASES.md).

## Referencia principal para las hipótesis

El documento rector para interpretar los patrones de trabajo es [**Algoritmo Detalle — Modelo Huánuco**](<./recursos/oficiales/Algoritmo.Bootcamp/Algoritmo Detalle.md>), incorporado por el equipo. Reúne el desglose estatal/local, las seis categorías, la reserva, la lectura de parciales y total, la jerarquía de espacios y la distinción propuesta entre planificación y ejecución. Se contrasta con las [diapositivas transcritas](./recursos/oficiales/Algoritmo.Bootcamp/Algoritmo.Bootcamp.md) y el CSV oficial, sin modificar estos originales.

Sus afirmaciones orientan las hipótesis; no sustituyen su comprobación arqueológica. Se distingue el esquema ideal de 4 000, la suma literal de los 23 servicios (3 880) y el CSV ampliado (4 028 en cuerdas principales). La auditoría de referencia es reproducible con `python3 analisis/22_auditoria_referencia_bootcamp.py`. El espaciado del modelo está marcado como ilustrativo y no se usa como medición física.

## Pregunta guía

- **Pregunta principal:** **Nivel 3** — *¿Cómo demostrar que las correspondencias identificadas responden a una regularidad verificable y no a una coincidencia?*
- **Preguntas secundarias:** **Nivel 1** (patrones estructurales, numéricos y cromáticos compatibles con el modelo y gramática pan-imperial) y **Nivel 2** (selección y evidencia del Top 5 del género de planificación: `QU0552`, `QU0184`, `QU0242`, `QU0051`, `QU0032`).

| Nivel | Pregunta |
| --- | --- |
| 1 | ¿Qué quipus del corpus presentan patrones estructurales, numéricos y cromáticos compatibles con el modelo etnohistórico? |
| 2 | ¿Cuáles son los cinco quipus arqueológicos del corpus que mejor representan el género del modelo etnohistórico y qué evidencias sustentan su selección? |
| 3 | ¿Cómo demostrar que las correspondencias identificadas responden a una regularidad verificable y no a una coincidencia? |

## Estructura del repositorio

```
.
├── analisis/                       # Scripts Python reproducibles (01–25, solo lectura sobre el corpus)
├── app/                            # Demo React y API Python
├── infra/                          # Cloud Run + bucket privado + sesión por enlace (Terraform)
├── recursos/
│   ├── oficiales/                  # Referencias oficiales (data/ ignorado por git)
│   └── equipo/                     # Notas, borradores y hallazgos (H-001–H-016)
├── BASES.md                        # Bases y reglas oficiales de la hackatón (referencia)
├── LICENSE                         # Licencia MIT
├── netlify.toml                    # Configuración de Netlify: publica app/
└── README.md                       # Este archivo
```

## Reproducción

La demo local se ejecuta con `cd app && npm ci && npm run dev`; ver [`app/README.md`](./app/README.md). La infraestructura Postgres anterior fue retirada. El nuevo [`infra/README.md`](./infra/README.md) prepara el alojamiento de la demo completa en Cloud Run con acceso por enlace, bucket privado y Secret Manager; no requiere Postgres.

Se conserva `netlify.toml` del remoto, que publica `app/` sin build. Esa configuración histórica **no ejecuta la demo React con su API Python**: el despliegue requiere una configuración específica y respetar las restricciones del corpus. La demo documentada aquí se sirve localmente.

### Requisitos

- Python 3.11+ (`numpy`, `scipy` — ver [`analisis/requirements.txt`](./analisis/requirements.txt))
- Corpus oficial descargado localmente en `recursos/oficiales/data/` (ignorado por git)

### Pasos

```bash
# 1. Clonar el repositorio
git clone <url-del-repo>
cd quipu-brothers

# 2. Descargar el corpus oficial Open Quipu y el modelo Huánuco (no redistribuido aquí)
bash recursos/oficiales/descargar-corpus.sh

# 3. Instalar dependencias de análisis
python3 -m venv .venv && source .venv/bin/activate
pip install -r analisis/requirements.txt

# 4. Ejecutar el pipeline reproducible (Rondas 1–6; ver analisis/README.md)
python3 analisis/01_controles_nulos_h6.py
python3 analisis/02_detector_planificacion.py
python3 analisis/03_taxonomia_y_auditoria_large.py
python3 analisis/04_nulo_multidimensional.py
python3 analisis/05_desciframiento_interno.py
python3 analisis/06_variables_constructivas_large.py
python3 analisis/07_leymebamba_nulo_interquipu.py
python3 analisis/08_leymebamba_autopsia_rv.py
python3 analisis/09_clustering_geografia_y_tasas.py
python3 analisis/10_contabilidad_restas_balances_periodos.py
python3 analisis/11_incahuasi_y_pares_duplicados.py
python3 analisis/12_gramatica_del_color.py
python3 analisis/13_auditoria_reconciliacion_contable.py
python3 analisis/14_patrones_modelo_huanuco_nulos.py
python3 analisis/15_subsidiarias_topcords_noknots_pares.py
python3 analisis/16_planificacion_benford_sierra_costa_nudos.py
python3 analisis/17_redes_interquipu_y_plantillas.py
python3 analisis/19_m6_topcords_arboles_y_constructivo.py
# Auditoría Bootcamp (Algoritmo Detalle.md: referencia, categorías locales, arquitectura estatal, sensibilidad H-015, Holm-154 y cruces)
python3 analisis/22_auditoria_referencia_bootcamp.py
python3 analisis/20_categorias_locales_bootcamp.py
python3 analisis/21_arquitectura_estatal_bootcamp.py
python3 analisis/21_arquitectura_estatal_bootcamp.py --permutations 4999 --out-dir /tmp/quipu-bootcamp-audit/state-b4999
python3 analisis/23_sensibilidad_fisica_bootcamp.py
python3 analisis/24_multiplicidad_conjunta_bootcamp.py
python3 analisis/25_cruce_bootcamp_color_region_convergencia.py
```

## Uso del corpus

> Qué quipus se usaron, cómo se filtraron o muestrearon y qué evidencias se obtuvieron.
> **El corpus oficial no se redistribuye en este repositorio** (prohibido por las bases, sección 8). Aquí solo se documenta su uso.

- **Ediciones empleadas:** Open Quipu **Medium** (600 quipus, 587 fichas con nivel 1, 52 706 cuerdas con subsidiarias y espaciados) y **Large** (38 tablas OKR/Ascher para auditoría física de terminaciones, nudos, direcciones `S`/`Z`, anclajes `R`/`V`, torsión, posiciones verticales y `NOTES`), contrastadas contra la reconstrucción del **Modelo de Huánuco (`QU1001`)**.
- **Filtrado y taxonomía reproducible ([`H-002`](./recursos/equipo/hallazgos/H-002-taxonomia-y-auditoria-medium-vs-large/README.md)):** de las 587 fichas L1, se clasificaron y excluyeron 379 fichas (217 fragmentarias/escasas, 84 seriadas cromáticas, 43 tallies planos, 33 sumación y 2 planas), aislando **208 `protocolo_multibloque`** (donde cae `QU1001`). La auditoría en `large` expuso **9 falsos positivos** de "múltiplos de 10" por rotura física (62–90% rotos), desplazamiento ×10 en `NOTES` o nudos `TF` recodificados (`QU0434`), dejando un universo limpio de `U2 = 150`–`153` protocolos íntegros.
- **Evidencias principales:**
  - Regularidad estadística robusta de **ordenamiento jerárquico de magnitudes** en grupos OKR (`z = +7.54`, `p = 0.0005`, 1 999 permutaciones de grupos intactos) junto con límites demostrados frente a `H6` y el número 6 ([`H-001`](./recursos/equipo/hallazgos/H-001-jerarquia-magnitudes-y-controles-nulos/README.md)).
  - **Convergencia multidimensional condicional y Top 5 consolidado ([`H-003`](./recursos/equipo/hallazgos/H-003-qu0552-y-top5-genero-planificacion/README.md)):** bajo 10 000 permutaciones estratificadas en `U2`, 5 fichas alcanzan `≥ 4` señales vs `1.543` esperadas (`p = 0.0077`, `Bonf-6 = 0.0462`), lideradas por **`QU0552`** (`FWER = 0.0127`, condicional a `S3`; densidad 100% tercios+`m20`, `p_mix = 7.1e-9`) junto a **`QU0184`** (`18/18` en sensibilidad), **`QU0242`** (`18/18`), **`QU0051`** (`10/18`) y **`QU0032`** (triple cerradura constructiva).
  - **Desciframiento contable interno y censo constructivo en `Large` ([`H-004`](./recursos/equipo/hallazgos/H-004-desciframiento-interno-y-variables-constructivas-large/README.md)):** en `QU0184`, la cabecera `#2 = 23 500 (MB)` totaliza sus 17 subsidiarias `MB = 23 204` (`98.7%`); `TWIST`/`FIBER` presentan `0` biparticiones limpias en 281 quipus íntegros; solo 4/153 protocolos muestran triple cerradura alineada (`QU0552`, `QU0032`, `QU0452`, `QU0374`); y los tres candidatos de Leymebamba (`QU0242`, `QU0241`, `QU0244`) forman un paquete físico atado en el cordón principal.
  - **Caso de contraste de Sierra — Leymebamba `LC1-257` ([`H-005`](./recursos/equipo/hallazgos/H-005-leymebamba-lc1-257-resumen-vr-y-nulo-interquipu/README.md)):** segundo desciframiento contable interno confirmado en `QU0244` (convenio `V detalle → R resumen`: `G6 = 2 018 = #57`, `G8 = 220 = #60`, `G7 = 2 761 ≈ #58+#59 = 2 763`), mientras el control nulo inter-quipu (1 000 lotes externos, FWER66) descarta vínculos contables entre piezas atadas por encima del azar.
  - **Deducciones fijas de Incahuasi y red de 21 pares físicos duplicados ([`H-006`](./recursos/equipo/hallazgos/H-006-incahuasi-impuestos-y-pares-duplicados/README.md)):** las restas de cuantía fija (`a - d = c`, `d >= 5`) se concentran exclusivamente en Incahuasi (`6/29` vs `0/558` resto del corpus, Fisher `p = 8.58e-9`; `5/7` significativos a `p = 0.002` en nulo permutacional), con jerarquía contable de 2 niveles descifrada en el *Quipu del Maní* (`QU0492`); además se certifican **21 pares físicos distintos** de "doble contabilidad" (`RR = 13.86×` intra-sitio vs inter-sitio, `p = 0.0008`), reuniendo pares dispersos entre Lima–Gotemburgo–Toronto (`QU0048`↔`QU0346`↔`QU0223`) y París–Lima (`QU0094`↔`QU0571`), tras exponer un duplicado de catálogo inédito en OKR (`QU0118`↔`QU0458`).
  - **Gramática imperial del color ([`H-007`](./recursos/equipo/hallazgos/H-007-gramatica-imperial-del-color/README.md)):** sobre `356` quipus íntegros (`39 650` cuerdas), el color actúa como sintaxis estructural: co-segmentación en bordes de grupo (`OR = 4.15`, `p = 8.8e-19`), blanco `W` como apertura (`OR = 2.76`) y mayor valor (`AUC = 0.573`), `:` barber-pole como cierre (`OR = 1.76`; `W:KB` `OR = 2.54`, validando `#26 = 500 W:KB` de Huánuco y `QU0552`), `-` moteado en el interior (`OR = 0.40`), giro a `KB` en L2/L3+ (`4.31×`/`7.23×`) y acoplamiento masivo `Color ↔ R/V` (`z = +23.64`) y `Color ↔ S/Z` (`z = +15.69`, `p = 0.0005`).
  - **Catálogo verificado de reconciliación contable y falsos positivos ([`H-008`](./recursos/equipo/hallazgos/H-008-reconciliacion-contable-y-partida-doble/README.md)):** bajo `1 000` permutaciones estrictas se verifican `QU0131` (`AS120`, único balance `Debe = Haber` `1/31`: `146 087` vs `146 088` con `7/8` columnas exactas), `QU0184` (única cabecera remota de subsidiarias por color, `p = 0.0010`), `QU0270` (auto-suma directa padre = 6 propios hijos `158 == 158`, `p = 0.0020`), `QU0244` (`V → R` puro) y la convención de cuerdas-resumen aisladas (`len(G)=1`) en `QU0239`, `QU0343`, `QU0389`, `QU0007` y `QU0006`; se descartan honestamente falsos positivos de quipus gigantes (`QU0048` `p = 0.809`, `QU0230` `p = 0.076`, `QU0079` `p = 0.312`).
  - **Clustering, geografía anti-museo, tasas exactas y perfiles proporcionales repetidos ([`H-009`](./recursos/equipo/hallazgos/H-009-clustering-geografia-tasas-y-perfiles-repetidos/README.md)):** el clustering ciego (`Ward K = 6`, `Silhouette = 0.089`, `p = 0.33`) no revela escuelas naturales y expone sesgo de colección (`C6`); en cambio, la asociación geográfica multivariada sobrevive incluso permutando dentro del mismo museo (`p_Holm = 0.0155`), `3` quipus muestran cuotas porcentuales exactas (`QU0552`, `QU0269`, `QU0153`, `FWER = 0.0192`), **`42/119`** fichas repiten perfiles proporcionales posicionales (`FWER = 0.0062` en Top 10) y `37` exhiben continuidad `lag-1` entre grupos consecutivos (descartando calendario de `365`/`730` días).
  - **Pruebas formales de `presentacion-resumen.md` / `Algoritmo Detalle.md`, separadores `no_knots`, `Top Cords` y pares numéricos ([`H-010`](./recursos/equipo/hallazgos/H-010-patrones-huanuco-subsidiarias-noknots-y-pares/README.md)):** se confirman la simetría adyacente multiescala global (`55/309`, `p_R6A = 0.006`), el **exceso agregado del perfil ordinal local canónico `H6 = [360, 440, 240, 180, 40, 120]`** tras corregir el vector de referencia en el script `14` (`27` a `rho >= 0.85` y `6` a `rho >= 0.95`, `p_R6A = 0.036` en ambos nulos; `0` fichas pasan FWER de ronda y sin atribución de oficios), `no_knots` como separadores de borde (`43.8%` vs `36.3%`, `p = 0.002`), `Top Cords` como sumadoras adyacentes (`20` quipus tras corregir adyacencia y `okr_level = 1, cls = 'T'`; detalle nulo en `H-013`) y que los pares duplicados copian números sin fijar color (`0–31%`); se mantienen descartados honestamente ratios `2:1`/`10:1` (`p = 0.086`), `bloques_declarados`, forma en "U", economía cromática vs `m10` y "efecto 68 azul".
  - **Índice exploratorio de planificación/ejecución (Benford), Sierra vs. Costa y falsación `Par/Impar ↔ S/Z` ([`H-011`](./recursos/equipo/hallazgos/H-011-planificacion-benford-sierra-costa-y-nudos/README.md)):** el `71.4%` de las 126 fichas de los sitios foco Lima/Ica no alcanza los umbrales operativos de planificación del índice, mientras `QU1001` está en el percentil `99.6`. Esto describe números, no valida función histórica ni el «98%» de la exposición. Se observan contrastes Sierra/Costa (`R/V` `95.0%` vs `21.8%`, `L2/L1` `3.3×`) y reglas cromáticas compartidas o limitadas al conjunto costeño; también se documenta que la asociación aparente `Par/Impar ↔ S/Z` desaparece al controlar el tipo de nudo.
  - **Redes inter-quipu de consolidación y anatomía de las 42 plantillas ([`H-012`](./recursos/equipo/hallazgos/H-012-redes-puruchuco-incahuasi-y-42-plantillas/README.md)):** el detector ciego con `4 250` controles nulos redescubre al 100% Puruchuco (`3` niveles, `14/14` columnas exactas), descubre una **2.ª cadena jerárquica en Incahuasi** (`QU0502 → QU0487/QU0499 -47`, `p = 0.0010`), certifica `3` nuevos pares físicos (`QU0423↔QU0424`, `QU0161↔QU0191`, `QU0209↔QU0410` → `24` pares) y clasifica las 42 plantillas de `H-009` (incluido `QU0027` con escalamiento exacto `12:4:2:1`).
  - **Plantilla panregional `M = 6` + `Top Cords` adyacentes, árboles multicolores `L1 = ∑ L2` y evidencia física constructiva no circular ([`H-013`](./recursos/equipo/hallazgos/H-013-plantilla-m6-y-top-cords-adyacentes/README.md), [`H-014`](./recursos/equipo/hallazgos/H-014-arboles-multicolores-l2-y-microestructura/README.md), [`H-015`](./recursos/equipo/hallazgos/H-015-evidencia-fisica-constructiva-large/README.md)):** en universo limpio `U1`, la plantilla posicional `M = 6` sobrevive control anti-museo (`1` quipu/museo, `p = 0.0225`; `9/9` quipus del clúster concentran subsidiarias en ranuras `2–4`), y **`46/127` `Top Cords` adyacentes** igualan exactamente a su grupo (`p = 0.0005`, `32/46 = 69.6%` en `M = 6`); al permitir cambio de color padre→hija (`80.35%`), **`QU0333`** (`UR113`, Nazca, `16/70` multi-hija, `Bonf-186 = 0.0093`) emerge como único árbol multicolor verificado tras Bonferroni (junto a espejos `1-a-1` `QU0246`/`QU0427`, acoplamiento `Color–Cuota` anti-Simpson `p = 4.4e-4` y cuartetos `ABAB` `p = 0.003`); y en `Large` se prueba el pre-corte uniforme de cuerdas (`CORD_LENGTH` anudadas `−4.07 cm`, `150/174` excluyendo `U`, y `−3.89 cm`, `154/184`, `p = 1.37e-21` admitiendo `U` *unfinished*), la grilla métrica estrictamente no circular `S` vs `L/E` (`146/153`, `AUC = 0.910` legado; y auditada estrictamente en `U1` + terminaciones no-`B` con `U` en **`93/98`, `AUC = 0.9118`, `p = 2.26e-22`** y sin `U` en **`88/93`, `AUC = 0.9080`, `p = 5.56e-21`**) y el empaquetado de `24 × 4 = 96` cuerdas con canutos en `QU0368`.
  - **Auditoría integral del modelo Huánuco (`Algoritmo Detalle.md`), categorías locales/estatales por separado, multiplicidad Holm-154 y cruces color/región/convergencia ([`H-016`](./recursos/equipo/hallazgos/H-016-auditoria-bootcamp-local-estatal-y-multiplicidad/README.md)):** con tolerancias prefijadas (`0/5/10/20%`), escala libre y corrección conjunta **Holm-154** (`B = 4 999` homogéneo en `20 + 21`), sobreviven **`21/154`** contrastes (`Holm-154 = 0.0308`) agrupados en 4 familias morfológicas correlacionadas: triples aprox. iguales (análogo *artesanos*, agrupación y orden intragrupo), trío igual + uno mayor / `[1,1,1,1.5]` al `20%` (análogo *productores*), tres pares contiguos distintos al `20%` (análogo bloque estatal) y pareja terminal bidireccional (`5/10/20%`). Sin exceso observado en extractores (`[2,1,2,1]` / razón repetida), tejedores (`10:1`), proxies de subsidiaria `1:6`, complementariedad dual bicolor `:`/`-` (agotada en terminales, `Holm_bilat = 0.0252`) ni contraste Sierra vs. Costa (`Holm >= 0.449`, reserva terminal presente en `17.1%` de Lima/Ica); jerarquía espacial no concluyente por baja cobertura (`15`/`7` fichas con huecos únicos). En `N = 331` hay co-ocurrencia parcial de motivos de repetición/pares (`>= 3`: `10` vs `3.79`, `Holm-12 = 0.007`), con un nulo independiente que no controla el solapamiento lógico entre motivos; cuatro motivos no superan Holm-12 (`0.164`). **`H6` no co-ocurre por encima del azar con los otros 4 motivos** (`p >= 0.14`); ningún patrón identifica ocupaciones históricas.

## Declaración de uso de IA

De acuerdo con la sección 9 de las bases, se declara **qué herramientas de IA se usaron y en qué partes**. Esta tabla es un documento vivo: **cada vez que la IA interviene en una parte nueva del proyecto, se agrega una fila** (herramienta · parte/componente · qué hizo). El equipo puede explicar cualquier módulo en sus propias palabras.

| Herramienta de IA | Parte / componente | Qué hizo |
| --- | --- | --- |
| Codex (OpenAI) | Infraestructura de alojamiento privado (`infra/`, `.dockerignore`, `.gitignore`) | Revisión de `/home/santiago/experiments/cines/infra` como referencia organizativa (Terraform + Docker + script de despliegue); implementación propia de Cloud Run, bucket privado de solo lectura, Secret Manager, servidor de frontend/API con sesiones firmadas y vencimiento por enlace, exclusión del corpus del build y pruebas de acceso/rutas. No se copiaron estado, credenciales ni recursos de cines. |
| Codex (OpenAI) | Integración de cambios remotos y demo (`README.md`, `app/README.md`, `app/package.json`) | Resolución de conflictos entre la eliminación remota de Terraform/Postgres y la demo nueva, conservando ambos historiales; retiro de comandos y dependencias de la base de datos eliminada y aclaración del alcance de la configuración histórica de Netlify. |
| Codex (OpenAI) | Exploraciones complementarias de evidencia (`app/src/EvidenceExplorations.tsx`, capítulos React, `app/demo/server.py` y pruebas) | Comparación numérica Huánuco–QU0184, esquemas de controles con huecos fijos, ejemplo de tolerancia sincronizado con los gráficos, inspección de hijas dentro de una suma y estabilidad de candidatos en 18 configuraciones; reproducción puntual del detector17 para cotejar ejemplos completos de conexiones entre QU0502 y QU0487/QU0499, servidos en solo lectura por una ruta acotada sin copiar cuerdas al bundle ni exportar el corpus. Se conservan las explicaciones y conclusiones; no implementa un juego ni introduce resultados inferenciales. |
| Codex (OpenAI) | Gráficos estadísticos didácticos de la demo (`app/src/StatisticalCharts.tsx`, `app/demo/build_chart_summary.py`, API y `H-016/datos/intervalos_controles_154.csv`) | Visualización de variación de controles mediante intervalos centrales de conteos, comparación de las cuatro tolerancias con selección sincronizada y agrupación de los 21 contrastes positivos en cuatro familias; extracción reproducible de solo intervalos agregados de las corridas20/21 homogéneas, cotejo con Holm-154 publicado, pruebas de integridad y etiquetas accesibles. No recalcula inferencias ni simula distribuciones para el dibujo. |
| Codex (OpenAI; subagente de revisión estadística) | Reorientación de la demo/presentación al modelo Bootcamp (`app/src/BootcampChapters.tsx`, `journey.ts`, API y documentación), actualización física y corrección de convergencia (`analisis/25_*`, `H-016`) | Construcción y revisión didáctica del orden explicativo modelo → integridad → relaciones locales/estatales → alcance; explicación autocontenida para el jurado, ejemplos con cantidades reales, etiquetas, factores y sumas antes de presentar proporciones; vista breve de cuatro capítulos y recorrido completo, rediseño del capítulo final como historia visual (una cuerda → relaciones entre piezas → modelo frente al corpus), gráficos con ejemplos y unidades explícitos, cierre compacto y detalles ampliables; integración inicial de un ejemplo de reordenación y un esquema seleccionable para distinguir cuerdas intactas sin nudos, rotas y valores no registrados; controles por tolerancia/cohorte/nulo con lectura de los 154 contrastes públicos, fuente principal accesible, distinción entre positivos/negativos/no contrastables, corrección de cifras físicas y del descarte H6 antiguo; Holm conjunto de las 12 pruebas de convergencia preservando Holm por bloque y límites por solapamiento; validación de compilación, API, renderizado y pruebas. |
| Antigravity / Gemini (Google; subagentes coordinados) | Cierre de auditoría Bootcamp: sensibilidad física `H-015` (`analisis/23_*`), multiplicidad conjunta Holm-154 (`analisis/24_*`, refinamiento `B=4999` en `21_*`), cruces color/región/convergencia (`analisis/25_*`) e integración documental (`H-010`, `H-015`, `H-016`, índices) | Auditoría en solo lectura de `H-015` (reproducción `34/34` del legado, cuantificación con/sin `U` y corrección de alcance de `strict_tiers` en `U1`+no-`B`), cálculo de Holm conjunto sobre `154` contrastes (`20+21`) con refinamiento Monte Carlo homogéneo `B=4999`, pruebas nulas de complementariedad dual cromática (`:`/`-`), contraste Sierra vs. Costa estratificado por tamaño y convergencia de 5 motivos + Top 5, tests unitarios (`test_23`, `test_24`, `test_25`) y redacción/actualización de `H-010`, `H-015`, `H-016`, `README.md` y `analisis/README.md`. |
| Codex (OpenAI; subagentes coordinados) | Auditoría de referencia y cobertura del Bootcamp (`analisis/14_*`, `20_*`, `21_*`, `22_*`) | Contraste del documento principal con CSV y diapositivas; corrección de referencia local del script 14; pruebas separadas por categorías locales y bloque estatal, tolerancias prefijadas, nulos de composición/orden/espacio y revisión de cobertura e invariancia; ejecución reproducible y documentación de resultados y límites. |
| Codex (OpenAI) | Demo de investigación (`app/src/`, `app/demo/`, configuración React/Vite) | Diseño e implementación del recorrido visual, primer capítulo interactivo de H-001, transiciones con Motion, selector de coincidencias, lectura local del CSV oficial de Huánuco y SQLite Medium, pruebas de reproducción de las 52 coincidencias y documentación de límites. |
| Codex (OpenAI) | Narrativa documentada y accesibilidad de la demo (`app/src/journey.ts`, capítulos React y API de hallazgos) | Revisión del índice y los 15 hallazgos, pipeline de análisis, notas y guías del equipo; reconstrucción editorial por rondas en ocho capítulos verticales, interacciones con resultados publicados, enlace a documentos originales, revisión de tamaños y contraste, y comprobación de navegación y lectura en navegador. |
| Claude Code (Anthropic) | Infraestructura del repo | Estructura del repositorio, `.gitignore`, licencia MIT, `AGENTS.md`. |
| Claude Code (Anthropic) | Documentación | Extracción y formateo de las bases a `BASES.md`, redacción del README y de los READMEs de recursos. |
| Claude Code (Anthropic) | Recursos / corpus | Catálogo del corpus Open Quipu y script de descarga (`recursos/oficiales/descargar-corpus.sh`). |
| Claude Code (Anthropic) | Gestión de tareas | Creación de las tareas iniciales en Linear. |
| Claude Code (Anthropic) | Infraestructura y base de datos (`app/`, `infra/`; retiradas) | Scaffold de Terraform (Postgres privado en GCP), migraciones Kysely del esquema del corpus y loader Python (`db/load.py`), posteriormente eliminados al descartar estos componentes. |
| Codex (OpenAI) | Retiro de infraestructura y aplicación | Eliminación de `infra/` y del contenido de `app/`, y actualización de la documentación por decisión del equipo. |
| Codex (OpenAI) | Configuración de Netlify | Creación de `netlify.toml` para publicar `app/` sin build y documentación de los requisitos del despliegue. |
| Codex (OpenAI) | Resolución de conflictos del README | Integración de las actualizaciones de investigación del remoto conservando `infra/` eliminada, `app/` vacía y la configuración de Netlify; ajuste de referencias a la demo retirada. |
| Antigravity (Google / Gemini) | Análisis de patrones y hallazgos (`recursos/equipo/hallazgos/H-001` a `H-005`) | Experimentos exploratorios sobre el corpus Medium/Large, pruebas nulas por permutación/binomial y redacción de fichas de hallazgos. |
| Antigravity / Gemini (Google) | Transcripción de la presentación (`recursos/oficiales/presentacion.md`) | Extracción de audio con `ffmpeg` y transcripción íntegra a Markdown del video de inauguración y presentación del modelo (`presentacion.mp4`). |
| Antigravity / Gemini (Google) | Orquestación de investigación, taxonomía y auditoría forense (`analisis/03_taxonomia_y_auditoria_large.py`, `H-002`, `H-003`) | Coordinación del loop de Rondas 1–4 sobre Medium + Large, diseño de la taxonomía estructural de 587 fichas, auditoría forense de `QU0552` (`S→Z` y rotura a 8 cm) y descarte de artefactos de rotura/codificación en `large/quipus.sqlite`; redacción de fichas `H-001`–`H-005` y empaquetado reproducible en `analisis/`. |
| Codex (OpenAI) | Controles nulos y pruebas anti-artefacto (`analisis/01_controles_nulos_h6.py`, `H-001`) | Barrido de patrones cromáticos `A-B-A-B-A-B`, pruebas permutacionales (1 999 permutaciones) para 1A/1B/1C, test de especificidad de las 360 permutaciones de `H6`, nulo estricto de grupos intactos, contraste del número 6 y cruce con cuotas. |
| Claude Code (Anthropic) | Detector de aritmética de planificación y auditoría inicial (`analisis/02_detector_planificacion.py`, `H-003`) | Evaluación de firmas numéricas y macro-partición (con descarte autocrítico de 50/50 y coseno `P15`), cálculo de tasa base empírica (34.6%) y p-valores binomiales por ficha, detección inicial de `QU0552` y auditoría de metadatos/notas en `large/quipus.sqlite`. |
| Codex (OpenAI) | Nulo multidimensional y auditoría de sensibilidad (`analisis/04_nulo_multidimensional.py`, `H-003`) | 10 000 permutaciones estratificadas en `U1`/`U2`, p-valores individuales y FWER (con control dependiente `S2/S5` + observabilidad `S/Z`), corrección geométrica del ancho `9.3 cm` de G6 y densidad de tercios en `QU0552`, y barrido de sensibilidad en 18 configuraciones del Top 5. |
| Claude Code (Anthropic) | Desciframiento interno y auditoría `S↔Z` (`analisis/05_desciframiento_interno.py`, `H-003`, `H-004`) | Comprobación contable de `QU0184` (`#2 = 23 500 MB` ≈ 17 subs `MB = 23 204`, 98.7%), descarte nulo de la hipótesis `×3 ≈ 28 000` (14.2% al azar), descarte de `QU0442` como inventario y auditoría de `TWIST`/`ATTACHMENT`/dirección de nudos en los quipus `S↔Z`. |
| Antigravity / Gemini (Google) | Censo de variables constructivas en `Large` (`analisis/06_variables_constructivas_large.py`, `H-002`, `H-004`) | Censo de `ATTACHMENT` (`R↔V`), `TWIST`, `FIBER` y saltos verticales de nudos sobre los 153 protocolos limpios, exposición del 9.º artefacto (`QU0434`, nudos `TF`), identificación de las 4 triples cerraduras constructivas, detección de `QU0505` (`17R→15V`) y verificación del paquete vinculado de Leymebamba (`QU0242`/`QU0241`/`QU0244`). |
| Codex (OpenAI) | Control nulo inter-quipu de Leymebamba (`analisis/07_leymebamba_nulo_interquipu.py`, `H-005`) | Comparación de los lotes `LC1-257` (6 piezas y trío atado `C/D/F`) y `LC1-109` (8 piezas) contra 1 000 lotes externos nulos (FWER66), demostrando ausencia de vínculos contables inter-quipu significativos tras corrección múltiple y ajuste monótono en `QU0240`. |
| Claude Code (Anthropic) | Autopsia física y etnohistórica de Leymebamba (`analisis/08_leymebamba_autopsia_rv.py`, `H-005`) | Extracción de notas Urton/Brezine, mapas `R`/`V` y `S`/`Z`, comprobación de subsidiarias no totalizadoras y análisis de los bloques `V` frente al resumen `11R` en `QU0244` (`LC1-257F`). |
| Antigravity / Gemini (Google) | Síntesis de Leymebamba y verificación del resumen `V→R` (`H-005`) | Censo inicial de los 22 quipus de Leymebamba, identificación de las coincidencias exactas `G6 = 2 018 = #57`, `G8 = 220 = #60` y `G7 = 2 761 ≈ #58+#59 = 2 763` en `QU0244`, y documentación de `H-005`. |
| Codex (OpenAI) | Clustering no supervisado, geografía anti-museo y tasas/perfiles proporcionales (`analisis/09_clustering_geografia_y_tasas.py`, `H-009`) | Evaluación de clustering `Ward`/`average` + PCA y exposición del sesgo de colección `C6`, PERMANOVA geográfica con permutación intra-museo (`1 999` perms), pruebas FWER (`9 999` perms) de tasas porcentuales exactas (`QU0552`, `QU0269`, `QU0153`) y perfiles proporcionales repetidos (`42/119` fichas). |
| Claude Code (Anthropic) | Contabilidad de restas/impuestos, balances y continuidad entre grupos (`analisis/10_contabilidad_restas_balances_periodos.py`, `H-006`, `H-009`) | Prueba permutacional (`500` perms) de restas de cuantía fija `a - b = c` (`5/7` significativos en Incahuasi), exploración de balances por gap y cuerdas-suma, y prueba `lag-1` de autocorrelación entre grupos (`37` fichas) junto con el descarte de la hipótesis calendárica `12`/`24` grupos. |
| Antigravity / Gemini (Google) | Auditoría de Incahuasi y catálogo de 21 pares físicos duplicados (`analisis/11_incahuasi_y_pares_duplicados.py`, `H-006`) | Test de Fisher sobre Incahuasi (`6/29` vs `0/558`, `p = 8.58e-9`), decodificación de 2 niveles en *Quipu del Maní* (`QU0492`), inventario de 23 quipus extra en `Large`, búsqueda global de pares con `10 000` permutaciones (`RR = 13.86×`), detección del duplicado OKR inédito `QU0118`↔`QU0458` y certificación de reuniones transcontinentales. |
| Antigravity / Gemini (Google) | Gramática imperial del color (`analisis/12_gramatica_del_color.py`, `H-007`) | Pruebas intra-ficha e intra-grupo sobre `356` quipus (`39 650` cuerdas): co-segmentación en bordes (`OR = 4.15`), rol posicional y numérico de `W`, `:` (`W:KB`), `-` y `KB` en L2/L3+, acoplamiento `Color ↔ R/V` y `Color ↔ S/Z`, y exposición de la paradoja de Simpson en cuerdas `T`. |
| Antigravity / Gemini (Google) | Auditoría estricta de reconciliación contable, partida doble y consolidación Ronda 5 (`analisis/13_auditoria_reconciliacion_contable.py`, `H-006`–`H-009`) | Auditoría de `1 000` permutaciones sobre balances `Debe = Haber` (`QU0131`), subsidiarias por color (`QU0184`, `QU0270`, descarte de `QU0048`), `V→R` (`QU0244`, descarte de `QU0230`) y cuerdas-resumen aisladas (`QU0239`, `QU0343`, `QU0389`, `QU0007`, `QU0006`); redacción de fichas `H-006`–`H-009` y empaquetado reproducible de `analisis/09`–`13`. |
| Antigravity / Gemini (Google) | Resumen visual interno de Rondas 1–6 (`recursos/equipo/notas/estado-investigacion-rondas-1-6.html`) | Generación de la presentación HTML autocontenida para el equipo con el embudo de filtros, hallazgos verificados de Rondas 1–6 (`H-001`–`H-012`), falsos positivos descartados y mapa de estado del repositorio. |
| Codex (OpenAI) | Pruebas formales de `presentacion-resumen.md` con FWER y máscara fija (`analisis/14_patrones_modelo_huanuco_nulos.py`, `H-010`) | Evaluación con `1 999` permutaciones de simetría adyacente multiescala (`55/309`, `p_R6A = 0.006`), orden monótono (`p_R6A = 0.036`), ratios vecinos `2:1`/`5:1`/`10:1`, economía cromática, perfil ordinal de 6 categorías y forma en "U" con nulo de máscara fija. |
| Claude Code (Anthropic) | Auditoría de subsidiarias, Top Cords, `no_knots` y pares duplicados (`analisis/15_subsidiarias_topcords_noknots_pares.py`, `H-010`) | Prueba intra-quipu del "efecto 68 azul" y redondez `L1` vs `L2`, auditoría inicial de Top Cords (corregida luego para adyacencia física y `okr_level = 1, cls = 'T'`), demostración de `no_knots` como separadores de borde (`p = 0.002`) y autopsia cromática/constructiva de los pares duplicados (color `0–31%`, deltas `±10` en `QU0094↔QU0571`). |
| Antigravity / Gemini (Google) | Espectro Benford, contraste Sierra vs. Costa y microestructura de nudos (`analisis/16_planificacion_benford_sierra_costa_nudos.py`, `H-011`) | Construcción del índice Planificación vs. Ejecución Local (validación §4.4: `71.4%` museos Lima/Ica orgánicos), contraste binario Sierra vs. Costa (`R/V`, `L2/L1`, pan-imperialidad `H-007`), medición de la asimetría `L` vs `S` (`16.13×`) y falsación forense del espejismo `Par/Impar ↔ S/Z`. |
| Antigravity / Gemini (Google) | Detector ciego de redes inter-quipu, anatomía de las 42 plantillas y consolidación Ronda 6 (`analisis/17_redes_interquipu_y_plantillas.py`, `H-010`–`H-012`) | Calibración nula de `4 250` pares/tríos inter-sitio, redescubrimiento ciego de Puruchuco (3 niveles), hallazgo de la 2.ª cadena paralela de Incahuasi (`QU0502→QU0487/QU0499`), certificación de `3` nuevos pares físicos, clasificación operativa de las 42 plantillas de `H-009` (`QU0027` `12:4:2:1`), documentación de `H-010`–`H-012` y empaquetado de `analisis/14`–`17`. |
| Antigravity / Gemini (Google) | Re-validación y consolidación de `M = 6` + `Top Cords`, árboles multicolores `L1 = ∑ L2` y pruebas físicas no circulares (`analisis/19_m6_topcords_arboles_y_constructivo.py`, corrección `analisis/15`, `H-013`–`H-015`) | Auditoría forense y filtrado de aportes exploratorios (descartando artefactos de rotura, hallazgos duplicados y prueba circular `100` vs `10`), corrección del emparejamiento adyacente de `Top Cords` en `script 15`, re-validación anti-museo de `M = 6`, pruebas Bonferroni-186 (`20 000` perms) sobre `QU0333`/`QU0246`, `Color–Cuota` pareado anti-Simpson, permutación intra-grupo de `ABAB`, `CORD_LENGTH` borde vs interior, grilla no circular `S` vs `L/E` y documentación de `H-013`–`H-015`. |
| Antigravity / Gemini (Google) | Guía maestra autocontenida de estadística e investigación (`recursos/equipo/notas/guia-estadistica-1-pagina.html`) | Redacción y visualizaciones interactivas en 15 escalones autocontenidos (Parte I: deducción desde cero de permutaciones, `p`, `α`, `FWER`/`BH-FDR`, `z`, `OR`, Paradoja de Simpson, Benford y `PERMANOVA`; Parte II: recorrido completo de Rondas 1–6, hallazgos `H-001`–`H-012` y respuestas al jurado). |

> Pendiente de declarar conforme se avance: láminas finales del pitch.

## Equipo

**Quipu Brothers**

- Ricardo Yrupailla Meza
- David Yrupailla Meza
- Jean Paul Yrupailla Meza
- Luigui Mamani Rojas

## Licencia

Distribuido bajo licencia [MIT](./LICENSE), compatible con lo exigido en la sección 8 de las bases.
