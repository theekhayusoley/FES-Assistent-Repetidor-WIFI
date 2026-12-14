import unittest

from analisi import comparar_configuracions
from models import Configuracio, SistemaWiFi


class TestIntegracio(unittest.TestCase):
    def test_sistema_i_algoritme_recomanen_endoll_b(self):
        sistema = SistemaWiFi()
        punts = ["Menjador", "Dormitori", "Cuina", "Despatx", "Passadis"]
        mesures_router = [-48, -82, -65, -78, -70]
        mesures_a = [-52, -63, -61, -76, -66]
        mesures_b = [-55, -60, -64, -70, -65]
        valors = [mesures_router, mesures_a, mesures_b]
        noms = ["Router", "Endoll A", "Endoll B"]

        for j in range(3):
            mesures = {}
            for i in range(5):
                mesures[punts[i]] = valors[j][i]
            sistema.afegir_configuracio(Configuracio(noms[j], mesures))

        resultat = comparar_configuracions(sistema.obtenir_configuracions(), -67)

        self.assertEqual(resultat["guanyadores"], ["Endoll B"])
        self.assertEqual(resultat["resultats"][2].punts_correctes, 4)
