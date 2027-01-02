# Fuentes

Regla del proyecto: no se da por contrastada una referencia sin abrir el documento original y comprobar el dato y la página. Revisión del 1 de enero de 2027; los cultivos añadidos después, el día 2.

| Marca | Significado |
|---|---|
| ✓ | Cotejado con el original |
| ◐ | Leído solo con un lector automático, o cotejado en parte |
| ✗ | Original no abierto |

## Datos que usa la app

| Dato | Fuente | Estado |
|---|---|---|
| ETo, lluvia y lluvia efectiva | SiAR, MAPA. API `servicio.mapa.gob.es/siarapi`, datos mensuales por estación | ✓ Consulta directa |
| Estaciones | `estaciones_siar.json`, copia del catálogo del SiAR (633 estaciones) | Copia de febrero de 2026; no se actualiza sola |
| Kc por etapas | FAO-56 revisada (2025) | ✓ |
| Kc mensual del naranjo | Web del SiAR, estación de Carlet, 2022-2026 | ✓ El SiAR no dice ahí de dónde sale |
| Floración y cosecha por provincia | Calendario del MAPA, 2014-2016 | ✓ Ver abajo |
| Nombres de la lista de 207 cultivos | Sativum, ITACyL | ✓ |
| Kc y etapas de esa lista | Nuestros | Sin actualizar. Ver [Estado](estado.md#lista-con-nombres-de-sativum) |

**FAO-56 revisada:** Pereira, L.S., Allen, R.G., Paredes, P., López-Urrea, R., Raes, D., Smith, M., Kilic, A. y Salman, M. (2025). *Crop evapotranspiration – Guidelines for computing crop water requirements. Second edition, revised 2025.* FAO Irrigation and Drainage Paper No. 56 Rev. 1. Roma, FAO. https://doi.org/10.4060/cd6621en. Licencia CC BY 4.0. En el PDF, página = impresa + 32.

**SIEX:** catálogo oficial de cultivos del FEGA. De él salen el nombre y el código de cada cultivo del catálogo de la app. No incluye Kc.

**Sativum:** Instituto Tecnológico Agrario de Castilla y León (ITACyL). [Portal de API](https://portal.api.itacyl.es). Licencia CC BY 4.0, según su documentación. Su catálogo no incluye Kc: **los Kc de esta app no deben citarse como de Sativum.**

## Calendario del MAPA

**Publicación:** Ministerio de Agricultura, Pesca y Alimentación. *Calendario de siembra, recolección y comercialización 2014-2016.* Madrid, 2021. NIPO en línea 003211182. 988 páginas en PDF.
**Página oficial:** https://www.mapa.gob.es/es/estadistica/temas/estadisticas-agrarias/agricultura/calendarios-siembras-recoleccion
**Consultado:** 1 de enero de 2027.

La página ofrece el PDF completo, un informe metodológico y ficheros PDF y Excel por grupo de cultivo y por comunidad autónoma.

### Qué contiene

- 159 cultivos, con datos provinciales, autonómicos y nacionales.
- Porcentaje medio de cada mes: de la superficie sembrada (en leñosos, **florecida**) y de la producción recolectada y comercializada (pág. 8).

### Qué hemos extraído

Una tabla con siembra o floración y recolección: 159 cultivos × 50 provincias, 10 comunidades y el total nacional. Cada fila lleva el total, los 12 porcentajes, la página del PDF y un aviso si es dudosa. No incluye la comercialización. La tabla no está en este repositorio; es la entrada de `scripts/fechas_cosecha.py`.

| Comprobación | Resultado |
|---|---|
| Frente a los Excel oficiales de Alicante, Castellón, Valencia, Comunitat Valenciana y España | Coincide |
| Suma de los meses | 100 en todas las filas con dato |
| Filas dudosas | 138, marcadas y sin corregir: 61 con el total en blanco (60 de Madrid) y 77 con total 0 pero con meses |
| Página 342 del PDF | Los meses vienen desplazados una columna en el original; en la tabla están en su sitio |
| `fechas_cosecha.json` | Al regenerarlo desde la tabla sale idéntico |

### Cómo se convierte en fechas

El MAPA da porcentajes por mes, no días. La fecha es **cálculo nuestro**: el día en que se acumula el 50 %, repartiendo por igual el porcentaje de cada mes.

Ejemplo, ciruelo en Valencia (pág. 847): florece un 40 % en febrero y un 60 % en marzo, y la mitad se alcanza el 6 de marzo. Se recolecta un 10 % en mayo, un 80 % en junio y un 10 % en julio, y la mitad cae el 16 de junio.

`fechas_cosecha.json` recoge ciruelo, albaricoque, melocotonero y cerezo en las 38 provincias con estación en el catálogo. Soria no tiene dato de ninguno. Se descartan las floraciones posteriores al 15 de mayo por poco creíbles: albaricoque en Almería y ciruelo en Ávila y Salamanca. Sin dato provincial, la fecha la escribe el usuario; no se usa la media nacional.

### Límites

- Es de 2014-2016 y de toda la provincia: no distingue variedad, zona ni parcela.
- La floración no es la brotación. No sirve como inicio de ciclo en todos los leñosos.
- No informa de la caída de la hoja.

Para regenerar el fichero:

```
python3 scripts/fechas_cosecha.py calendario_provincias_2014-2016.csv
```

## Riego tras la cosecha

| Cultivo | Fuente | Estado |
|---|---|---|
| Ciruelo, 60 % | CICYTEX, *Manual práctico de riego. Ciruelo japonés*, págs. 7, 8 y 14 | ✓ Recomendación, no ensayo |
| Ciruelo, aviso | Ruiz-Sánchez, Domingo y Castel (2010), *Spanish Journal of Agricultural Research* 8(S2), pág. S11 | ✓ La bajada del 10 % no fue significativa y eran árboles jóvenes |
| Melocotonero, 50 % | Prieto, Moñino y Vivas (2005), *Vida Rural* 206, págs. 38-42 | ✓ Nectarina temprana, Badajoz |
| Melocotonero, aviso | Abrisqueta y otros (2010), *Spanish Journal of Agricultural Research* 8(S2), págs. S30-S39 | ✓ Con recortes mayores que el nuestro, la producción bajó un 30-45 % |
| Albaricoque | Pérez-Sarmiento y otros (2016), *Spanish Journal of Agricultural Research* 14(4), e1205; Ruiz-Sánchez y otros (2010), págs. S10-S11 | ✓ La combinación 100/50/40 es nuestra |
| Cerezo | Blanco y otros (2018), comunicación al *7th Workshop on Agri-food Research*, págs. 63-66 | ◐ |
| Cerezo, apoyo | Blanco y otros (2020), *Plants* 9(1), 94. Ensayó un 55 % tras la cosecha | ◐ No se cita en la app |

## Kc que no son de la FAO-56

| Cultivo | Fuente | Estado |
|---|---|---|
| Mango y chirimoya | Rodríguez Pleguezuelo (2010), tesis, Universidad de Granada, págs. 123 y 125 | ✓ Kc mensual leído por nosotros de la figura 8 |
| Níspero | IVIA, ficha técnica n.º 14, [*Riego del níspero*](http://riegos.ivia.es/ficheros/recursos/ficha_tecnica_riego_nispero.pdf), tabla 1, pág. 2 | ✓ La ficha no dice de dónde sale el Kc |
| Platanera | Méndez Hernández, Cabildo de Tenerife, *Recomendaciones de riego en Tenerife* | ◐ Pendiente de cotejar |
| Tabaco, 0,5/1,1/0,8 | Página de la FAO sobre el tabaco | ◐ La atribución al manual FAO 24 no está contrastada |
| Adormidera, 0,30/1,00/0,30 | Cuesta y otros (2005), *ITEA* 101(3), págs. 212-224 | ✓ El 0,30 final es analogía nuestra |
| Veza (3), veza vellosa y trébol encarnado | Ninguna | Criterio nuestro |

## Marcos de plantación

| Cultivo | Fuente | Estado |
|---|---|---|
| Ciruelo, albaricoque, cerezo y melocotonero | García García, IMIDA (2018), tabla 4, pág. 46; cerezo, pág. 21 | ✓ |
| Almendro, pistacho, nogal, peral y viña de vinificación | García García, CARM-IMIDA (2019), págs. 18, 30, 24, 28 y 36 | ✓ |
| Cítricos | *Guía práctica de la fertilización racional de los cultivos en España*, tabla 24.4, pág. 200 | ✓ |
| Avellano | Tous y Rovira (2004), *Vida Rural* 201, pág. 44 | ✓ La app cita por error la pág. 43 |
| Níspero | IVIA, ficha técnica n.º 14, pág. 2 | ✓ Marco del ejemplo de la ficha |
| Granado | Bonet, Bartual e Intrigliolo, IVIA (2012), *Interempresas* | ✓ |
| Caqui | Malagón y Monzó (2015), *Agrícola Vergel* | ✓ La app cita solo a Malagón |
| Manzano, densidad | MAPA, encuesta de frutales de 2017, pág. 90 | ✓ |
| Uva de mesa, tipo por defecto | MAPA, ESYRCE 2019, tabla 13 | ◐ Deducido de la densidad; no hay cifra por sistema de formación |

Los demás leñosos no proponen marco: falta una fuente contrastada.

## Normativa

- [RD 1051/2022](https://www.boe.es/buscar/act.php?id=BOE-A-2022-23052), nutrición sostenible de los suelos agrarios: art. 6.3 y anexo IX. ✓
- [RD 1048/2022](https://www.boe.es/buscar/act.php?id=BOE-A-2022-23048), intervenciones de la PAC: arts. 3.33, 42 y 43. ✓ Los códigos P6 y P7 que muestra la app no figuran en el texto del real decreto.
