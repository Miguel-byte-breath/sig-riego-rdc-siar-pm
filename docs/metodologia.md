# Metodología

Qué hace la app con cada dato, de dónde sale y qué hemos decidido nosotros. Las páginas citadas de la FAO-56 son las **impresas** de la edición revisada de 2025. Referencias completas en [Fuentes](fuentes.md).

## Qué es de cada uno

| Dato | FAO-56 revisada | SiAR | Dato local | Supuesto nuestro |
|---|---|---|---|---|
| ETo, lluvia y lluvia efectiva | | ✓ | | La ventana de 36 meses |
| Kc de hortícolas, leguminosas y la mayoría de extensivos | ✓ | | | Asimilaciones, cuando no hay fila propia |
| Kc de leñosos | ✓ | | | Qué tipo de plantación sale por defecto |
| Kc de cítricos | Nivel | Temporada | | Combinar ambos |
| Kc de platanera, mango, chirimoya y níspero | Alternativa | | ✓ | Meses sin medir; media de zonas |
| Duración de las etapas en leñosos | | | | ✓ |
| Floración y cosecha por provincia | | | MAPA | El día concreto |
| Fin de ciclo en frutal de hueso | | | | ✓ |
| Riego tras la cosecha | | | Ensayos y recomendaciones | Aplicarlo a la necesidad neta |
| Reparto de recursos y plan semanal | | | | ✓ |

## 1. Clima

**Estación.** Se ordenan las estaciones por distancia a la parcela y se consultan la más cercana y hasta cinco de apoyo. Para cada mes se usa la más próxima con datos. ETo, lluvia y lluvia efectiva de un mes salen siempre de la misma estación, pero meses distintos pueden venir de estaciones distintas.

**Ventana.** Son los últimos 36 meses cerrados desde el día del cálculo, sea cual sea el año del ciclo. Cada mes del calendario tiene así hasta tres valores, y se usa su media. Un cálculo hecho en enero de 2027 usa de enero de 2024 a diciembre de 2026.

**Variables.** `EtPMon` (ETo), `Precipitacion` (P) y `PePMon` (Pe), tal como las publica el SiAR. La app no recalcula la ETo ni la lluvia efectiva. Si un mes entra solo en parte en el ciclo, se toma la parte proporcional a sus días.

## 2. Kc

### Curva por etapas

Es el método general. El ciclo se divide en cuatro etapas, como un porcentaje de su duración:

| Etapa | Kc |
|---|---|
| Inicial | Constante, Kc inicial |
| Desarrollo | Sube en línea recta hasta el Kc medio |
| Media | Constante, Kc medio |
| Final | Baja en línea recta hasta el Kc final |

El Kc de cada mes es la media de sus días dentro del ciclo. Por eso las fechas importan tanto como el Kc.

La tabla 6.3 de la FAO no da la duración de las etapas en leñosos. Usamos un reparto propio: 13/22/43/22 % en la mayoría de los de hoja caduca, con otros repartos en viña de vinificación y kiwi, y 10/10/60/20 % en los de hoja perenne. En muchos extensivos el reparto sale de los grados-día de las tablas 6.11 y 6.12 (págs. 209-212); en el resto es una aproximación indicada en su nota.

### De dónde sale el Kc

Entre paréntesis, las entradas de cada grupo en los archivos del catálogo de la app. Son más que los cultivos del desplegable, porque varias comparten nombre SIEX y Kc.

| Grupo | Fuente |
|---|---|
| Hortícolas (48) | Tablas 6.1 y 6.2, págs. 165-169. La acelga no tiene fila y se asimila a la espinaca |
| Leguminosas de grano (10) | Tabla 6.2, pág. 168 |
| Cereales, oleaginosas, azucareras, fibras y tubérculos | Tablas 6.1 y 6.2. Algunos sin fila propia se asimilan a un cultivo cercano |
| Alholva, hinojo para semilla, azafrán, menta y lúpulo | Tabla 6.1, págs. 166-167; lúpulo, tabla 6.3, pág. 172. Que el hinojo de la FAO sea el de semilla, y la menta de varios cortes, es criterio nuestro |
| Praderas para heno | Tabla 6.4, pág. 176, fila general de heno en regadío |
| Alfalfa (4) | 0,50/1,05/1,05. La tabla 6.4 da 1,20 para cada corte; con una sola curva para toda la campaña, el medio suele ser 1,05 (pág. 198). El final de 1,05 es nuestro |
| Avena y centeno para heno | Tabla 6.2, pág. 169. El Kc final, 0,90 y 0,85, es nuestro; el ciclo debe acabar en la siega |
| Veza (3), veza vellosa y trébol encarnado | Sin fila en la FAO y sin otra fuente: criterio nuestro |
| Tabaco (2) y adormidera | Otras fuentes, con reservas. Ver [Fuentes](fuentes.md) |
| Leñosos (32) | Tabla 6.3, págs. 170-174, salvo lo que sigue |

La regla de asimilación es usar un cultivo con parentesco botánico cercano y decirlo en la nota. El membrillero, por ejemplo, usa la fila del peral.

### Cítricos

El Kc de la FAO para el naranjo apenas cambia en el año. Para que siga la temporada combinamos dos fuentes:

> Kc del mes = Kc del naranjo en SiAR ese mes × (Kc medio FAO del tipo elegido ÷ 0,70)

- **Temporada (SiAR, naranjo, estación de Carlet, 2022-2026):** 0,50 de noviembre a febrero; 0,55 de marzo a mayo y en octubre; 0,67 de junio a septiembre.
- **Nivel (tabla 6.3, pág. 170):** 0,70 es el Kc medio del naranjo en vaso con 400-600 árb./ha.

Son supuestos nuestros que el Kc de SiAR corresponde a esa densidad, y que mandarino, clementina, limonero y pomelo siguen la temporada del naranjo. SiAR no publica ahí de dónde salen sus Kc; está pendiente de estudiar.

### Kc locales

Si hay un Kc local respaldado por un organismo oficial o un trabajo reconocido, es el valor por defecto. Las filas de la FAO quedan como alternativa. La propia FAO-56 prevé el uso de valores locales y pide revisar cómo se midieron si el Kcb se aparta más de 0,2 de la tabla (pág. 216).

| Cultivo | Kc por mes | Fuente | Límites |
|---|---|---|---|
| Platanera | 0,82 a 0,99 | Cabildo de Tenerife | Media nuestra de cuatro zonas. **Pendiente de cotejar con el original** |
| Mango | 0,26 a 0,78 | Tesis, Universidad de Granada, 2010 | Dos lisímetros con un árbol cada uno, 2007-2008. Valores leídos de una figura. De noviembre a febrero no se midió |
| Chirimoya | 0,21 a 0,65 | La misma | Los mismos. De noviembre a abril no se midió |
| Níspero | 0,40 a 0,59 | IVIA, ficha técnica n.º 14 | Ejemplo de Callosa d'en Sarrià, con un 31 % de suelo cubierto. La ficha no explica cómo se obtuvo el Kc |

En mango y chirimoya, en los meses sin medir se repite el valor de después de la cosecha, por decisión nuestra.

## 3. Tipo de plantación

Los leñosos ofrecen las filas de la tabla 6.3 como tarjetas (en platanera, las de la tabla 6.1). **Manda el suelo cubierto**, es decir, lo que tapan las copas vistas desde arriba; la densidad solo desempata. Si el usuario escribe el marco y el ancho de copa, la app calcula la cobertura y sugiere una tarjeta.

El tipo por defecto es una elección nuestra y se puede cambiar. Casos que conviene conocer:

- **Almendro:** tradicional, cobertura baja (0,35/0,55/0,45).
- **Ciruelo y albaricoque:** 40-65 % de suelo cubierto (0,45/0,90/0,45).
- **Uva de mesa:** parral; espaldera si la estación está en Alicante, Castellón o Valencia.
- **Higuera:** tradicional. **Olivo:** intensivo.

**Cubierta entre filas.** La app pregunta cómo está en los meses de más riego. Si está verde, avisa de que el consumo real será mayor, porque el de la hierba se suma aparte (ec. 9.10, pág. 299). Solo avisa: no cambia el Kc.

**Medidas para la PAC.** Anchura libre = calle − ancho de copa. La cubierta debe ocupar al menos el 40 % de esa anchura y no menos de 0,5 m (RD 1048/2022, arts. 3.33, 42 y 43).

## 4. Fechas y riego tras la cosecha

Se aplica a ciruelo, albaricoque, melocotonero y cerezo. Al elegir estación, la app propone según la provincia:

- **Inicio de ciclo:** mitad de la floración.
- **Cosecha:** mitad de la recolección.
- **Fin de ciclo:** 10 de noviembre; 15 de noviembre en cerezo.

Las dos primeras se calculan a partir del [calendario del MAPA](fuentes.md#calendario-del-mapa). Las tres se pueden cambiar, y conviene hacerlo: la provincia no distingue variedades ni zonas.

Desde la cosecha, la app rellena un porcentaje de la necesidad:

| Cultivo | Regla | Apoyo |
|---|---|---|
| Ciruelo | 60 % | Recomendación técnica del CICYTEX |
| Melocotonero | 50 % | Ensayo en nectarina temprana, Badajoz |
| Albaricoque | 100 % dos meses, 50 % el tercero, 40 % después | Dos trabajos de Murcia; la combinación es nuestra |
| Cerezo | 100 % un mes, 65 % después | Ensayo de dos años en Jumilla; los autores piden confirmarlo |

Es **manejo del riego, no un cambio de Kc**, y por eso se muestran las dos cifras: necesidad plena y con ajuste. La FAO-56 define el riego deficitario controlado (pág. 346), pero no da porcentajes para frutal de hueso. En melocotonero, albaricoque y cerezo los ensayos aplican el porcentaje a la ETc; la app, a la necesidad neta.

## 5. Necesidad, ajuste y asignación

```
ETc       = ETo × Kc × días del mes en el ciclo        (mm)
NHn       = máximo(0, ETc − Pe) × 10                   (m³/ha)
Ajustada  = NHn × % RDC del mes                        (100 % si no se escribe nada)
Asignado  = Ajustada ÷ Σ Ajustada × mínimo(Recursos, Σ Ajustada)
```

- **Si falta agua,** se reparte toda la disponible en proporción a la necesidad.
- **Si sobra,** cada mes recibe su necesidad y nada más.
- **El ajuste RDC** va de 0 a 100 %. Un 0 deja el mes sin riego. El asignado nunca supera los recursos.

La API no aplica el ajuste RDC ni la regla de poscosecha.

## 6. Plan semanal

El asignado de cada mes se reparte entre sus días y se agrupa por semanas naturales. Por defecto el reparto dentro del mes es uniforme.

Con la redistribución térmica activada, los días pesan según la ETo, interpolada entre ese mes y el siguiente. Cada semana queda entre el 80 % y el 120 % del reparto uniforme, y el total del mes se conserva. El ±20 % es un criterio operativo nuestro. En la API está siempre activada.

## Límites

- **Lluvia:** tres años es una serie corta, y una lluvia torrencial puede dejar un mes sin riego en la previsión.
- **Recursos:** se tratan como agua neta, la que llega al cultivo. La dotación suele ser bruta, a pie de finca, así que hay que descontar antes las pérdidas de la red de la finca y del sistema de riego. Si no, la previsión reparte más agua de la que llega.
- **Suelo:** no se simula su reserva de agua.
- **Invernaderos:** quedan fuera de la metodología (pág. 12).
- **Kc:** los de la FAO son valores de referencia para cultivo sin estrés. No se corrigen por el clima local.
- **Acolchado:** los Kc de tabla no lo incluyen (pág. 164).
- **Estación:** se elige solo por distancia, sin mirar la altitud ni el relieve.
- **Recursos variables:** se admite una sola cifra por ciclo, sin cambios a mitad de campaña.
