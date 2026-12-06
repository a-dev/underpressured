# Store listing (de-DE)

## Name

Underpressured

## Subtitle

Bilder komprimieren, umwandeln

## Promotional text

Ganze Bilderordner auf einmal komprimieren und skalieren oder HEIC, WebP und AVIF in JPEG oder PNG umwandeln. Kostenlos und Open Source. Alles läuft auf deinem Mac.

## Description

Underpressured ist eine kostenlose Open-Source-App für den Mac, die Bilder komprimiert, konvertiert und skaliert. Leg einen ganzen Ordner oder ein einzelnes Bild ab, wähl deine Einstellungen, und die App erledigt alles auf einmal. Deine Einstellungen kannst du als Voreinstellung für das nächste Mal sichern und festlegen, wohin die Ergebnisse gehen. Danach vergleichst du die Dateigrößen vorher und nachher.

Alles läuft auf deinem Mac. Nichts wird hochgeladen, du brauchst keinen Account, und die App sammelt keine Analysedaten.

VOREINSTELLUNGEN, DIE SICH DEINE EINSTELLUNGEN MERKEN
• Als JPEG oder PNG sichern oder das Originalformat behalten
• Qualität beliebig von 0 bis 100 einstellen oder verlustfrei arbeiten
• Breite, Höhe oder längste Seite begrenzen. Das Seitenverhältnis bleibt, und nichts wird je vergrößert
• Metadaten wie EXIF, GPS, IPTC und XMP beibehalten oder entfernen
• Vier Voreinstellungen sind schon dabei: Ausgewogenes JPEG, Web, Klein und Bildschirmfotos PNG. Bearbeite, dupliziere und sortiere sie und behalte bis zu 20
• Mit Befehl-1 bis Befehl-9 zwischen Voreinstellungen wechseln. Versehentlich eine geändert? Einfach widerrufen

WOHIN DIE KLEINEREN DATEIEN GEHEN
• Originale ersetzen. Als Sicherheitsnetz kann Underpressured jedes Original in den Papierkorb legen, statt es zu überschreiben
• Oder Kopien in einen Ordner deiner Wahl exportieren. Abgelegte Ordner behalten ihre Unterordner
• Underpressured überschreibt nie eine vorhandene Datei, sondern hängt ein Suffix an, etwa foto-2.jpg
• Gesicherte Dateien behalten Datum, Finder-Tags und Zugriffsrechte des Originals
• Jedes Ergebnis landet zuerst in einer temporären Datei, und Underpressured prüft vor dem Sichern, dass sich das Original nicht verändert hat

FORMATE
Öffnet JPEG, PNG, HEIC, WebP, TIFF, AVIF und JPEG XL. Sichert JPEG und PNG. GIF, RAW, animierte Bilder und mehrseitige TIFFs werden nicht unterstützt.

UNTER DER HAUBE
• jpegli schreibt progressive JPEGs. Im verlustfreien Modus werden JPEGs ohne Neukodierung der Pixeldaten neu geschrieben
• Palettenreduktion verkleinert verlustbehaftete PNGs, ohne eine Mindestqualität zu unterschreiten
• oxipng verkleinert verlustfreie PNGs, ohne ein einziges Pixel zu ändern
• Skalierung mit Lanczos-Filter im linearen Farbraum
• Farbprofile bleiben erhalten. CMYK-Bilder werden beim Neukodieren in sRGB umgewandelt

WEISS, WANN SCHLUSS IST
• Würde eine Datei durch Komprimieren größer, bleibt das Original erhalten und das Bild wird als „Bereits optimal“ markiert
• Mit denselben Einstellungen bereits optimierte Bilder werden übersprungen
• Unsichtbare Dateien, Pakete und alles, was kein Bild ist, bleiben unberührt

GEMACHT FÜR DEN MAC
• Dateien oder Ordner auf das Fenster oder das Dock-Symbol ziehen, „Ablage“ > „Öffnen“ verwenden oder im Finder „Öffnen mit“ wählen
• Jede optimierte Datei zeigt in der Liste eine kleine Vorschau. Wartende, übersprungene und fehlgeschlagene Dateien zeigen ein Statussymbol, und eine verschobene oder gelöschte Ausgabedatei ist als nicht mehr verfügbar markiert. In den Einstellungen kannst du die Vorschauen ausschalten
• Ergebnisse mit Quick Look ansehen, öffnen oder im Finder zeigen
• Ergebnisse filtern: optimiert, übersprungen, fehlgeschlagen oder abgebrochen
• Doch anders entschieden? Abbrechen stoppt die ganze Warteschlange, auch mitten im Durchsuchen eines Ordners, und Underpressured räumt halb geschriebene Dateien auf
• Dein Mac bleibt wach, solange die Warteschlange läuft
• Ist ein Stapel fertig, bekommst du eine Mitteilung. Standardmäßig erscheint sie nur, wenn Underpressured im Hintergrund ist. Auch das kannst du ausschalten
• Das Dock-Symbol kann außerdem einmal hüpfen, wenn ein Stapel im Hintergrund fertig wird
• Spricht Englisch, Spanisch, brasilianisches Portugiesisch, Deutsch, Französisch, Arabisch, Japanisch und vereinfachtes Chinesisch

Underpressured ist kostenlos und Open Source unter der MIT-Lizenz.

## Keywords

jpeg,jpg,png,heic,webp,avif,jxl,skalieren,optimieren,dateigröße,konvertieren,foto,exif,verlustfrei

## What's New

Die Dateiliste zeigt jetzt eine kleine Vorschau jedes optimierten Bildes. Dateien, die warten, gerade verarbeitet werden, übersprungen wurden oder fehlgeschlagen sind, zeigen stattdessen ein Statussymbol. Verschiebst oder löschst du eine Ausgabedatei, steht in ihrer Zeile, dass die Datei nicht mehr verfügbar ist. Die Vorschauen schaltest du unter Einstellungen > Allgemein > Dateiliste aus.

Zwei neue Optionen für Mitteilungen unter Einstellungen > Allgemein:
• Das Dock-Symbol hüpft einmal, wenn die Verarbeitung im Hintergrund abgeschlossen ist
• Auf Wunsch kommt eine Mitteilung auch dann, wenn Underpressured im Vordergrund ist

Fehlerbehebungen:
• Abbrechen stoppt das Durchsuchen eines Ordners jetzt sofort, statt erst den ganzen Ordner einzulesen
• Ein Fehler im PNG-Optimierer beendet die App nicht mehr. Das Bild wird dann mit dem Standard-PNG-Encoder von macOS gesichert
• Verlustbehaftete PNGs belegen nicht mehr ein Vielfaches des geplanten Arbeitsspeichers. Underpressured verarbeitet jetzt weniger große PNGs gleichzeitig
