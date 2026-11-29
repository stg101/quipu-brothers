# Coincidencias parciales: aprovechar lo observado sin completar lo desconocido

Codex (OpenAI), 29 de noviembre de 2026: implementación del módulo 35, pruebas y documentación; declarado por componente en el README.

**No se excluían todos los quipus dañados.** La cohorte conservadora de 331 permite cierto daño global y enmascara las cuerdas no utilizables. QU0120 ya muestra una coincidencia en un tramo legible de una pieza con datos desconocidos en otros sectores; esos desconocidos no son todos cuerdas físicamente rotas.

La cohorte sí excluye piezas por daño global, enlaces incompletos o tamaño. La revisión local 31/33 recuperó oportunidades en ellas, pero seguía buscando dos bloques grandes. Una pieza puede carecer de esos bloques y conservar un trío, una pareja o colores.

## Ampliación por característica

El [módulo 35](../../../analisis/35_vectores_parciales.py) genera **576 perfiles de fichas ×18 características**, con disponibilidad separada. Mantiene fuera 11 artefactos, sin descartar piezas enteras por longitud o daño global.

- Pares y tríos usan ventanas locales conocidas. Puede observarse un trío aunque otra cuerda del mismo grupo esté dañada.
- La pareja final usa las dos últimas cuerdas; una desconocida no se sustituye por una pareja interior.
- Color y construcción tienen su propia cobertura y pueden ser observables aunque falte el valor numérico.
- Una suma de grupo requiere todas sus cantidades conocidas. No se trata la suma parcial como total verdadero.
- Las relaciones padre–hijas requieren padre e hijas pertinentes observados y con terminaciones utilizables.
- Los huecos se describen con las mediciones disponibles y su cobertura; no se inventan ceros.

Los números desconocidos, rotos o sin enlace siguen siendo NA. Los ceros registrados utilizables siguen siendo ceros. U de terminación se conserva como *unfinished*, según el diccionario oficial.

## Cobertura recuperada

| Característica | Evaluables | Dentro de las 331 | Fuera de las 331 |
| --- | ---: | ---: | ---: |
| Pares intragrupo | 396 | 250 | **146** |
| Tríos intragrupo | 314 | 213 | **101** |
| Trío + mayor | 242 | 173 | **69** |
| Tres pares en seis cuerdas | 198 | 150 | **48** |
| Pareja final | 113 | 68 | **45** |
| H6 con cuatro/cinco sumas completas de seis | 120 | 106 | **14** |
| Cambios de color | 565 | 331 | **234** |
| Relaciones padre–hijas completas | 314 | 208 | **106** |

**Son oportunidades de evaluación, no hallazgos significativos.** Las 101 piezas adicionales permiten evaluar tríos; no se afirma que las 101 los contengan. Fuera de la cohorte hay piezas cortas y otras exclusiones, además de dañadas.

Los indicadores numéricos de ventanas usan cantidades ≥10. Puede haber datos conocidos fuera de ese rango; eso se distingue de daño o ausencia de información. Las definiciones actuales no se sustituyen retrospectivamente por las de pruebas anteriores.

## Valores y disponibilidad son archivos distintos

| Estado | Significado |
| --- | --- |
| `observado` | Se pudo calcular; 0 puede ser un negativo observado. |
| `no_evaluable` | La evidencia pertinente es insuficiente o desconocida. |
| `no_aplica` | No existe la estructura mínima necesaria para la medida. |
| `fuera_rango` | Hay datos, pero ninguna ventana/cantidad entra en el rango declarado. |
| `base_nula` | Una medida relativa no está definida porque su referencia observada es cero. |

Una celda vacía es NA. El soporte registra ventanas posibles, observadas y evaluadas, o posiciones conocidas. Son vectores **por pieza**: los motivos pueden aparecer en lugares distintos. No prueban una arquitectura co-localizada; para eso se conservan los testigos 32/33/34.

## Descriptores nuevos que requieren calibración

El H6 parcial compara cuatro o cinco sumas completas dentro de una ventana fija de seis grupos. Conserva las posiciones desconocidas; no las elimina y desplaza las posteriores. No identifica ocupaciones.

Con cuatro puntos es fácil obtener correlaciones altas por azar y se buscaron varias ventanas y orientaciones. **Un rho parcial de 1 no es mejor evidencia que uno completo de 0,9.** Requiere controles con la misma máscara, cantidad observada y selección repetida. Las p anteriores de H6 no se transfieren.

También se registra si tres pares tienen la secuencia mayor–menor–intermedio, o reversa. Es un descriptor específico del ejemplo estatal; todavía no una firma validada.

## Vectores y clusters

La matriz alimenta la [exploración complementaria ya ejecutada](./clusters-y-similares-ejecutados.md): 292 piezas con cobertura suficiente para clustering y 571 representantes para vecinos. El módulo 37 busca analogías por categorías sobre partes conocidas de las 576 fichas. No se imputan vacíos; se publican pesos por familia, cobertura compartida y sensibilidades a documentación y construcción. P-valores y pertenencia al Top 5 no son rasgos para agrupar.

## Reproducción

```sh
python3 -m unittest discover -s analisis -p 'test_35_*.py'
python3 analisis/35_vectores_parciales.py
```

Archivos: [valores](./datos/vectores-parciales/35_vectores_parciales.csv), [disponibilidad](./datos/vectores-parciales/35_disponibilidad.csv), [soporte](./datos/vectores-parciales/35_soporte.csv), [cobertura](./datos/vectores-parciales/35_cobertura.csv) y [diccionario, límites y hashes](./datos/vectores-parciales/35_esquema.json).

Se lee Medium/Large en solo lectura. Se exportan descriptores derivados, sin inventarios de cuerdas ni tablas crudas. La cohorte principal y las p anteriores permanecen identificadas; las nuevas oportunidades no heredan su validación.
