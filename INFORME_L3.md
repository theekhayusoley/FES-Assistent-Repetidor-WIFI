# L3 - Informe de versió beta

## 1. Resum de la beta

La versió beta implementa el flux principal de l'Assistent per triar la ubicació d'un repetidor Wi-Fi. Permet introduir les mesures RSSI de cinc punts per a tres configuracions de xarxa, establir un llindar i obtenir una recomanació.

Les tres configuracions que es comparen són:
- Router sense repetidor.
- Router amb repetidor a l'endoll A.
- Router amb repetidor a l'endoll B.

Les mesures s'introdueixen manualment. L'aplicació no consulta el senyal Wi-Fi directament.

## 2. Flux principal funcional

1. L'usuari escriu els noms dels cinc punts de mesura.
2. Introdueix les quinze mesures RSSI en dBm.
3. Estableix el llindar mínim de cobertura.
4. Prem el botó **Analitzar cobertura**.
5. El programa valida les dades, compara les configuracions i mostra els resultats.

Per a cada configuració, es mostra el nombre de punts que compleixen el llindar, el valor RSSI del punt més feble i els punts que queden per sota del llindar.

L'algoritme aplica primer el nombre de punts que compleixen el llindar. Si hi ha empat, compara el senyal del punt més feble. Si els dos criteris coincideixen, mostra totes les configuracions empatades.

## 3. Organització del codi

- `main.py`: interfície gràfica amb Flet i recollida de les dades.
- `models.py`: classes `Configuracio`, `ResultatConfiguracio` i `SistemaWiFi`.
- `analisi.py`: conversió, validació i comparació de les mesures.
- `tests/`: proves de l'algoritme, del sistema de configuracions i d'integració.

La classe `SistemaWiFi` organitza les configuracions en un diccionari i evita que s'afegeixin dues configuracions amb el mateix nom. Aquesta estructura aplica la composició d'objectes treballada a classe.

També s'utilitzen tuples per als noms fixos de les configuracions i els punts per defecte, i `math.isfinite()` per rebutjar valors RSSI no finits.

## 4. Proves inicials

La beta inclou dotze proves automatitzades amb `unittest`:

| Àmbit | Nombre de proves |
|---|---:|
| Algoritme i validació RSSI | 9 |
| Classe `SistemaWiFi` | 2 |
| Integració entre sistema i algoritme | 1 |
| **Total** | **12** |

Resultat de l'execució al nostre entorn de desenvolupament: **12 proves superades, 0 errors i 0 fallades**.

La comanda per executar-les és:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Aquestes proves comproven el nucli Python i la integració entre classes i algoritme. No substitueixen la prova manual de la interfície Flet.

## 5. Dificultats trobades

La primera dificultat és interpretar els valors RSSI, ja que són negatius i un valor més proper a zero representa un senyal més fort. Per això, en el desempat s'ha de seleccionar el valor més alt del punt més feble.

Una altra dificultat és garantir que les tres configuracions utilitzin exactament els mateixos cinc punts i que no hi hagi mesures buides, no numèriques o no finites.

Finalment, s'ha hagut d'organitzar la informació de les configuracions en classes i diccionaris per poder-la passar de la interfície a l'algoritme de manera ordenada.

## 6. Feina pendent

- Executar les proves a l'ordinador de desenvolupament i comprovar que el resultat coincideix.
- Fer una prova manual completa de la interfície Flet amb dades correctes i incorrectes.
- Comprovar l'accés des del navegador d'un mòbil connectat a la mateixa xarxa local.
- Prendre mesures reals en cinc punts i amb les tres configuracions.
- Incorporar el desament i la càrrega de mesures amb JSON en la versió final.
- Afegir captures de pantalla de l'aplicació i dels resultats.

## 7. Repositori

Codi de la versió beta L3:

https://github.com/theekhayusoley/FES-Assistent-Repetidor-WIFI/tree/l3-beta

Les dades utilitzades en les proves automatitzades són sintètiques; no s'han de presentar com a mesures reals d'un habitatge.
