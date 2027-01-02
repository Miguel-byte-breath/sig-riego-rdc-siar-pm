# Estado del proyecto

A 2 de enero de 2027. Lo publicado coincide con la rama `main`.

## Publicado

| Cambio | PR |
|---|---|
| Longitudes de las estaciones SiAR bien leídas | [1](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/1) |
| Coma o punto decimal en latitud, longitud y recursos | [2](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/2) |
| Última parcela usada, con aviso y botón para borrarla | [3](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/3) |
| Descarga nocturna de 10 años de lluvia (aún no la usa la app) | [4](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/4) |
| 39 hortícolas con Kc de la FAO-56 revisada | [5](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/5) y [6](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/6) |
| Cítricos: tipos de plantación y Kc por temporada | [7](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/7) y [9](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/9) |
| Caqui, otros 13 frutales y 5 leguminosas | [10](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/10) |
| Fecha de cosecha y riego tras la cosecha en frutal de hueso | [11](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/11) |
| Un solo porcentaje de ajuste RDC por mes | [12](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/12) |
| «Tu plantación» por suelo cubierto y cubiertas de la PAC | [13](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/13) |
| Los 18 cultivos que faltaban y el almendro tradicional | [14](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/14) |
| Retirada la consulta a AEMET, que ya no se usaba | [16](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/16) |
| Nombres y códigos del catálogo SIEX, y nota de dotación neta | [18](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/18) |
| 18 cultivos SIEX más, y aviso en la API de los que no tienen Kc de referencia | [19](https://github.com/Miguel-byte-breath/sig-riego-rdc-siar-pm/pull/19) |

El catálogo de la app muestra 138 cultivos con su nombre SIEX. Las 160 entradas de sus archivos llevan anotado el origen de su Kc. No todos tienen una fuente externa: ver [Fuentes](fuentes.md#kc-que-no-son-de-la-fao-56).

## Decisiones

| Tema | Decisión |
|---|---|
| Referencia de Kc | FAO-56 revisada (2025), no la de 1998 |
| Kc locales | Prevalecen si los respalda un organismo oficial o un trabajo reconocido |
| Cultivo sin fila | Se asimila a uno con parentesco cercano y se dice |
| Cultivo sin Kc de referencia | No se calcula y la API dice por qué. Hoy: algarrobo, endrino y alverja húngara (en Sativum, veza panónica) |
| Valores por defecto | Siempre hay uno y el usuario puede cambiarlo |
| Agua disponible | Se conserva como centro del cálculo, junto a la ETc. La dotación es agua bruta, a pie de finca |
| Eficiencia del riego | La app no la aplica: el contador puede estar en cualquier punto de la red y el dato sería engañoso. Solo avisa, con una nota junto a los recursos |
| Catálogo de la app | Cada entrada corresponde a un cultivo del SIEX. Se retiraron 10 sin equivalente claro |
| Cubierta entre filas | Solo avisa; no cambia el Kc |
| Alfalfa | Una sola curva para toda la campaña |
| Lluvia de 10 años | Se usará la mediana, menos sensible a un mes extraordinario |
| Grados-día | Aparcado: en la prueba con almendro apenas cambió la necesidad neta |
| Buenas prácticas de riego y nutrientes del agua (RD 1051/2022, art. 17) | Van en plandeabonado.app, no aquí |

## Siguiente

**11 cultivos SIEX sin fila propia en la FAO.** Hay una propuesta para asimilarlos a un cultivo parecido, por decidir: esparceta, castaño, col de Milán, cardo, lavandín, trigo Khorasan, judía escarlata, canónigo, judía de Egipto, grelos y remolacha forrajera.

## Pendiente

- **Lluvia de 10 años.** Descargadas 87 de las 206 estaciones de Andalucía, Región de Murcia y Comunitat Valenciana. Están en la rama `datos-lluvia`. Falta terminar la descarga y llevar la mediana a la app.
- **Kc del SiAR.** Averiguar de dónde salen y para qué plantación valen, porque de ellos depende la temporada de los cítricos.
- **Platanera.** Cotejar los Kc con el original del Cabildo de Tenerife.
- **Uva de mesa.** Cotejar las densidades de ESYRCE 2019.
- **Plan de abonado.** Decidir cómo recibe la fecha de cosecha y la necesidad reducida.

### Lista con nombres de Sativum

Sus 207 cultivos conservan los Kc y etapas de junio de 2026. Se atribuyeron entonces a la FAO-56 revisada, pero no todos lo son: el almendro, por ejemplo, lleva los de 1998. Comparación del 31 de diciembre de 2026 con la edición revisada:

| Resultado | Cultivos |
|---|---|
| Coincide | 33 |
| Diferencia de hasta 0,05 | 27 |
| Diferencia mayor de 0,05 | 72 |
| Sin fila propia en la FAO | 75 |

Actualizarlos cambia las cifras que recibe plandeabonado.app, así que se hará por grupos y coordinando los dos proyectos.

### Ideas para más adelante

- Cambiar los recursos a mitad de campaña, al alza o a la baja.
- Alfalfa por fechas de siega.
- Escribir un Kc propio.
- Cambiar el nombre de la app.

## Fallos conocidos

- **Cultivos sin Kc de referencia desde la propia página.** `calcularBalanceAPI` no comprueba el aviso y los calcula. `POST /api/calcular-riego` sí lo comprueba.
- **Ciclos de un año o más.** Si el ciclo acaba en el mismo mes en que empezó un año antes (del 15 de octubre al 14 de octubre, por ejemplo) o dura más, solo se consulta el clima de parte de los meses y el resto sale a cero, sin aviso. Del 1 de enero al 31 de diciembre funciona.
- **Semana 1.** En los años en que los últimos días de diciembre pertenecen a la semana 1, un ciclo de enero a diciembre los suma a la primera semana de enero.
- **Recursos 0 en la API.** Se convierten en 4.000 m³/ha.
- **Límite de consultas del SiAR.** Al superarlo, la app lo muestra como falta de datos.
- **Tres estaciones con la longitud dudosa.** Benicarló (CS12), Tamarite (HU04) y Selgua (HU06) figuran al oeste en el catálogo y sus coordenadas UTM las sitúan al este.
- **Dos citas por corregir en la app.** Avellano: es la pág. 44, no la 43. Caqui: falta Monzó como coautor.
