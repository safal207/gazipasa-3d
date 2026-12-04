# 3B Gazipaşa Haritası

[**Haritayı aç**](https://gazipasa-3d.safalex.chatgpt.site) · **Türkçe** · [English](../README.md) · [Deutsch](README.de.md) · [Polski](README.pl.md) · [Русский](README.ru.md)

Türkiye’nin Antalya ilindeki Gazipaşa’yı, GZP Havalimanı’nı ve Akdeniz kıyılarını üç boyutlu olarak keşfedin. Harita 10,7 × 10,9 km’lik bir alanı kapsar. 08/26 pisti, yolcu terminali, D400 karayolu, şehir mahalleleri ve Selinus ile Koru plajları haritada yer alır.

![Gazipaşa ve GZP Havalimanı’nın 3B görünümü](../output/Gazipasa-GZP-preview.png)

## Haritayı keşfedin

- [Çevrimdışı HTML haritası](../output/Gazipasa-GZP-3D.html) dosyasını indirin ve WebGL destekli güncel bir tarayıcıda açın. Döndürmek için sürükleyin. Yakınlaştırmak için fare tekerleğini veya iki parmağınızı kullanın. Masaüstünde Shift tuşuna basarak sürüklediğinizde görünüm kayar.
- [Blender projesi](../output/Gazipasa-GZP-3D.blend) Blender 4.3.2 ile açılır. Arazi, yollar, binalar ve havalimanı ayrı koleksiyonlardadır. Genel görünüm ve havalimanı için iki kamera vardır.
- [glTF 2.0 modeli](../output/Gazipasa-GZP-3D-glb.zip) arşivinde bir GLB dosyası bulunur. Bu dosyayı açarak geometriyi ve malzemeleri bir 3B düzenleyiciye veya oyun motoruna aktarabilirsiniz.

Dil menüsünde Türkçe, İngilizce, Almanca, Lehçe ve Rusça bulunur. Seçiminiz tarayıcıda saklanır. Katmanlardan binaları, yolları ve etiketleri açıp kapatabilirsiniz.

## Veri kaynakları ve derleme

Bina planları, yollar ve kıyı çizgisi [© OpenStreetMap katkıda bulunanları](https://www.openstreetmap.org/copyright) tarafından sağlanır ve [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) kapsamındadır. Yükseklik verileri [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/), pist eğimi için kullanılan referans [DHMİ havaalanı haritası](https://www.dhmi.gov.tr/AIPDocuments/LT_AD_2_LTFG_ADC_en.pdf) kaynaklıdır.

Arazinin dikey ölçeği 1,65 kat büyütülmüştür. Bina yüksekliklerinin çoğu tahminidir. Yollar ve pist işaretleri görselleştirme amacıyla basitleştirilmiştir.

Python ve Blender komutları [kaynak koddan derleme bölümünde](../README.md#build-from-source) yer alır.
