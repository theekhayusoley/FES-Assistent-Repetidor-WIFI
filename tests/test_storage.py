import json
import tempfile
import unittest
from pathlib import Path

from models import Configuracio
from storage import carregar_dades, guardar_dades


class TestStorage(unittest.TestCase):
    def crear_configuracions(self, punts):
        return [
            Configuracio("Router", {
                punts[0]: -50, punts[1]: -60, punts[2]: -70,
                punts[3]: -80, punts[4]: -65
            }),
            Configuracio("Endoll A", {
                punts[0]: -51, punts[1]: -61, punts[2]: -71,
                punts[3]: -81, punts[4]: -66
            }),
            Configuracio("Endoll B", {
                punts[0]: -52, punts[1]: -62, punts[2]: -72,
                punts[3]: -82, punts[4]: -67
            })
        ]

    def test_desar_i_carregar(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "mesures.json"
            punts = ["Sala", "Dormitori", "Cuina", "Despatx", "Passadis"]
            configuracions = self.crear_configuracions(punts)

            guardar_dades(punts, -67, configuracions, ruta)
            dades = carregar_dades(ruta)

            self.assertEqual(dades["llindar"], -67)
            self.assertEqual(dades["punts"], punts)
            self.assertEqual(len(dades["configuracions"]), 3)
            self.assertEqual(dades["configuracions"][0].mesures["Sala"], -50)

    def test_fitxer_inexistent(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "no_existeix.json"
            with self.assertRaises(ValueError):
                carregar_dades(ruta)

    def test_json_incorrecte(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "mesures.json"
            with open(ruta, "w", encoding="utf-8") as fitxer:
                fitxer.write("{ no és json")
            with self.assertRaises(ValueError):
                carregar_dades(ruta)

    def test_estructura_incorrecta(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "mesures.json"
            with open(ruta, "w", encoding="utf-8") as fitxer:
                fitxer.write('{"punts": [], "llindar": -67, "configuracions": []}')
            with self.assertRaises(ValueError):
                carregar_dades(ruta)

    def test_desar_rebutja_valors_no_finis(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "mesures.json"
            punts = ["Sala", "Dormitori", "Cuina", "Despatx", "Passadis"]
            configuracions = self.crear_configuracions(punts)
            configuracions[0].mesures["Sala"] = float("nan")

            with self.assertRaises(ValueError):
                guardar_dades(punts, -67, configuracions, ruta)

            self.assertFalse(ruta.exists())

    def test_carregar_rebutja_mesura_no_finita(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "mesures.json"
            punts = ["Sala", "Dormitori", "Cuina", "Despatx", "Passadis"]
            configuracions = self.crear_configuracions(punts)
            dades = {
                "punts": punts,
                "llindar": -67,
                "configuracions": []
            }

            for configuracio in configuracions:
                dades["configuracions"].append({
                    "nom": configuracio.nom,
                    "mesures": configuracio.mesures
                })

            dades["configuracions"][0]["mesures"]["Sala"] = float("inf")

            with open(ruta, "w", encoding="utf-8") as fitxer:
                json.dump(dades, fitxer)

            with self.assertRaises(ValueError):
                carregar_dades(ruta)


if __name__ == "__main__":
    unittest.main()
