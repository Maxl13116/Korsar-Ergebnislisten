# Korsar-Ergebnislisten

Windows-Programm für druckfertige Korsar-Regattaergebnisse und Jahresranglisten als DIN-A5-Excel-Dateien.

## Download und Installation

**[Aktuelles Windows-Setup herunterladen](https://github.com/Maxl13116/Korsar-Ergebnislisten/releases/latest)**

Unter **Assets** die Datei `Korsar-Ergebnislisten-Setup-<Version>.exe` herunterladen und ausführen. Für Download und Update-Prüfung ist kein GitHub-Konto nötig. Ein vorhandenes Programm kannst du mit dem neueren Setup aktualisieren.

## Was das Programm kann

- Regattaergebnisse von der Website, aus PDFs oder aus Bildern in DIN-A5-Excel-Dateien umwandeln. Bei unsicherer OCR-Erkennung zeigt das Programm die Stellen zur Kontrolle an.
- Die [Korsar-Jahresrangliste](https://segler-rangliste.de/korsar/de/#/year) als Excel-Datei exportieren: **Pos. / Segel-Nr. / Name / Vorschoter / Punkte**, mit 10-Punkt-Schrift und klickbarem Link zur vollständigen Rangliste.
- In der Jahresrangliste eine rote Linie direkt oberhalb der ersten Zeile mit **„Gew.“ ≤ 8** einfügen. Die Spalte „Gew.“ selbst wird nicht exportiert.
- Saison und Ausgabeordner in der App einstellen. Der Browser für den Abruf kann unsichtbar im Hintergrund laufen. Die Oberfläche unterstützt Hell- und Dunkelmodus; in einem kleinen Fenster lässt sich der Einstellungsbereich scrollen.

## Updates

In der App auf **Updates prüfen** klicken. Wird eine neue Version gefunden, kannst du Download und Installation bestätigen. Die App prüft die SHA-256-Prüfsumme des Downloads. Alternativ steht das Setup auf der [Release-Seite](https://github.com/Maxl13116/Korsar-Ergebnislisten/releases/latest) bereit.

## Entwicklung

Der [Windows-Workflow](https://github.com/Maxl13116/Korsar-Ergebnislisten/actions/workflows/windows-installer.yml) baut aus dem eingecheckten Projektpaket und den aktuellen Ergänzungen die Qt/PySide6-Anwendung samt Inno-Setup-Installer. Er führt die automatisierten Tests aus und prüft auf Windows, ob sich das Setup installieren lässt und die installierte Anwendung ihren Selbsttest besteht. Zu den Release-Dateien gehört auch eine SHA-256-Prüfsumme.
