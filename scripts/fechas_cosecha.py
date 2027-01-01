"""Genera fechas_cosecha.json: mitad de la floración y de la cosecha por provincia.

Fuente: MAPA, «Calendario de siembra, recolección y comercialización», años 2014-2016
(porcentaje de floración y de recolección por mes). Entrada: el CSV extraído del PDF.
La mitad se obtiene repartiendo por igual el porcentaje de cada mes: cálculo propio.
Una floración posterior al 15 de mayo se descarta (criterio propio); el inicio lo pone el usuario.

Uso: python3 scripts/fechas_cosecha.py calendario_provincias_2014-2016.csv
"""
import csv, json, os, sys
from datetime import date, timedelta

MESES = "ene feb mar abr may jun jul ago sep oct nov dic".split()
# Nombre en la app -> nombre en el calendario del MAPA
CULTIVOS = {"Albaricoque": "Albaricoquero", "Cerezo": "Cerezo y guindo", "Ciruelo": "Ciruelo", "Melocotonero": "Melocotonero"}
# Letras con las que empieza el código de estación de SiAR -> provincia
PROVINCIAS = {
    "A": "Alicante", "AB": "Albacete", "AL": "Almería", "AV": "Ávila", "BA": "Badajoz", "BU": "Burgos",
    "C": "A Coruña", "CA": "Cádiz", "CC": "Cáceres", "CO": "Córdoba", "CR": "Ciudad Real", "CS": "Castellón",
    "CU": "Cuenca", "GC": "Las Palmas", "GR": "Granada", "GU": "Guadalajara", "H": "Huelva", "HU": "Huesca",
    "IB": "Illes Balears", "J": "Jaén", "LE": "León", "LU": "Lugo", "M": "Madrid", "MA": "Málaga",
    "MU": "Murcia", "NA": "Navarra", "P": "Palencia", "SA": "Salamanca", "SE": "Sevilla", "SG": "Segovia",
    "SO": "Soria", "TE": "Teruel", "TF": "Santa Cruz de Tenerife", "TO": "Toledo", "V": "Valencia",
    "VA": "Valladolid", "Z": "Zaragoza", "ZA": "Zamora",
}


def mitad(pct):
    """Día en que se alcanza el 50 %, como MM-DD; None si no hay datos."""
    total, suma = sum(pct), 0
    if not total:
        return None
    for i, p in enumerate(pct):
        if p and suma + p >= total / 2:
            dias = (date(2027 + (i == 11), (i + 1) % 12 + 1, 1) - date(2027, i + 1, 1)).days
            return (date(2027, i + 1, 1) + timedelta(int((total / 2 - suma) / p * dias))).strftime("%m-%d")
        suma += p


def main(ruta):
    with open(ruta, encoding="utf-8-sig") as f:
        filas = [r for r in csv.DictReader(f, delimiter=";") if r["ambito"] == "provincia"]
    datos = {(r["provincia"], r["cultivo"], r["dato"]): [float(r[m] or 0) for m in MESES] for r in filas}
    salida = {}
    for codigo, prov in PROVINCIAS.items():
        cultivos = {}
        for app, mapa in CULTIVOS.items():
            flor, cos = (mitad(datos.get((prov, mapa, d), [])) for d in ("floración", "recolección"))
            if flor and flor > "05-15":
                print(f"{prov}, {app}: floración {flor}, poco creíble; no se usa")
                flor = None
            fechas = {k: v for k, v in (("floracion", flor), ("cosecha", cos)) if v}
            if fechas:
                cultivos[app] = fechas
        salida[codigo] = {"provincia": prov, "cultivos": cultivos}
    destino = os.path.join(os.path.dirname(__file__), "..", "fechas_cosecha.json")
    with open(destino, "w", encoding="utf-8") as f:
        f.write('{\n  "fuente": "MAPA, calendario de siembra, recolección y comercialización, 2014-2016",\n  "provincias": {\n')
        f.write(",\n".join(f"    {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in salida.items()))
        f.write("\n  }\n}\n")


if __name__ == "__main__":
    main(sys.argv[1])
