import os
import re
import socket
import webbrowser
import warnings
import requests
from requests.exceptions import RequestsDependencyWarning

warnings.filterwarnings("ignore", category=RequestsDependencyWarning)

try:
    import whois as pywhois
except ImportError:
    pywhois = None

try:
    import instaloader
except ImportError:
    instaloader = None


HEADERS = {"User-Agent": "NambiyaOSINT/1.0"}


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    input("\nDevam etmek icin Enter'a bas...")


# ==========================================
# MEVCUT NAMBIYA OSINT MODULLERI ([1] - [9])
# ==========================================

def nambiya_ip_lookup():
    ip_informations()


def nambiya_ip_scanner():
    subnet = input("Alt ag / IP gir (ornek: 192.168.1.1): ").strip()
    if not subnet:
        print("[!] Gecerli bir adres gir.")
        return
    print(f"[i] {subnet} icin temel ag kontrolu yapiliyor...")
    try:
        host, _, ips = socket.gethostbyname_ex(subnet)
        print(f"[+] Host: {host} | IP: {', '.join(ips)}")
    except socket.gaierror:
        print(f"[+] Dogrudan IP/hedef kontrol edildi: {subnet}")


def nambiya_port_scanner():
    target = input("Hedef IP veya domain: ").strip()
    if not target:
        print("[!] Gecerli bir hedef gir.")
        return

    common_ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 3306, 8080]
    print(f"\n[+] {target} icin yaygin portlar taraniyor...")
    for port in common_ports:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.6)
        try:
            if sock.connect_ex((target, port)) == 0:
                print(f"  [ACIK] Port {port}")
        except socket.error:
            pass
        finally:
            sock.close()


def nambiya_ip_pinger():
    target = input("Ping atilacak IP veya domain: ").strip()
    if not target:
        print("[!] Gecerli bir hedef gir.")
        return
    cmd = f"ping -n 2 {target}" if os.name == "nt" else f"ping -c 2 {target}"
    os.system(cmd)


def nambiya_username_tracker():
    username = input("Aranacak kullanici adi: ").strip()
    if not username:
        print("[!] Kullanici adi gir.")
        return

    platforms = {
        "GitHub": f"https://api.github.com/users/{username}",
        "Reddit": f"https://www.reddit.com/user/{username}/about.json",
    }
    print(f"\n[+] '{username}' icin acik profil kontrolu:")
    for name, url in platforms.items():
        try:
            r = requests.get(url, headers=HEADERS, timeout=8)
            status = "BULUNDU" if r.status_code == 200 else f"YOK ({r.status_code})"
        except requests.RequestException:
            status = "ERISILEMEDI"
        print(f"  - {name}: {status}")


def nambiya_email_lookup():
    email_verifier()


def nambiya_phone_lookup():
    phone_lookup()


def nambiya_whois_lookup():
    whois_lookup()


def nambiya_relation_board():
    print("\n=== RELATION BOARD ===")
    target = input("Baglanti notu eklenecek hedef/kisi adi: ").strip()
    note = input("Iliski / not bilgisi: ").strip()
    if target and note:
        with open("relation_board.txt", "a", encoding="utf-8") as f:
            f.write(f"[{target}] -> {note}\n")
        print("[+] Kayit 'relation_board.txt' dosyasina eklendi.")
    else:
        print("[!] Hedef ve not alanlari bos birakilamaz.")


# ==========================================
# AKTARILAN BUTCHER OSINT MODULLERI ([01] - [14])
# ==========================================

# [01] Leakcheck.io Searcher
def leakcheck_search():
    query = input("Sorgulanacak e-posta / kullanici adi: ").strip()
    api_key = input("Leakcheck API Key (bos birakilirsa bilgi verir): ").strip()
    if not query:
        print("[!] Gecerli bir deger gir.")
        return
    if not api_key:
        print("[!] Leakcheck.io v2 API sorgusu icin gecerli bir API anahtari gerekir.")
        print("[i] Ucretsiz kontrol icin [12] Email Breach Checker (HudsonRock) kullanabilirsin.")
        return

    try:
        resp = requests.get(
            f"https://leakcheck.io/api/v2/query/{query}",
            headers={"Accept": "application/json", "X-API-Key": api_key, **HEADERS},
            timeout=12,
        )
        if resp.status_code == 401:
            print("[-] API anahtari gecersiz veya yetkisiz.")
            return
        resp.raise_for_status()
        data = resp.json()
        print(f"\n[+] Kayit Sayisi : {data.get('found', 0)}")
        for item in data.get("result", [])[:20]:
            src = item.get("source", {})
            src_name = src.get("name", src) if isinstance(src, dict) else src
            src_date = src.get("date", "N/A") if isinstance(src, dict) else "N/A"
            print(f"  - Kaynak: {src_name} | Tarih: {src_date}")
    except requests.RequestException as e:
        print(f"[-] Leakcheck baglanti hatasi: {e}")


# [02] IP Informations
def ip_informations():
    target = input("IP adresi gir (bos birakirsan kendi dis IP'n): ").strip()
    url = f"http://ip-api.com/json/{target}" if target else "http://ip-api.com/json/"
    params = {"fields": "status,message,country,regionName,city,zip,lat,lon,isp,org,as,query"}

    try:
        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        d = resp.json()
        if d.get("status") != "success":
            print(f"[-] IP sorgusu basarisiz: {d.get('message', 'Bilinmeyen hata')}")
            return

        print(f"\n[+] IP Adresi   : {d.get('query')}")
        print(f"[+] Ulke        : {d.get('country', 'N/A')}")
        print(f"[+] Bolge/Sehir : {d.get('regionName', 'N/A')} / {d.get('city', 'N/A')} ({d.get('zip', 'N/A')})")
        print(f"[+] Koordinat   : {d.get('lat', 'N/A')}, {d.get('lon', 'N/A')}")
        print(f"[+] ISP / Org   : {d.get('isp', 'N/A')} | {d.get('org', 'N/A')}")
        print(f"[+] ASN         : {d.get('as', 'N/A')}")
    except requests.RequestException as e:
        print(f"[-] IP API hatasi: {e}")


# [03] OsintKit GUI
def osintkit_gui():
    gui_file = "osintkit_gui.py"
    if os.path.exists(gui_file):
        os.system(f'python "{gui_file}"')
    else:
        print(f"[!] '{gui_file}' bulunamadi. CLI modu aktif.")


# [04] DNS Lookup
def dns_lookup():
    domain = input("Alan adi (ornek: example.com): ").strip()
    if not domain:
        print("[!] Gecerli bir alan adi gir.")
        return

    try:
        host, aliases, ips = socket.gethostbyname_ex(domain)
        print(f"\n[+] Ana Host : {host}")
        print(f"[+] Aliaslar : {', '.join(aliases) if aliases else 'Yok'}")
        print(f"[+] IPv4     : {', '.join(ips) if ips else 'Bulunamadi'}")
        for ip in ips:
            try:
                rev_host, _, _ = socket.gethostbyaddr(ip)
                print(f"[+] PTR ({ip}) -> {rev_host}")
            except socket.herror:
                print(f"[-] PTR ({ip}) -> Kayit yok")
    except socket.gaierror as e:
        print(f"[-] DNS sorgusu basarisiz: {e}")


# [05] GitHub Informations Searcher
def github_info():
    username = input("GitHub kullanici adi: ").strip()
    if not username:
        print("[!] Kullanici adi gir.")
        return

    try:
        resp = requests.get(
            f"https://api.github.com/users/{username}",
            headers=HEADERS,
            timeout=10,
        )
        if resp.status_code == 404:
            print("[-] Kullanici bulunamadi.")
            return
        resp.raise_for_status()
        d = resp.json()

        print(f"\n[+] Kullanici    : {d.get('login')} (ID: {d.get('id')})")
        print(f"[+] Isim         : {d.get('name') or 'N/A'}")
        print(f"[+] Biyografi    : {d.get('bio') or 'N/A'}")
        print(f"[+] Konum / Web  : {d.get('location') or 'N/A'} | {d.get('blog') or 'N/A'}")
        print(f"[+] Public Repo  : {d.get('public_repos', 0)} | Gist: {d.get('public_gists', 0)}")
        print(f"[+] Takipci/Takip: {d.get('followers', 0)} / {d.get('following', 0)}")
        print(f"[+] Olusturma    : {d.get('created_at', 'N/A')}")
        print(f"[+] Profil URL   : {d.get('html_url')}")
    except requests.RequestException as e:
        print(f"[-] GitHub API hatasi: {e}")


# [06] GitHub Email Finder
def github_email_finder():
    username = input("GitHub kullanici adi: ").strip()
    if not username:
        print("[!] Kullanici adi gir.")
        return

    found_emails = set()
    try:
        u_resp = requests.get(
            f"https://api.github.com/users/{username}",
            headers=HEADERS,
            timeout=10,
        )
        if u_resp.status_code == 404:
            print("[-] Kullanici bulunamadi.")
            return
        u_resp.raise_for_status()
        pub_mail = u_resp.json().get("email")
        if pub_mail:
            found_emails.add(pub_mail)

        ev_resp = requests.get(
            f"https://api.github.com/users/{username}/events/public",
            headers=HEADERS,
            timeout=10,
        )
        ev_resp.raise_for_status()
        for ev in ev_resp.json():
            if ev.get("type") == "PushEvent":
                for commit in ev.get("payload", {}).get("commits", []):
                    mail = commit.get("author", {}).get("email")
                    if mail and "noreply.github.com" not in mail:
                        found_emails.add(mail)

        if found_emails:
            print(f"\n[+] Bulunan e-postalar ({username}):")
            for m in sorted(found_emails):
                print(f"  - {m}")
        else:
            print("\n[-] Acik commit veya profil e-postasi bulunamadi.")
    except requests.RequestException as e:
        print(f"[-] GitHub API hatasi: {e}")


# [07] Phone Lookup
def phone_lookup():
    raw = input("Telefon numarasi (+905xxxxxxxxx seklinde gir): ").strip()
    cleaned = re.sub(r"[^\d+]", "", raw)
    digits = cleaned.lstrip("+")

    if len(digits) < 7:
        print("[!] Gecerli bir telefon numarasi gir.")
        return

    prefixes = {
        "90": ("Turkiye (+90)", "Mobil (5xx)" if re.match(r"^905\d{9}$", digits) else "Sabit / Diger"),
        "1": ("ABD / Kanada (+1)", "NANP"),
        "44": ("Birlesik Krallik (+44)", "UK"),
        "49": ("Almanya (+49)", "DE"),
    }

    country, line_type = "Bilinmeyen Ulke Kodu", "Genel Numara"
    for code, info in prefixes.items():
        if digits.startswith(code):
            country, line_type = info
            break

    print(f"\n[+] Ham Girdi   : {raw}")
    print(f"[+] Temiz Numara : +{digits}")
    print(f"[+] Ulke / Bolge : {country}")
    print(f"[+] Hat Tipi     : {line_type}")
    print(f"[+] Basamak Say. : {len(digits)}")


# [08] WHOIS Lookup
def whois_lookup():
    domain = input("Domain gir (ornek: wikipedia.org): ").strip().lower()
    if not domain:
        print("[!] Gecerli bir domain gir.")
        return

    if pywhois is not None:
        try:
            w = pywhois.whois(domain)
            print(f"\n[+] Domain      : {w.domain_name or domain}")
            print(f"[+] Registrar   : {w.registrar or 'N/A'}")
            print(f"[+] Olusturma   : {w.creation_date or 'N/A'}")
            print(f"[+] Bitis       : {w.expiration_date or 'N/A'}")
            print(f"[+] NameServer  : {w.name_servers or 'N/A'}")
            return
        except Exception as e:
            print(f"[i] python-whois yanit vermedi ({e}), RDAP deneniyor...")

    try:
        r = requests.get(f"https://rdap.org/domain/{domain}", headers=HEADERS, timeout=12)
        r.raise_for_status()
        data = r.json()
        nameservers = [ns.get("ldhName") for ns in data.get("nameservers", []) if ns.get("ldhName")]
        events = {ev.get("eventAction"): ev.get("eventDate") for ev in data.get("events", [])}
        print(f"\n[+] Domain      : {data.get('ldhName', domain)}")
        print(f"[+] Durum       : {', '.join(data.get('status', [])) or 'N/A'}")
        print(f"[+] Kayit Tarih : {events.get('registration', 'N/A')}")
        print(f"[+] Son Tarih   : {events.get('expiration', 'N/A')}")
        print(f"[+] NameServer  : {', '.join(nameservers) if nameservers else 'N/A'}")
    except requests.RequestException as e:
        print(f"[-] WHOIS/RDAP sorgusu basarisiz: {e}")


# [09] Email Verifier
def email_verifier():
    email = input("Dogrulanacak e-posta adresi: ").strip()
    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    if not re.match(pattern, email):
        print("[-] E-posta formati gecersiz.")
        return

    local_part, domain_part = email.split("@", 1)
    try:
        _, _, ips = socket.gethostbyname_ex(domain_part)
        domain_ok = len(ips) > 0
    except socket.gaierror:
        domain_ok = False

    print(f"\n[+] E-posta    : {email}")
    print(f"[+] Kullanici  : {local_part}")
    print(f"[+] Alan Adi   : {domain_part}")
    print("[+] Format     : Gecerli")
    print(f"[+] Domain DNS : {'Aktif' if domain_ok else 'Cozumlenemedi'}")


# [10] All OSINT Websites
def all_osint_websites():
    sites = [
        ("crt.sh", "https://crt.sh/"),
        ("HudsonRock Cavalier", "https://cavalier.hudsonrock.com/"),
        ("GitHub API Docs", "https://docs.github.com/rest"),
        ("OSINT Framework", "https://osintframework.com/"),
    ]
    print("\n[+] OSINT Kaynaklari:")
    for idx, (name, url) in enumerate(sites, start=1):
        print(f"  [{idx}] {name} -> {url}")

    sec = input("\nTarayicida acmak istedigin numara (Enter = gec): ").strip()
    if sec.isdigit() and 1 <= int(sec) <= len(sites):
        webbrowser.open(sites[int(sec) - 1][1])


# [11] Subdomains Finder
def subdomains_finder():
    domain = input("Domain gir (ornek: example.com): ").strip().lower()
    if not domain:
        print("[!] Gecerli bir domain gir.")
        return

    try:
        resp = requests.get(
            "https://crt.sh/",
            params={"q": f"%.{domain}", "output": "json"},
            headers=HEADERS,
            timeout=15,
        )
        resp.raise_for_status()
        subs = set()
        for row in resp.json():
            for line in str(row.get("name_value", "")).splitlines():
                clean = line.strip().lstrip("*.")
                if clean == domain or clean.endswith(f".{domain}"):
                    subs.add(clean)

        sorted_subs = sorted(subs)
        print(f"\n[+] {domain} icin {len(sorted_subs)} alt alan adi bulundu:")
        for sub in sorted_subs[:50]:
            print(f"  - {sub}")
        if len(sorted_subs) > 50:
            print(f"  ... ve {len(sorted_subs) - 50} tane daha.")
    except requests.RequestException as e:
        print(f"[-] Subdomain sorgusu basarisiz: {e}")
    except ValueError:
        print("[-] crt.sh gecersiz JSON dondurdu.")


# [12] Email Breach Checker
def email_breach_checker():
    email = input("Kontrol edilecek e-posta: ").strip()
    if not email or "@" not in email:
        print("[!] Gecerli bir e-posta adresi gir.")
        return

    try:
        resp = requests.get(
            "https://cavalier.hudsonrock.com/api/json/v2/osint-tools/search-by-email",
            params={"email": email},
            headers=HEADERS,
            timeout=12,
        )
        resp.raise_for_status()
        stealers = resp.json().get("stealers", [])
        if not stealers:
            print(f"\n[+] {email} icin stealer sizinti kaydi bulunamadi.")
            return

        print(f"\n[!] {email} icin {len(stealers)} kayit bulundu:")
        for s in stealers:
            print(f"  - Zararli Ailesi : {s.get('stealer_family', 'N/A')}")
            print(f"    Tarih          : {s.get('date_compromised', 'N/A')}")
            print(f"    Cihaz          : {s.get('computer_name', 'N/A')}")
    except requests.RequestException as e:
        print(f"[-] E-posta sizinti sorgusu basarisiz: {e}")


# [13] Instagram Lookup
def instagram_lookup():
    if instaloader is None:
        print("[-] 'instaloader' kurulu degil. Kurmak icin: pip install instaloader")
        return

    username = input("Instagram kullanici adi: ").strip().lstrip("@")
    if not username:
        print("[!] Kullanici adi gir.")
        return

    try:
        loader = instaloader.Instaloader(
            download_pictures=False,
            download_videos=False,
            download_video_thumbnails=False,
            download_geotags=False,
            download_comments=False,
            save_metadata=False,
        )
        profile = instaloader.Profile.from_username(loader.context, username)
        print(f"\n[+] Kullanici Adi : @{profile.username}")
        print(f"[+] Tam Isim      : {profile.full_name or 'N/A'}")
        print(f"[+] Biyografi     : {profile.biography or 'N/A'}")
        print(f"[+] Takipci       : {profile.followers}")
        print(f"[+] Takip Edilen  : {profile.followees}")
        print(f"[+] Gonderi       : {profile.mediacount}")
        print(f"[+] Gizli Hesap   : {'Evet' if profile.is_private else 'Hayir'}")
    except Exception as e:
        print(f"[-] Instagram sorgusu basarisiz (rate limit veya gecersiz hesap): {e}")


# [14] genderize.io
def genderize_lookup():
    name = input("Isim gir: ").strip()
    if not name:
        print("[!] Bir isim gir.")
        return

    first_name = name.split()[0]
    try:
        resp = requests.get(
            "https://api.genderize.io/",
            params={"name": first_name},
            headers=HEADERS,
            timeout=10,
        )
        resp.raise_for_status()
        d = resp.json()
        prob = d.get("probability")
        prob_str = f"%{round(float(prob) * 100, 1)}" if prob is not None else "N/A"
        print(f"\n[+] Isim     : {d.get('name', first_name)}")
        print(f"[+] Cinsiyet : {d.get('gender') or 'Bilinmiyor'}")
        print(f"[+] Olasilik : {prob_str}")
        print(f"[+] Kayit    : {d.get('count', 'N/A')}")
    except requests.RequestException as e:
        print(f"[-] genderize.io hatasi: {e}")


def butcher_osint_menu():
    actions = {
        "1": leakcheck_search,
        "2": ip_informations,
        "3": osintkit_gui,
        "4": dns_lookup,
        "5": github_info,
        "6": github_email_finder,
        "7": phone_lookup,
        "8": whois_lookup,
        "9": email_verifier,
        "10": all_osint_websites,
        "11": subdomains_finder,
        "12": email_breach_checker,
        "13": instagram_lookup,
        "14": genderize_lookup,
    }

    while True:
        clear_screen()
        print("=== NAMBIYA OSINT | AKTARILAN OSINT MODULLERI ===")
        print("[01] Leakcheck.io Searcher     [06] GitHub Email Finder     [11] Subdomains Finder")
        print("[02] IP Informations           [07] Phone Lookup            [12] Email Breach Checker")
        print("[03] OsintKit GUI              [08] WHOIS Lookup            [13] Instagram Lookup")
        print("[04] DNS Lookup                [09] Email Verifier          [14] genderize.io")
        print("[05] GitHub Info Searcher      [10] All OSINT Websites      [00] Geri Don")

        choice = input("\nSecim: ").strip().lstrip("0") or "0"
        if choice == "0":
            break

        func = actions.get(choice)
        if func:
            clear_screen()
            func()
            pause()
        else:
            print("[!] Gecersiz secim.")
            pause()


def nambiya_ana_menu():
    main_actions = {
        "1": nambiya_ip_lookup,
        "2": nambiya_ip_scanner,
        "3": nambiya_port_scanner,
        "4": nambiya_ip_pinger,
        "5": nambiya_username_tracker,
        "6": nambiya_email_lookup,
        "7": nambiya_phone_lookup,
        "8": nambiya_whois_lookup,
        "9": nambiya_relation_board,
        "10": butcher_osint_menu,
    }

    while True:
        clear_screen()
        print("=========================================")
        print("            NAMBIYA OSINT")
        print("     multi-tool-nambiya.py | CLI Recon")
        print("=========================================")
        print("[1] IP Lookup          [6] Email Lookup")
        print("[2] IP Scanner         [7] Phone Number Lookup")
        print("[3] Port Scanner       [8] WHOIS Lookup")
        print("[4] IP Pinger          [9] Relation Board")
        print("[5] Username Tracker   [10] Aktarilan OSINT Modulleri")
        print("[0] Cikis")

        secim = input("\nSecim: ").strip()
        if secim == "0":
            print("\nCikis yapiliyor...")
            break

        func = main_actions.get(secim)
        if func:
            if secim != "10":
                clear_screen()
            func()
            if secim != "10":
                pause()
        else:
            print("[!] Gecersiz secim.")
            pause()


if __name__ == "__main__":
    nambiya_ana_menu()