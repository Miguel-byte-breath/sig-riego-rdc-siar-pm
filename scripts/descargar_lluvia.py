"""
Descarga 10 años de lluvia mensual (P y Pe) del SIAR, por tandas.

Uso: python scripts/descargar_lluvia.py CARPETA_DE_DATOS

Deja en la carpeta:
  lluvia_mensual.json   valores mes a mes; sirve para continuar al día siguiente
  lluvia_10anios.json   mediana mensual por estación, el archivo que usará la app

Lee SIAR_BASE_URL, SIAR_NIF y SIAR_PASSWORD del entorno, igual que la app.
Los registros de GitHub Actions de este repo son públicos: no imprimir nunca
una URL ni el texto de una excepción, porque llevan el token o las claves.
"""
import json
import os
import re
import statistics
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "api"))
import requests
import siar_mensual as siar

DESDE, HASTA = "2016-12", "2026-11"  # 120 meses
# Orden de prioridad: Andalucía, Región de Murcia, Comunitat Valenciana
PROVINCIAS = ["AL", "CA", "CO", "GR", "H", "J", "MA", "SE", "MU", "A", "CS", "V"]

# Límites de la cuenta: 100 registros/min y 10.000/día, compartidos con la app.
# Con 60 por minuto cabe además un cálculo de la app (36 registros).
MESES_POR_PETICION = 60
PAUSA_S = 61
TOPE_DIARIO = 5000


def num_mes(ym):
    return int(ym[:4]) * 12 + int(ym[5:7]) - 1


def texto_mes(n):
    return f"{n // 12}-{n % 12 + 1:02d}"


def ultimo_dia(ym):
    y, m = int(ym[:4]), int(ym[5:7])
    return f"{ym}-{siar.monthrange(y, m)[1]:02d}"


def tramos_pendientes(estaciones, hechos):
    """[(código, desde, hasta)] que faltan, sin pedir meses sin estación."""
    out = []
    for prov in PROVINCIAS:
        for e in sorted(estaciones, key=lambda e: e["Codigo"]):
            if re.match(r"[A-Z]+", e["Codigo"]).group() != prov:
                continue
            ini = max(num_mes(DESDE), num_mes(e["Fecha_Instalacion"]))
            fin = min(num_mes(HASTA), num_mes(e["Fecha_Baja"] or HASTA))
            while ini <= fin:
                f = min(fin, ini + MESES_POR_PETICION - 1)
                if f"{e['Codigo']} {texto_mes(ini)}" not in hechos:
                    out.append((e["Codigo"], texto_mes(ini), texto_mes(f)))
                ini = f + 1
    return out


def consumo_de_hoy(base, token):
    r = requests.get(f"{base}/API/V1/Info/ACCESOS", params={"token": token},
                     timeout=60, verify=siar.SIAR_CA_BUNDLE)
    d = r.json()
    d = d.get("datos", d) if isinstance(d, dict) else d
    d = d[0] if isinstance(d, list) else d
    return int(d["RegistrosAcumuladosDia"])


def pedir(base, token, code, desde, hasta):
    """Filas del tramo; None si SIAR no las da (límite u otro error)."""
    r = requests.get(
        f"{base}/API/V1/Datos/Mensuales/ESTACION",
        params={"Id": code, "token": token, "FechaInicial": f"{desde}-01",
                "FechaFinal": ultimo_dia(hasta), "DatosCalculados": "true"},
        timeout=60, verify=siar.SIAR_CA_BUNDLE)
    if r.status_code != 200:
        print(f"{code} {desde}: SIAR responde HTTP {r.status_code}")
        return None
    filas = r.json().get("datos")
    return filas if isinstance(filas, list) else None


def numero(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def resumir(meses, nombres):
    """Mediana de cada mes del calendario, con los años que tienen P y Pe."""
    out = {}
    for code, serie in sorted(meses.items()):
        por_mes = {}
        for ym, (p, pe) in serie.items():
            if DESDE <= ym <= HASTA:
                por_mes.setdefault(int(ym[5:7]), []).append((p, pe))
        if por_mes:
            out[code] = {"nombre": nombres.get(code), "meses": {
                str(m): {"p": round(statistics.median(x[0] for x in v), 2),
                         "pe": round(statistics.median(x[1] for x in v), 2),
                         "anios": len(v)}
                for m, v in sorted(por_mes.items())}}
    return {
        "descripcion": "Mediana de la lluvia mensual por estación SIAR (p y pe en mm/mes; "
                       "pe = PePMon). anios = años con dato.",
        "periodo": {"desde": DESDE, "hasta": HASTA},
        "fuente": "SIAR, datos mensuales",
        "estaciones": out,
    }


def guardar(ruta, doc):
    with open(ruta + ".tmp", "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, separators=(",", ":"))
    os.replace(ruta + ".tmp", ruta)


def main(carpeta):
    os.makedirs(carpeta, exist_ok=True)
    f_datos = os.path.join(carpeta, "lluvia_mensual.json")
    datos = {"hechos": [], "meses": {}}
    if os.path.exists(f_datos):
        with open(f_datos, encoding="utf-8") as f:
            datos = json.load(f)

    estaciones = siar.load_estaciones()
    nombres = {e["Codigo"]: e["Estacion"] for e in estaciones}
    pendientes = tramos_pendientes(estaciones, set(datos["hechos"]))
    print(f"Pendientes: {len(pendientes)} peticiones")
    if not pendientes:
        return 0

    base = os.environ["SIAR_BASE_URL"]
    token = siar.get_siar_token()
    # SIAR no pone a cero el contador del día hasta la primera petición de
    # datos: antes de ella puede mostrar el total de la víspera. Por eso el
    # consumo real se lee después del primer tramo.
    print(f"Contador antes de empezar: {consumo_de_hoy(base, token)}")
    usados = None
    time.sleep(PAUSA_S)

    fallos = 0
    for code, desde, hasta in pendientes:
        if usados is not None and usados + MESES_POR_PETICION > TOPE_DIARIO:
            print("Tope de hoy alcanzado; sigue en la próxima tanda")
            break
        try:
            filas = pedir(base, token, code, desde, hasta)
        except (requests.RequestException, ValueError) as e:
            print(f"{code} {desde}: {type(e).__name__}")
            filas = None
        if filas is None:
            fallos += 1
            if fallos >= 3:
                print("Tres fallos seguidos; se deja para la próxima tanda")
                break
            time.sleep(PAUSA_S)
            continue  # el tramo queda pendiente
        fallos = 0
        if usados is None:
            usados = consumo_de_hoy(base, token)
            print(f"Registros gastados hoy en la cuenta: {usados}")
        else:
            usados += len(filas)
        serie = datos["meses"].setdefault(code, {})
        for fila in filas:
            p, pe = numero(fila.get("Precipitacion")), numero(fila.get("PePMon"))
            anio = fila.get("Año", fila.get("Anio", fila.get("Ano")))
            if anio is None:
                raise RuntimeError("SIAR no devuelve el campo del año")
            if p is not None and pe is not None:
                serie[f"{int(anio)}-{int(fila['Mes']):02d}"] = [p, pe]
        datos["hechos"].append(f"{code} {desde}")
        guardar(f_datos, datos)
        print(f"{code} {desde} a {hasta}: {len(filas)} meses")
        time.sleep(PAUSA_S)

    guardar(os.path.join(carpeta, "lluvia_10anios.json"), resumir(datos["meses"], nombres))
    quedan = len(tramos_pendientes(estaciones, set(datos["hechos"])))
    print(f"Estaciones con datos: {len(datos['meses'])}. Quedan {quedan} peticiones")
    return 1 if fallos >= 3 else 0


if __name__ == "__main__":
    try:
        codigo = main(sys.argv[1])
    except Exception as e:  # sin detalle: podría llevar la URL con las claves
        print(f"Error: {type(e).__name__}")
        codigo = 1
    sys.exit(codigo)
