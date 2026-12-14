# Assistent per triar la ubicació d'un repetidor Wi-Fi

## Versió beta L3

Aquesta beta permet completar el flux principal del projecte: introduir les mesures RSSI de les tres configuracions, analitzar-les i veure la recomanació.

## Funcionalitats disponibles

- Introduir els noms de cinc punts de mesura.
- Introduir les quinze mesures RSSI en dBm.
- Escollir el llindar mínim de senyal.
- Comparar el router sense repetidor amb dues ubicacions candidates del repetidor.
- Mostrar quants punts compleixen el llindar i quins punts queden per sota.
- Recomanar una configuració o indicar un empat.

Les mesures s'obtenen amb una eina externa i s'introdueixen manualment. Cal utilitzar el mateix dispositiu i els mateixos punts en les tres configuracions. L'aplicació no mesura el Wi-Fi automàticament.

## Requisits

- Python 3.10 o superior.
- Flet 1.1.2.

## Executar amb Visual Studio Code (Windows)

1. Obre aquesta carpeta amb Visual Studio Code.
2. Obre el terminal integrat: **Terminal > New Terminal**.
3. Crea l'entorn virtual:

```powershell
python -m venv .venv
```

4. Instal·la Flet:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

5. Executa l'aplicació:

```powershell
.\.venv\Scripts\flet.exe run main.py
```

## Proves inicials

Executa les proves amb:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

La beta inclou proves del criteri principal, del desempat, dels empats, de la validació RSSI, de la classe `SistemaWiFi` i una prova d'integració entre el sistema i l'algoritme.

## Estructura del projecte

- `main.py`: interfície gràfica amb Flet i flux d'entrada/anàlisi.
- `models.py`: classes `Configuracio`, `ResultatConfiguracio` i `SistemaWiFi`.
- `analisi.py`: conversió, validació i comparació de les mesures.
- `tests/`: proves unitàries i d'integració.
- `requirements.txt`: biblioteca necessària per a la interfície.

## Conceptes de classe utilitzats

- Tuples per representar els noms fixos de les configuracions i els punts per defecte.
- Mòduls propis i importacions per separar el programa.
- Funcions, condicionals, bucles, llistes i diccionaris.
- Classes, objectes, `__init__()` i `self`.
- Composició: `SistemaWiFi` conté les configuracions.
- Excepcions `ValueError` per rebutjar dades incorrectes.
- `unittest` per provar els càlculs i el funcionament conjunt.

## Dificultats trobades

La principal dificultat és interpretar els valors RSSI, perquè són negatius i un valor més proper a zero representa un senyal més fort. Per això, el criteri de desempat no consisteix a seleccionar el valor numèric més petit, sinó el valor més alt del punt més feble.

Una altra dificultat és assegurar que les tres configuracions utilitzin exactament els mateixos cinc punts i que no hi hagi mesures buides, no numèriques o no finites. També cal organitzar les configuracions de manera que la interfície i l'algoritme treballin amb les mateixes dades.

## Feina pendent després de la beta

- Afegir el desament i la recuperació de les mesures amb fitxers JSON.
- Fer proves amb mesures reals d'un habitatge.
- Comprovar l'ús de la interfície des del navegador d'un mòbil a la mateixa xarxa local.
- Fer una prova manual completa de la interfície amb dades vàlides i incorrectes.
- Revisar la presentació dels resultats.

Aquesta beta se centra en el flux principal de comparació. Les funcions de desament i càrrega s'incorporaran en la versió final.
