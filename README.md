# S.I.G. Riego Pro

Planificación del riego de una campaña, por parcela y cultivo, con datos oficiales del SiAR.

**App:** https://sig-riego-rdc-siar-pm.vercel.app

Para cada mes del ciclo calcula cuánta agua necesita el cultivo, descuenta la lluvia y reparte el agua **realmente disponible**. Después baja ese reparto a semanas. Está pensada para el asesor y el agricultor que planifican la campaña, y complementa el plan de abonado de [plandeabonado.app](https://plandeabonado.app).

| Documento | Contenido |
|---|---|
| [Metodología](docs/metodologia.md) | Cómo se calcula cada cifra y qué es supuesto nuestro |
| [Fuentes](docs/fuentes.md) | De dónde sale cada dato y si se ha cotejado con el original. Incluye el calendario del MAPA |
| [API](docs/api.md) | Llamada `POST /api/calcular-riego` |
| [Estado del proyecto](docs/estado.md) | Qué está publicado, qué falta y qué se ha decidido |

## Cómo se usa

1. **Parcela.** Latitud y longitud. La app busca la estación SiAR más cercana.
2. **Cultivo y ciclo.** Cultivo, fechas y recursos disponibles (m³/ha). En los leñosos se elige además el tipo de plantación; en ciruelo, albaricoque, melocotonero y cerezo, la fecha de cosecha.
3. **Balance mensual.** Tabla con ETo, Kc, ETc, lluvia, necesidad neta, ajuste RDC y riego asignado.
4. **Ajuste por mes (opcional).** Porcentaje de la necesidad que se quiere regar cada mes.
5. **Plan semanal.** Riego neto por semana natural. Las dos tablas se exportan a Excel.

La app propone valores por defecto y el usuario puede cambiar las fechas, el tipo de plantación, los recursos y los porcentajes de ajuste. Lo último que se calculó se recuerda solo en ese navegador.

## El cálculo en breve

| Paso | Fórmula o dato | Origen |
|---|---|---|
| ETo | `EtPMon`, media de los últimos 36 meses cerrados | SiAR |
| Kc | Según cultivo, etapa y tipo de plantación | FAO-56 revisada (2025), con excepciones documentadas |
| ETc | ETo × Kc | FAO-56 |
| Lluvia efectiva (Pe) | `PePMon`, misma ventana de 36 meses | SiAR |
| Necesidad neta (NHn) | (ETc − Pe) × 10, en m³/ha, nunca menor que 0 | Balance mensual |
| Ajuste RDC | NHn × % del mes | Usuario, o regla de poscosecha en frutal de hueso |
| Asignado | Reparto proporcional de los recursos, sin superar la necesidad ajustada | Cálculo propio |

El detalle está en [Metodología](docs/metodologia.md).

## Cultivos y procedencia de los Kc

Hay dos listas independientes:

- **Catálogo de la app:** 138 cultivos en el desplegable, con el nombre del catálogo SIEX: 31 leñosos, 42 hortícolas, 9 leguminosas de grano y 56 extensivos y forrajeros. El nombre añade el uso cuando cambia el Kc, como en «Maíz (grano)» y «Maíz (ensilado)». La nota `_nota` de cada entrada dice de dónde sale su Kc.
- **Nuestra lista con nombres de Sativum:** 207 cultivos, solo para la API. De [Sativum](https://portal.api.itacyl.es) (ITACyL, CC BY 4.0) son **los nombres**. Los Kc y las etapas son nuestros y todavía no se han actualizado: una parte no coincide con la FAO-56 revisada. Cuatro entradas no tienen Kc de referencia y la API no las calcula: algarroba, endrino y las dos de veza panónica.

Los archivos del catálogo de la app guardan 160 entradas. Las que comparten nombre SIEX y Kc se ven una sola vez, pero todas siguen disponibles en la API por su nombre interno (`nombre`). El nombre visible está en `etiqueta` y el cultivo oficial, en `siex`.

Cuando existe un Kc local respaldado por un organismo oficial o un trabajo reconocido, prevalece sobre el de la FAO. Hoy se aplica a platanera, mango, chirimoya y níspero.

## Encaje normativo

- **RD 1051/2022, art. 6.3:** el plan de abonado debe tener en cuenta la lluvia habitual, su distribución anual y los recursos hídricos disponibles, «con el fin de programar los momentos en que se realizarán las labores de fertilización». La app aporta esos datos.
- **RD 1051/2022, anexo IX:** cita el SiAR, junto a los servicios de asesoramiento al regante, como referencia para ajustar dosis y frecuencia de riego.
- **RD 1048/2022, arts. 3.33, 42 y 43:** la ayuda «Tu plantación» calcula las anchuras que pide el ecorrégimen de cubiertas en cultivos leñosos.

El RD 1051/2022 no exige un plan de riego como documento aparte. La app es un apoyo: no sustituye al plan de abonado ni al asesor.

## Límites principales

- Es una previsión con clima medio, no un programa de riego en tiempo real. No predice el tiempo.
- Trata los recursos como agua **neta**, y así lo avisa junto al campo. La dotación suele ser bruta, a pie de finca: hay que descontar antes las pérdidas de la red de la finca y del sistema de riego.
- No simula el agua almacenada en el suelo.
- La metodología FAO-56 no se aplica a invernaderos (pág. 12).
- Tres años son pocos para la lluvia: un mes extraordinario pesa mucho en la media. Hay una serie de 10 años en preparación.

La lista completa está en [Metodología](docs/metodologia.md#límites) y los fallos conocidos, en [Estado](docs/estado.md#fallos-conocidos).

## Estructura

```
index.html                    Interfaz y cálculo de la app
api/siar_mensual.py           Consulta al SiAR y elección de estación
api/calcular-riego.js         API de cálculo para otras aplicaciones
api/ping.py                   Comprobación de servicio
cultivos_frutales.json        32 entradas de leñosos, con tipos de plantación
cultivos_horticolas.json      48 entradas de hortícolas
cultivos_leguminosas.json     10 entradas de leguminosas de grano
cultivos_extensivos.json      70 entradas de extensivos y forrajeros
cultivos_sativum.json         207 nombres de Sativum, con Kc y etapas nuestros
fechas_cosecha.json           Floración y cosecha por provincia, calculadas del MAPA
estaciones_siar.json          Copia del catálogo de 633 estaciones SiAR
scripts/fechas_cosecha.py     Genera fechas_cosecha.json
scripts/descargar_lluvia.py   Descarga 10 años de lluvia mensual
.github/workflows/            Descarga nocturna de la lluvia
```

Interfaz en HTML y JavaScript sin framework, con Chart.js y SheetJS. Funciones en Python y Node.js sobre Vercel.

## Puesta en marcha

La app se publica en Vercel al fusionar en `main`. Necesita tres variables de entorno:

| Variable | Contenido |
|---|---|
| `SIAR_BASE_URL` | `https://servicio.mapa.gob.es/siarapi` |
| `SIAR_NIF` | Usuario de la API del SiAR |
| `SIAR_PASSWORD` | Contraseña de la API del SiAR |

La descarga nocturna usa los secretos de GitHub `SIAR_NIF` y `SIAR_PASSWORD`. Nunca se escriben en el código.

`api/calcular-riego.js` llama siempre a `/api/siar_mensual` de **producción**, también desde una versión de prueba. Un cambio en `siar_mensual.py` no se ve en la API de prueba hasta publicarlo.
