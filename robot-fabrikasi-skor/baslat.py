#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ROBOT FABRİKASI - skor tablolu sınıf sunucusu (öğretmen bilgisayarında çalışır)

  python baslat.py            Her şeyi ayarlar, sunucuyu açar, skor tablosunu gösterir
  python baslat.py --kaldir   Güvenlik duvarına eklenen izni siler
  python baslat.py --yerel    Sadece bu bilgisayarda dener, güvenlik duvarına dokunmaz

Ek kurulum gerekmez, Python 3.8+ yeterlidir. Durdurmak için: Ctrl+C
"""
import argparse, ctypes, json, os, re, secrets, shutil, socket, struct, subprocess, sys, threading, time, urllib.request, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

KLASOR = os.path.dirname(os.path.abspath(__file__))
KAYIT = os.path.join(KLASOR, "skorlar.json")
KAYNAK = "https://kadirduyar.github.io/dersMateryalleri/robot-fabrikasi-skor/"
SAYFALAR = {"/": "oyun.html", "/skor": "skor.html"}
AD = "robot.local"                      # çocukların tarayıcıya yazacağı ad
PORTLAR = (80, 8080)                    # 80 doluysa 8080 denenir
KURAL = "Robot Fabrikasi Sinif Sunucusu"
GOREVLER = ("bant av piksel oruntu bahce agac hat ressam kaynak uydurma kalkan anket patron").split()
EN_COK_OYUNCU = 200
WIN = os.name == "nt"


# ------------------------------------------------------------------ skorlar
class Skorlar:
    """Sınıfların (oturumların) skorları. Her değişiklikte skorlar.json'a yazılır."""

    def __init__(self, dosya):
        self.dosya, self.kilit, self.oturumlar = dosya, threading.RLock(), []
        try:
            with open(dosya, encoding="utf-8") as f:
                self.oturumlar = json.load(f)["oturumlar"]
        except FileNotFoundError:
            pass
        except (ValueError, KeyError, TypeError, OSError):
            yedek = dosya + ".bozuk-%d" % time.time()
            os.replace(dosya, yedek)
            print("! Skor dosyası okunamadı, yedeklendi:", yedek)
        # Sunucu ders ortasında kapanıp açılırsa aynı sınıf sürsün
        if not self.oturumlar or time.time() - self.oturumlar[-1]["son"] > 3 * 3600:
            self.yeni("")

    @property
    def simdi(self):
        return self.oturumlar[-1]

    def yaz(self):
        self.simdi["son"] = time.time()
        gecici = self.dosya + ".yeni"
        with open(gecici, "w", encoding="utf-8") as f:
            json.dump({"oturumlar": self.oturumlar}, f, ensure_ascii=False, indent=1)
        for _ in range(5):              # virüs tarayıcı dosyayı anlık kilitleyebilir
            try:
                return os.replace(gecici, self.dosya)
            except PermissionError:
                time.sleep(.05)

    def yeni(self, sinif):
        with self.kilit:
            if self.oturumlar and not self.simdi["oyuncular"]:
                self.oturumlar.pop()
            self.oturumlar.append({"id": secrets.token_hex(6), "sinif": temiz(sinif, 20) or time.strftime("%d.%m.%Y %H:%M"),
                                   "son": time.time(), "sayac": 0, "oyuncular": {}})
            self.yaz()

    def guncelle(self, v):
        """Oyundan gelen bilgiyi denetler, puanı sunucuda hesaplar."""
        kimlik = v.get("kimlik")
        if not isinstance(kimlik, str) or not re.fullmatch(r"[0-9a-z]{12,40}", kimlik):
            raise ValueError("kimlik")
        yildiz, hata = v.get("y"), v.get("hata")
        if not isinstance(yildiz, dict) or not isinstance(hata, dict):
            raise ValueError("skor")
        with self.kilit:
            o = self.simdi
            if v.get("oturum") != o["id"]:
                return None
            p = o["oyuncular"].get(kimlik)
            if p is None:
                if len(o["oyuncular"]) >= EN_COK_OYUNCU:
                    raise ValueError("dolu")
                o["sayac"] += 1
                p = o["oyuncular"][kimlik] = {"no": o["sayac"], "ad": temiz(v.get("ad"), 18) or "Oyuncu", "y": {}, "hata": {}, "zaman": time.time()}
            p["robot"] = temiz(v.get("robot"), 14) or "Robot"
            eski = puan(p)
            for g in GOREVLER:
                y, h = yildiz.get(g), hata.get(g)
                if type(y) is int and 1 <= y <= 3:
                    p["y"][g] = max(y, p["y"].get(g, 0))
                    if g not in p["hata"]:
                        p["hata"][g] = min(max(h, 0), 999) if type(h) is int else 0
            if puan(p) != eski:
                p["zaman"] = time.time()
            self.yaz()
            return kimlik

    def sil(self, no):
        with self.kilit:
            self.simdi["oyuncular"] = {k: p for k, p in self.simdi["oyuncular"].items() if p["no"] != no}
            self.yaz()

    def tablo(self):
        with self.kilit:
            l = sorted(self.simdi["oyuncular"].items(), key=lambda q: (-puan(q[1]), q[1]["zaman"]))
            return [(k, {"no": p["no"], "ad": p["ad"], "robot": p["robot"], "puan": puan(p), "yildiz": sum(p["y"].values()),
                         "parca": sum(1 for g in p["y"] if g != "patron"), "bitti": "patron" in p["y"]}) for k, p in l]


def puan(p):
    """Her yıldız 100 puan. İlk denemedeki her yanlış 5 puan götürür (görev başına en çok 50)."""
    return sum(100 * y - min(50, 5 * p["hata"].get(g, 0)) for g, y in p["y"].items())


def temiz(s, n):
    return re.sub(r"\s+", " ", "".join(c for c in s if c.isprintable())).strip()[:n] if isinstance(s, str) else ""


# ------------------------------------------------------------------ web sunucusu
class Istek(BaseHTTPRequestHandler):
    skorlar = sayfalar = adresler = None
    server_version, sys_version = "RobotFabrikasi", ""
    timeout = 15

    def log_message(self, *a):
        pass

    def gonder(self, kod, veri, tur="application/json; charset=utf-8"):
        if not isinstance(veri, bytes):
            veri = json.dumps(veri, ensure_ascii=False).encode()
        self.send_response(kod)
        self.send_header("Content-Type", tur)
        self.send_header("Content-Length", str(len(veri)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(veri)

    def ogretmen(self):
        """Yönetim sadece öğretmen bilgisayarından yapılabilir."""
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        return self.client_address[0] == "127.0.0.1" and host in ("localhost", "127.0.0.1")

    def do_GET(self):
        yol = self.path.split("?")[0].rstrip("/") or "/"
        o = self.skorlar.simdi
        if yol in self.sayfalar:
            self.gonder(200, self.sayfalar[yol], "text/html; charset=utf-8")
        elif yol == "/api/durum":
            self.gonder(200, {"oturum": o["id"], "sinif": o["sinif"]})
        elif yol == "/api/tablo":
            self.gonder(200, {"sinif": o["sinif"], "adresler": self.adresler, "ogretmen": self.ogretmen(), "liste": [p for _, p in self.skorlar.tablo()]})
        else:
            self.gonder(404, {"hata": "yok"})

    do_HEAD = do_GET

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if not 0 < n <= 4096 or "application/json" not in (self.headers.get("Content-Type") or ""):
                raise ValueError("istek")
            v = json.loads(self.rfile.read(n).decode("utf-8"))
            if not isinstance(v, dict):
                raise ValueError("istek")
            if self.path == "/api/skor":
                kimlik = self.skorlar.guncelle(v)
                if kimlik is None:
                    return self.gonder(409, {"hata": "yeni ders"})
                t = self.skorlar.tablo()
                sira = [k for k, _ in t].index(kimlik)
                self.gonder(200, {"sira": sira + 1, "toplam": len(t), "puan": t[sira][1]["puan"], "ilk": [p for _, p in t[:10]]})
            elif self.path in ("/api/yeni", "/api/sil"):
                if not self.ogretmen():
                    return self.gonder(403, {"hata": "sadece öğretmen"})
                if self.path == "/api/yeni":
                    self.skorlar.yeni(v.get("sinif"))
                else:
                    self.skorlar.sil(v.get("no"))
                self.gonder(200, {"tamam": True})
            else:
                self.gonder(404, {"hata": "yok"})
        except (ValueError, RecursionError) as e:
            self.close_connection = True
            self.gonder(400, {"hata": str(e)[:60]})


class Sunucu(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 64
    allow_reuse_address = not WIN       # Windows'ta dolu portu sessizce paylaşmasın

    def server_bind(self):
        if WIN:
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        self.socket.bind(self.server_address)
        self.server_address = self.socket.getsockname()
        self.server_name, self.server_port = "robot", self.server_address[1]

    def handle_error(self, request, client_address):
        if not isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
            super().handle_error(request, client_address)


# ------------------------------------------------------------------ ağ: adres, robot.local
def yerel_ip(hedef="8.8.8.8"):
    """Hedefe giden ağ kartının adresi. UDP connect paket göndermez."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect((hedef, 9))
            return s.getsockname()[0]
        except OSError:
            return None


def ip_listesi():
    l = [yerel_ip()]
    try:
        l += socket.gethostbyname_ex(socket.gethostname())[2]
    except OSError:
        pass
    return [i for n, i in enumerate(l) if i and i not in l[:n] and not i.startswith(("127.", "169.254."))]


def mdns_adi(ad):
    return b"".join(bytes([len(p)]) + p.encode() for p in ad.split(".")) + b"\0"


def mdns_yanit(paket, ip):
    """Yalnızca robot.local sorusuna cevap üretir, başka hiçbir ada karışmaz."""
    if len(paket) < 12:
        return None
    no, bayrak, soru = struct.unpack("!HHH", paket[:6])
    if bayrak & 0x8000:
        return None
    ad, i = mdns_adi(AD), 12
    for _ in range(min(soru, 20)):
        bas = i
        while i < len(paket) and paket[i] and paket[i] < 64:
            i += paket[i] + 1
        if i >= len(paket):
            return None
        i += 2 if paket[i] >= 192 else 1
        if i + 4 > len(paket):
            return None
        tur = struct.unpack("!H", paket[i:i + 2])[0]
        if paket[bas:i].lower() == ad and tur in (1, 28, 255):
            if tur == 28:               # IPv6 adresi yok, sadece IPv4 var (NSEC)
                kayit = ad + struct.pack("!HHIH", 47, 0x8001, 60, len(ad) + 3) + ad + b"\0\1\x40"
            else:
                kayit = ad + struct.pack("!HHIH", 1, 0x8001, 60, 4) + socket.inet_aton(ip)
            return no, paket[bas:i + 4], kayit
        i += 4
    return None


def mdns_calistir():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    if hasattr(socket, "SO_REUSEPORT"):
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
    s.bind(("", 5353))
    for ip in ip_listesi():
        try:
            s.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, socket.inet_aton("224.0.0.251") + socket.inet_aton(ip))
        except OSError:
            pass

    def dongu():
        while True:
            try:
                paket, kim = s.recvfrom(2048)
                ip = yerel_ip(kim[0])
                y = ip and mdns_yanit(paket, ip)
                if not y:
                    continue
                if kim[1] == 5353:
                    s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_IF, socket.inet_aton(ip))
                    s.sendto(struct.pack("!HHHHHH", 0, 0x8400, 0, 1, 0, 0) + y[2], ("224.0.0.251", 5353))
                else:
                    s.sendto(struct.pack("!HHHHHH", y[0], 0x8400, 1, 1, 0, 0) + y[1] + y[2], kim)
            except OSError:
                time.sleep(.2)
    threading.Thread(target=dongu, daemon=True).start()


# ------------------------------------------------------------------ güvenlik duvarı
def yonetici_calistir(komut):
    """Sadece bu komutları yönetici yapar. Sunucunun kendisi normal kullanıcıyla çalışır."""
    class Bilgi(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_ulong), ("fMask", ctypes.c_ulong), ("hwnd", ctypes.c_void_p), ("lpVerb", ctypes.c_wchar_p),
                    ("lpFile", ctypes.c_wchar_p), ("lpParameters", ctypes.c_wchar_p), ("lpDirectory", ctypes.c_wchar_p), ("nShow", ctypes.c_int),
                    ("hInstApp", ctypes.c_void_p), ("lpIDList", ctypes.c_void_p), ("lpClass", ctypes.c_wchar_p), ("hkeyClass", ctypes.c_void_p),
                    ("dwHotKey", ctypes.c_ulong), ("hIcon", ctypes.c_void_p), ("hProcess", ctypes.c_void_p)]
    b = Bilgi(fMask=0x40, lpVerb="runas", lpFile=os.path.join(os.environ["SystemRoot"], "System32", "cmd.exe"), lpParameters='/c "%s"' % komut, nShow=0)
    b.cbSize = ctypes.sizeof(b)
    if not ctypes.windll.shell32.ShellExecuteExW(ctypes.byref(b)):
        return False
    h = ctypes.c_void_p(b.hProcess)
    ctypes.windll.kernel32.WaitForSingleObject(h, 30000)
    ctypes.windll.kernel32.CloseHandle(h)
    return True


def kural_var():
    return subprocess.run(["netsh", "advfirewall", "firewall", "show", "rule", "name=" + KURAL], capture_output=True).returncode == 0


def duvar_komutlari():
    ek = 'netsh advfirewall firewall add rule name="%s" dir=in action=allow profile=any remoteip=localsubnet protocol=' % KURAL
    return "%sTCP localport=%s & %sUDP localport=5353" % (ek, ",".join(map(str, PORTLAR)), ek)


def duvar_ac(port):
    if WIN:
        if kural_var():
            return True
        print("  Güvenlik duvarı izni gerekiyor. Açılan pencerede EVET'e bas...")
        return yonetici_calistir(duvar_komutlari()) and kural_var()
    if shutil.which("ufw"):
        print("  ufw için yönetici parolası istenebilir...")
        return all(subprocess.run(["sudo", "ufw", "allow", k, "comment", KURAL]).returncode == 0 for k in ("%d/tcp" % port, "5353/udp"))
    return True


def duvar_kapat():
    if WIN:
        if not kural_var():
            return print("Silinecek izin yok.")
        yonetici_calistir('netsh advfirewall firewall delete rule name="%s"' % KURAL)
        print("İzin silindi." if not kural_var() else "İzin silinemedi.")
    elif shutil.which("ufw"):
        for k in ["%d/tcp" % p for p in PORTLAR] + ["5353/udp"]:
            subprocess.run(["sudo", "ufw", "delete", "allow", k])


# ------------------------------------------------------------------ başlat
def sayfalari_hazirla():
    hazir = {}
    for yol, ad in SAYFALAR.items():
        dosya = os.path.join(KLASOR, ad)
        if not os.path.exists(dosya):
            print("  %s indiriliyor..." % ad)
            with urllib.request.urlopen(KAYNAK + ad, timeout=30) as r:
                veri = r.read()
            with open(dosya, "wb") as f:
                f.write(veri)
        with open(dosya, "rb") as f:
            hazir[yol] = f.read()
    return hazir


def main():
    a = argparse.ArgumentParser(description="Robot Fabrikası sınıf sunucusu")
    a.add_argument("--kaldir", action="store_true", help="güvenlik duvarı iznini sil")
    a.add_argument("--yerel", action="store_true", help="sadece bu bilgisayarda çalış")
    a.add_argument("--port", type=int, help="başka bir port kullan")
    a.add_argument("--kayit", default=KAYIT, help=argparse.SUPPRESS)
    a.add_argument("--acma", action="store_true", help="tarayıcıyı kendiliğinden açma")
    s = a.parse_args()
    for akis in (sys.stdout, sys.stderr):
        akis.reconfigure(encoding="utf-8", errors="replace")
    global PORTLAR, KURAL
    if s.port:
        PORTLAR, KURAL = (s.port,), "%s %d" % (KURAL, s.port)
    if s.kaldir:
        return duvar_kapat()
    print("\nROBOT FABRİKASI hazırlanıyor")
    try:
        Istek.sayfalar = sayfalari_hazirla()
    except OSError as e:
        sys.exit("! Oyun dosyaları indirilemedi (%s). oyun.html ve skor.html dosyalarını bu klasöre koy." % e)
    if not s.yerel and WIN and not duvar_ac(0):
        print("! İzin verilmedi. Sunucu açılıyor ama çocuklar bağlanamayabilir.")
    sunucu = None
    for port in PORTLAR:
        try:
            sunucu = Sunucu(("127.0.0.1" if s.yerel else "0.0.0.0", port), Istek)
            break
        except OSError:
            print("  Port %d kullanılamıyor." % port)
    if not sunucu:
        sys.exit("! Uygun port yok. Şöyle dene: python baslat.py --port 8765")
    if not s.yerel and not WIN and not duvar_ac(port):
        print("! Güvenlik duvarı açılamadı, çocuklar bağlanamayabilir.")
    Istek.skorlar = Skorlar(s.kayit)
    ek = "" if port == 80 else ":%d" % port
    adres = []
    if not s.yerel:
        try:
            mdns_calistir()
            adres.append(AD + ek)
        except OSError as e:
            print("  %s adı kullanılamıyor (%s), aşağıdaki sayısal adresi kullan." % (AD, e))
        ipler = ip_listesi()
        adres += [i + ek for i in ipler]
        if not ipler:
            print("! Ağ bağlantısı bulunamadı. Bilgisayarı okul ağına bağlayıp yeniden başlat.")
    Istek.adresler = adres
    tahta = "http://localhost%s/skor" % ek
    print("\n  Çocuklar tarayıcıya yazsın:")
    for i in adres[:2] or ["localhost" + ek]:
        print("      http://%s" % i)
    if adres[2:]:
        print("  Bunlar açılmazsa dene: " + ", ".join("http://" + i for i in adres[2:]))
    print("\n  Tahtadaki skor tablosu:  %s\n  Durdurmak için: Ctrl+C\n" % tahta)
    if not s.acma:
        threading.Timer(.5, webbrowser.open, (tahta,)).start()
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu kapandı. Skorlar kaydedildi:", s.kayit)


if __name__ == "__main__":
    main()
