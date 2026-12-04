# Gazipaşa in 3D

[**Live-Karte öffnen**](https://gazipasa-3d.safalex.chatgpt.site) · [Türkçe](README.tr.md) · [English](../README.md) · **Deutsch** · [Polski](README.pl.md) · [Русский](README.ru.md)

Die interaktive 3D-Karte zeigt Gazipaşa, den Flughafen GZP und die Mittelmeerküste der türkischen Provinz Antalya auf 10,7 × 10,9 km. Sie umfasst die Start- und Landebahn 08/26, das Passagierterminal, die Fernstraße D400, die Stadtviertel sowie die Strände Selinus und Koru.

![3D-Ansicht von Gazipaşa und dem Flughafen GZP](../output/Gazipasa-GZP-preview.png)

## Karte und Modelle

- Die [Offline-Karte als HTML-Datei](../output/Gazipasa-GZP-3D.html) lässt sich in einem aktuellen Browser mit WebGL öffnen. Ziehen dreht die Ansicht. Zum Zoomen verwenden Sie das Mausrad oder eine Geste mit zwei Fingern. Am Desktop verschiebt Umschalt + Ziehen die Karte.
- Das [Blender-Projekt](../output/Gazipasa-GZP-3D.blend) lässt sich mit Blender 4.3.2 öffnen. Gelände, Straßen, Gebäude und Flughafen liegen in getrennten Sammlungen. Zwei Kameras zeigen die Gesamtkarte und den Flughafen.
- Das [glTF-2.0-Modell](../output/Gazipasa-GZP-3D-glb.zip) enthält eine GLB-Datei mit Geometrie und Materialien für den Import in einen 3D-Editor oder eine Spiel-Engine.

Im Sprachmenü stehen Türkisch, Englisch, Deutsch, Polnisch und Russisch zur Wahl. Der Browser speichert Ihre Auswahl. Gebäude, Straßen und Beschriftungen lassen sich ein- und ausblenden.

## Datenquellen und Build

Gebäudegrundrisse, Straßen und Küstenlinie stammen von [© OpenStreetMap-Mitwirkenden](https://www.openstreetmap.org/copyright) und sind unter [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) verfügbar. Die Geländehöhen stammen aus [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/). Die Neigung der Start- und Landebahn basiert auf der [DHMİ-Flugplatzkarte](https://www.dhmi.gov.tr/AIPDocuments/LT_AD_2_LTFG_ADC_en.pdf).

Die Geländehöhen sind um den Faktor 1,65 überhöht. Die meisten Gebäudehöhen sind geschätzt. Straßen und Bahnmarkierungen sind stilisiert.

Die Python- und Blender-Befehle stehen in der [Build-Anleitung](../README.md#build-from-source).
