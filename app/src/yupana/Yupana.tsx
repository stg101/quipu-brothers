/**
 * Yupana animada (Tawa Pukllay) — tablero reutilizable.
 *
 * Dibuja el tablero 5x4 (pesos 5,3,2,1) en SVG y anima las fichas mientras el
 * motor (./engine) recorre sus programas. Sin stepKey conserva el ciclo continuo;
 * con stepKey avanza un estado por cambio de clave, sin temporizador.
 * Sin dependencias externas: sólo React (framework de la app) + SVG + CSS.
 *
 * No muestra nombres, números, operaciones ni controles: sólo el tablero y las
 * semillas calculando continuamente, como pide el encargo.
 */
import React, { useEffect, useRef, useState } from 'react';
import { ROWS, COLS, WEIGHTS, type Snapshot, nextProgram, type OpKind } from './engine';

// --- Geometría del tablero -------------------------------------------------
const CELL = 58; // casilla cuadrada
const GAP = 8;
const PAD = 18;
const BOARD_W = COLS * CELL + (COLS - 1) * GAP + PAD * 2;
const BOARD_H = ROWS * CELL + (ROWS - 1) * GAP + PAD * 2;
const SEED_R = 5.5;

// Centro (x,y) de la casilla (fila r, columna c). Fila 0 (unidades) abajo.
function cellCenter(r: number, c: number) {
  const x = PAD + c * (CELL + GAP) + CELL / 2;
  const y = PAD + (ROWS - 1 - r) * (CELL + GAP) + CELL / 2;
  return { x, y };
}

// Posiciones de las semillas dentro de una casilla (rejilla centrada).
function seedSlots(cx: number, cy: number, count: number): { x: number; y: number }[] {
  if (count <= 0) return [];
  const cols = Math.min(4, Math.ceil(Math.sqrt(count)));
  const rows = Math.ceil(count / cols);
  const step = Math.min(13, (CELL - 14) / Math.max(cols, rows));
  const slots: { x: number; y: number }[] = [];
  for (let i = 0; i < count; i++) {
    const rr = Math.floor(i / cols);
    const cc = i % cols;
    const rowItems = Math.min(cols, count - rr * cols);
    const x = cx + (cc - (rowItems - 1) / 2) * step;
    const y = cy + (rr - (rows - 1) / 2) * step;
    slots.push({ x, y });
  }
  return slots;
}

// Puntos (huecos) decorativos que marcan el peso de cada casilla (5,3,2,1).
function weightDots(cx: number, cy: number, weight: number): { x: number; y: number }[] {
  const layouts: Record<number, [number, number][]> = {
    1: [[0, 0]],
    2: [[-0.5, 0], [0.5, 0]],
    3: [[-0.7, 0.4], [0, -0.5], [0.7, 0.4]],
    5: [[-0.7, -0.6], [0.7, -0.6], [0, 0], [-0.7, 0.6], [0.7, 0.6]],
  };
  const s = 15;
  return (layouts[weight] || []).map(([dx, dy]) => ({ x: cx + dx * s, y: cy + dy * s }));
}

// --- Reconciliación de semillas (para que se deslicen entre casillas) ------
interface Seed {
  id: number;
  x: number;
  y: number;
  pol: 1 | -1;
  dying?: boolean;
  born?: boolean;
}
interface Slot {
  x: number;
  y: number;
  pol: 1 | -1;
}

function snapshotSlots(s: Snapshot): Slot[] {
  const slots: Slot[] = [];
  for (let r = 0; r < ROWS; r++) {
    for (let c = 0; c < COLS; c++) {
      const { x, y } = cellCenter(r, c);
      for (const [grid, pol] of [[s.pos, 1], [s.neg, -1]] as const) {
        const n = grid[r][c];
        if (n > 0) {
          for (const p of seedSlots(x, y, n)) slots.push({ x: p.x, y: p.y, pol });
        }
      }
    }
  }
  return slots;
}

let SEED_ID = 1;

/** Empareja semillas previas con los destinos nuevos (misma polaridad, más cerca). */
function reconcile(prev: Seed[], targets: Slot[]): Seed[] {
  const alive = prev.filter((s) => !s.dying);
  const result: Seed[] = [];
  const used = new Set<number>();
  for (const pol of [1, -1] as const) {
    const avail = alive.filter((s) => s.pol === pol);
    const tgs = targets.filter((t) => t.pol === pol);
    const takenAvail = new Array(avail.length).fill(false);
    const assigned = new Array(tgs.length).fill(-1);
    const dist2 = (i: number, t: Slot) => (avail[i].x - t.x) ** 2 + (avail[i].y - t.y) ** 2;

    // Pase 1: fija las semillas que NO se mueven (misma posición). Evita que una
    // semilla "robe" la identidad de otra y parezca deslizarse sin motivo.
    for (let ti = 0; ti < tgs.length; ti++) {
      for (let i = 0; i < avail.length; i++) {
        if (takenAvail[i]) continue;
        if (dist2(i, tgs[ti]) < 1) {
          assigned[ti] = i;
          takenAvail[i] = true;
          break;
        }
      }
    }
    // Pase 2: el resto de destinos toma la semilla disponible más cercana (movimiento real).
    for (let ti = 0; ti < tgs.length; ti++) {
      if (assigned[ti] >= 0) continue;
      let best = -1;
      let bestD = Infinity;
      for (let i = 0; i < avail.length; i++) {
        if (takenAvail[i]) continue;
        const d = dist2(i, tgs[ti]);
        if (d < bestD) {
          bestD = d;
          best = i;
        }
      }
      if (best >= 0) {
        assigned[ti] = best;
        takenAvail[best] = true;
      }
    }
    // Construye el resultado
    for (let ti = 0; ti < tgs.length; ti++) {
      const t = tgs[ti];
      if (assigned[ti] >= 0) {
        const b = avail[assigned[ti]];
        used.add(b.id);
        result.push({ ...b, x: t.x, y: t.y, born: false });
      } else {
        result.push({ id: SEED_ID++, x: t.x, y: t.y, pol, born: true });
      }
    }
  }
  // Semillas previas no reutilizadas: se desvanecen, pero deslizándose hacia el
  // punto de fusión (la semilla superviviente más cercana de su color). Así un
  // acarreo como Pisqa (2 en [5] -> 1 en el nivel superior) o una anulación se ven
  // como una fusión suave y no como un salto brusco.
  const survivors = result.slice();
  for (const s of alive) {
    if (used.has(s.id)) continue;
    let tx = s.x;
    let ty = s.y;
    let bestD = Infinity;
    for (const w of survivors) {
      if (w.pol !== s.pol) continue;
      const d = (w.x - s.x) ** 2 + (w.y - s.y) ** 2;
      if (d < bestD) {
        bestD = d;
        tx = w.x;
        ty = w.y;
      }
    }
    result.push({ ...s, x: tx, y: ty, dying: true });
  }
  return result;
}

// --- Componente ------------------------------------------------------------
export default function Yupana({ stepKey, compact = false }: { stepKey?: string; compact?: boolean } = {}) {
  const [seeds, setSeeds] = useState<Seed[]>([]);
  const prevKind = useRef<OpKind | null>(null);
  const program = useRef<Snapshot[]>([]);
  const step = useRef(0);
  const lastKey = useRef<string | null>(null);
  const movements = useRef(0);
  const seedsRef = useRef<Seed[]>([]);
  seedsRef.current = seeds;

  const reduced =
    typeof window !== 'undefined' &&
    window.matchMedia &&
    window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const interval = reduced ? 950 : 620;
  const controlled = stepKey !== undefined;

  function advance(initial = false) {
    if (step.current >= program.current.length) {
      const { kind, snaps } = nextProgram(prevKind.current);
      prevKind.current = kind;
      program.current = snaps;
      // La miniatura empieza con un estado cargado del mismo programa.
      const loaded = initial ? snaps.findIndex(s => snapshotSlots(s).length >= 5) : 0;
      step.current = Math.max(0, loaded);
    }
    const snap = program.current[step.current++];
    setSeeds(prev => reconcile(prev, snapshotSlots(snap)));
  }

  useEffect(() => {
    if (stepKey === undefined || lastKey.current === stepKey) return;
    const initial = lastKey.current === null;
    lastKey.current = stepKey;
    if (!initial) movements.current++;
    advance(initial);
  }, [stepKey]);

  useEffect(() => {
    if (controlled) return;
    let timer: number;
    const tick = () => {
      advance();
      timer = window.setTimeout(tick, interval);
    };
    timer = window.setTimeout(tick, 300);
    return () => window.clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [controlled, interval]);

  const transition = reduced ? 'none' : 'transform .5s cubic-bezier(.4,.1,.2,1), opacity .45s ease';

  return (
    <div className={`yupana-stage${compact ? ' yupana-compact' : ''}`} data-yupana-movement={controlled ? movements.current : undefined}>
      <svg
        className="yupana-board"
        viewBox={`0 0 ${BOARD_W} ${BOARD_H}`}
        width={BOARD_W}
        height={BOARD_H}
        role="img"
        aria-label={compact ? 'Yupana animada que acompaña la lectura' : 'Yupana inca animada calculando con el método Tawa Pukllay'}
      >
        {/* casillas con sus huecos de peso */}
        {Array.from({ length: ROWS }).flatMap((_, r) =>
          Array.from({ length: COLS }).map((__, c) => {
            const { x, y } = cellCenter(r, c);
            return (
              <g key={`cell-${r}-${c}`}>
                <rect
                  className="yupana-cell"
                  x={x - CELL / 2}
                  y={y - CELL / 2}
                  width={CELL}
                  height={CELL}
                  rx={9}
                />
                {weightDots(x, y, WEIGHTS[c]).map((d, i) => (
                  <circle key={i} className="yupana-hole" cx={d.x} cy={d.y} r={2} />
                ))}
              </g>
            );
          }),
        )}
        {/* semillas */}
        {seeds.map((s) => (
          <circle
            key={s.id}
            r={compact ? 8 : SEED_R}
            className={
              'yupana-seed ' +
              (s.pol === 1 ? 'is-pos' : 'is-neg') +
              (s.born ? ' is-born' : '')
            }
            style={{
              transform: `translate(${s.x}px, ${s.y}px)`,
              transition,
              opacity: s.dying ? 0 : 1,
            }}
          />
        ))}
      </svg>
    </div>
  );
}
