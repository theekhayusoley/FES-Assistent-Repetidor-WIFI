# Assistent per triar la ubicació d'un repetidor Wi-Fi

Aplicació en Python amb una interfície gràfica Flet per comparar tres configuracions Wi-Fi a partir de mesures RSSI introduïdes manualment en entre dos i cinc punts d'un habitatge.

## Funcionament

1. Escriu un llindar mínim de cobertura en dBm.
2. Tria quants punts vols comparar, entre un i cinc.
3. Introdueix els noms dels punts a les primeres files i les seves mesures RSSI per a les tres configuracions.
4. Prem **Analitzar cobertura** per veure els resultats, la gràfica de cobertura i la configuració recomanada.
5. Fes servir **Desar mesures** i **Carregar mesures** per guardar o recuperar les dades en un fitxer JSON.

Per a cada punt seleccionat cal introduir les tres mesures: router sense repetidor, repetidor a l'endoll A i repetidor a l'endoll B. Les tres configuracions sempre es comparen als mateixos punts. Les files posteriors al nombre seleccionat no s'utilitzen.

Les mesures s'obtenen amb una eina externa d'anàlisi Wi-Fi i s'introdueixen manualment. Cal utilitzar el mateix dispositiu als mateixos punts per comparar les configuracions. L'aplicació no mesura el Wi-Fi automàticament.

## Criteris de comparació

- Primer es compten els punts que igualen o superen el llindar RSSI.
- Guanya la configuració que compleix el llindar en més punts.
- Si hi ha un empat, es compara el valor RSSI del punt més feble. Guanya el valor més alt, és a dir, el més proper a zero.
- Si continua l'empat, es mostren totes les configuracions empatades.

La gràfica de barres representa el nombre de punts que compleixen el llindar en cada configuració. El criteri del punt més feble continua apareixent en el resum textual dels resultats.

Els valors RSSI vàlids per a l'aplicació van de -120 a 0 dBm.

## Requisits

- Python 3.10 o superior.
- Flet 1.1.2.
- flet-charts 1.1.2.

## Executar amb Visual Studio Code (Windows)

1. Obre la carpeta del projecte amb Visual Studio Code.
2. Obre el terminal: **Terminal > New Terminal**.
3. Crea l'entorn virtual:

```powershell
python -m venv .venv
```

4. Instal·la les dependències:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

5. Executa l'aplicació:

```powershell
.\.venv\Scripts\flet.exe run main.py
```

Les mesures es desen al fitxer `mesures.json`, situat a la carpeta del projecte.

## Proves

Executa totes les proves automatitzades amb:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Les proves cobreixen l'algoritme, els criteris de desempat, la validació de les dades, la classe `SistemaWiFi`, la persistència JSON i la integració entre aquests components. La gràfica representa els resultats calculats per l'algoritme i no canvia els criteris de decisió.

## Estructura del projecte

- `main.py`: interfície gràfica Flet, gràfica de barres i accions dels botons.
- `models.py`: classes `Configuracio`, `ResultatConfiguracio` i `SistemaWiFi`.
- `analisi.py`: conversió, validació i algoritme de comparació.
- `storage.py`: lectura i escriptura de dades JSON.
- `tests/`: proves unitàries i d'integració.
- `data/mesures_exemple.json`: dades sintètiques per provar el projecte.
- `requirements.txt`: biblioteques necessàries per a la interfície i la gràfica.

## Conceptes de programació utilitzats

El projecte utilitza variables, condicionals, bucles, funcions, llistes, diccionaris i tuples. També incorpora mòduls propis, classes i objectes, composició mitjançant `SistemaWiFi`, excepcions, fitxers amb `Path`, JSON i proves amb `unittest`.

No s'utilitza herència ni SQLite perquè no són necessaris per a les funcionalitats d'aquest projecte.

## Limitacions

- Es comparen un màxim de cinc punts i tres configuracions fixes.
- Les mesures s'introdueixen manualment.
- S'utilitza un únic llindar per a les tres configuracions.
- Només s'avalua el nivell RSSI; no es mesuren velocitat, latència, jitter ni interferències.
