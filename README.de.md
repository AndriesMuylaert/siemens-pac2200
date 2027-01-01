# Siemens PAC2200 – Home-Assistant-Integration

[English](README.md) | **Deutsch**

[![Home Assistant öffnen und dieses Repository zu HACS hinzufügen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=AndriesMuylaert&repository=siemens-pac2200&category=integration)

[![HACS](https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge&logo=homeassistantcommunitystore&logoColor=white)](https://hacs.xyz/)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-Custom%20Integration-blue.svg?style=for-the-badge&logo=homeassistant&logoColor=white)](https://www.home-assistant.io/)
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-Andries%20Muylaert-ffdd00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://www.buymeacoffee.com/AndriesMuylaert)

> **Diese Integration wurde mit Hilfe von [Claude](https://claude.ai) von Anthropic ermöglicht.**

Eine benutzerdefinierte HACS-Integration für das Messgerät **Siemens SENTRON PAC2200** über Modbus TCP.

> *Siemens* und *SENTRON* sind Marken oder eingetragene Marken der Siemens AG. Diese Integration ist ein unabhängiges Projekt und steht in keiner Verbindung zu Siemens; sie wird von Siemens weder unterstützt noch empfohlen. Die Nutzung erfolgt auf eigene Gefahr.

## Funktionen

| Messgröße | HA-Plattform | Einheit | Beschreibung |
|---|---|---|---|
| **Spannung L-N** | `sensor` | V | Spannungen je Phase VL1-N, VL2-N, VL3-N |
| **Spannung L-L** | `sensor` | V | Außenleiterspannungen VL1-L2, VL2-L3, VL3-L1 |
| **Strom** | `sensor` | A | Ströme je Phase L1, L2, L3 |
| **Wirkleistung** | `sensor` | W | Wirkleistung je Phase und gesamt |
| **Blindleistung** | `sensor` | var | Blindleistung je Phase und gesamt |
| **Scheinleistung** | `sensor` | VA | Scheinleistung je Phase und gesamt |
| **Leistungsfaktor** | `sensor` | – | Leistungsfaktor je Phase und gesamt |
| **Frequenz** | `sensor` | Hz | Netzfrequenz |
| **Mittlere Spannung** | `sensor` | V | Mittlere L-N- und L-L-Spannung |
| **Mittlerer Strom** | `sensor` | A | Mittlerer Strom über alle Phasen |
| **Bezogene Energie** | `sensor` | kWh | Zählerstand des Messgeräts für den Bezug, Tarif 1 + Tarif 2 |
| **Eingespeiste Energie** | `sensor` | kWh | Zählerstand des Messgeräts für die Einspeisung, Tarif 1 + Tarif 2 |
| **Energie je Tarif** | `sensor` | kWh | Bezug und Einspeisung, Tarif 1 und Tarif 2 einzeln |

Insgesamt 35 Sensor-Entitäten, die alle im einstellbaren Abfrageintervall aktualisiert werden.

Die Oberfläche der Integration und die Sensornamen in Home Assistant sind auf Englisch.

## Voraussetzungen

- Home Assistant **Core 2026.3+**
- Siemens SENTRON **PAC2200** mit aktiviertem Modbus TCP
- Python-Paket: `pymodbus>=3.6.9` (verwendet die in HA bereits installierte Version, derzeit 3.11.2)

## Installation über HACS

### Installation mit einem Klick

Klicke auf die folgende Schaltfläche:

[![Home Assistant öffnen und dieses Repository zu HACS hinzufügen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=AndriesMuylaert&repository=siemens-pac2200&category=integration)

Installiere anschließend **Siemens PAC2200** über HACS und starte Home Assistant neu.

### Manuelle Installation über HACS

1. Öffne HACS → **Integrationen** → ⋮-Menü → *Benutzerdefinierte Repositories*
2. Füge `https://github.com/AndriesMuylaert/siemens-pac2200` als **Integration** hinzu
3. Suche nach *Siemens PAC2200* und installiere die Integration
4. Starte Home Assistant neu

## Konfiguration

Gehe zu **Einstellungen → Geräte & Dienste → Integration hinzufügen** und suche nach *Siemens PAC2200*.

| Einstellung | Standard | Bereich | Beschreibung |
|---|---|---|---|
| Modbus-IP-Adresse | *(leer)* | beliebige IPv4 | IP-Adresse des PAC2200 |
| Modbus-Port | `502` | 1–65535 | TCP-Port (PAC2200-Standard: 502) |
| Slave-ID | `1` | 1–247 | Modbus-Slave-/Unit-ID |
| Verbindungsverzögerung | `2` s | 0–30 s | Wartezeit nach dem Verbinden bis zum ersten Lesen |
| Abfrageintervall | `10` s | 5–3600 s | Häufigkeit der Abfrage |

Verzögerung und Abfrageintervall können später über **Konfigurieren** auf der Karte der Integration geändert werden. Um IP-Adresse, Port oder Unit-ID zu ändern, öffne die Karte der Integration, klicke auf **⋮** und wähle **Neu konfigurieren**; die Sensoren und ihre Historie bleiben erhalten.

## Modbus-Registerübersicht

Alle Register sind **Holding Register** und werden über **Modbus TCP** (Framer: socket) gelesen.
Die folgenden Momentanwerte verwenden **float32** (je 2 Register).
Die Adressen werden direkt als Modbus-Offsets übergeben, ohne eins abzuziehen.

| Sensor | Adresse | Einheit | Geräteklasse |
|---|---|---|---|
| Voltage VL1-N | 1 | V | voltage |
| Voltage VL2-N | 3 | V | voltage |
| Voltage VL3-N | 5 | V | voltage |
| Voltage VL1-L2 | 7 | V | voltage |
| Voltage VL2-L3 | 9 | V | voltage |
| Voltage VL3-L1 | 11 | V | voltage |
| Current L1 | 13 | A | current |
| Current L2 | 15 | A | current |
| Current L3 | 17 | A | current |
| Apparent Power L1 | 19 | VA | apparent_power |
| Apparent Power L2 | 21 | VA | apparent_power |
| Apparent Power L3 | 23 | VA | apparent_power |
| Active Power L1 | 25 | W | power |
| Active Power L2 | 27 | W | power |
| Active Power L3 | 29 | W | power |
| Reactive Power L1 | 31 | var | reactive_power |
| Reactive Power L2 | 33 | var | reactive_power |
| Reactive Power L3 | 35 | var | reactive_power |
| Power Factor L1 | 37 | – | power_factor |
| Power Factor L2 | 39 | – | power_factor |
| Power Factor L3 | 41 | – | power_factor |
| Frequency | 55 | Hz | frequency |
| Average Voltage L-N | 57 | V | voltage |
| Average Voltage L-L | 59 | V | voltage |
| Average Current | 61 | A | current |
| Total Apparent Power | 63 | VA | apparent_power |
| Total Active Power | 65 | W | power |
| Total Reactive Power | 67 | var | reactive_power |
| Total Power Factor | 69 | – | power_factor |

### Energiezähler des Messgeräts

| Zähler | Holding-Register-Offset | Typ | Rohwert-Einheit |
|---|---|---|---|
| Bezogene Wirkenergie, Tarif 1 | 801 | Float64, 4 Register | Wh |
| Bezogene Wirkenergie, Tarif 2 | 805 | Float64, 4 Register | Wh |
| Eingespeiste Wirkenergie, Tarif 1 | 809 | Float64, 4 Register | Wh |
| Eingespeiste Wirkenergie, Tarif 2 | 813 | Float64, 4 Register | Wh |

Die Zähler verwenden die Byte-Reihenfolge Big-Endian mit dem höchstwertigen Wort zuerst. Die Integration stellt bereit:

- **Grid Total Imported Energy** (Suffix der eindeutigen ID: `EIMPORT`): `(801 + 805) / 1000` kWh.
- **Grid Total Exported Energy** (Suffix der eindeutigen ID: `EEXPORT`): `(809 + 813) / 1000` kWh.
- **Grid Imported Energy Tariff 1 / 2** (`EIMPORT_T1`, `EIMPORT_T2`) und **Grid Exported Energy Tariff 1 / 2** (`EEXPORT_T1`, `EEXPORT_T2`): jeder Zähler einzeln, in kWh.

Addiert werden dabei die dekodierten Zählerstände, nicht die Registeradressen. Alle sechs Sensoren
haben die Geräteklasse `energy` und die Zustandsklasse `total_increasing` und eignen sich damit
im Energie-Dashboard von HA als Netzbezug bzw. Netzeinspeisung.
Die tatsächlichen Entitäts-IDs hängen von der Entitätsregistrierung in HA ab; die oben genannten Suffixe sind keine Entitäts-IDs.
Jeder Zähler wird pro Abfrage einmal gelesen; die Summen entstehen aus denselben Werten. Helfer zur Leistungsintegration werden nicht angelegt.

#### Einschränkungen und Fehlerbehandlung

- Dies sind die fortlaufenden Zähler des Messgeräts, keine von HA aus der Momentanleistung
  berechnete Energie. Ihr Anfangswert enthält die bisherige Historie des Messgeräts, auch
  Werte aus der Zeit vor einer Korrektur der Polarität oder Verdrahtung von L1. Diese Integration
  repariert diese Historie **nicht**, zieht keinen Anfangswert ab und korrigiert keine Verdrahtungs- oder Vorzeichenfehler.
- Jede Summe benötigt beide Tarifwerte aus der aktuellen Abfrage. Ein Modbus-Fehler, ein
  fehlender oder fehlerhafter Messwert, ein negativer Wert, NaN, Unendlich oder eine nicht endliche Summe
  macht die betreffende Summe unbekannt (`None`); sie wird nicht durch null, eine Teilsumme oder einen
  früheren Wert ersetzt. Schlägt die Verbindung fehl oder bricht sie während einer Abfrage ab, sind
  alle Sensoren bis zur nächsten erfolgreichen Abfrage nicht verfügbar. Echte Zählerstände von null sind gültig.
- Die Tarife werden nacheinander gelesen, nicht als gleichzeitige Momentaufnahme. Pro erfolgreicher
  Abfrage fallen vier zusätzliche Modbus-Anfragen an. Ob Messgerät und Firmware diese Offsets unterstützen,
  muss am jeweiligen Gerät geprüft werden; ein Test an echter Hardware wird hier nicht behauptet.
- Sinkende Zählerstände werden unverändert weitergegeben. HA wertet sie bei `total_increasing` als
  Zurücksetzen; ein Zurücksetzen oder Umkonfigurieren des Messgeräts kann daher die Statistiken beeinflussen.
- Die Genauigkeit der Zähler bleibt erhalten; die vorgeschlagene Anzeigegenauigkeit beträgt
  zwei Nachkommastellen. Die Momentanwert-Sensoren werden wie bisher gerundet.
- Diese Sensoren übernehmen oder korrigieren keine bestehenden Statistiken des Energie-Dashboards.
  Wähle nicht gleichzeitig alte Helfer und diese Sensoren aus, sonst wird dieselbe Energie doppelt gezählt.

## Offline-Tests

Im Hauptverzeichnis des Repositorys, nur mit der Python-Standardbibliothek:

```sh
python3 -m unittest discover -s tests -v
```

Die Tests führen den echten Code für Dekodierung, Abfrage und Einrichtung der Entitäten mit einfachen
HA-Platzhaltern und simulierten Modbus-Antworten aus. Sie benötigen weder ein installiertes Home Assistant
oder pymodbus noch eine Verbindung zum Messgerät und ersetzen keinen Kompatibilitätstest mit einem laufenden HA.

## Modbus am PAC2200 einrichten

1. Aktiviere **Modbus TCP** in den Kommunikationseinstellungen, am Bedienfeld des PAC2200 oder über dessen Weboberfläche
2. Notiere die IP-Adresse und den Port (Standard: **502**)
3. Stelle bei Bedarf die Slave-ID ein (Standard: **1**)

## Hinweis zum HACS-Symbol

Das in HACS angezeigte Symbol wird direkt von GitHub geladen. Es erscheint, sobald das Repository auf GitHub veröffentlicht ist – bei lokalen Installationen zeigt HACS bis dahin „icon not available“ an.

## Mitwirkende

**Autor:** [Andries Muylaert](https://github.com/AndriesMuylaert)

**Beiträge:**

- [bauffman](https://github.com/bauffman) – Energiezähler des Messgeräts für Netzbezug und Netzeinspeisung (v1.1.0)
- [DrLippe](https://github.com/DrLippe) – Verbesserungen der Modbus-Verbindung (v1.1.1), Energiesensoren je Tarif (v1.2.0)

Diese Integration wurde mit Hilfe von **[Claude](https://claude.ai)** von [Anthropic](https://www.anthropic.com) ermöglicht.

## Unterstützung

Gefällt dir dieses Projekt? Du kannst mich mit einem Kaffee unterstützen ☕ Scanne den QR-Code oder klicke darauf. Vielen Dank!

[![QR-Code, um Andries Muylaert einen Kaffee zu spendieren](docs/buymeacoffee-qr.png)](https://www.buymeacoffee.com/AndriesMuylaert)

---

*© Andries Muylaert – MIT-Lizenz*
