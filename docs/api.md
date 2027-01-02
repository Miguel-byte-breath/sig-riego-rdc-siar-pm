# API: `POST /api/calcular-riego`

Devuelve el balance mensual y el plan semanal de una parcela. Es pública, sin clave y con CORS abierto. La usa [plandeabonado.app](https://plandeabonado.app): **no se deben cambiar los nombres ni las unidades de los campos.**

```
https://sig-riego-rdc-siar-pm.vercel.app/api/calcular-riego
```

## Petición

```json
{
  "lat": 39.2266,
  "lon": -0.5136,
  "cultivo": "Naranjo",
  "fecha_ini": "2027-03-01",
  "fecha_fin": "2027-10-31",
  "vol_disponible": 4000,
  "origen": "sativum"
}
```

| Campo | Obligatorio | Contenido |
|---|---|---|
| `lat`, `lon` | Sí | Grados decimales, WGS84 |
| `cultivo` | Sí | Nombre del cultivo. No distingue mayúsculas ni tildes; por lo demás debe ser exacto |
| `fecha_ini`, `fecha_fin` | Sí | `AAAA-MM-DD` |
| `vol_disponible` | No | Recursos en m³/ha. Por defecto, 4.000. **Un 0 también se convierte en 4.000** |
| `origen` | No | En qué lista buscar. Ver abajo |

| `origen` | Lista |
|---|---|
| `"sativum"` | Nuestra lista con nombres de Sativum, 207 cultivos |
| `"fertipro"` | Catálogo de la app, 160 entradas. El valor conserva el nombre antiguo del proyecto |
| Sin indicar | Las dos, con prioridad para el catálogo de la app |

En el catálogo de la app, `cultivo` es el nombre interno (`nombre` en los JSON), no el nombre SIEX que muestra el desplegable (`etiqueta`).

Desde el 2 de enero de 2027 ya no existen diez entradas de este catálogo y devuelven 404: palma de aceite; mijo africano; mijo perla, en grano y ensilado; bromo, raigrás, meliloto y pasto de trigo para heno; y Poaceae genérica, para heno y ensilada.

El mismo nombre puede dar cifras distintas en cada lista, porque los Kc no son los mismos. Conviene indicar siempre `origen`.

## Respuesta

Ejemplo real de naranjo con el catálogo de la app, recortado a una semana y un mes:

```json
{
  "ok": true,
  "cultivo": "Naranjo",
  "estacion": "Carlet CE Coop",
  "redistribucion_termica": true,
  "programacion_semanal": [
    { "semana": 21, "fecha_ini": "24/05", "fecha_fin": "30/05", "riego_neto_m3ha": 139 }
  ],
  "balance_mensual": [
    { "mes": "may-27", "dias": 31, "eto_mm_dia": 4.86, "kc": 0.55,
      "etc_mm": 82.8, "p_mm": 16.4, "pe_mm": 6.9,
      "nhn_m3ha": 759, "asignado_m3ha": 590,
      "estacion": "Carlet CE Coop", "anios_datos": 3 }
  ],
  "meses_sin_datos": []
}
```

| Campo | Contenido |
|---|---|
| `estacion` | Estación usada; `null` si los meses vienen de varias. La de cada mes está en `balance_mensual` |
| `redistribucion_termica` | Siempre `true` en la API |
| `riego_neto_m3ha` | Riego de la semana, en m³/ha |
| `eto_mm_dia` | ETo media diaria, en mm/día |
| `etc_mm`, `p_mm`, `pe_mm` | Totales del mes dentro del ciclo, en mm |
| `nhn_m3ha`, `asignado_m3ha` | Necesidad neta y riego asignado, en m³/ha |
| `anios_datos` | Años con dato en la media de ese mes, hasta 3 |
| `meses_sin_datos` | Meses (1-12) sin dato en ninguna estación. Cuentan como cero, así que rebajan el total |

## Errores

Responden `{ "ok": false, "error": "…" }`.

| Código | Motivo |
|---|---|
| 400 | Falta un parámetro |
| 404 | El cultivo no está en la lista consultada, o no tiene Kc de referencia. El texto de `error` los distingue |
| 405 | El método no es `POST` |
| 502 | El SiAR no responde o rechaza la consulta |
| 500 | Error interno |

Sin Kc de referencia (`sin_kc_referencia` en `cultivos_sativum.json`): Algarroba, Endrino, Veza panónica (ensilado) y Veza panónica (heno).

El SiAR limita las consultas por minuto de cada cuenta. Varias peticiones seguidas pueden devolver un 502 aunque la parcela tenga datos.

## Diferencias con la app

- No aplica el ajuste RDC ni la reducción de riego tras la cosecha: devuelve siempre la necesidad plena.
- Usa el tipo de plantación por defecto de cada leñoso. No tiene en cuenta la provincia, así que la uva de mesa va siempre en parral.
- La redistribución térmica está siempre activada; en la app es opcional.

## Desde la propia página

`index.html` expone `window.calcularBalanceAPI(params)` con los mismos parámetros, salvo `origen`. No comprueba si el cultivo carece de Kc de referencia. Busca primero en el catálogo de la app y luego en la lista con nombres de Sativum. Su respuesta solo trae `ok`, `redistribucion_termica`, `programacion_semanal` y `balance_mensual`, este último sin estación ni años de datos.
