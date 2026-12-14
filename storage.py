import json
from pathlib import Path

from analisi import convertir_rssi, validar_configuracions
from models import Configuracio


def guardar_dades(punts, llindar, configuracions, ruta):
    """Desa els noms, el llindar i les mesures en un fitxer JSON."""
    if len(punts) != 5:
        raise ValueError("Cal desar exactament cinc punts.")

    punts_validats = []
    for punt in punts:
        if not isinstance(punt, str) or punt.strip() == "":
            raise ValueError("Els noms dels punts no poden estar buits.")
        if punt in punts_validats:
            raise ValueError("Els noms dels punts han de ser diferents.")
        punts_validats.append(punt)

    llindar = convertir_rssi(llindar, "llindar")
    configuracions = validar_configuracions(configuracions)

    dades = {
        "punts": punts_validats,
        "llindar": llindar,
        "configuracions": []
    }

    for configuracio in configuracions:
        mesures = {}

        for punt in punts_validats:
            if punt not in configuracio.mesures:
                raise ValueError("Falta la mesura del punt " + punt + ".")
            mesures[punt] = convertir_rssi(configuracio.mesures[punt], punt)

        dades["configuracions"].append({
            "nom": configuracio.nom,
            "mesures": mesures
        })

    # Preparem el JSON abans d'obrir el fitxer. allow_nan=False rebutja nan i inf.
    text_json = json.dumps(
        dades,
        ensure_ascii=False,
        indent=4,
        allow_nan=False
    )

    ruta = Path(ruta)
    with open(ruta, "w", encoding="utf-8") as fitxer:
        fitxer.write(text_json)


def carregar_dades(ruta):
    """Carrega les dades d'un JSON i comprova que tinguin l'estructura esperada."""
    ruta = Path(ruta)

    try:
        with open(ruta, "r", encoding="utf-8") as fitxer:
            dades = json.load(fitxer)
    except FileNotFoundError:
        raise ValueError("No s'ha trobat el fitxer de mesures.")
    except json.JSONDecodeError:
        raise ValueError("El fitxer de mesures no conté un JSON vàlid.")

    if not isinstance(dades, dict):
        raise ValueError("El contingut del fitxer no és correcte.")

    if "punts" not in dades or "llindar" not in dades or "configuracions" not in dades:
        raise ValueError("El fitxer no conté totes les dades necessàries.")

    punts = dades["punts"]
    if not isinstance(punts, list) or len(punts) != 5:
        raise ValueError("El fitxer ha de contenir cinc punts de mesura.")

    punts_validats = []
    for punt in punts:
        if not isinstance(punt, str) or punt.strip() == "":
            raise ValueError("El fitxer conté un nom de punt incorrecte.")
        if punt in punts_validats:
            raise ValueError("El fitxer conté noms de punts repetits.")
        punts_validats.append(punt)

    llindar = convertir_rssi(dades["llindar"], "llindar")

    dades_configuracions = dades["configuracions"]
    if not isinstance(dades_configuracions, list) or len(dades_configuracions) != 3:
        raise ValueError("El fitxer ha de contenir tres configuracions.")

    configuracions = []
    noms_configuracions = []

    for dades_configuracio in dades_configuracions:
        if not isinstance(dades_configuracio, dict):
            raise ValueError("Una configuració del fitxer no és correcta.")

        if "nom" not in dades_configuracio or "mesures" not in dades_configuracio:
            raise ValueError("Falten dades d'una configuració.")

        nom = dades_configuracio["nom"]
        mesures_originals = dades_configuracio["mesures"]

        if not isinstance(nom, str) or nom.strip() == "":
            raise ValueError("El nom d'una configuració no és correcte.")

        if nom in noms_configuracions:
            raise ValueError("El fitxer conté configuracions repetides.")
        noms_configuracions.append(nom)

        if not isinstance(mesures_originals, dict) or len(mesures_originals) != 5:
            raise ValueError("Cada configuració ha de contenir cinc mesures.")

        mesures = {}
        for punt in punts_validats:
            if punt not in mesures_originals:
                raise ValueError("Al fitxer falta la mesura del punt " + punt + ".")
            mesures[punt] = convertir_rssi(mesures_originals[punt], punt)

        configuracions.append(Configuracio(nom, mesures))

    dades_recuperades = {
        "punts": punts_validats,
        "llindar": llindar,
        "configuracions": configuracions
    }

    # Tornem a comprovar que les tres configuracions comparteixen els mateixos punts.
    dades_recuperades["configuracions"] = validar_configuracions(configuracions)

    return dades_recuperades
