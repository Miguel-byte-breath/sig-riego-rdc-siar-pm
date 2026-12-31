from http.server import BaseHTTPRequestHandler
import json
import math
import os
import requests
import time
from datetime import date
from calendar import monthrange

# ==========================================================
# Certificados para SIAR (servicio.mapa.gob.es)
# ----------------------------------------------------------
# Desde el 04/10/2026 el MAPA usa un certificado de la nueva jerarquía FNMT
# "G2R" y su servidor envía en la cadena la raíz G2R autofirmada, que aún no
# está en certifi → requests falla con "self-signed certificate in
# certificate chain". Se añade esa raíz OFICIAL a la lista estándar de
# certifi, solo para las llamadas a SIAR. La verificación sigue activa.
# Fuente: sede.fnmt.gob.es → "Descarga AC RAIZ FNMT-RCM Servidores Seguros G2R"
# SHA-1 (publicada por la FNMT): 19:87:94:8D:AB:7D:62:00:9E:2D:6B:BE:D8:83:DC:3A:F5:67:99:E8
# Válida 16/12/2025 – 12/12/2040. Cambio 2026-10-14.
# ==========================================================
FNMT_G2R_ROOT_PEM = """-----BEGIN CERTIFICATE-----
MIIFlTCCA32gAwIBAgIUKg4cpNS2hPioWgPAf0hBdOZpz0AwDQYJKoZIhvcNAQEM
BQAwUjELMAkGA1UEBhMCRVMxETAPBgNVBAoMCEZOTVQtUkNNMTAwLgYDVQQDDCdB
QyBSQUlaIEZOTVQtUkNNIFNFUlZJRE9SRVMgU0VHVVJPUyBHMlIwHhcNMjUxMjE2
MTAzNDIwWhcNNDAxMjEyMTAzNDE5WjBSMQswCQYDVQQGEwJFUzERMA8GA1UECgwI
Rk5NVC1SQ00xMDAuBgNVBAMMJ0FDIFJBSVogRk5NVC1SQ00gU0VSVklET1JFUyBT
RUdVUk9TIEcyUjCCAiIwDQYJKoZIhvcNAQEBBQADggIPADCCAgoCggIBALQ5a+qw
hJLRhbQIUIwPLu/7VIlvnpwiQdmDtH+x6dYHfGFJq53a8p5U6upv8qCFPjKdeIf5
FdCGlZb6ZQGn+OG2lG1t2hNUipNIAqfYWdqJzDGIkSDnCgubEsR85/CSB10E9bZB
3FkQJpYgqEsfIz84C0DQNYToJz7qdObLPUrp/BUZvFa/L0wnsx2/RirDmau83zlS
6MYdQTZQDbmsy/0pi+sV8Cu+GYfYcr2DALC111t9RIZoQ59evDzcJsa4S/y5t3qE
gMZs9UzNoGiix2fR/N0QP02cuUiW8DVLcNueqG/ow949OxGwSkJc7dkaZDTeezRB
yG/02e/MBhrfgUodp9aoGxO/sbtpr6Ptvp+FC5SwnTJtqAtxZl2LUPhNyN9eCebl
rJ12rrLI7mzpwPTM9UiJa9pYOfegeXieDwoHufFHR2Hg3RQm/lo75BSvaman89NT
va5tS1bx2Rwed2CEKoT8WrWETGBGKupbAp+c9eE7z39Kx7MkooNqX2TbC5k3OIkc
bbeBu7WByP7OSpM1bz4fuj2JgDsmyMtw4J4pD8+w0k65j+Pmpz82+tbxuoEWw5MP
FRQquMjQ+5b63zlguLtdy+2U4uEhGap0v0UOm9ZIS1tTKGc2vJU4NHBM5nF91AUA
wifsxQu2JUBkO9R6FFmL261K+jpLZETs2dpRAgMBAAGjYzBhMA8GA1UdEwEB/wQF
MAMBAf8wHwYDVR0jBBgwFoAUI4JUVDBhTKBOgbmDiPLKBfYZuJswHQYDVR0OBBYE
FCOCVFQwYUygToG5g4jyygX2GbibMA4GA1UdDwEB/wQEAwIBBjANBgkqhkiG9w0B
AQwFAAOCAgEABImYw67waq5tDwafixQWg2GqO4C1n+M1iEn+UTzmt3BmLojZAgFW
J/0mvcTJcCJEo2+d1NtsTRj2DL1eOfRx0JjiM0a2xEPex+iHNJnmY3KrFo0p5Ilq
AAONNvDbjrZblz7jiO6DaQl1RpX6bjxobPzGM3og0r0TQPkM2KcOnjkfaxsF54sz
Rdm+aqs4mPlVSj09tt1Lv/LwuCboY47Sgza/w6qc/Pm0V5w6cLmG6INiBZv462Yq
/zV2ghkF/w4jg4Eny/euSGnyjLxzMjbYT6tF9/4hVW+Y72US04J8/F4rqa1bMw64
usT+i9M1cFU3suPAX/8lDG2xUplzIoNuFrJqx+LgIXA+CkpMTHLanp+7YelZBnB2
1pEi86THFrJdvttbi7DQdHgJLBjAVGadYdSWc17M3YOXQNWb802aLVBPLEts5Ypl
b+s1bzdN7KPutkzByXMQPbgdZvv26ZbPYEIz1Zq11dXElF+k1tR50f3d/SAfQU2c
hgM/F8Io4fsYQ+mz2hPIgwVt5c5mjq4mrPsyQ9bMBzZd7JlnOlR1DOSCrVBvdDd7
so3XBVp/blKClLGY7PlFsn6FjFUOyWBHkCRGn3zj8adZdAHhgTQJeFUTFojXKGXq
b9LCPP72TbTYzAGD9iSfRE4hFklQsFu9GDmLWpsu6OOK5w0NIS3odxc=
-----END CERTIFICATE-----
"""


def _build_siar_ca_bundle():
    """certifi + raíz FNMT G2R en /tmp (único sitio escribible en Vercel)."""
    try:
        import certifi
        path = "/tmp/siar_ca_bundle.pem"
        with open(certifi.where(), "r", encoding="utf-8") as f:
            base = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(base.rstrip() + "\n" + FNMT_G2R_ROOT_PEM)
        return path
    except Exception as e:
        print(f"[siar] No se pudo construir el bundle CA, se usa el de serie: {e}")
        return True  # verificación estándar de requests


SIAR_CA_BUNDLE = _build_siar_ca_bundle()


# ==========================================================
# Util: enviar respuesta JSON
# ==========================================================
def _send_json(handler, status_code, payload):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status_code)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Cache-Control", "no-store")
    handler.end_headers()
    handler.wfile.write(body)


# ==========================================================
# Conversión coordenadas SIAR DMS → decimal
# ==========================================================
def siar_to_dec(coord, is_lon):
    coord = (coord or "").strip()
    if not coord:
        raise ValueError("Coordenada vacía")

    hemi = coord[-1].upper()
    digits = coord[:-1]

    # SiAR usa GGMMSSmmm: 2 dígitos de grados tanto en latitud como en
    # longitud (ej. "015512000W" = 1°55'12"). Contrastado con XUTM/YUTM/Huso.
    deg_len = 2

    deg = int(digits[0:deg_len])
    mins = int(digits[deg_len : deg_len + 2])
    secs = float(digits[deg_len + 2 :]) / 1000.0

    dec = deg + (mins / 60.0) + (secs / 3600.0)
    if hemi in ("W", "S"):
        dec = -dec

    return dec


# ==========================================================
# Distancia Haversine (km)
# ==========================================================
def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(p1) * math.cos(p2) * math.sin(dlambda / 2) ** 2
    )
    return 2 * R * math.asin(math.sqrt(a))


# ==========================================================
# Cargar estaciones SIAR
# ==========================================================
def load_estaciones():
    here = os.path.dirname(__file__)
    fp = os.path.abspath(os.path.join(here, "..", "estaciones_siar.json"))

    with open(fp, "r", encoding="utf-8") as f:
        data = json.load(f)

    arr = data.get("datos", data)
    if not isinstance(arr, list):
        raise ValueError("Formato estaciones_siar.json inválido")

    return arr


# ==========================================================
# Lluvia de 10 años: mediana mensual (archivo del repo)
# ----------------------------------------------------------
# La lluvia varía mucho más entre años que la ETo y 3 años se quedan cortos.
# Se usa la mediana (año normal): un episodio extremo, como octubre de 2024
# en Godelleta (665 mm), aún arrastra la media de 10 años.
# SIAR limita los registros por minuto, así que la serie larga no se pide en
# cada cálculo: se guarda ya resumida en lluvia_10anios.json, que se
# actualiza una vez al año. La ETo sigue con la ventana de 36 meses.
# Una estación (o un mes) que no esté en el archivo usa los 36 meses.
# ==========================================================
def load_lluvia_larga():
    here = os.path.dirname(__file__)
    fp = os.path.abspath(os.path.join(here, "..", "lluvia_10anios.json"))
    try:
        with open(fp, "r", encoding="utf-8") as f:
            return json.load(f).get("estaciones", {})
    except Exception as e:
        print(f"[siar] lluvia_10anios.json no disponible, se usan 36 meses: {e}")
        return {}


def lluvia_larga_mes(lluvia, code, mes, anios_ventana):
    """
    (p, pe, años) del archivo para esa estación y mes, o None si no está o si
    no aporta más años que la ventana de 36 meses.
    """
    try:
        fila = lluvia[code]["meses"][str(mes)]
        p, pe, anios = float(fila["p"]), float(fila["pe"]), int(fila["anios"])
    except (KeyError, TypeError, ValueError):
        return None
    return (p, pe, anios) if anios > anios_ventana else None


# ==========================================================
# Encontrar estación más cercana
# ==========================================================
def nearest_station(lat, lon):
    estaciones = load_estaciones()
    best = None

    for e in estaciones:
        try:
            lat_e = siar_to_dec(e.get("Latitud"), False)
            lon_e = siar_to_dec(e.get("Longitud"), True)
            dist = haversine_km(lat, lon, lat_e, lon_e)

            if best is None or dist < best["dist_km"]:
                best = {
                    "Codigo": e.get("Codigo"),
                    "Estacion": e.get("Estacion"),
                    "dist_km": dist,
                    "lat": lat_e,
                    "lon": lon_e,
                }
        except Exception:
            continue

    if not best:
        raise ValueError("No se pudo determinar estación más cercana")

    return best
# ==========================================================
# Encontrar N estaciones más cercanas (principal + apoyos)
# ==========================================================
def nearest_stations(lat, lon, n=6):
    estaciones = load_estaciones()
    ranked = []

    for e in estaciones:
        try:
            lat_e = siar_to_dec(e.get("Latitud"), False)
            lon_e = siar_to_dec(e.get("Longitud"), True)
            dist = haversine_km(lat, lon, lat_e, lon_e)

            ranked.append(
                {
                    "Codigo": e.get("Codigo"),
                    "Estacion": e.get("Estacion"),
                    "dist_km": dist,
                    "lat": lat_e,
                    "lon": lon_e,
                }
            )
        except Exception:
            continue

    ranked.sort(key=lambda x: x["dist_km"])

    if not ranked:
        raise ValueError("No se pudieron cargar estaciones SIAR")

    return ranked[: max(1, n)]

# ==========================================================
# Obtener token SIAR
# ==========================================================
def _get_with_retry(url, params, timeout=(5, 25), attempts=2,backoff=(0.4, 0.8)):
    last_exc = None
    for i in range(attempts):
        try:
            r = requests.get(url, params=params, timeout=timeout, verify=SIAR_CA_BUNDLE)
            if r.status_code in (429, 500, 502, 503, 504):
                raise requests.HTTPError(f"HTTP {r.status_code}", response=r)
            r.raise_for_status()
            return r
        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError, requests.HTTPError) as e:
            last_exc = e
            if i < attempts - 1:
                time.sleep(backoff[min(i, len(backoff) - 1)])
            continue
    raise last_exc
    
def get_siar_token():
    base_url = os.environ.get("SIAR_BASE_URL")
    nif = os.environ.get("SIAR_NIF")
    password = os.environ.get("SIAR_PASSWORD")

    if not base_url or not nif or not password:
        raise ValueError("Faltan variables de entorno SIAR")

    r1 = _get_with_retry(
        f"{base_url}/API/V1/Autenticacion/cifrarCadena",
        params={"cadena": nif},
    )
    nif_cifrado = r1.text.strip().replace('"', "")

    r2 = _get_with_retry(
        f"{base_url}/API/V1/Autenticacion/cifrarCadena",
        params={"cadena": password},
    )
    password_cifrado = r2.text.strip().replace('"', "")

    r3 = _get_with_retry(
        f"{base_url}/API/V1/Autenticacion/obtenerToken",
        params={"Usuario": nif_cifrado, "Password": password_cifrado},
    )

    return r3.text.strip().replace('"', "")


# ==========================================================
# Rangos temporales
# ==========================================================
def build_range_from_fIni(payload):
    """
    Ventana 36 meses (3 años completos cerrados) basada en fIni.
    fIni admite 'YYYY-MM' o 'YYYY-MM-DD'. Si no viene, usa hoy.
    Devuelve (FechaInicial, FechaFinal) en 'YYYY-MM-DD'.
    """
    def _parse_fini(fini_str):
        if not fini_str:
            return date.today()
        s = str(fini_str).strip()
        if len(s) == 7 and s[4] == "-":  # YYYY-MM
            y = int(s[0:4])
            m = int(s[5:7])
            return date(y, m, 1)
        y = int(s[0:4])
        m = int(s[5:7])
        d = int(s[8:10])
        return date(y, m, d)

    def _add_months(d, months):
        y = d.year + (d.month - 1 + months) // 12
        m = (d.month - 1 + months) % 12 + 1
        return date(y, m, 1)

    fIni = payload.get("fIni")
    ref = _parse_fini(fIni)

    first_of_ref_month = date(ref.year, ref.month, 1)
    # Fin = último día del mes anterior al mes de referencia
    fecha_final_date = first_of_ref_month.fromordinal(first_of_ref_month.toordinal() - 1)
    # Inicio = 36 meses antes (primer día de mes)
    fecha_inicial_date = _add_months(first_of_ref_month, -36)

    return (
        fecha_inicial_date.strftime("%Y-%m-%d"),
        fecha_final_date.strftime("%Y-%m-%d"),
    )


def build_range_from_ciclo(payload):
    """
    Climatología mensual para previsión: últimos 36 meses CERRADOS contados
    desde hoy (no desde el año del ciclo), vía build_range_from_fIni().
    36 meses contienen cada mes del calendario exactamente 3 veces, así que
    cada mes del ciclo se promedia con sus 3 valores más recientes disponibles.
    - Ciclos en años futuros (ej. 2027) funcionan: antes la ventana se anclaba
      a año(cicloIni)-1 y caía en fechas sin datos todavía.
    - Ciclos que cruzan el año (ej. Sep->Ago) usan 3 campañas, no 2.
    Los meses del ciclo (mes_inicio/mes_fin) solo filtran qué meses se usan.
    Cambio 2026-10-01.
    Devuelve (FechaInicial, FechaFinal, mes_inicio, mes_fin).
    """
    cicloIni = payload["cicloIni"]
    cicloFin = payload["cicloFin"]

    mes_inicio = int(cicloIni[5:7])
    mes_fin = int(cicloFin[5:7])

    FechaInicial, FechaFinal = build_range_from_fIni({})  # ancla = hoy

    return FechaInicial, FechaFinal, mes_inicio, mes_fin

# ==========================================================
# Fallback helpers
# ==========================================================
def _fallback_note(idx: int) -> str:
    return "principal" if idx == 0 else f"apoyo #{idx}"


def _is_valid_pack(eto_mensual: dict, pe_mensual: dict) -> bool:
    return (
        isinstance(eto_mensual, dict)
        and isinstance(pe_mensual, dict)
        and len(eto_mensual) > 0
        and len(pe_mensual) > 0
    )


def meses_del_ciclo(mes_inicio: int, mes_fin: int) -> set:
    """
    Conjunto de meses (1-12) que forman parte del ciclo.
    Soporta ciclos que cruzan el año natural (ej. Sep->Ago: mes_inicio=9,
    mes_fin=8) devolviendo sep-dic + ene-ago, en vez de un rango vacío.
    """
    if mes_inicio <= mes_fin:
        return set(range(mes_inicio, mes_fin + 1))
    return set(range(mes_inicio, 13)) | set(range(1, mes_fin + 1))
# ==========================================================
# Intentar obtener pack (ETo+Pe) de una estación concreta
# ==========================================================
def fetch_pack_for_station(base_url_data, token, station_code, FechaInicial, FechaFinal, mes_inicio, mes_fin):
    r = requests.get(
        f"{base_url_data}/API/V1/Datos/Mensuales/ESTACION",
        params={
            "Id": station_code,
            "token": token,
            "FechaInicial": FechaInicial,
            "FechaFinal": FechaFinal,
            "DatosCalculados": "true",
        },
        timeout=60,
        verify=SIAR_CA_BUNDLE,
    )

    if r.status_code != 200:
        return False, {}, {}, {}, {}, {"http_status": r.status_code, "text_head": r.text[:180]}

    try:
        data = r.json().get("datos", [])
    except Exception:
        return False, {}, {}, {}, {}, {"error": "json_parse_error", "text_head": r.text[:180]}

    if not isinstance(data, list) or not data:
        return False, {}, {}, {}, {}, {"error": "no_rows"}

    eto_por_mes = {}
    pe_por_mes = {}
    p_por_mes  = {}
    conteo = {}

    meses_validos = meses_del_ciclo(mes_inicio, mes_fin)

    for row in data:
        try:
            mes = int(row.get("Mes"))
        except Exception:
            continue

        if mes not in meses_validos:
            continue

        eto = row.get("EtPMon")
        pe = row.get("PePMon")
        p = row.get("Precipitacion")

        try:
            eto_v = float(eto) if eto is not None and str(eto).strip() != "" else None
        except Exception:
            eto_v = None
        try:
            pe_v = float(pe) if pe is not None and str(pe).strip() != "" else None
        except Exception:
            pe_v = None
        try:
            p_v = float(p) if p is not None and str(p).strip() != "" else None
        except Exception:
            p_v = None   

        # Pack completo por fila
        if eto_v is None or pe_v is None or p_v is None:
            continue

        eto_por_mes[mes] = eto_por_mes.get(mes, 0.0) + eto_v
        pe_por_mes[mes] = pe_por_mes.get(mes, 0.0) + pe_v
        p_por_mes[mes] = p_por_mes.get(mes, 0.0) + p_v
        conteo[mes] = conteo.get(mes, 0) + 1

    eto_climatologica = {
        mes: round(eto_por_mes[mes] / conteo[mes], 3)
        for mes in eto_por_mes
        if conteo.get(mes, 0) > 0
    }
    pe_climatologica = {
        mes: round(pe_por_mes[mes] / conteo[mes], 3)
        for mes in pe_por_mes
        if conteo.get(mes, 0) > 0
    }
    p_climatologica = {
        mes: round(p_por_mes[mes] / conteo[mes], 3)
        for mes in p_por_mes
        if conteo.get(mes, 0) > 0
    }

    ok = _is_valid_pack(eto_climatologica, pe_climatologica) \
        and isinstance(p_climatologica, dict) \
        and len(p_climatologica) > 0

    return ok, eto_climatologica, pe_climatologica, p_climatologica, conteo, {
        "rows": len(data),
        "months_ok": sorted(list(eto_climatologica.keys())),
    }
# ==========================================================
# Handler Vercel
# ==========================================================
class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        _send_json(self, 200, {"ok": True, "route": "GET /api/siar_mensual.py", "mode": "BASE"})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)

            # Normalizar entrada JSON (robusto: BOM + espacios)
            text = raw.decode("utf-8", "replace")
            text = text.lstrip("\ufeff").strip()
            payload = json.loads(text)

            lat = float(payload["lat"])
            lon = float(payload["lon"])

            # Estación más cercana (por ahora: una sola; fallback vendrá después)
            candidatas = nearest_stations(lat, lon, n=6)

            # Token SIAR
            token = get_siar_token()

            # Base URL para datos: usa SIAR_BASE_URL si existe, si no el dominio estándar
            base_url_data = os.environ.get("SIAR_BASE_URL") or "https://servicio.mapa.gob.es/siarapi"

            # Elegir modo: BALANCE (ciclo) o DIAGNÓSTICO (fIni)
            has_ciclo = ("cicloIni" in payload) and ("cicloFin" in payload)
            if has_ciclo:
                FechaInicial, FechaFinal, mes_inicio, mes_fin = build_range_from_ciclo(payload)
            else:
                FechaInicial, FechaFinal = build_range_from_fIni(payload)
                mes_inicio, mes_fin = 1, 12

             # ==========================================================
            # Fallback SIAR Mensual — mosaico por mes
            # Para cada mes del ciclo: estación más cercana con dato.
            # Criterio: proximidad primero, profundidad histórica secundaria.
            # Soporta ciclos que cruzan el año natural (ej. Sep->Ago) vía
            # meses_del_ciclo() — antes asumía mes_fin >= mes_inicio y
            # devolvía un conjunto vacío para esos ciclos (fix 2026-07-30).
            # ==========================================================
            meses_ciclo = meses_del_ciclo(mes_inicio, mes_fin)
            # Solo en BALANCE: el DIAGNÓSTICO devuelve la ventana pedida tal cual
            lluvia_larga = load_lluvia_larga() if has_ciclo else {}
            meses_cubiertos = set()
            estacion_por_mes = {}   # {mes: {code, nombre, dist_km, anios}}
            estaciones_probadas = []
            eto_climatologica = {}
            pe_climatologica = {}
            p_climatologica = {}
            estacion_usada = None
            estacion_nombre = None
            fallback_index = None

            for idx, st in enumerate(candidatas):
                if meses_cubiertos >= meses_ciclo:
                    break

                code = st["Codigo"]
                estaciones_probadas.append(
                    {
                        "idx": idx,
                        "Codigo": code,
                        "Estacion": st.get("Estacion"),
                        "dist_km": round(st.get("dist_km", 0.0), 3),
                        "fallbackNote": _fallback_note(idx),
                    }
                )

                ok_any, eto_tmp, pe_tmp, p_tmp, conteo_tmp, info = fetch_pack_for_station(
                    base_url_data=base_url_data,
                    token=token,
                    station_code=code,
                    FechaInicial=FechaInicial,
                    FechaFinal=FechaFinal,
                    mes_inicio=mes_inicio,
                    mes_fin=mes_fin,
                )

                nuevos = []
                for mes in sorted(meses_ciclo - meses_cubiertos):
                    if mes in eto_tmp and mes in pe_tmp and mes in p_tmp:
                        eto_climatologica[mes] = eto_tmp[mes]
                        pe_climatologica[mes] = pe_tmp[mes]
                        p_climatologica[mes] = p_tmp[mes]
                        anios_lluvia = conteo_tmp.get(mes, 0)
                        larga = lluvia_larga_mes(lluvia_larga, code, mes, anios_lluvia)
                        if larga:
                            p_climatologica[mes], pe_climatologica[mes], anios_lluvia = larga
                        estacion_por_mes[mes] = {
                            "code": code,
                            "nombre": st.get("Estacion"),
                            "dist_km": round(st.get("dist_km", 0.0), 3),
                            "anios": conteo_tmp.get(mes, 0),
                            "aniosLluvia": anios_lluvia,
                        }
                        nuevos.append(mes)

                meses_cubiertos.update(nuevos)
                estaciones_probadas[-1]["meses_aportados"] = nuevos
                estaciones_probadas[-1]["result"] = "ok" if nuevos else "fail"
                estaciones_probadas[-1]["info"] = info

                if nuevos and estacion_usada is None:
                    estacion_usada = code
                    estacion_nombre = st.get("Estacion")
                    fallback_index = idx

            pack_ok = len(meses_cubiertos) > 0
            meses_sin_datos = sorted(list(meses_ciclo - meses_cubiertos))

            if not pack_ok:
                _send_json(
                    self,
                    200,
                    {
                        "ok": False,
                        "error": "No se pudo obtener un pack completo (EtPMon + PePMon) en ninguna estación (principal + 5 apoyos).",
                        "estacionesProbadas": estaciones_probadas,
                        "FechaInicial": FechaInicial,
                        "FechaFinal": FechaFinal,
                        "mode": "BALANCE" if has_ciclo else "DIAGNOSTICO",
                    },
                )
                return

            _send_json(
                self,
                200,
                {
                    "ok": True,
                    "estacion": estacion_usada,
                    "estacionUsada": estacion_usada,
                    "estacionNombre": estacion_nombre,
                    "fallbackIndex": fallback_index,
                    "fallbackNote": _fallback_note(fallback_index) if fallback_index is not None else "sin_datos",
                    "estacionesProbadas": estaciones_probadas,
                    "estacionPorMes": estacion_por_mes,
                    "mesesSinDatos": meses_sin_datos,
                    "etoMensual": eto_climatologica,
                    "peMensual": pe_climatologica,
                    "pMensual": p_climatologica,
                    "FechaInicial": FechaInicial,
                    "FechaFinal": FechaFinal,
                    "mode": "BALANCE" if has_ciclo else "DIAGNOSTICO",
                },
            )

        except requests.exceptions.Timeout as e:
            # Detalle (puede incluir URL con credenciales) solo en logs de Vercel
            print(f"[siar] Timeout: {e}")
            _send_json(self, 503, {"ok": False, "error": "SIAR no respondió a tiempo. Inténtalo de nuevo en unos minutos."})
        except requests.exceptions.SSLError as e:
            print(f"[siar] SSLError: {e}")
            _send_json(self, 502, {"ok": False, "error": "No se pudo establecer una conexión segura con SIAR (certificado no válido)."})
        except requests.exceptions.RequestException as e:
            print(f"[siar] RequestException: {e}")
            _send_json(self, 502, {"ok": False, "error": "No se pudo conectar con el servicio SIAR."})
        except Exception as e:
            print(f"[siar] Error: {e}")
            _send_json(self, 400, {"ok": False, "error": str(e)})
