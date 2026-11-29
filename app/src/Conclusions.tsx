import type { JourneyData } from './journey';
import { Sources, Unavailable } from './Story';

const numbers = new Intl.NumberFormat('es-PE', { maximumFractionDigits: 1 });
const patterns = [
  { name: 'Tres cantidades iguales', family: 'artesanos_tres_iguales', tolerance: '0', rule: 'Igualdad exacta', module: '20_local' },
  { name: 'Tres iguales y una mayor', family: 'productores_tres_iguales_uno_mayor', tolerance: '0.1', rule: 'Parecido local al 10 %', module: '20_local' },
  { name: 'Tres parejas contiguas', family: 'tres_pares_estatales', tolerance: '0.2', rule: 'Parecido entre parejas al 20 %', module: '21_estatal' },
  { name: 'Una pareja en un extremo', family: 'reserva_pareada_terminal', tolerance: '0.1', rule: 'Parecido entre parejas al 10 %', module: '21_estatal' },
];

export default function Conclusions({ data, error = '', extended = false }: {
  data: JourneyData | null; error?: string; extended?: boolean;
}) {
  return <div className="findings-summary">
    <div className="conclusion-answer"><span className="eyebrow mono">NUESTRA RESPUESTA</span>
      <h3>Algunas relaciones de Huánuco sí reaparecen con regularidad. La organización completa y sus significados siguen sin demostrarse.</h3>
      <p>Ese es el avance frente a un parecido a simple vista: podemos señalar qué relación encontramos, en qué registros, contra qué control y con qué límite.</p>
    </div>

    <article className="conclusion-finding">
      <h3>Encontramos cuatro formas numéricas que aparecen más de lo esperado.</h3>
      <p>Repeticiones locales y parejas como las del modelo conservan una señal después de corregir las 154 comparaciones. Estos son ejemplos de condiciones que sí superan ese control:</p>
      {data ? <div className="evidence-table-wrap"><table className="evidence-table conclusion-evidence">
        <caption>Qué encontramos frente a lo que aparece al mezclar las mismas cantidades</caption>
        <thead><tr><th>Relación buscada</th><th>En los originales</th><th>Promedio al mezclar</th><th>Condición comprobada</th></tr></thead>
        <tbody>{patterns.map(pattern => {
          const row = data.bootcamp.find(r => r.module === pattern.module && r.family === pattern.family &&
            r.metric === pattern.tolerance && r.cohort === (pattern.module === '20_local' ? 'integras_conservadoras' : 'todas_limpias') &&
            r.null === (pattern.module === '20_local' ? 'agrupacion' : 'valores_ficha'));
          return <tr key={pattern.family}><th scope="row">{pattern.name}</th><td>{row ? `${numbers.format(Number(row.observed))} de ${row.n_eligible}` : 'Sin datos'}</td><td>{row ? numbers.format(Number(row.expected_refined)) : 'Sin datos'}</td><td>{pattern.rule}</td></tr>;
        })}</tbody>
      </table></div> : <Unavailable error={error}/>}
      <p className="caption">Cada fila cuenta registros y usa su propio conjunto evaluable. Los porcentajes de parecido local y entre parejas se calculan de manera distinta. Las condiciones que no pasan siguen visibles en el capítulo de pruebas. En total son 21 contrastes positivos de cuatro familias relacionadas; no 21 descubrimientos independientes.</p>
      <p><strong>Qué significa:</strong> algunas formas de agrupar cantidades son más frecuentes de lo que explica ese control. Todavía no podemos llamar «artesanos» o «reserva militar» a sus cuerdas.</p>
      <Sources ids={['H-016']}/>
    </article>

    <article className="conclusion-finding">
      <h3>El orden de las seis categorías también deja una señal, después de corregir un error nuestro.</h3>
      <p>Con las categorías correctamente agrupadas aparecen <strong>27 registros con un orden parecido, frente a 8,4 esperados</strong> en el control que conserva los datos ausentes. Al exigir un parecido mayor quedan seis frente a uno. La prueba contempla 122 registros con estructura suficiente y conserva su señal tras la corrección de ronda.</p>
      <p><strong>Qué cambió:</strong> el descarte anterior se debía a una referencia mal agrupada. Corregirla cambió la conclusión sin aflojar los umbrales. La señal es del conjunto; ninguna pieza individual supera toda la corrección de esta prueba.</p>
      <Sources ids={['H-010','H-016']}/>
    </article>

    {extended && <>
      <article className="conclusion-finding">
        <h3>Verificamos cuentas que pueden comprobarse cuerda a cuerda.</h3>
        <p>En <strong>QU0333, de Nazca, 16 de 70 cuerdas padre con varias hijas igualan exactamente la suma de esas hijas</strong>. Por ejemplo, una cuerda de ocho se desglosa en 2 + 1 + 1 + 4. La señal se mantiene después de corregir la búsqueda en 186 registros.</p>
        <p>El auditor también redescubrió una cuenta ya publicada: en <strong>QU0131 coinciden siete de ocho columnas</strong> entre detalle y resumen, con una diferencia total de una unidad. Su valor aquí es comprobar que el método recupera una relación conocida y descarta parecidos engañosos.</p>
        <Sources ids={['H-008','H-014']}/>
      </article>

      <article className="conclusion-finding">
        <h3>Las cuentas también conectan algunas piezas entre sí.</h3>
        <p>El detector recuperó la red conocida de <strong>Puruchuco</strong> y señaló una segunda cadena en <strong>Incahuasi: QU0502 → QU0487 y QU0499</strong>. En esas dos relaciones coinciden 18 de 33 y 15 de 33 sumas de grupo; once y siete son exactas, respectivamente.</p>
        <p>La comparación se contrastó con 4 250 pares y tríos de control. Esto aporta candidatos a relaciones de detalle y resumen entre piezas; no identifica por sí solo las actividades históricas registradas ni demuestra cómo circularon los objetos.</p>
        <Sources ids={['H-012']}/>
      </article>

      <article className="conclusion-finding">
        <h3>La evidencia física conserva su señal al corregir los filtros.</h3>
        <p>En <strong>154 de 184 registros</strong>, las cuerdas anudadas son más cortas que las intactas sin nudos: una diferencia media de <strong>3,89 cm</strong>. En otra muestra, <strong>93 de 98</strong> conservan la diferencia de altura entre nudos simples de decenas y nudos de unidades.</p>
        <p>Estas mediciones son compatibles con diferencias de construcción. Se mantienen tras precisar qué registros y terminaciones incluimos, pero no demuestran una secuencia única de fabricación ni una función administrativa.</p>
        <Sources ids={['H-015','H-016']}/>
      </article>
    </>}

    <div className="conclusion-limits"><h3>Lo que esta evidencia todavía no demuestra</h3>
      <ul>
        <li><strong>No hemos identificado los oficios de las piezas arqueológicas ni una firma exclusiva del modelo completo.</strong> El orden local no coaparece por encima del azar con las otras cuatro formas. Reunir cuatro pistas tampoco supera la corrección conjunta de las doce pruebas de convergencia.</li>
        <li><strong>No todas las predicciones dieron una señal.</strong> Las razones de extractores y tejedores, la comparación tentativa de cuerdas pastorales y el vínculo entre pares iguales e hilos bicolores no muestran el exceso corregido buscado. Las diferencias regionales tampoco fueron concluyentes.</li>
        <li><strong>La jerarquía de grandes huecos queda abierta por falta de medidas.</strong> Solo 15 registros permiten elegir un mayor hueco sin empate y siete permiten elegir los dos mayores. Esa cobertura no basta para generalizar al corpus.</li>
      </ul>
    </div>
    <div className="conclusion-next"><h3>Qué dejamos para la siguiente investigación</h3>
      <p>Pruebas reproducibles y cinco piezas priorizadas para inspección: <strong>QU0552, QU0184, QU0242, QU0051 y QU0032</strong>. No son cinco desciframientos ni un ranking recalculado con las nuevas formas. QU0184 reúne orden local y tres parejas; QU0552 reúne un trío igual y una pareja extrema, con una prioridad que depende también de la dirección de sus nudos.</p>
      <p>La siguiente comprobación debe aportar contexto arqueológico y evidencia independiente para decidir si esas formas compartían una misma función.</p>
      <Sources ids={['H-003','H-016']}/>
    </div>
  </div>;
}
