import json
import tempfile
import unittest
from pathlib import Path

from models import Configuracio
from storage import carregar_dades, guardar_dades


class TestStorage(unittest.TestCase):
    def crear_configuracions(self, punts):
        valors = [
            [-50, -60, -70, -80, -65],
            [-51, -61, -71, -81, -66],
            [-52, -62, -72, -82, -67]
        ]
        noms = ["Router", "Endoll A", "Endoll B"]
        configuracions = []

        for j in range(3):
            mesures = {}
            for i in range(len(punts)):
                mesures[punts[i]] = valors[j][i]
            configuracions.append(Configuracio(noms[j], mesures))

        return configuracions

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

    def test_desar_i_carregar_diferents_quantitats_de_punts(self):
        for num_punts in [2, 3, 5]:
            with self.subTest(num_punts=num_punts):
                with tempfile.TemporaryDirectory() as carpeta:
                    ruta = Path(carpeta) / "mesures.json"
                    punts = ["Punt " + str(i + 1) for i in range(num_punts)]
                    configuracions = self.crear_configuracions(punts)

                    guardar_dades(punts, -67, configuracions, ruta)
                    dades = carregar_dades(ruta)

                    self.assertEqual(len(dades["punts"]), num_punts)
                    for configuracio in dades["configuracions"]:
                        self.assertEqual(len(configuracio.mesures), num_punts)

    def test_no_permet_desar_zero_punts(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "mesures.json"
            configuracions = [
                Configuracio("Router", {}),
                Configuracio("Endoll A", {}),
                Configuracio("Endoll B", {})
            ]
            with self.assertRaises(ValueError):
                guardar_dades([], -67, configuracions, ruta)

    def test_no_permet_desar_un_punt(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "mesures.json"
            punts = ["Sala"]
            configuracions = self.crear_configuracions(punts)

            with self.assertRaises(ValueError):
                guardar_dades(punts, -67, configuracions, ruta)

    def test_no_permet_carregar_un_punt(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "mesures.json"
            dades = {
                "punts": ["Sala"],
                "llindar": -67,
                "configuracions": [
                    {"nom": "Router", "mesures": {"Sala": -50}},
                    {"nom": "Endoll A", "mesures": {"Sala": -60}},
                    {"nom": "Endoll B", "mesures": {"Sala": -55}}
                ]
            }

            with open(ruta, "w", encoding="utf-8") as fitxer:
                json.dump(dades, fitxer)

            with self.assertRaises(ValueError):
                carregar_dades(ruta)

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
