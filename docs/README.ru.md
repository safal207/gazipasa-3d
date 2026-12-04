# Газипаша в 3D

[**Открыть карту**](https://gazipasa-3d.safalex.chatgpt.site) · [Türkçe](README.tr.md) · [English](../README.md) · [Deutsch](README.de.md) · [Polski](README.pl.md) · **Русский**

Картографическая 3D-модель Газипаши, аэропорта GZP и побережья от Айнсултана до пляжа Кору. Размер участка 10,7 × 10,9 км. На карте есть полоса 08/26, терминал, D400, городские кварталы и пляжи Селинус и Кору.

![Общий вид карты Газипаши](../output/Gazipasa-GZP-preview.png)

## Открыть

| Файл | Назначение |
| --- | --- |
| [Gazipasa-GZP-3D.html](../output/Gazipasa-GZP-3D.html) | Скачайте и откройте в браузере с WebGL. Карта работает без интернета. Потяните для вращения, используйте колесо или два пальца для приближения. Shift + перетаскивание перемещает карту. |
| [Gazipasa-GZP-3D.blend](../output/Gazipasa-GZP-3D.blend) | Blender 4.3.2. Рельеф, дороги, здания и аэропорт организованы в коллекции. В сцене есть обзорная камера и крупный план GZP. |
| [Gazipasa-GZP-3D-glb.zip](../output/Gazipasa-GZP-3D-glb.zip) | Переносимая модель glTF 2.0 (`.glb`). Архив распаковывается одним файлом, геометрия и материалы внутри него. |

В меню карты доступны турецкий, английский, немецкий, польский и русский. Выбранный язык сохраняется в браузере.

## Геометрия и данные

- Границы WGS84 в порядке запад, юг, восток, север — 32.235°, 36.233°, 32.354°, 36.331°. Локальные координаты сцены в метрах относительно 32.2945° E, 36.2820° N.
- Рельеф увеличен по вертикали в 1,65 раза. Дороги и разметка полосы стилизованы. У большинства зданий высота оценочная, а контур взят из картографических данных.
- Контуры, дороги и берег — [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Производный картографический слой можно пересобрать из OSM с помощью `generator/download.py` и `generator/build_data.py`.
- Высоты — [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/), [атрибуция поставщиков](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). Уклон ВПП моделируется по [DHMİ, AIP Türkiye](https://www.dhmi.gov.tr/AIPDocuments/LT_AD_2_LTFG_ADC_en.pdf).
- Браузерная карта содержит [Three.js](https://threejs.org/) под лицензией MIT. Текст лицензии находится в `generator/three-LICENSE` и в сборке HTML.

## Пересборка

Выполните из корня проекта в Bash. Нужны Python 3.11+ и Blender 4.3.

```bash
python3 -m pip install -r generator/requirements.txt
mkdir -p generator/data output
python3 generator/download.py
python3 generator/build_data.py
python3 generator/pack_viewer.py
blender -b --python-exit-code 1 --python generator/make_blender.py
blender -b output/Gazipasa-GZP-3D.blend --python-exit-code 1 --python generator/export_glb.py
```

Чтобы собрать статический сайт, добавьте `--site-directory dist` к команде сборки карты. На сайте данные загружаются отдельным сжатым файлом, а скачиваемый HTML содержит их внутри.

Скрипт загружает актуальные данные, поэтому повторная сборка со временем может дать другие контуры и улицы.

## Использование в игре

GLB можно импортировать в редактор игрового движка. Для игровой версии понадобится разделить сцену на загружаемые участки, подготовить упрощённые уровни детализации и коллизии и проверять, как машина едет от терминала GZP по D400. Адаптация для GTA VI зависит от появления инструментов импорта для этой игры.
