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

[`robot-fabrikasi-skor`](robot-fabrikasi-skor) klasörü, Robot Fabrikası'nı öğretmen bilgisayarından sınıfa açar ve puanları canlı bir tabloda gösterir. Öğrenci bilgisayarlarına hiçbir şey kurulmaz. Ders sırasında internet gerekmez, aynı yerel ağda olmak yeterlidir.

### 1. İndir ve çalıştır (Pardus)

Öğretmen bilgisayarında uçbirimi (terminal) aç. Aşağıdaki yollardan **biri** yeterli.

**Yol A: git clone.** `github.io` kapalı ama `github.com` açıksa bunu kullan:

```bash
cd ~ && git clone --depth 1 https://github.com/KadirDuyar/dersMateryalleri.git && python3 ~/dersMateryalleri/robot-fabrikasi-skor/baslat.py
```

`git: komut yok` derse önce git'i kur:

```bash
sudo apt update && sudo apt install -y git
```

**Yol B: tek dosya.** `github.io` açılıyorsa:

```bash
mkdir -p ~/robot-fabrikasi && cd ~/robot-fabrikasi && wget -O baslat.py https://kadirduyar.github.io/dersMateryalleri/robot-fabrikasi-skor/baslat.py && python3 baslat.py
```

**Yol C: USB bellek (en garantisi).** Evde [depo sayfasında](https://github.com/KadirDuyar/dersMateryalleri) **Code > Download ZIP** ile indir, ZIP'i aç, `robot-fabrikasi-skor` klasörünü USB belleğe kopyala. Okulda ev klasörüne yapıştır ve çalıştır:

```bash
python3 ~/robot-fabrikasi-skor/baslat.py
```

### 2. Derste

1. Parola istenirse yaz, Enter'a bas. Yazarken ekranda görünmez.
2. Skor tablosu açılır, tahtaya yansıt.
3. Çocuklar tarayıcıya `http://robot.local` yazar. Açılmazsa tahtada yazan sayısal adresi yazarlar. Baştaki `http://` de yazılmalı.
4. Bağlanan her bilgisayar uçbirimde "Bağlandı" diye görünür.
5. Yeni sınıfta skor sayfasından **Yeni sınıf başlat**'a bas.
6. Ders boyunca uçbirimi kapatma. Bitince `Ctrl+C`.

Sunucu yanlışlıkla kapanırsa yeniden çalıştır. Skorlar durur, çocuklar kaldığı yerden devam eder.

### Komutlar

Aşağıdakiler Yol A içindir. Klasörün başka yerdeyse yolu ona göre değiştir.

| İş | Komut |
|---|---|
| Başlat | `python3 ~/dersMateryalleri/robot-fabrikasi-skor/baslat.py` |
| Menüye kısayol ekle | `python3 ~/dersMateryalleri/robot-fabrikasi-skor/baslat.py --kisayol` |
| Son sürümü al | `git -C ~/dersMateryalleri pull` |
| Başka port kullan | `python3 ~/dersMateryalleri/robot-fabrikasi-skor/baslat.py --port 8765` |
| Aynı anda ikinci sınıf | `python3 ~/dersMateryalleri/robot-fabrikasi-skor/baslat.py --ad lab2` (adres `http://lab2.local` olur) |
| Ağa açmadan dene | `python3 ~/dersMateryalleri/robot-fabrikasi-skor/baslat.py --yerel` |
| Güvenlik duvarı iznini sil | `python3 ~/dersMateryalleri/robot-fabrikasi-skor/baslat.py --kaldir` |
| Bilgisayarın adresini gör | `hostname -I` |

### Sorun çıkarsa

| Belirti | Çözüm |
|---|---|
| `robot.local` açılmıyor | Tahtadaki sayısal adresi yaz, örneğin `http://192.168.1.20`. Sonunda `:8080` varsa onu da yaz. |
| Tarayıcı arama sonucu gösteriyor | Adresin başına `http://` yaz. `https` olmamalı. |
| Sayısal adres de açılmıyor | Öğrenci bilgisayarında `ping 192.168.1.20` dene (kendi adresini yaz). Cevap yoksa bilgisayarlar farklı ağdadır ya da ağ cihazları birbirinden ayırıyordur. Hepsini aynı ağa, mümkünse kabloya bağla. Olmazsa B planına geç. |
| `ping` cevap veriyor, sayfa açılmıyor | Güvenlik duvarı engelliyor olabilir. Sunucuyu yönetici yetkisi olan hesapla başlat. |
| Tarayıcı "proxy" hatası veriyor | Tarayıcının ağ ayarlarında "vekil sunucu kullanma" listesine sunucunun adresini ekle. |
| Yönetici parolam yok | Parola sorusunu Enter'a basarak geç. Sunucu 8080 portunda açılır. |
| `Uygun port yok` | Sunucu zaten açık olabilir, diğer uçbirimi kapat. Ya da `--port 8765` ekle. |
| `git clone` sertifika hatası veriyor | Okul ağının sertifikası bilgisayarda kurulu değildir. Yol C'yi kullan. |
| Skor "bağlantı yok" diyor | Oyun sürer. Bağlantı gelince skor kendiliğinden gönderilir. |

### B planı: skor tablosu olmadan

**Dosyayı dağıt:** [`robot-fabrikasi.html`](robot-fabrikasi.html) dosyasını dosya paylaşımıyla ya da USB bellekle öğrenci bilgisayarlarına kopyala. Çift tıklayınca açılır, ağ ve internet gerekmez. Yarışma için çocuklar yıldızlarını okur, sen tahtaya yazarsın.

**Bütün etkinlikleri öğretmen bilgisayarından aç:** Yerel ağ çalışıyor ama `github.io` kapalıysa bütün materyaller sınıfa şöyle açılır:

```bash
cd ~/dersMateryalleri && python3 -m http.server 8000
```

Çocuklar `http://` ile öğretmen bilgisayarının adresini ve sonuna `:8000` yazar, örneğin `http://192.168.1.20:8000`. Güvenlik duvarı açıksa bu porta ayrıca izin gerekir.

### Bilgisayar yeter mi?

4 çekirdekli, 8 GB RAM'li bir öğretmen bilgisayarı 25 öğrenciye rahat yeter. Oyun öğrencinin kendi bilgisayarında çalışır, sunucu yalnızca sayfayı ve skorları gönderir. 25 öğrencilik denemede sunucu yaklaşık 26 MB bellek kullandı.

### Puanlama ve gizlilik

Her yıldız 100 puan. İlk denemedeki her yanlış 5 puan götürür, görev başına en çok 50. Skorlar yalnızca öğretmen bilgisayarındaki `skorlar.json` dosyasında tutulur, internete gönderilmez. Bu yarışma içindir, not vermek için tek başına kullanma.

### Windows

Klasörü indir, `BASLAT.bat` dosyasına çift tıkla (Python 3.7 veya üstü gerekir). Güvenlik duvarı izni sorulursa **Evet**'e bas.
