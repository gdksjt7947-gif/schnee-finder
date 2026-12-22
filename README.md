# Schnee-Finder

**Wo sind die Pisten gerade gut?** Startort eingeben, Umkreis wählen und sehen, welche Skigebiete in der Nähe gerade gute Bedingungen haben und wo in den nächsten Wochen Schnee kommt.

**Ausprobieren:** https://DEIN-GITHUB-NAME.github.io/schnee-finder/

## Was der Schnee-Finder zeigt

- **Pisten-Check** für rund 100 Skigebiete in den Alpen, den deutschen Mittelgebirgen, Skandinavien und den Pyrenäen: gut, okay, mäßig oder zu
- Offene Lifte und Pisten, Schneehöhe am Berg und im Tal, Schneeart und letzter Schneefall
- Neuschnee pro Tag für die nächsten 15 Tage
- Trend für die nächsten 5 Wochen: wird es eher schneien oder eher trocken bleiben?
- Filter nach Entfernung und Pistenlage, Sortierung nach Pisten-Check oder Entfernung

Die Daten werden jeden Morgen automatisch aktualisiert.

## Woher die Daten kommen

- Pistenmeldungen der Skigebiete: [skiresort.com](https://www.skiresort.com/)
- Wetterprognosen: [Open-Meteo](https://open-meteo.com/) (CC BY 4.0), ECMWF-Ensemble für 15 Tage, GFS-Ensemble für 5 Wochen

Der Pisten-Check ist eine eigene Einschätzung aus diesen Daten und ersetzt nicht den Blick auf den offiziellen Schneebericht des Gebiets.

## Feedback

Fehlt dein Skigebiet, oder stimmt etwas nicht? Schreib es gern unter [Issues](../../issues).

## Selbst bauen

```
python3 build.py
```

Nur Python 3.9 oder neuer ist nötig, es werden keine Pakete installiert. Die Liste der Skigebiete steht in `resorts.json`, das Aussehen der Seite in `template.html`.
