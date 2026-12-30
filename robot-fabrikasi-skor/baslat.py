#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ROBOT FABRİKASI - skor tablolu sınıf sunucusu (öğretmen bilgisayarında çalışır)

Pardus'ta (Windows'ta python3 yerine python yaz):
  python3 baslat.py             Her şeyi ayarlar, sunucuyu açar, skor tablosunu gösterir
  python3 baslat.py --kisayol   Uygulama menüsüne "Robot Fabrikası Sunucusu" ekler
  python3 baslat.py --ad lab2   robot.local yerine lab2.local kullanır (okulda iki sunucu varsa)
  python3 baslat.py --kaldir    Güvenlik duvarına eklenen izni ve kısayolu siler
  python3 baslat.py --yerel     Sadece bu bilgisayarda dener, hiçbir ayara dokunmaz

Ek kurulum gerekmez, Python 3.7+ yeterlidir. Durdurmak için: Ctrl+C
"""
import argparse, atexit, ctypes, json, os, re, secrets, shutil, socket, struct, subprocess, sys, threading, time, urllib.request, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

KLASOR = os.path.dirname(os.path.abspath(__file__))
KAYIT = os.path.join(KLASOR if os.access(KLASOR, os.W_OK) else os.path.expanduser("~"), "skorlar.json")
DEPO = "https://github.com/KadirDuyar/dersMateryalleri"
KAYNAKLAR = ("https://kadirduyar.github.io/dersMateryalleri/robot-fabrikasi-skor/", DEPO + "/raw/main/robot-fabrikasi-skor/")
SAYFALAR = {"/": "oyun.html", "/skor": "skor.html"}
AD = "robot.local"                      # çocukların tarayıcıya yazacağı ad
PORTLAR = (80, 8080, 8888)              # sırayla denenir
KURAL = "Robot Fabrikasi Sinif Sunucusu"
GOREVLER = ("bant av piksel oruntu bahce agac hat ressam kaynak uydurma kalkan anket patron").split()
EN_COK_OYUNCU = 200
WIN = os.name == "nt"
KISAYOL = os.path.expanduser("~/.local/share/applications/robot-fabrikasi-sunucu.desktop")
OZEL_AGLAR = ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
UFW_AYAR = "/etc/ufw/ufw.conf"
YETKI = None
PORT_SINIRI = "/proc/sys/net/ipv4/ip_unprivileged_port_start"


# ------------------------------------------------------------------ skorlar
class Skorlar:
    """Sınıfların (oturumların) skorları. Her değişiklikte skorlar.json'a yazılır."""
    uyarildi = False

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
        try:
            self.dosyaya_yaz()
        except OSError as e:            # disk dolu, klasör kilitli: ders bellekteki skorla sürer
            if not self.uyarildi:
                print("! Skorlar dosyaya yazılamıyor (%s). Yarışma sürüyor ama sunucuyu kapatma." % e)
            self.uyarildi = True

    def dosyaya_yaz(self):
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
    baglanan = set()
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
            kim = self.client_address[0]
            if kim != "127.0.0.1" and kim not in self.baglanan:
                self.baglanan.add(kim)
                print("  Bağlandı: %s (toplam %d bilgisayar)" % (kim, len(self.baglanan)), flush=True)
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
    if not WIN:                         # Debian/Pardus'ta bilgisayar adı 127.0.1.1 döner
        try:
            l += re.findall(r"(?<!\S)\d+(?:\.\d+){3}(?!\S)", subprocess.run(["hostname", "-I"], capture_output=True, text=True).stdout)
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


def avahi_yayinla(ip):
    """Pardus'taki Avahi hizmeti adı duyurabiliyorsa onu kullanır."""
    komut = shutil.which("avahi-publish")
    if WIN or not komut:
        return None
    p = subprocess.Popen([komut, "-a", "-R", AD, ip], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        p.wait(1.5)
        return None                     # hemen kapandıysa hizmet yok ya da ad kullanımda
    except subprocess.TimeoutExpired:
        atexit.register(p.terminate)
        return p


def mdns_calistir():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    if hasattr(socket, "SO_REUSEPORT"):
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEPORT, 1)
    s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 255)
    s.bind(("", 5353))
    mdns_katil(s)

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
    return s


def mdns_katil(s):
    for ip in ip_listesi():
        try:
            s.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, socket.inet_aton("224.0.0.251") + socket.inet_aton(ip))
        except OSError:
            pass                        # bu karta zaten katılınmış


class Duyuru:
    """Adresleri duyurur. Ders sırasında IP değişirse ya da kablo sonradan takılırsa yeniler."""

    def __init__(self, ek):
        self.ek, self.ipler, self.avahi, self.soket = ek, None, None, None
        self.yenile()

    def yenile(self):
        ipler = ip_listesi()
        if ipler == self.ipler and (self.avahi is None or self.avahi.poll() is None):
            return False
        self.ipler = ipler
        if self.avahi:
            self.avahi.terminate()
        self.avahi = avahi_yayinla(ipler[0]) if ipler else None
        ad = bool(self.avahi)
        if not ad:
            try:
                if self.soket is None:
                    self.soket = mdns_calistir()
                else:
                    mdns_katil(self.soket)
                ad = True
            except OSError as e:
                print("  %s adı kullanılamıyor (%s), sayısal adresi kullan." % (AD, e))
        Istek.adresler = ([AD + self.ek] if ad and ipler else []) + [i + self.ek for i in ipler]
        return True

    def izle(self):
        while True:
            time.sleep(15)
            try:
                if self.yenile():
                    adresleri_yaz(self.ek)
            except Exception as e:      # ağ anlık kopmuş olabilir, sonra yine denenir
                print("  Ağ denetlenemedi:", e)


def adresleri_yaz(ek):
    adres = Istek.adresler
    if not adres:
        return print("\n! Ağ bağlantısı yok. Kabloyu tak ya da Wi-Fi'a bağlan, adres burada kendiliğinden çıkar.", flush=True)
    print("\n  Çocuklar tarayıcıya yazsın (http:// dahil):")
    for i in adres[:2]:
        print("      http://%s" % i)
    if adres[2:]:
        print("  Bunlar açılmazsa dene: " + ", ".join("http://" + i for i in adres[2:]))
    sys.stdout.flush()


def uyutma():
    """Ders sürerken Pardus'un bilgisayarı uykuya almasını önler. Sunucu kapanınca kendiliğinden biter."""
    if not WIN and shutil.which("systemd-inhibit"):
        try:
            subprocess.Popen(["systemd-inhibit", "--what=idle:sleep", "--who=Robot Fabrikasi", "--why=Ders suruyor", "tail", "--pid=%d" % os.getpid(), "-f", "/dev/null"],
                             stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            pass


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


def duvar_ac():
    if WIN:
        if kural_var():
            return True
        print("  Güvenlik duvarı izni gerekiyor. Açılan pencerede EVET'e bas...")
        return yonetici_calistir(duvar_komutlari()) and kural_var()
    ufw = sistem_komutu("ufw")
    if not ufw:
        return True                     # Pardus'ta ufw yoksa engel de yoktur
    try:
        with open(UFW_AYAR) as f:
            if re.search(r"(?mi)^\s*ENABLED\s*=\s*no", f.read()):
                return True             # duvar kapalı, parola sormaya gerek yok
    except OSError:
        pass
    c = sudo(ufw, "status")
    if c is None:
        return False
    return "inactive" in c or all(sudo(ufw, *k) is not None for k in ufw_kurallari())


def sistem_komutu(ad):
    return shutil.which(ad, path=os.environ.get("PATH", "") + ":/usr/sbin:/sbin")


def yetki_al():
    """Parolayı bir kez sorar. Hesap yönetici değilse bir daha sormadan yetkisiz devam eder."""
    global YETKI
    if YETKI is None:
        try:
            YETKI = os.geteuid() == 0 or subprocess.run(["sudo", "-v"]).returncode == 0
        except OSError:
            YETKI = False
        if not YETKI:
            print("  Yönetici yetkisi alınamadı, yetkisiz devam ediliyor.")
    return YETKI


def sudo(*komut):
    """Yalnızca bu komutu yönetici olarak çalıştırır. Başarısızsa None döner."""
    if not yetki_al():
        return None
    try:
        r = subprocess.run(([] if os.geteuid() == 0 else ["sudo"]) + ["env", "LC_ALL=C"] + list(komut), stdout=subprocess.PIPE, universal_newlines=True)
    except OSError:
        return None
    return r.stdout if r.returncode == 0 else None


def ufw_kurallari():
    return [["allow", "proto", t, "from", ag, "to", "any", "port", p] for ag in OZEL_AGLAR
            for t, p in (("tcp", ",".join(map(str, PORTLAR))), ("udp", "5353"))]


def port_ac(adres):
    """Boş portu bulup sunucuyu açar. Linux'ta 80 için sınır bir anlığına indirilir, port alınınca geri konur."""
    for port in PORTLAR:
        eski = None
        if not WIN and port < 1024 and adres != "127.0.0.1" and os.geteuid() != 0:
            try:
                with open(PORT_SINIRI) as f:
                    sinir = int(f.read())
            except (OSError, ValueError):
                sinir = 0
            if sinir > port and sudo(sistem_komutu("sysctl") or "sysctl", "-w", "net.ipv4.ip_unprivileged_port_start=%d" % port) is not None:
                eski = sinir
        try:
            return Sunucu((adres, port), Istek), port
        except OSError:
            print("  Port %d kullanılamıyor." % port)
        finally:
            if eski is not None:
                sudo(sistem_komutu("sysctl") or "sysctl", "-w", "net.ipv4.ip_unprivileged_port_start=%d" % eski)
    return None, 0


def duvar_kapat():
    if WIN:
        if not kural_var():
            return print("Silinecek izin yok.")
        yonetici_calistir('netsh advfirewall firewall delete rule name="%s"' % KURAL)
        print("İzin silindi." if not kural_var() else "İzin silinemedi.")
        return
    if os.path.exists(KISAYOL):
        os.remove(KISAYOL)
        print("Kısayol silindi.")
    ufw = sistem_komutu("ufw")
    if ufw:
        print("İzin silindi." if all(sudo(ufw, "delete", *k) is not None for k in ufw_kurallari()) else "Silinecek izin yok ya da silinemedi.")


def kisayol_ekle():
    if WIN:
        return print("Windows'ta BASLAT.bat dosyasını kullan.")
    os.makedirs(os.path.dirname(KISAYOL), exist_ok=True)
    kacis = lambda y: '"%s"' % re.sub(r'(["`$\\])', r"\\\\\1", y).replace("%", "%%")
    with open(KISAYOL, "w", encoding="utf-8") as f:
        f.write("[Desktop Entry]\nType=Application\nName=Robot Fabrikası Sunucusu\nComment=Skor tablolu sınıf oyunu\n"
                "Exec=%s %s --bekle\nIcon=applications-games\nTerminal=true\nCategories=Education;\n" % (kacis(sys.executable), kacis(os.path.abspath(__file__))))
    print("Uygulama menüsüne eklendi: Robot Fabrikası Sunucusu")


# ------------------------------------------------------------------ başlat
def indir(ad):
    for kaynak in KAYNAKLAR:
        print("  %s indiriliyor: %s" % (ad, kaynak.split("/")[2]))
        try:
            with urllib.request.urlopen(kaynak + ad, timeout=15) as r:
                veri = r.read()
            if b"Robot Fabrikas" in veri and veri.rstrip().endswith(b"</html>"):
                return veri
            print("    Gelen dosya oyun değil (okulun engel sayfası olabilir).")
        except OSError as e:
            print("    Olmadı: %s" % e)
    raise OSError(ad)


def sayfalari_hazirla():
    hazir = {}
    for yol, ad in SAYFALAR.items():
        dosya = os.path.join(KLASOR, ad)
        if not os.path.exists(dosya):
            veri = indir(ad)
            with open(dosya, "wb") as f:
                f.write(veri)
        with open(dosya, "rb") as f:
            hazir[yol] = f.read()
    return hazir


def main():
    a = argparse.ArgumentParser(description="Robot Fabrikası sınıf sunucusu")
    a.add_argument("--kaldir", action="store_true", help="güvenlik duvarı iznini sil")
    a.add_argument("--kisayol", action="store_true", help="uygulama menüsüne kısayol ekle (Pardus)")
    a.add_argument("--ad", help="robot.local yerine kullanılacak ad, örnek: lab2")
    a.add_argument("--yerel", action="store_true", help="sadece bu bilgisayarda çalış")
    a.add_argument("--port", type=int, help="başka bir port kullan")
    a.add_argument("--kayit", default=KAYIT, help=argparse.SUPPRESS)
    a.add_argument("--bekle", action="store_true", help=argparse.SUPPRESS)
    a.add_argument("--acma", action="store_true", help="tarayıcıyı kendiliğinden açma")
    s = a.parse_args()
    for akis in (sys.stdout, sys.stderr):
        akis.reconfigure(encoding="utf-8", errors="replace")
    global PORTLAR, KURAL, AD
    if s.ad:
        AD = s.ad.lower()[:-6] if s.ad.lower().endswith(".local") else s.ad.lower()
        if not re.fullmatch(r"[a-z0-9]([a-z0-9-]{0,30}[a-z0-9])?", AD):
            sys.exit("! Ad yalnızca küçük İngilizce harf, rakam ve tire içerebilir. Örnek: --ad lab2")
        AD += ".local"
    if s.port:
        PORTLAR, KURAL = (s.port,), "%s %d" % (KURAL, s.port)
    if s.kaldir:
        return duvar_kapat()
    if s.kisayol:
        return kisayol_ekle()
    print("\nROBOT FABRİKASI hazırlanıyor")
    try:
        Istek.sayfalar = sayfalari_hazirla()
    except OSError as e:
        sys.exit("! Oyun dosyası hazırlanamadı: %s\n  Çözüm: git clone %s\n  ya da oyun.html ve skor.html dosyalarını USB bellekle şu klasöre koy: %s" % (e, DEPO, KLASOR))
    if not s.yerel:
        if not WIN:
            print("  Ağ ayarları için parola istenebilir. Yazarken görünmez, yazıp Enter'a bas.")
        if not duvar_ac():
            print("! Güvenlik duvarı izni verilemedi. Sunucu açılıyor ama çocuklar bağlanamayabilir.")
    sunucu, port = port_ac("127.0.0.1" if s.yerel else "0.0.0.0")
    if not sunucu:
        sys.exit("! Uygun port yok. Şöyle dene: python3 baslat.py --port 8765")
    Istek.skorlar = Skorlar(s.kayit)
    ek = "" if port == 80 else ":%d" % port
    Istek.adresler = []
    if not s.yerel:
        duyuru = Duyuru(ek)
        threading.Thread(target=duyuru.izle, daemon=True).start()
        uyutma()
    tahta = "http://localhost%s/skor" % ek
    if s.yerel:
        print("\n  Yerel deneme: http://localhost%s" % ek)
    else:
        adresleri_yaz(ek)
    print("\n  Tahtadaki skor tablosu:  %s\n  Durdurmak için: Ctrl+C\n" % tahta, flush=True)
    if not s.acma:
        threading.Timer(.5, webbrowser.open, (tahta,)).start()
    try:
        sunucu.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu kapandı. Skorlar kaydedildi:", s.kayit)


if __name__ == "__main__":
    try:
        main()
    finally:
        if "--bekle" in sys.argv:       # kısayolla açılınca pencere hemen kapanmasın
            if isinstance(sys.exc_info()[1], SystemExit):
                print(sys.exc_info()[1])
            input("Kapatmak için Enter'a bas...")
