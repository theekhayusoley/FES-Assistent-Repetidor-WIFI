class Configuracio:
    """Representa una configuració de la xarxa Wi-Fi."""

    def __init__(self, nom, mesures):
        self.nom = nom
        self.mesures = mesures


class ResultatConfiguracio:
    """Guarda el resultat de l'anàlisi d'una configuració."""

    def __init__(self, nom, punts_correctes, senyal_minim, punts_febles):
        self.nom = nom
        self.punts_correctes = punts_correctes
        self.senyal_minim = senyal_minim
        self.punts_febles = punts_febles


class SistemaWiFi:
    """Organitza les configuracions que es volen comparar."""

    def __init__(self):
        self.configuracions = {}

    def afegir_configuracio(self, configuracio):
        """Afegeix una configuració i evita repetir-ne el nom."""
        if configuracio.nom in self.configuracions:
            raise ValueError("Ja existeix una configuració amb aquest nom.")

        self.configuracions[configuracio.nom] = configuracio

    def obtenir_configuracions(self):
        """Retorna les configuracions guardades en una llista."""
        llista = []

        for nom in self.configuracions:
            llista.append(self.configuracions[nom])

        return llista
