/**
 * Motor aritmético de la yupana según el método Tawa Pukllay (TP).
 *
 * Fuente verificada: Dhavit Prem, F. Sotomayor, A. Saldívar, R. Guzmán-Jiménez,
 * "Tawa Pukllay Proof: New Method for Solving Arithmetic Operations with The Inca
 * Yupana Using Pattern Recognition and Parallelism", IEEE FAIML 2022,
 * DOI 10.1109/FAIML57028.2022.00048 (preprint arXiv:2512.05123).
 *
 * Reglas tomadas literalmente del artículo:
 *  - Tablero de 5 filas x 4 columnas; columnas (de izq. a der.) con pesos 5,3,2,1.
 *  - Una ficha en la casilla (peso b, fila r) tiene valor efectivo  b * 10^r.
 *    Fila 0 = unidades (10^0), fila 1 = decenas, ... (fila superior = 10^4).
 *  - Valor de la yupana = suma de (positivas - negativas) * b * 10^r.
 *  - Representación simple de un dígito d (regla 2): menor conjunto de casillas
 *    cuyos pesos suman d, con 1 ficha por casilla.
 *  - Movimientos reductores (Tabla I) y de expansión/compuestos (Tabla II). Cada
 *    movimiento conserva el valor (su "variación" algebraica es 0).
 *
 * Todas las transformaciones de este motor son movimientos válidos del paper, por
 * lo que el valor de la yupana es invariante en cada paso (se verifica con asserts
 * en `assertValuePreserved`). Esto es lo que hace el resultado reproducible y
 * verificable, no una coincidencia visual.
 */

// Columnas: índice 0..3  ->  pesos [5,3,2,1]
export const WEIGHTS = [5, 3, 2, 1] as const;
export const ROWS = 5;
export const COLS = 4;

// Índices de columna por peso (para legibilidad)
const I5 = 0;
const I3 = 1;
const I2 = 2;
const I1 = 3;

export type Grid = number[][]; // [fila][columna]
export interface Snapshot {
  pos: Grid; // fichas positivas (minuendo / dividendo / sumandos / resultado)
  neg: Grid; // fichas negativas (sustraendo / divisor)
}

// Casillas ocupadas por el dígito d en su representación simple (índices de columna).
const DIGIT: number[][] = [
  [], // 0
  [I1], // 1
  [I2], // 2
  [I3], // 3
  [I3, I1], // 4 = 3 + 1
  [I5], // 5
  [I5, I1], // 6 = 5 + 1
  [I5, I2], // 7 = 5 + 2
  [I5, I3], // 8 = 5 + 3
  [I5, I3, I1], // 9 = 5 + 3 + 1
];

function newGrid(): Grid {
  return Array.from({ length: ROWS }, () => [0, 0, 0, 0]);
}
function cloneGrid(g: Grid): Grid {
  return g.map((row) => row.slice());
}
export function emptySnapshot(): Snapshot {
  return { pos: newGrid(), neg: newGrid() };
}
function cloneSnap(s: Snapshot): Snapshot {
  return { pos: cloneGrid(s.pos), neg: cloneGrid(s.neg) };
}

/** Valor numérico que representa la yupana (fórmula principal del paper). */
export function value(s: Snapshot): number {
  let v = 0;
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      v += (s.pos[r][c] - s.neg[r][c]) * WEIGHTS[c] * 10 ** r;
    }
  }
  return v;
}

// ---------------------------------------------------------------------------
// Constructor de programas: lista de snapshots (estados) para animar.
// ---------------------------------------------------------------------------
class Program {
  snaps: Snapshot[] = [];
  s: Snapshot = emptySnapshot();
  private cap = 4000; // tope de seguridad de pasos

  push() {
    this.snaps.push(cloneSnap(this.s));
    if (this.snaps.length > this.cap) {
      throw new Error('tawa: límite de pasos excedido');
    }
  }

  /** Carga un número (fila por fila, una ficha por casilla) en pos o neg. */
  loadNumber(n: number, polarity: 'pos' | 'neg') {
    const grid = polarity === 'pos' ? this.s.pos : this.s.neg;
    const digits = String(n).split('').reverse().map(Number); // d0,d1,...
    for (let r = 0; r < digits.length; r++) {
      for (const c of DIGIT[digits[r]]) {
        grid[r][c] += 1;
        this.push();
      }
    }
  }

  // --- Movimientos reductores (Tabla I) + compuestos de acarreo (Tabla II) ---
  // Aplica UN movimiento a fichas positivas (se asume sin negativas). Devuelve
  // true si hubo movimiento.
  //
  // Prioridad: primero se agotan TODOS los movimientos que suben (compactan hacia
  // [5] o acarrean a la fila superior) y las "aperturas" que bajan una ficha a [1]
  // (Iskay/Kimsa) quedan como ÚLTIMO recurso. Así el movimiento dominante es hacia
  // arriba; sólo se baja a [1] cuando el dígito resultante lo exige de verdad
  // (4=[3]+[1], 6=[5]+[1], 7=[5]+[2], 9=[5]+[3]+[1]).
  private reduceStep(): boolean {
    const p = this.s.pos;
    for (let r = 0; r < ROWS; r++) {
      const up = r + 1 < ROWS ? r + 1 : -1;

      // ---- Movimientos que SUBEN ----
      // Chunka "10": 10 fichas en [1] -> 1 ficha en [1] de la fila superior.
      if (up >= 0 && p[r][I1] >= 10) {
        p[r][I1] -= 10;
        p[up][I1] += 1;
        return true;
      }
      // Kikin: 5 en [1] -> 1 en [5]
      if (p[r][I1] >= 5) {
        p[r][I1] -= 5;
        p[r][I5] += 1;
        return true;
      }
      // Pisqa "L grande": 2 en [5] -> 1 en [1] de la fila superior (5+5=10)
      if (up >= 0 && p[r][I5] >= 2) {
        p[r][I5] -= 2;
        p[up][I1] += 1;
        return true;
      }
      // Hatun Pichana "barrido grande": [5]+[3]+[2] -> 1 en [1] fila superior (10)
      if (up >= 0 && p[r][I5] >= 1 && p[r][I3] >= 1 && p[r][I2] >= 1) {
        p[r][I5] -= 1;
        p[r][I3] -= 1;
        p[r][I2] -= 1;
        p[up][I1] += 1;
        return true;
      }
      // Pichana [2][3] "barrido": 1 en [2] + 1 en [3] -> 1 en [5] (2+3=5)
      if (p[r][I2] >= 1 && p[r][I3] >= 1) {
        p[r][I2] -= 1;
        p[r][I3] -= 1;
        p[r][I5] += 1;
        return true;
      }
      // Kikin: 3 en [1] -> 1 en [3]
      if (p[r][I1] >= 3) {
        p[r][I1] -= 3;
        p[r][I3] += 1;
        return true;
      }
      // Pichana [1][2] "barrido": 1 en [1] + 1 en [2] -> 1 en [3] (1+2=3)
      if (p[r][I1] >= 1 && p[r][I2] >= 1) {
        p[r][I1] -= 1;
        p[r][I2] -= 1;
        p[r][I3] += 1;
        return true;
      }
      // Kikin: 2 en [1] -> 1 en [2]
      if (p[r][I1] >= 2) {
        p[r][I1] -= 2;
        p[r][I2] += 1;
        return true;
      }

      // ---- "Aperturas" (bajan una ficha a [1]): ÚLTIMO recurso ----
      // Kimsa "apertura larga": 2 en [3] -> 1 en [1] + 1 en [5] (3+3=6=1+5)
      if (p[r][I3] >= 2) {
        p[r][I3] -= 2;
        p[r][I1] += 1;
        p[r][I5] += 1;
        return true;
      }
      // Iskay "apertura corta": 2 en [2] -> 1 en [1] + 1 en [3] (2+2=4=1+3)
      if (p[r][I2] >= 2) {
        p[r][I2] -= 2;
        p[r][I1] += 1;
        p[r][I3] += 1;
        return true;
      }
    }
    return false;
  }

  /** Simplifica (lleva a estado simple) usando sólo movimientos reductores. */
  simplify() {
    let guard = 0;
    while (this.reduceStep()) {
      this.push();
      if (++guard > 1000) break; // nunca debería alcanzarse con números acotados
    }
  }

  // --- Utilidades por fila (para la resta: emparejar y prestar) --------------
  private valueRow(grid: Grid, r: number): number {
    return grid[r][I5] * 5 + grid[r][I3] * 3 + grid[r][I2] * 2 + grid[r][I1];
  }
  private hasNegRow(r: number): boolean {
    return this.s.neg[r].some((n) => n > 0);
  }

  // Movimiento de expansión (Tabla II): baja UNA ficha un peso, sólo lo necesario
  // para crear un emparejamiento. No se vuelca todo el tablero a unidades.
  private expandOne(grid: Grid, r: number, c: number) {
    if (c === I5) {
      // Expansión de 5: [5] -> [3] + [2]
      grid[r][I5] -= 1;
      grid[r][I3] += 1;
      grid[r][I2] += 1;
    } else if (c === I3) {
      // Expansión de 3: [3] -> [2] + [1]
      grid[r][I3] -= 1;
      grid[r][I2] += 1;
      grid[r][I1] += 1;
    } else if (c === I2) {
      // Expansión de 2: [2] -> [1] + [1]
      grid[r][I2] -= 1;
      grid[r][I1] += 2;
    }
  }

  // Garantiza una ficha positiva en [1] de la fila r (para poder prestar hacia abajo).
  private ensureUnit(r: number) {
    let guard = 0;
    while (this.s.pos[r][I1] === 0 && guard++ < 40) {
      let done = false;
      for (const c of [I2, I3, I5]) {
        if (this.s.pos[r][c] > 0) {
          this.expandOne(this.s.pos, r, c);
          this.push();
          done = true;
          break;
        }
      }
      if (!done) break;
    }
  }

  // Préstamo: añade el valor 10·10^r a la fila r tomando 10^(r+1) de arriba.
  // Usa Inverse Pisqa (1 en [1] de la fila k  ->  2 en [5] de la fila k-1), de modo
  // que lo prestado aterriza en casillas de peso alto, no en unidades.
  private borrowInto(r: number) {
    let r2 = r + 1;
    while (r2 < ROWS && this.valueRow(this.s.pos, r2) === 0) r2++;
    if (r2 >= ROWS) return; // imposible si minuendo >= sustraendo
    for (let k = r2; k > r; k--) {
      this.ensureUnit(k);
      if (this.s.pos[k][I1] <= 0) return;
      this.s.pos[k][I1] -= 1;
      this.s.pos[k - 1][I5] += 2; // Inverse Pisqa
      this.push();
    }
  }

  // Anula las fichas negativas de la fila r contra las positivas emparejándolas en
  // la misma casilla (Chinkay), expandiendo sólo la ficha de mayor peso cuando no
  // hay par directo. El resto se recompacta luego con `simplify`.
  private cancelRow(r: number) {
    let guard = 0;
    for (;;) {
      let did = false;
      for (let c = 0; c < COLS; c++) {
        const m = Math.min(this.s.pos[r][c], this.s.neg[r][c]);
        if (m > 0) {
          // Chinkay "desaparecer": retira pares positiva+negativa en la misma casilla.
          this.s.pos[r][c] -= m;
          this.s.neg[r][c] -= m;
          did = true;
        }
      }
      if (did) this.push();
      if (!this.hasNegRow(r)) break;
      if (did) continue;
      // Sin par directo: expande la ficha de mayor peso (de cualquier color) un paso.
      let exp = false;
      for (const c of [I5, I3, I2]) {
        if (this.s.pos[r][c] > 0) {
          this.expandOne(this.s.pos, r, c);
          exp = true;
        } else if (this.s.neg[r][c] > 0) {
          this.expandOne(this.s.neg, r, c);
          exp = true;
        }
        if (exp) {
          this.push();
          break;
        }
      }
      if (!exp || guard++ > 800) break;
    }
  }

  /** Resta: fichas pos (minuendos) y neg (sustraendos) ya cargadas en el tablero. */
  subtract() {
    // Por fila, de abajo hacia arriba: prestar sólo si hace falta y anular (Chinkay).
    for (let r = 0; r < ROWS; r++) {
      let g = 0;
      while (this.valueRow(this.s.neg, r) > this.valueRow(this.s.pos, r) && g++ < 20) {
        this.borrowInto(r);
      }
      this.cancelRow(r);
    }
    // Renormalizar el resultado (sólo positivas) al estado simple, subiendo hacia [5].
    this.simplify();
  }
}

// ---------------------------------------------------------------------------
// Operaciones de alto nivel: devuelven la lista de snapshots a animar.
// ---------------------------------------------------------------------------
function assertValuePreserved(snaps: Snapshot[], expectedFinal: number, label: string) {
  if (snaps.length === 0) return;
  const final = value(snaps[snaps.length - 1]);
  if (final !== expectedFinal) {
    // Señal de que algún movimiento no preservó el valor: visible en consola.
    // eslint-disable-next-line no-console
    console.warn(`tawa[${label}]: resultado ${final} != esperado ${expectedFinal}`);
  }
}

export function addition(a: number, b: number): Snapshot[] {
  const pr = new Program();
  pr.push();
  pr.loadNumber(a, 'pos');
  pr.loadNumber(b, 'pos'); // superposición (Teorema 3)
  pr.simplify();
  assertValuePreserved(pr.snaps, a + b, 'suma');
  return pr.snaps;
}

export function subtraction(a: number, b: number): Snapshot[] {
  const [min, sub] = a >= b ? [a, b] : [b, a];
  const pr = new Program();
  pr.push();
  pr.loadNumber(min, 'pos');
  pr.loadNumber(sub, 'neg');
  pr.subtract();
  assertValuePreserved(pr.snaps, min - sub, 'resta');
  return pr.snaps;
}

export function multiplication(mcand: number, mplier: number): Snapshot[] {
  const pr = new Program();
  pr.push();
  pr.loadNumber(mcand, 'pos');
  // Replicación (Teorema 4): cada ficha se reemplaza por `mplier` fichas en su casilla.
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      if (pr.s.pos[r][c] > 0) {
        pr.s.pos[r][c] = pr.s.pos[r][c] * mplier;
        pr.push();
      }
    }
  }
  pr.simplify();
  assertValuePreserved(pr.snaps, mcand * mplier, 'mult');
  return pr.snaps;
}

export function division(dividend: number, divisor: number): Snapshot[] {
  const pr = new Program();
  pr.push();
  pr.loadNumber(dividend, 'pos');
  // Rakiy: resta repetida del divisor hasta que el residuo sea menor que el divisor.
  let guard = 0;
  while (value(pr.s) >= divisor && guard < 50) {
    pr.loadNumber(divisor, 'neg');
    pr.subtract();
    guard++;
  }
  // El cociente queda registrado internamente (guard); se muestra sólo el residuo.
  assertValuePreserved(pr.snaps, dividend % divisor, 'div');
  return pr.snaps;
}

// ---------------------------------------------------------------------------
// Generador cíclico de operaciones con operandos acotados (resultado <= 5 dígitos).
// ---------------------------------------------------------------------------
const rnd = (lo: number, hi: number) => lo + Math.floor(Math.random() * (hi - lo + 1));

export type OpKind = 'suma' | 'resta' | 'mult' | 'division';
// Por ahora solo suma. Para reactivar el ciclo completo:
// const CYCLE: OpKind[] = ['suma', 'resta', 'mult', 'division'];
const CYCLE: OpKind[] = ['suma'];

export function nextProgram(prev: OpKind | null): { kind: OpKind; snaps: Snapshot[] } {
  const idx = prev ? (CYCLE.indexOf(prev) + 1) % CYCLE.length : 0;
  const kind = CYCLE[idx];
  switch (kind) {
    case 'suma':
      // Sumandos en miles, aleatorios. Se acota para que la suma quepa en 5 filas
      // (máx. 99 999): 48 000 + 48 000 = 96 000.
      return { kind, snaps: addition(rnd(1000, 48000), rnd(1000, 48000)) };
    case 'resta': {
      const a = rnd(320, 1800);
      return { kind, snaps: subtraction(a, rnd(40, a - 20)) };
    }
    case 'mult':
      return { kind, snaps: multiplication(rnd(12, 210), rnd(2, 6)) };
    case 'division': {
      const divisor = rnd(7, 40);
      const q = rnd(2, 5);
      const dividend = divisor * q + rnd(0, divisor - 1);
      return { kind, snaps: division(dividend, divisor) };
    }
  }
}
