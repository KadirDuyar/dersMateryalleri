# 6. Sınıf Bilişim Dersi Etkinlikleri ve Oyunları

6. sınıf **Bilişim Teknolojileri ve Yazılım** dersi için oyunlaştırılmış, ücretsiz ders materyalleri. Hepsi tarayıcıda açılır, kurulum gerekmez.

**Hepsi bir arada: [kadirduyar.github.io/dersMateryalleri](https://kadirduyar.github.io/dersMateryalleri/)**

| Etkinlik | Konu | İçerik |
|---|---|---|
| [Robot Fabrikası](https://kadirduyar.github.io/dersMateryalleri/robot-fabrikasi.html) | Yapay Zekâ | Yapay zekâ veriyle nasıl öğrenir? Veriyi etiketle, modeli eğit, komut yaz, uydurma bilgiyi yakala. Her görev robotuna yeni bir parça takar. (12 görev, final ve 3 ek oyun) |
| [Lisans Dedektifleri](https://kadirduyar.github.io/dersMateryalleri/lisans-dedektifleri.html) | Yazılım Lisansları | Demo mu, deneme sürümü mü, korsan mı? İpuçlarını topla, yazılımın türünü bul ve kararını kanıtla. (10 dosya ve 3 ek görev) |
| [Karbon Ayak İzim](https://kadirduyar.github.io/dersMateryalleri/karbon_ayak_izi.html) | Çevre | Günlük alışkanlıklarının Dünya’da bıraktığı izi hesapla, nereden geldiğini keşfet ve küçültmek için söz ver. (Hesaplama ve bilgi yarışması) |
| [Operasyon: ARES-6](https://kadirduyar.github.io/dersMateryalleri/ARES-6.html) | E-Tablo: EĞER | Mars üssünün kararlarını EĞER fonksiyonuyla sen ver. Astronotu koru, reaktörü yönet, formül yapbozunu çöz. (3 görev ve hata avı) |

ARES-6'nın iki sürümü daha var: [Kriyo-Uyku ve Kargo görevli](https://kadirduyar.github.io/dersMateryalleri/uyg.html) ve [YZ Koçlu](https://kadirduyar.github.io/dersMateryalleri/EGER/index.html). YZ Koçu, GitHub Pages üzerinde çevrimdışı modda hazır formül bankasıyla çalışır.

## Konular

- **Yapay zekâ:** yapay zekâda verinin rolü (BTY.6.5.1), veri etiketleme, veri türleri, örüntü, model eğitme, girdi-işlem-çıktı, istem (prompt) yazma, bilgi doğrulama, kişisel verilerin korunması
- **Yazılım lisansları:** lisanslı, ücretsiz (freeware), deneme (trial), demo, beta ve açık kaynak kodlu yazılım, korsan yazılım
- **E-tablo (elektronik tablolama):** EĞER fonksiyonu, toplam, en büyük, en küçük ve ortalama
- **Çevre:** karbon ayak izi hesaplama

## İndirilecek dosya

- [9. hafta e-tablo uygulaması](hafta-9_Uygulama.ods) (ODS): not tablosunda toplam, en büyük, en küçük ve ortalama hesaplama

## Sınıfta kullanım

1. Etkinliğin `.html` dosyasını indir.
2. Dosya paylaşımıyla ya da USB bellekle öğrenci bilgisayarlarına kopyala.
3. Çift tıkla, tarayıcıda açılsın.

**Robot Fabrikası için:** Sol üstteki başlığa 5 kez tıklamak bütün atölyeleri açar. Yeni sınıf "Yeni oyuncu" düğmesiyle başlamalı, çünkü oyun ilerlemeyi o bilgisayarda saklar.

## Skor tablolu sürüm (sınıf içi yarışma)

[`robot-fabrikasi-skor`](robot-fabrikasi-skor) klasörü, Robot Fabrikası'nı öğretmen bilgisayarından sınıfa açar ve puanları canlı bir tabloda gösterir. Pardus'ta ek kurulum gerekmez, öğrenci bilgisayarlarına hiçbir şey yüklenmez.

**Pardus:** Öğretmen bilgisayarında uçbirimi aç, şunu yapıştır:

```bash
mkdir -p ~/robot-fabrikasi && cd ~/robot-fabrikasi && wget -O baslat.py https://kadirduyar.github.io/dersMateryalleri/robot-fabrikasi-skor/baslat.py && python3 baslat.py
```

Sonraki derslerde `python3 ~/robot-fabrikasi/baslat.py` yeterli. Uygulama menüsüne kısayol eklemek için `python3 ~/robot-fabrikasi/baslat.py --kisayol`.

**Windows:** Klasörü indir, `BASLAT.bat` dosyasına çift tıkla (Python 3.7 veya üstü gerekir).

1. Ağ ayarları için parola ya da izin istenirse ver.
2. Çocuklar tarayıcıya `http://robot.local` ya da ekranda yazan sayısal adresi yazar.
3. Her yeni sınıfta skor sayfasından **Yeni sınıf başlat**'a bas.

Skorlar yalnızca öğretmen bilgisayarındaki `skorlar.json` dosyasında tutulur, internete gönderilmez. Eklenen izni silmek için `--kaldir` seçeneğiyle çalıştır.
