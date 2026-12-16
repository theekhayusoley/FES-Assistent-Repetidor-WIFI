import tempfile
import unittest
from pathlib import Path

from analisi import comparar_configuracions
from models import Configuracio, SistemaWiFi
from storage import carregar_dades, guardar_dades


class TestIntegracio(unittest.TestCase):
    def crear_sistema(self, punts, valors):
        noms = ["Router", "Endoll A", "Endoll B"]
        sistema = SistemaWiFi()

        for j in range(3):
            mesures = {}
            for i in range(len(punts)):
                mesures[punts[i]] = valors[j][i]
            sistema.afegir_configuracio(Configuracio(noms[j], mesures))

        return sistema

    def test_comparar_desar_carregar_i_tornar_a_comparar(self):
        punts = ["Menjador", "Dormitori", "Cuina", "Despatx", "Passadis"]
        valors = [
            [-48, -82, -65, -78, -70],
            [-52, -63, -61, -76, -66],
            [-55, -60, -64, -70, -65]
        ]

        sistema = self.crear_sistema(punts, valors)

        primer_resultat = comparar_configuracions(
            sistema.obtenir_configuracions(),
            -67
        )
        self.assertEqual(primer_resultat["guanyadores"], ["Endoll B"])

        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "mesures.json"
            guardar_dades(
                punts,
                -67,
                sistema.obtenir_configuracions(),
                ruta
            )
            dades = carregar_dades(ruta)

        segon_resultat = comparar_configuracions(
            dades["configuracions"],
            dades["llindar"]
        )

        self.assertEqual(
            segon_resultat["guanyadores"],
            primer_resultat["guanyadores"]
        )
        self.assertEqual(
            segon_resultat["resultats"][2].punts_correctes,
            primer_resultat["resultats"][2].punts_correctes
        )

    def test_integracio_amb_dos_punts(self):
        punts = ["Sala", "Dormitori"]
        valors = [
            [-80, -80],
            [-60, -75],
            [-55, -65]
        ]
        sistema = self.crear_sistema(punts, valors)

        primer_resultat = comparar_configuracions(
            sistema.obtenir_configuracions(),
            -67
        )
        self.assertEqual(primer_resultat["num_punts"], 2)
        self.assertEqual(primer_resultat["guanyadores"], ["Endoll B"])

        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "mesures.json"
            guardar_dades(punts, -67, sistema.obtenir_configuracions(), ruta)
            dades = carregar_dades(ruta)

        segon_resultat = comparar_configuracions(
            dades["configuracions"],
            dades["llindar"]
        )

        self.assertEqual(dades["punts"], punts)
        self.assertEqual(segon_resultat["num_punts"], 2)
        self.assertEqual(segon_resultat["guanyadores"], ["Endoll B"])


if __name__ == "__main__":
    unittest.main()
