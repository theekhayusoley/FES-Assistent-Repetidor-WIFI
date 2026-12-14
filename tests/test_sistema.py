import unittest

from models import Configuracio, SistemaWiFi


class TestSistemaWiFi(unittest.TestCase):
    def test_afegir_i_obtenir_configuracions(self):
        sistema = SistemaWiFi()
        configuracio = Configuracio("Router", {"Sala": -55})

        sistema.afegir_configuracio(configuracio)
        llista = sistema.obtenir_configuracions()

        self.assertEqual(len(llista), 1)
        self.assertEqual(llista[0].nom, "Router")

    def test_no_permetre_noms_repetits(self):
        sistema = SistemaWiFi()
        sistema.afegir_configuracio(Configuracio("Router", {}))

        with self.assertRaises(ValueError):
            sistema.afegir_configuracio(Configuracio("Router", {}))
