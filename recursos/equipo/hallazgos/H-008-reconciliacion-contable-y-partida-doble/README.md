# H-008: Catálogo verificado de reconciliación contable, partida doble y falsos positivos en Open Quipu

| Campo | Valor |
| --- | --- |
| **ID** | `H-008` |
| **Estado** | 🟢 Validado |
| **Pregunta guía** | Nivel 3 (regularidad contable verificable vs coincidencia) y Nivel 1 |
| **Autor** | Ricardo Yrupailla Meza |
| **Fecha** | 2026-11-28 |
| **Corpus / edición** | Open Quipu **Large** (`large/quipus.sqlite`, 357 fichas L1 íntegras limpias tras excluir `n_l1 < 12`, `frac_broken > 0.25` y los 9 artefactos de `H-002`) |
| **Script reproducible** | [`analisis/13_auditoria_reconciliacion_contable.py`](../../../../analisis/13_auditoria_reconciliacion_contable.py) (complementado por [`analisis/10_contabilidad_restas_balances_periodos.py`](../../../../analisis/10_contabilidad_restas_balances_periodos.py)) |

## Resumen

Sometimos a auditoría nula estricta (`1 000` permutaciones por prueba, `NULL != 0`) tres familias de mecanismos de reconciliación contable interna candidatos en el corpus Open Quipu: (1) **cuerdas-suma de subsidiarias L2 por color**, (2) **resúmenes por anclaje `V ↔ R` y cuerdas-resumen aisladas**, y (3) **balances físicos `Debe = Haber`** (`<= 1%`, cero `NULL`, `>= 100`/lado).

La auditoría separa con precisión quirúrgica **cuatro mecanismos contables genuinos verificados (`p <= 0.01`)** de **falsos positivos de quipus gigantes** que engañan a cualquier detector sin control nulo:

1. **Balance matricial `Debe = Haber` (`QU0131` / `AS120`, Ica):** único balance estricto (`1/31` sin `NULL`, `1/59` incluso contando `no_knots` intactas como `0`). Un gap físico de `4.50 cm` separa `G1` (`8` cuerdas `= 146 087`) de `G2+G3+G4` (`24` cuerdas `= 146 088`, `Δ = −1`, `0.0007%`, `p_crd(<=obs) = 0.0010`), con **7 de 8 columnas exactas (`Δ = 0`)** emparejadas por secuencia cromática idéntica (redescubrimiento ciego del libro mayor tabular `AS120` de Ascher & Ascher).
2. **Cuerda-suma remota de subsidiarias por color (`QU0184` / `AS172`, Pachacamac):** único caso remoto verificado en 145 fichas elegibles (`#2 MB = 23 500` vs `Σ 17` subsidiarias `MB = 23 204`, `98.74%`, `99.8%` del total L2; `p_L2col(any 2%) = 0.0010`, `p_logUnif = 0.0068`).
3. **Auto-suma directa padre = `Σ` propios hijos del mismo color (`QU0270` / `UR048`, Pueblo Libre, Lima):** `#21 (AB:W) = 158 == Σ 6` subsidiarias propias `AB:W` (`[7, 48, 8, 67, 8, 20] = 158`, `0.00%`, `#1/39` máximo L1, `95.8%` del total L2; `p_L2col = 0.0020`, `p_logUnif = 0.0040`), respaldado por la nota física de Urton sobre su atadura especial.
4. **Resúmenes por anclaje `V → R` (`QU0244`, Leymebamba) y convención de cuerdas-resumen aisladas (`len(G)=1`) (`QU0239`, `QU0343`, `QU0389`, `QU0007`, `QU0006`):** `QU0244` es el único convenio estricto `V puro → R` (`#57=2 018==G6`, `#60=220==G8`, `p_val_inRV(±0, >=50) = 0.0010`); en cambio `QU0239` (Leymebamba) no es `V↔R` puro (`p = 0.247`), pero revela una convención distinta verificable donde **5/5 cuerdas aisladas** (`len(G)=1`, `>=50`) igualan grupos multi-cuerda a `±1` (`p_perm_multi = 0.0020`, `p_allL1 = 0.0010`), replicada con `p <= 0.005` en `QU0343` (Paracas), `QU0389` (control `H-002`), `QU0007` y `QU0006`.

A la vez, los controles nulos **descartan honestamente** los falsos positivos preliminares más tentadores: **`QU0048`** (`p_L2col(any 2%) = 0.765` exacto / `0.809` color base), **`QU0230`** (`406` cuerdas, `p_inRV = 0.076` con `9–11 NULL` por grupo), **`QU0233`** (`472` cuerdas), **`QU0450`** (múltiplos repetidos de `20–90`) y **`QU0079`** (`1 650` cuerdas, `p_perm_multi = 0.312`).

## Evidencia cuantitativa

### 1. Mecanismos verificados (`p <= 0.01`, `1 000` permutaciones)

| Quipu (Alias) | Procedencia | Mecanismo verificado | Evidencia numérica exacta | Control nulo |
| --- | --- | --- | --- | --- |
| **`QU0131`** (`AS120`) | Ica (Costa Sur) | Balance `Debe = Haber` / matriz por columnas tras gap `4.50 cm` | `G1 = 146 087` vs `G2+G3+G4 = 146 088` (`Δ = −1`, `0.0007%`); **7/8 columnas exactas (`Δ=0`)** con secuencia cromática idéntica | `p_crd(<=obs) = 0.0010`, `p_crd(<=1%) = 0.0020` |
| **`QU0184`** (`AS172`) | Pachacamac | Cuerda-suma remota de subsidiarias L2 por color | `#2 (MB) = 23 500` vs `Σ 17` subs `MB = 23 204` (`err = 1.26%`, `#1/31`, `99.8%` de L2) | `p_L2col(any 2%) = 0.0010`, `p_logUnif(2%) = 0.0068` |
| **`QU0270`** (`UR048`) | Pueblo Libre, Lima | Auto-suma directa padre = `Σ` propios hijos del mismo color | `#21 (AB:W) = 158 == [7,48,8,67,8,20]` (`err = 0.00%`, `#1/39`, `95.8%` de L2) | `p_L2col(any 2%) = 0.0020`, `p_logUnif(2%) = 0.0040` |
| **`QU0244`** (`LC1-257F`) | Leymebamba | Resumen estricto `V puro → R` | `#57(R)=2 018==G6(4V)`, `#60(R)=220==G8(2V)`, más `#58+#59=2 763≈G7=2 761` | `p_val_inRV(±0,>=50) = 0.0010`, `p(±0,>=20) = 0.0020` |
| **`QU0239`** (`UR010`) | Leymebamba | Cuerdas-resumen aisladas (`len(G)=1`, 4/5 `R`) | `5/5` aisladas `>=50` coinciden a `±1` (`3/5` exactas: `112, 106, 92`) | `p_perm_multi(±1) = 0.0020`, `p_allL1 = 0.0010` |
| **`QU0343`**, **`QU0389`**, **`QU0007`**, **`QU0006`** | Paracas / Chancay / s.p. | Cuerdas-resumen aisladas (`len(G)=1`) | `QU0343`: `5/8` exactas; `QU0389`: `3/5`; `QU0007`: `4/9` (`6/9 ±1`); `QU0006`: `3/5` | `p_perm_multi(±0) = 0.0010–0.0050` |

### 2. Verificación matricial columna por columna de `QU0131` (`AS120`, Ica)

| Pos. | Color (`G1..G4`) | `G1` (Resumen) | `G2` | `G3` | `G4` | `G2+G3+G4` | `Δ` |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `GG` | 25 691 | 8 731 | 11 730 | 5 230 | 25 691 | `0` |
| 2 | `LB:B` | 1 068 | 362 | 457 | 249 | 1 068 | `0` |
| 3 | `B \| LB` | 42 760 | 14 743 | 18 053 | 9 964 | 42 760 | `0` |
| 4 | `CB \| B` | 1 896 | 641 | 808 | 448 | 1 897 | `−1` |
| 5 | `B \| CB:B` | 19 274 | 6 521 | 8 220 | 4 533 | 19 274 | `0` |
| 6 | `B-GG` | 5 485 | 1 862 | 2 330 | 1 293 | 5 485 | `0` |
| 7 | `B \| B:GG` | 6 541 | 2 222 | 2 777 | 1 542 | 6 541 | `0` |
| 8 | `GG:W` | 43 372 | 14 701 | 18 475 | 10 196 | 43 372 | `0` |
| **Total** | | **146 087** | **49 783** | **62 850** | **33 455** | **146 088** | **`−1`** |

### 3. Falsos positivos descartados por control nulo

| Quipu | Prueba | Coincidencia aparente | Motivo de descarte nulo |
| --- | --- | --- | --- |
| **`QU0048`** (`108` L1, `259` L2) | Subs por color | `#18 (AB)=3 524 ≈ Σ AB*=3 533` (`0.25%`) | `p_L2col(any 2%) = 0.765` (exacto) / **`0.809`** (base); `43` cuerdas L1 `AB` saturan `[1500, 4500]`; mediana L2 `AB = 5.0`; `AB` exacto (`3 424`) coincide mejor con `#2 (W) = 3 417` de otro color. |
| **`QU0230`** (`406` L1) | `V ↔ R` | `3` hits `R→V` mayoritarios | `p_val_inRV(±1,>=20) = 0.076` (no supera `0.01`); `0` exactos en grupos puros; cada grupo objetivo tiene `9–11` cuerdas `NULL`. |
| **`QU0233`** (`472` L1) | Subs / `V↔R` | `#310 KB = 97`, `25` hits `V↔R` | Quipu gigante: `p_L2col(any) = 0.185`; en `V↔R`, `25` obs vs `16.41` esp. (`p = 0.063`). |
| **`QU0450`** (`75` L1) | `V ↔ R` | `18` hits exactos | Múltiplos repetidos (`20, 40, 60, 70, 90`): nulo espera `13.58` (`p = 0.122`). |
| **`QU0079`** (`1 650` L1) | Aisladas | `3/3` a `±1` | `227` grupos multi-cuerda saturan el rango (`2.07` esperados por azar, `p_perm_multi = 0.312`). |
| **`QU0032`**, **`QU0440`**, **`QU0108`** | Subs por color | Exactos `97`, `111`, `60` | Look-elsewhere sobre `149–177` pares quipu-color (`p_L2col(any) = 0.021–0.051`, `p_L1col = 0.206–0.861`). |

Tabla completa en [`datos/catalogo_reconciliacion_contable.csv`](./datos/catalogo_reconciliacion_contable.csv).

## Límites e interpretación honesta

- **Balances `Debe = Haber` estrictos son excepcionales (`1/31`, o `1/59` contando `no_knots` como `0`):** el filtro exploratorio sin nulo (script `10`) produjo 17 candidatos a `gap >= 2 cm`, pero casi todos involucran valores pequeños (`~100`), múltiples cortes o cuerdas `NULL`; bajo auditoría estricta solo **`QU0131` (`AS120`)** sobrevive con contundencia.
- **Un mismo código de anclaje (`R`/`V`) no opera igual en todos los quipus:** `QU0244` separa bloques puros `V` de un bloque resumen `R`, mientras `QU0239` usa cuerdas aisladas `len(G)=1` (4/5 `R`, 1/5 `V`). Documentar esta distinción evita sobregeneralizar.
- **`QU0131` (`AS120`)** ya es un libro mayor clásico en la literatura (Ascher & Ascher); su valor metodológico aquí es demostrar que nuestro auditor ciego con nulos lo redescubre como único positivo estricto mientras rechaza el ruido del resto del corpus.

## Cómo reproducir

```bash
python3 analisis/13_auditoria_reconciliacion_contable.py
# (Opcional) barrido exploratorio complementario:
python3 analisis/10_contabilidad_restas_balances_periodos.py
```
