# HAmex - Home Assistant Integration für Heizoel24 MEX (Inoffiziell)

Diese Integration ermöglicht es, Daten vom Heizoel24 MEX Dashboard in Home Assistant zu integrieren und Ihre Heizöltanks zu überwachen.

## Features

### Geräte-Struktur

Die Integration erstellt automatisch separate **Geräte** für bessere Organisation:

#### Pro Tank (z.B. "Tank 1", "Tank 2")
Jeder physische Tank wird als eigenes Gerät angelegt mit folgenden Sensoren:
- **Füllstand** (%) - Aktueller Füllstand in Prozent
- **Volumen** (L) - Aktuelle Füllmenge in Litern
- **Batterie** (%) - Batteriestand des MEX-Sensors
- **Verbrauch** (L/Tag) - Durchschnittlicher täglicher Verbrauch; 0, wenn sich der Tankstand seit 24 h nicht verändert hat (Toleranz ±2 L)
- **Reichweite** (Tage) - Geschätzte verbleibende Tage bis Tank leer

#### Virtuelles "Heizöl Gesamt" Gerät (nur bei mehreren Tanks)
Zusammenfassung aller Tanks mit Gesamtwerten (wird nur erstellt, wenn mindestens 2 Tanks vorhanden sind):
- **Gesamtvolumen** (L) - Summe aller Tanks
- **Gesamtfüllstand** (%) - Gewichteter Durchschnitt
- **Gesamtverbrauch** (L/Tag) - Systemverbrauch
- **Gesamtreichweite** (Tage) - Geschätzte Restdauer

Zusätzlich werden Preis-Sensoren angelegt (in separatem Gerät):
- **Preis Vergleich** (%) - Preisänderung zu gestern
- **Preis Prognose** (%) - Erwartete Preisentwicklung

**Hinweis:** Bei nur einem Tank wird kein Gesamt-Gerät erstellt, da die Werte identisch wären.

Alle Sensoren enthalten zusätzliche Attribute mit detaillierten Informationen.

## Installation

### Home Assistant Marketplace (empfohlen)

Voraussetzung: Home Assistant **2026.11** oder neuer.

[![Im Home Assistant Marketplace öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=proBieri&repository=HAmex&category=integration)

1. Klicken Sie auf den Button oben, oder öffnen Sie **Einstellungen → Marketplace** und suchen Sie nach „HAmex“
2. Installieren Sie „HAmex - Heizoel24 MEX Integration“
3. Fügen Sie die Integration unter **Einstellungen → Geräte & Dienste** hinzu (siehe [Konfiguration](#konfiguration))

Updates werden anschließend direkt im Marketplace angeboten.

**Umstieg von HACS:** Mit Home Assistant 2026.11 werden bestehende HACS-Installationen automatisch in den Marketplace übernommen. Es ist nichts weiter zu tun.

### Manuelle Installation

1. Kopieren Sie den gesamten Ordner `custom_components/heizoel24mex` in Ihr Home Assistant `custom_components` Verzeichnis
   - Pfad: `<config_dir>/custom_components/heizoel24mex/`
2. Starten Sie Home Assistant neu

## Konfiguration

1. Gehen Sie zu "Einstellungen" → "Geräte & Dienste"
2. Klicken Sie auf "+ Integration hinzufügen"
3. Suchen Sie nach "HAmex"
4. Geben Sie Ihre Heizoel24 Zugangsdaten ein:
   - **Benutzername**: Ihre E-Mail-Adresse bei Heizoel24
   - **Passwort**: Ihr Heizoel24-Passwort

Die Integration verwendet Cookie-basierte Authentifizierung und erstellt automatisch alle verfügbaren Sensoren.

Ändert sich Ihr Heizoel24-Passwort, meldet Home Assistant dies unter **Einstellungen → Reparaturen** bzw. bei der Integration; dort können Sie das neue Passwort eingeben, ohne die Integration neu einzurichten.

## Technische Details

### Authentifizierung

Die Integration nutzt die Heizoel24 Web-API mit Cookie-basierter Session-Verwaltung:
- Login erfolgt über `https://www.heizoel24.de/api/account/anmelden`
- Session-Cookies werden automatisch verwaltet
- Bei Ablauf erfolgt automatische Re-Authentifizierung

### API-Endpunkte

- **Login**: `https://www.heizoel24.de/api/account/anmelden`
- **Dashboard**: `https://www.heizoel24.de/api/customer/mex/dashboard/get`

### Update-Intervall

Standard: **3600 Sekunden (60 Minuten)**

## Anpassung

### Update-Intervall ändern

Das Standard-Update-Intervall beträgt 3600 Sekunden (60 Minuten). Um dies zu ändern, bearbeiten Sie die Datei `const.py`:

```python
UPDATE_INTERVAL = 3600  # Sekunden
```

### Sensor-Namen anpassen

Die Sensoren werden automatisch aus den API-Daten erstellt. Um die Sensor-Konfiguration anzupassen, bearbeiten Sie die Datei `sensor.py`.

## Debugging

Um Debug-Logs zu aktivieren, fügen Sie folgendes zu Ihrer `configuration.yaml` hinzu:

```yaml
logger:
  default: info
  logs:
    custom_components.heizoel24mex: debug
```

## Support

Bei Problemen oder Fragen erstellen Sie bitte ein Issue auf GitHub.


## Copyright
Alle Rechte an den API's und den verwendeten Icons liegen bei https://www.heizoel24.de

## Lizenz

MIT License.
