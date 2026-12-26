import flet as ft
import flet_charts as fch
from pathlib import Path

from analisi import comparar_configuracions, convertir_rssi
from models import Configuracio, SistemaWiFi
from storage import carregar_dades, guardar_dades

# Les configuracions i els punts per defecte són fixos: utilitzem tuples.
NOMS_CONFIGURACIO = (
    "Router sense repetidor",
    "Repetidor - endoll A",
    "Repetidor - endoll B"
)

PUNTS_PER_DEFECTE = ("Menjador", "Dormitori", "Cuina", "Despatx", "Passadís")
FITXER_DADES = Path(__file__).resolve().parent / "mesures.json"


def main(page):
    page.title = "Assistent per triar la ubicació d'un repetidor Wi-Fi"
    page.padding = 16
    page.scroll = ft.ScrollMode.AUTO

    camp_llindar = ft.TextField(
        label="Llindar mínim de cobertura (dBm)",
        value="-67",
        width=230
    )

    missatge = ft.Text(
        "Tria entre 2 i 5 punts. Per cada punt cal introduir les tres mesures."
    )
    resultats = ft.Column(spacing=8)
    camps_punts = []
    camps_mesures = []
    targetes = []

    for i in range(5):
        camp = ft.TextField(
            label="Nom del punt " + str(i + 1),
            value=PUNTS_PER_DEFECTE[i],
            expand=True
        )
        camps_punts.append(camp)

    for i in range(5):
        camps_configuracio = []

        for j in range(3):
            camp = ft.TextField(
                label=NOMS_CONFIGURACIO[j],
                hint_text="Ex. -65",
                width=220
            )
            camps_configuracio.append(camp)

        camps_mesures.append(camps_configuracio)

        targetes.append(
            ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Punt de mesura " + str(i + 1), weight=ft.FontWeight.BOLD),
                        camps_punts[i],
                        ft.Column(camps_configuracio, spacing=6)
                    ],
                    spacing=8
                ),
                padding=12,
                border=ft.Border.all(1, "#cbd5e1"),
                border_radius=10
            )
        )

    def actualitzar_visibilitat_punts(e=None):
        """Mostra només les files que s'han seleccionat."""
        try:
            num_punts = int(camp_nombre_punts.value.strip())
        except (ValueError, AttributeError):
            missatge.value = "El nombre de punts ha de ser un número entre 2 i 5."
            missatge.color = "#b91c1c"
            page.update()
            return

        if num_punts < 2 or num_punts > 5:
            missatge.value = "Has de seleccionar entre dos i cinc punts."
            missatge.color = "#b91c1c"
            page.update()
            return

        for i in range(5):
            targetes[i].visible = i < num_punts

        missatge.value = "Introdueix les tres mesures per a cada punt visible."
        missatge.color = "#334155"
        page.update()

    camp_nombre_punts = ft.TextField(
        label="Nombre de punts a comparar (2-5)",
        value="5",
        width=230,
        on_change=actualitzar_visibilitat_punts
    )

    def recollir_dades():
        """Recull i valida els camps dels punts seleccionats."""
        try:
            num_punts = int(camp_nombre_punts.value.strip())
        except (ValueError, AttributeError):
            raise ValueError("El nombre de punts ha de ser un número entre 2 i 5.")

        if num_punts < 2 or num_punts > 5:
            raise ValueError("Has de seleccionar entre dos i cinc punts.")

        punts = []

        for i in range(num_punts):
            nom = camps_punts[i].value.strip()

            if nom == "":
                raise ValueError("Cal escriure el nom del punt " + str(i + 1) + ".")

            if nom in punts:
                raise ValueError("Els noms dels punts han de ser diferents.")

            punts.append(nom)

        llindar = convertir_rssi(camp_llindar.value, "llindar")
        sistema = SistemaWiFi()

        for j in range(3):
            mesures = {}

            for i in range(num_punts):
                punt = punts[i]
                valor = camps_mesures[i][j].value
                nom_camp = NOMS_CONFIGURACIO[j] + " / " + punt
                mesures[punt] = convertir_rssi(valor, nom_camp)

            configuracio = Configuracio(NOMS_CONFIGURACIO[j], mesures)
            sistema.afegir_configuracio(configuracio)

        return punts, llindar, sistema.obtenir_configuracions()

    def crear_grafica(comparacio):
        """Crea una gràfica de barres amb els punts que compleixen el llindar."""
        grups = []
        etiquetes = [
            "Router",
            "Endoll A",
            "Endoll B"
        ]
        colors = [
            ft.Colors.BLUE,
            ft.Colors.ORANGE,
            ft.Colors.GREEN
        ]

        for i in range(len(comparacio["resultats"])):
            resultat = comparacio["resultats"][i]

            grups.append(
                fch.BarChartGroup(
                    x=i,
                    rods=[
                        fch.BarChartRod(
                            from_y=0,
                            to_y=resultat.punts_correctes,
                            width=42,
                            color=colors[i],
                            tooltip=(
                                resultat.nom + ": "
                                + str(resultat.punts_correctes)
                                + "/" + str(comparacio["num_punts"])
                            ),
                            border_radius=6
                        )
                    ]
                )
            )

        etiquetes_eix = []
        for i in range(len(etiquetes)):
            etiquetes_eix.append(
                fch.ChartAxisLabel(
                    value=i,
                    label=ft.Text(etiquetes[i])
                )
            )

        grafica = fch.BarChart(
            groups=grups,
            bottom_axis=fch.ChartAxis(
                labels=etiquetes_eix,
                label_size=70
            ),
            left_axis=fch.ChartAxis(
                title=ft.Text("Punts amb cobertura suficient"),
                label_size=35
            ),
            horizontal_grid_lines=fch.ChartGridLines(
                color=ft.Colors.GREY_300,
                width=1
            ),
            min_y=0,
            max_y=comparacio["num_punts"],
            interactive=True,
            border=ft.Border.all(1, ft.Colors.GREY_300),
            height=280
        )

        return ft.Container(
            content=grafica,
            padding=10,
            border_radius=8
        )

    def mostrar_resultats(comparacio):
        """Mostra la recomanació, la gràfica i el resum de cada configuració."""
        resultats.controls.clear()

        if len(comparacio["guanyadores"]) == 1:
            text_recomanacio = (
                "Configuració recomanada: " + comparacio["guanyadores"][0]
            )
        else:
            text_recomanacio = (
                "Empat entre: " + ", ".join(comparacio["guanyadores"])
            )

        resultats.controls.append(
            ft.Text(text_recomanacio, size=18, weight=ft.FontWeight.BOLD)
        )
        resultats.controls.append(
            ft.Text("Comparació visual de la cobertura", size=16, weight=ft.FontWeight.BOLD)
        )
        resultats.controls.append(crear_grafica(comparacio))
        resultats.controls.append(
            ft.Text(
                "La gràfica mostra quants punts compleixen el llindar en cada "
                "configuració. Si hi ha empat, el programa aplica el criteri "
                "del senyal del punt més feble.",
                size=12,
                color="#64748b"
            )
        )

        num_punts = comparacio["num_punts"]

        for resultat in comparacio["resultats"]:
            if len(resultat.punts_febles) > 0:
                febles = ", ".join(resultat.punts_febles)
            else:
                febles = "Cap"

            resultats.controls.append(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Text(resultat.nom, weight=ft.FontWeight.BOLD, size=16),
                            ft.Text(
                                "Cobertura suficient: "
                                + str(resultat.punts_correctes)
                                + "/"
                                + str(num_punts)
                                + " punts"
                            ),
                            ft.Text(
                                "Senyal del punt més feble: "
                                + str(resultat.senyal_minim)
                                + " dBm"
                            ),
                            ft.Text("Punts per sota del llindar: " + febles)
                        ],
                        spacing=4
                    ),
                    padding=10,
                    border=ft.Border.all(1, "#cbd5e1"),
                    border_radius=8
                )
            )

    def analitzar_click(e):
        try:
            punts, llindar, configuracions = recollir_dades()
            comparacio = comparar_configuracions(configuracions, llindar)
            mostrar_resultats(comparacio)
            missatge.value = "Anàlisi completada correctament."
            missatge.color = "#166534"

        except ValueError as error:
            resultats.controls.clear()
            missatge.value = str(error)
            missatge.color = "#b91c1c"

        page.update()

    def desar_click(e):
        try:
            punts, llindar, configuracions = recollir_dades()
            guardar_dades(punts, llindar, configuracions, FITXER_DADES)
            missatge.value = (
                "Mesures desades correctament a " + str(FITXER_DADES.name) + "."
            )
            missatge.color = "#166534"

        except (ValueError, OSError) as error:
            missatge.value = str(error)
            missatge.color = "#b91c1c"

        page.update()

    def carregar_click(e):
        try:
            dades = carregar_dades(FITXER_DADES)
            punts = dades["punts"]
            configuracions = dades["configuracions"]
            num_punts = len(punts)

            camp_nombre_punts.value = str(num_punts)
            camp_llindar.value = str(dades["llindar"])

            for i in range(5):
                if i < num_punts:
                    camps_punts[i].value = punts[i]
                else:
                    camps_punts[i].value = PUNTS_PER_DEFECTE[i]

            for j in range(3):
                mesures = configuracions[j].mesures

                for i in range(5):
                    if i < num_punts:
                        camps_mesures[i][j].value = str(mesures[punts[i]])
                    else:
                        camps_mesures[i][j].value = ""

            actualitzar_visibilitat_punts()
            resultats.controls.clear()
            missatge.value = "Mesures carregades correctament."
            missatge.color = "#166534"

        except (ValueError, OSError, KeyError, TypeError, IndexError) as error:
            resultats.controls.clear()
            missatge.value = str(error)
            missatge.color = "#b91c1c"

        page.update()

    elements = [
        ft.Text(
            "Assistent per triar la ubicació d'un repetidor Wi-Fi",
            size=24,
            weight=ft.FontWeight.BOLD
        ),
        ft.Text(
            "Compara el router sol amb dues ubicacions candidates del repetidor. "
            "Utilitza el mateix dispositiu i els mateixos punts per a les mesures."
        ),
        ft.Divider(),
        ft.Text("1. Paràmetres de comparació", size=18, weight=ft.FontWeight.BOLD),
        camp_llindar,
        camp_nombre_punts,
        ft.Text(
            "Només es mostraran les files seleccionades. "
            "Per a cada punt visible cal introduir les tres mesures.",
            size=12
        ),
        ft.Text("2. Mesures de la xarxa", size=18, weight=ft.FontWeight.BOLD)
    ]

    for targeta in targetes:
        elements.append(targeta)

    elements.append(
        ft.Row(
            [
                ft.FilledButton("Analitzar cobertura", on_click=analitzar_click),
                ft.OutlinedButton("Desar mesures", on_click=desar_click),
                ft.OutlinedButton("Carregar mesures", on_click=carregar_click)
            ],
            wrap=True
        )
    )
    elements.append(missatge)
    elements.append(ft.Divider())
    elements.append(ft.Text("3. Resultats", size=18, weight=ft.FontWeight.BOLD))
    elements.append(resultats)
    elements.append(
        ft.Text(
            "Les mesures s'introdueixen manualment. Un valor RSSI més proper a 0 dBm "
            "indica un senyal més fort.",
            size=12,
            color="#64748b"
        )
    )

    page.add(ft.Column(elements, spacing=12))
    actualitzar_visibilitat_punts()


if __name__ == "__main__":
    ft.run(main)
