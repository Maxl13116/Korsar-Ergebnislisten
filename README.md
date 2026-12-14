# Korsar Ergebnislisten – Windows-Anwendung

Aus dem Korsar-A5-Ergebnislisten-Automaten wird ein installierbares Windows-Programm.

## Status

Die GitHub-Actions-Automatisierung für **Korsar-Ergebnislisten-Setup-3.2.0.exe** ist eingerichtet. Der vollständige Quellcode wird aus dem vorbereiteten Projektpaket eingebunden. **Solange das Projektpaket noch nicht im Repository liegt, gibt es keinen Installer.**

## Einmaliges Projektpaket hochladen

1. Lade das vorbereitete Projekt-ZIP aus dem ChatGPT-Projekt herunter.
2. Öffne [Datei hochladen](https://github.com/Maxl13116/Korsar-Ergebnislisten/upload/main).
3. Ziehe die Datei **Korsar_Ergebnislisten_Windows_3_2_0_GitHub_Projekt.zip** in die Seite (nicht vorher entpacken).
4. Klicke unten auf **Commit changes**.

Der Upload startet den [Windows-Installer-Build](https://github.com/Maxl13116/Korsar-Ergebnislisten/actions/workflows/windows-installer.yml). Nach erfolgreichem Build findest du unter [Releases](https://github.com/Maxl13116/Korsar-Ergebnislisten/releases) die **Korsar-Ergebnislisten-Setup-3.2.0.exe**. Ein grünes Häkchen im Workflow ist die Bestätigung, dass der Installer gebaut und der Selbsttest bestanden wurde.

## Funktionen

- Automatischer Regatta-Ergebnislisten-Export als DIN-A5-Excel
- Jahresrangliste mit **Pos. / Segel-Nr. / Name / Mitsegler / Punkte**
- Im letzten Abschnitt der Jahresrangliste: **Gesamte Rangliste auf der Website: https://segler-rangliste.de/korsar/de/#/year**
- PDF-/Bild-Import und Protokollierung
- Update-Prüfung bei zukünftigen veröffentlichten Releases

> **Wichtig:** Das Repository ist derzeit **privat**. Die in der Anwendung vorgesehene anonyme Update-Prüfung auf GitHub Releases kann private Releases ohne Authentifizierung nicht abrufen. Für automatische Updates anderer Segler muss die Release-Verteilung später öffentlich zugänglich sein. Bis dahin kann die Anwendung nach erfolgreichem Build lokal verwendet werden.

## Für Entwickler

Das Projektpaket enthält die Quellen, die Testfälle, das Python-Buildskript und den Inno-Setup-Installer. Der Workflow erstellt eine Windows-EXE in einer echten Windows-Umgebung; ein Linux-Lokaltest ersetzt das nicht.
