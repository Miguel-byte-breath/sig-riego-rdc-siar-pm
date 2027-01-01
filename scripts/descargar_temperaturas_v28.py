"""
Prueba de grados-día: temperaturas diarias de Godelleta (V28), 2024-2026, del SIAR.

Uso: python scripts/descargar_temperaturas_v28.py SALIDA.csv

No forma parte de la app. Los registros de GitHub Actions son públicos: no
imprimir nunca una URL ni el texto de una excepción (llevan el token o las claves).
"""
import csv
import os
import sys
import time
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "api"))
import requests
import siar_mensual as siar

CODIGO = "V28"
PAUSA_S = 61  # 2 meses por petición (62 registros) y una por minuto: límite, 100/min


def main(salida):
    base = os.environ["SIAR_BASE_URL"]
    token = siar.get_siar_token()
    time.sleep(PAUSA_S)
    filas = {}
    for anio in (2024, 2025, 2026):
        for mes in range(1, 13, 2):
            ini = date(anio, mes, 1)
            fin = (date(anio, mes + 2, 1) if mes < 11 else date(anio + 1, 1, 1)) - timedelta(days=1)
            r = requests.get(
                f"{base}/API/V1/Datos/Diarios/ESTACION",
                params={"Id": CODIGO, "token": token, "FechaInicial": ini.isoformat(),
                        "FechaFinal": fin.isoformat(), "DatosCalculados": "false"},
                timeout=60, verify=siar.SIAR_CA_BUNDLE)
            if r.status_code != 200:
                print(f"{ini}: SIAR responde HTTP {r.status_code}")
                return 1
            datos = r.json().get("datos") or []
            for d in datos:
                filas[str(d["Fecha"])[:10]] = (d.get("TempMax"), d.get("TempMin"))
            print(f"{ini} a {fin}: {len(datos)} días")
            with open(salida, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["fecha", "tmax", "tmin"])
                w.writerows([k, *v] for k, v in sorted(filas.items()))
            time.sleep(PAUSA_S)
    return 0


if __name__ == "__main__":
    try:
        codigo = main(sys.argv[1])
    except Exception as e:  # sin detalle: podría llevar la URL con las claves
        print(f"Error: {type(e).__name__}")
        codigo = 1
    sys.exit(codigo)
