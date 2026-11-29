# Metodología de desarrollo y organización del proyecto

Esta nota describe cómo organizamos Quipu Brothers: recursos, registros de hallazgos, cambios y privacidad. El método estadístico y sus resultados se explican en el Reto y los informes científicos. Esta página no reemplaza esos informes.

## Estructura de recursos

La [guía del repositorio](../../../AGENTS.md) establece estas convenciones:

| Lugar | Función |
| --- | --- |
| `recursos/oficiales/` | Fuentes originales de la organización; el corpus restringido vive en `data/`, ignorado por Git. |
| `recursos/equipo/borradores/<persona>/` | Exploración personal; avisar antes de editar la de otra persona. |
| `recursos/equipo/notas/` | Notas compartidas, auditorías, comparaciones y decisiones. |
| `recursos/equipo/hallazgos/` | Registros H-00X con evidencia, estado, límites y reproducción. |
| `analisis/` | Scripts, protocolos y pruebas de investigación. |
| `app/` | Interfaz y API; presentación de resultados existentes. |
| `infra/` | Código de despliegue y control de acceso, separado de secretos y estado local. |

Origen, función y autorización de publicación son decisiones distintas. Una carpeta llamada «oficial» no es por sí sola un mecanismo de privacidad.

## Registro de hallazgos

El [índice de hallazgos](../hallazgos/README.md) y su [plantilla](../hallazgos/PLANTILLA.md) describen el mecanismo:

1. Una observación con evidencia obtiene un ID correlativo y una carpeta `H-00X-nombre/`.
2. `README.md` registra autores, fecha, pregunta, edición del corpus, piezas, uso de IA, descripción, evidencia, controles, incertidumbre y reproducción.
3. `datos/` conserva únicamente evidencia derivada publicable; `figuras/`, las visualizaciones. No se copia el corpus.
4. Se añade el registro al índice y el cambio se conserva en Git con autoría individual.
5. Las revisiones actualizan el estado y la explicación, manteniendo el historial y las correcciones.

Los estados distinguen candidato, en validación, validado, no concluyente y descartado. Una p ajustada alta no basta para descartar un patrón. Los negativos, errores corregidos y límites también quedan registrados; no todos los borradores deben convertirse en un hallazgo.

## Privacidad de datos y documentos críticos

El [código](../../../LICENSE) tiene licencia MIT; eso no autoriza redistribuir el corpus. Las [bases](../../../BASES.md) mantienen restricciones propias sobre los datos.

- `.gitignore` excluye el corpus, archivos de entorno, claves de servicio y estados/variables privados de Terraform. Esto reduce publicaciones accidentales; no cifra archivos ni despublica un archivo ya versionado.
- `.dockerignore` permite explícitamente los archivos que necesita la aplicación. La imagen no contiene el corpus, credenciales ni estados locales.
- Los datos oficiales se leen sin modificarlos. Se separan las salidas detalladas de trabajo de los resultados derivados destinados a documentación y presentación.
- La configuración de despliegue utiliza almacenamiento privado para el corpus y un secreto de acceso separado de la imagen y de Terraform.
- El enlace con fragmento de acceso se intercambia por una sesión firmada y con vencimiento. El servidor protege páginas y API; sus registros omiten URL, cookies y cuerpos de petición.
- El lector de fuentes abre una lista fija de documentos públicos del proyecto y notas autorizadas. No acepta rutas arbitrarias, no sirve `.env`, claves ni estados, y no ofrece descarga del corpus.
- La API local de desarrollo escucha en localhost. El acceso por sesión se aplica al servidor de despliegue privado.

El enlace es una credencial que puede reenviarse: se comparte solo con visitantes autorizados. No se incluyen aquí tokens reales, credenciales ni el contenido de documentos sensibles. Los detalles de implementación y pruebas están en [infra/README.md](../../../infra/README.md).

## Desarrollo y trazabilidad

La guía del equipo sitúa la gestión de tareas en Linear. Git conserva cambios y autoría; las notas y hallazgos conservan el estado de la evidencia. Los scripts de cálculo, la API, la interfaz y el despliegue tienen responsabilidades separadas.

Las comprobaciones se eligen según el cambio: integridad y resultados de datos, fidelidad de las tablas presentadas, compilación de interfaz y pruebas de acceso privado y rutas permitidas. Las instrucciones permanecen en los README correspondientes. Los cambios de método y las correcciones no se ocultan en la presentación.

El [README principal](../../../README.md) declara el uso de IA por herramienta, componente y contribución. Las reglas, referencias y definiciones deben poder explicarse en palabras propias, conforme a las bases.

## Páginas del proyecto

La raíz abre el Reto. La navegación compartida permite pasar a Slides, Reto, Recorrido y Metodología. El recorrido original conserva su entrada `recorrido.html`; la metodología es una página única de desarrollo, sin una línea de tiempo de investigación.

Uso de IA: Codex (OpenAI), componente de navegación y metodología de desarrollo; organización y redacción a partir de AGENTS, BASES, plantilla/índice de hallazgos y controles de privacidad existentes. No se ejecuta investigación científica nueva en esta nota.
