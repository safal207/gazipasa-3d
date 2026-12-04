# Gazipaşa w 3D

[**Otwórz mapę online**](https://gazipasa-3d.safalex.chatgpt.site) · [Türkçe](README.tr.md) · [English](../README.md) · [Deutsch](README.de.md) · **Polski** · [Русский](README.ru.md)

Interaktywna mapa 3D Gazipaşy, lotniska GZP i wybrzeża Morza Śródziemnego w tureckiej prowincji Antalya. Obejmuje obszar 10,7 × 10,9 km z drogą startową 08/26, terminalem pasażerskim, trasą D400, dzielnicami miasta oraz plażami Selinus i Koru.

![Widok 3D Gazipaşy i lotniska GZP](../output/Gazipasa-GZP-preview.png)

## Mapa i modele

- Pobierz [mapę HTML offline](../output/Gazipasa-GZP-3D.html) i otwórz ją w aktualnej przeglądarce z obsługą WebGL. Przeciągnij, aby obrócić widok. Do przybliżania użyj kółka myszy albo gestu dwoma palcami. Na komputerze możesz przesuwać mapę, przeciągając z wciśniętym klawiszem Shift.
- [Projekt Blendera](../output/Gazipasa-GZP-3D.blend) otwiera się w Blenderze 4.3.2. Osobne kolekcje zawierają teren, drogi, budynki i lotnisko. Dwie kamery pokazują całą mapę i zbliżenie lotniska.
- [Model glTF 2.0](../output/Gazipasa-GZP-3D-glb.zip) zawiera plik GLB z geometrią i materiałami, który można zaimportować do edytora 3D lub silnika gry.

W menu mapy można wybrać język turecki, angielski, niemiecki, polski lub rosyjski. Przeglądarka zapamiętuje wybór. Widoczność budynków, dróg i etykiet można zmieniać osobno.

## Źródła i budowanie

Obrysy budynków, drogi i linia brzegowa pochodzą od [© autorów OpenStreetMap](https://www.openstreetmap.org/copyright) na licencji [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Wysokości terenu pochodzą z [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/). Nachylenie drogi startowej odwzorowano na podstawie [mapy lotniska DHMİ](https://www.dhmi.gov.tr/AIPDocuments/LT_AD_2_LTFG_ADC_en.pdf).

Wysokości terenu zwiększono wizualnie 1,65 raza. Wysokości większości budynków są szacunkowe. Drogi i oznakowanie drogi startowej zostały uproszczone.

Polecenia dla Pythona i Blendera są w [instrukcji budowania ze źródeł](../README.md#build-from-source).
