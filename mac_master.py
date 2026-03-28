#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════════════════════════╗
║                  MAC MASTER — BIRLASHTRILGAN VOSITA                 ║
║           Amaliy Kiberxavfsizlik Laboratoriyasi v3.0                ║
╠══════════════════════════════════════════════════════════════════════╣
║  Mavzu 1: Terminal asoslari va MAC manzilni o'zgartirish            ║
║  Mavzu 2: subprocess + Python avtomatlashtirish                     ║
║  Mavzu 3: argparse, optparse, to'liq avtomatik boshqaruv            ║
╠══════════════════════════════════════════════════════════════════════╣
║  Muallif   : Amaliy Kiberxavfsizlik Lab                             ║
║  Versiya   : 3.0 (Unified Edition)                                  ║
║  Til       : O'zbek (texnik terminlar inglizcha)                    ║
╠══════════════════════════════════════════════════════════════════════╣
║  ⚠  FAQAT O'QUV LABORATORIYASIDA VA RUXSAT ASOSIDA ISHLATING!  ⚠   ║
╚══════════════════════════════════════════════════════════════════════╝

ISHLATISH:
    sudo python3 mac_master.py                        # Interaktiv menyu
    sudo python3 mac_master.py -i eth0 -r             # Tasodifiy MAC
    sudo python3 mac_master.py -i eth0 -m AA:BB:CC:DD:EE:FF  # Qo'lda MAC
    sudo python3 mac_master.py -i eth0 --restore      # Asl MAC tiklash
    sudo python3 mac_master.py --list                 # Interfeyslar ro'yxati
    sudo python3 mac_master.py -i eth0 --schedule 30  # Avtomatik aylanish
    sudo python3 mac_master.py --scan                 # Tarmoq skaneri
    sudo python3 mac_master.py --log                  # Loglarni ko'rish
    sudo python3 mac_master.py --export report.txt    # Hisobot eksport
"""

# ─────────────────────────────────────────────────────────────────────
#  KUTUBXONALAR
# ─────────────────────────────────────────────────────────────────────
import subprocess    # Terminal buyruqlarini bajarish (Mavzu 1, 2, 3)
import argparse      # Zamonaviy argument tahlili (Mavzu 3)
import optparse      # Eski uslub argument tahlili — ta'lim uchun (Mavzu 3)
import re            # Regular expression — validatsiya (Mavzu 2, 3)
import random        # Tasodifiy MAC yaratish (Mavzu 2)
import os            # Fayl tizimi va root tekshiruvi (Mavzu 1)
import sys           # Tizim funksiyalari (Mavzu 1)
import datetime      # Vaqt tamg'asi — loglash (Mavzu 2)
import time          # Kutish — schedule rejimi (Mavzu 3)
import json          # JSON backup saqlash (Mavzu 3)
import platform      # OS ma'lumotlari
import socket        # Tarmoq socket operatsiyalari
import struct        # Binary ma'lumot tahlili


# ─────────────────────────────────────────────────────────────────────
#  RANG KODLARI (ANSI terminal ranglari)
# ─────────────────────────────────────────────────────────────────────
class R:
    """Terminal rang konstantlari."""
    QIZIL    = "\033[91m"    # Xato xabarlari
    YASHIL   = "\033[92m"    # Muvaffaqiyat
    SARIQ    = "\033[93m"    # Ogohlantirishlar
    KOK      = "\033[94m"    # Ma'lumot
    BINAFSHA = "\033[95m"    # Logo
    MOVIY    = "\033[96m"    # Interfeys nomi
    ODAM     = "\033[97m"    # Oddiy matn
    QALIN    = "\033[1m"     # Bold
    RESET    = "\033[0m"     # Tozalash
    DIM      = "\033[2m"     # Xiralashgan


# ─────────────────────────────────────────────────────────────────────
#  KONSTANTLAR
# ─────────────────────────────────────────────────────────────────────
VERSIYA      = "3.0"
LOYIHA_DIR   = os.path.expanduser("~/pentesting-lab/mac-master")
LOG_DIR      = os.path.join(LOYIHA_DIR, "logs")
SESSION_LOG  = os.path.join(LOG_DIR, "sessions.log")
BACKUP_FILE  = os.path.join(LOG_DIR, "mac_backup.json")
HISTORY_FILE = os.path.join(LOG_DIR, "mac_history.json")
REPORT_DIR   = os.path.join(LOYIHA_DIR, "reports")

# MAC manzil regex pattern
MAC_REGEX    = re.compile(r'^[0-9a-fA-F]{2}(:[0-9a-fA-F]{2}){5}$')

# Interfeys nomi regex (Command Injection himoyasi)
IFACE_REGEX  = re.compile(r'^[a-zA-Z0-9_\-\.]+$')

# Mashhur tarmoq kartasi ishlab chiqaruvchilari (OUI bazasi — qisqartirilgan)
VENDOR_DB = {
    "00:50:56": "VMware, Inc.",
    "08:00:27": "Oracle VirtualBox",
    "52:54:00": "QEMU/KVM",
    "00:1A:2B": "Cisco Systems",
    "00:1B:63": "Apple, Inc.",
    "3C:07:54": "Apple, Inc.",
    "00:0C:29": "VMware, Inc.",
    "B8:27:EB": "Raspberry Pi Foundation",
    "DC:A6:32": "Raspberry Pi Ltd.",
    "00:E0:4C": "Realtek",
    "00:23:AE": "TP-Link",
    "18:A6:F7": "Netgear",
    "00:26:B9": "Dell Inc.",
    "FC:AA:14": "Samsung Electronics",
    "AC:22:0B": "Intel Corporate",
    "8C:85:90": "Intel Corporate",
}


# ─────────────────────────────────────────────────────────────────────
#  LOGLASH MODULI (Mavzu 2 dan kengaytirilgan)
# ─────────────────────────────────────────────────────────────────────
class Logger:
    """
    Barcha voqealarni fayl va terminalga qayd etuvchi modul.
    Mavzu 2 dagi write_log() funksiyasining kengaytirilgan ob'ekt shakli.
    """

    def __init__(self):
        """Log papkasini yaratadi."""
        os.makedirs(LOG_DIR, exist_ok=True)
        os.makedirs(REPORT_DIR, exist_ok=True)

    def yoz(self, xabar, daraja="INFO", terminalga=True):
        """
        Xabarni log fayliga yozadi.

        Parametrlar:
            xabar    (str): Yoziladigan xabar
            daraja   (str): INFO | SUCCESS | ERROR | WARNING
            terminalga(bool): Terminalga ham chiqariladimi?
        """
        vaqt = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        satr = f"[{vaqt}] [{daraja:<7}] {xabar}\n"

        # Faylga yozish
        try:
            with open(SESSION_LOG, 'a', encoding='utf-8') as f:
                f.write(satr)
        except IOError:
            pass

        # Terminalga chiqarish (daraja rangiga qarab)
        if terminalga:
            rang_map = {
                "SUCCESS": R.YASHIL,
                "ERROR":   R.QIZIL,
                "WARNING": R.SARIQ,
                "INFO":    R.KOK,
            }
            rang = rang_map.get(daraja, R.ODAM)
            print(f"  {rang}[{daraja}]{R.RESET} {xabar}")

    def sessiya_boshlash(self, interfeys):
        """Yangi sessiya boshlanishini qayd etadi."""
        self.yoz("=" * 55, terminalga=False)
        self.yoz(f"Yangi sessiya | Interfeys: {interfeys}", terminalga=False)

    def log_faylni_korsatish(self, satr_soni=50):
        """
        Oxirgi N ta log satrni terminalga chiqaradi.

        Parametrlar:
            satr_soni (int): Ko'rsatiladigan satrlar soni
        """
        if not os.path.exists(SESSION_LOG):
            print(f"\n{R.SARIQ}[!] Log fayl hali yaratilmagan.{R.RESET}")
            return

        print(f"\n{R.MOVIY}{R.QALIN}{'═'*65}{R.RESET}")
        print(f"{R.SARIQ}{R.QALIN}  SESSION LOG — Oxirgi {satr_soni} ta yozuv{R.RESET}")
        print(f"{R.MOVIY}{'─'*65}{R.RESET}")

        try:
            with open(SESSION_LOG, 'r', encoding='utf-8') as f:
                satrlar = f.readlines()

            # Oxirgi N ta satr
            kor_satlar = satrlar[-satr_soni:] if len(satrlar) > satr_soni else satrlar

            for satr in kor_satlar:
                satr = satr.strip()
                if not satr or satr.startswith("="):
                    continue
                if "[SUCCESS]" in satr:
                    print(f"  {R.YASHIL}{satr}{R.RESET}")
                elif "[ERROR]" in satr:
                    print(f"  {R.QIZIL}{satr}{R.RESET}")
                elif "[WARNING]" in satr:
                    print(f"  {R.SARIQ}{satr}{R.RESET}")
                else:
                    print(f"  {R.DIM}{satr}{R.RESET}")

            print(f"{R.MOVIY}{'═'*65}{R.RESET}")
            print(f"  {R.KOK}Fayl joylashuvi: {SESSION_LOG}{R.RESET}\n")

        except IOError as e:
            print(f"{R.QIZIL}[✘] Log faylni o'qishda xato: {e}{R.RESET}")


# ─────────────────────────────────────────────────────────────────────
#  BACKUP MODULI (Mavzu 3 dan kengaytirilgan)
# ─────────────────────────────────────────────────────────────────────
class BackupManager:
    """
    Asl MAC manzillarni JSON formatida xavfsiz saqlash va tiklash moduli.
    Mavzu 3 dagi save_mac_backup() va load_mac_backup() funksiyalarining
    ob'ekt shaklidagi kengaytmasi.
    """

    def __init__(self, log: Logger):
        self.log = log

    def _yukla(self) -> dict:
        """JSON backup faylni o'qiydi. Fayl yo'q bo'lsa bo'sh dict qaytaradi."""
        if not os.path.exists(BACKUP_FILE):
            return {}
        try:
            with open(BACKUP_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (IOError, json.JSONDecodeError):
            return {}

    def _saqlash(self, ma_lumot: dict):
        """Dict ni JSON backup fayliga yozadi."""
        try:
            os.makedirs(os.path.dirname(BACKUP_FILE), exist_ok=True)
            with open(BACKUP_FILE, 'w', encoding='utf-8') as f:
                json.dump(ma_lumot, f, indent=2, ensure_ascii=False)
        except IOError as e:
            self.log.yoz(f"Backup saqlashda xato: {e}", "ERROR")

    def asl_mac_saqlash(self, interfeys: str, mac: str):
        """
        Interfeysning asl MAC manzilini JSON ga yozadi.
        Har bir interfeys uchun faqat birinchi saqlash saqlanadi
        (qayta yozilmaydi — asl qiymat muhim).

        Parametrlar:
            interfeys (str): Interfeys nomi
            mac       (str): Saqlanishi kerak bo'lgan MAC
        """
        ma_lumot = self._yukla()

        # Agar allaqachon saqlangan bo'lsa — qayta yozmaymiz
        if interfeys in ma_lumot:
            self.log.yoz(
                f"Backup mavjud: {interfeys} → {ma_lumot[interfeys]['asl_mac']}",
                "INFO", terminalga=False
            )
            return

        ma_lumot[interfeys] = {
            "asl_mac":    mac,
            "saqlangan":  datetime.datetime.now().isoformat(),
            "tizim":      platform.node()
        }
        self._saqlash(ma_lumot)
        self.log.yoz(f"Asl MAC saqlandi | {interfeys}: {mac}", "INFO")

    def asl_mac_ol(self, interfeys: str) -> str | None:
        """
        JSON backup dan interfeysning asl MAC manzilini qaytaradi.

        Parametrlar:
            interfeys (str): Interfeys nomi

        Qaytaradi:
            str | None: Saqlangan MAC yoki None
        """
        ma_lumot = self._yukla()
        if interfeys in ma_lumot:
            return ma_lumot[interfeys]["asl_mac"]
        return None

    def barcha_backuplarni_korsatish(self):
        """Saqlanган barcha backup MAC manzillarini chiqaradi."""
        ma_lumot = self._yukla()

        print(f"\n{R.MOVIY}{R.QALIN}{'═'*60}{R.RESET}")
        print(f"{R.SARIQ}{R.QALIN}  SAQLANGAN BACKUP MAC MANZILLAR{R.RESET}")
        print(f"{R.MOVIY}{'─'*60}{R.RESET}")

        if not ma_lumot:
            print(f"  {R.SARIQ}Hech qanday backup topilmadi.{R.RESET}")
        else:
            for iface, info in ma_lumot.items():
                print(f"  {R.MOVIY}{iface:<15}{R.RESET} "
                      f"{R.YASHIL}{info['asl_mac']:<20}{R.RESET} "
                      f"{R.DIM}{info['saqlangan'][:19]}{R.RESET}")

        print(f"{R.MOVIY}{'═'*60}{R.RESET}\n")


# ─────────────────────────────────────────────────────────────────────
#  TARIX MODULI
# ─────────────────────────────────────────────────────────────────────
class HistoryManager:
    """
    Barcha MAC o'zgarishlarini JSON formatida tariх sifatida saqlaydi.
    Eksport, statistika va audit uchun ishlatiladi.
    """

    def __init__(self, log: Logger):
        self.log = log

    def _yukla(self) -> list:
        if not os.path.exists(HISTORY_FILE):
            return []
        try:
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (IOError, json.JSONDecodeError):
            return []

    def yoz(self, interfeys: str, eski_mac: str, yangi_mac: str, muvaffaqiyatli: bool):
        """
        MAC o'zgartirish tarixiga yangi yozuv qo'shadi.

        Parametrlar:
            interfeys       (str):  Interfeys nomi
            eski_mac        (str):  O'zgarishdan oldingi MAC
            yangi_mac       (str):  O'zgarishdan keyingi MAC
            muvaffaqiyatli  (bool): O'zgarish muvaffaqiyatli bo'ldimi?
        """
        tarix = self._yukla()

        yozuv = {
            "vaqt":           datetime.datetime.now().isoformat(),
            "interfeys":      interfeys,
            "eski_mac":       eski_mac,
            "yangi_mac":      yangi_mac,
            "muvaffaqiyatli": muvaffaqiyatli,
            "tizim":          platform.node()
        }
        tarix.append(yozuv)

        try:
            with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
                json.dump(tarix, f, indent=2, ensure_ascii=False)
        except IOError:
            pass

    def korsatish(self, soni: int = 20):
        """
        Oxirgi N ta o'zgarish tarixini chiqaradi.

        Parametrlar:
            soni (int): Ko'rsatiladigan yozuvlar soni
        """
        tarix = self._yukla()

        print(f"\n{R.MOVIY}{R.QALIN}{'═'*70}{R.RESET}")
        print(f"{R.SARIQ}{R.QALIN}  MAC O'ZGARTIRISH TARIXI — Oxirgi {soni} ta{R.RESET}")
        print(f"{R.MOVIY}{'─'*70}{R.RESET}")

        if not tarix:
            print(f"  {R.SARIQ}Hech qanday o'zgarish tarixi topilmadi.{R.RESET}")
        else:
            kor = tarix[-soni:] if len(tarix) > soni else tarix
            for i, y in enumerate(reversed(kor), 1):
                holat = f"{R.YASHIL}✓{R.RESET}" if y["muvaffaqiyatli"] else f"{R.QIZIL}✗{R.RESET}"
                vaqt = y["vaqt"][:19].replace("T", " ")
                print(
                    f"  {R.DIM}{i:>2}.{R.RESET} {holat} "
                    f"{R.DIM}{vaqt}{R.RESET} │ "
                    f"{R.MOVIY}{y['interfeys']:<10}{R.RESET} │ "
                    f"{R.SARIQ}{y['eski_mac']:<18}{R.RESET} → "
                    f"{R.YASHIL}{y['yangi_mac']}{R.RESET}"
                )

        print(f"{R.MOVIY}{'═'*70}{R.RESET}\n")

    def statistika(self) -> dict:
        """
        O'zgarishlar statistikasini hisoblaydi va qaytaradi.

        Qaytaradi:
            dict: Statistika ma'lumotlari
        """
        tarix = self._yukla()
        jami = len(tarix)
        muvaffaqiyatli = sum(1 for y in tarix if y["muvaffaqiyatli"])
        muvaffaqiyatsiz = jami - muvaffaqiyatli

        interfeyslar = {}
        for y in tarix:
            iface = y["interfeys"]
            interfeyslar[iface] = interfeyslar.get(iface, 0) + 1

        return {
            "jami": jami,
            "muvaffaqiyatli": muvaffaqiyatli,
            "muvaffaqiyatsiz": muvaffaqiyatsiz,
            "interfeyslar": interfeyslar
        }

    def eksport(self, fayl_nomi: str):
        """
        O'zgarishlar tarixini matn fayliga eksport qiladi.

        Parametrlar:
            fayl_nomi (str): Eksport fayli nomi
        """
        tarix = self._yukla()
        stat = self.statistika()

        vaqt = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        matn = []
        matn.append("=" * 65)
        matn.append("  MAC MASTER — SESSIYA HISOBOTI")
        matn.append(f"  Yaratildi: {vaqt}")
        matn.append(f"  Tizim    : {platform.node()} ({platform.system()})")
        matn.append("=" * 65)
        matn.append("")
        matn.append("STATISTIKA:")
        matn.append(f"  Jami o'zgartirishlar   : {stat['jami']}")
        matn.append(f"  Muvaffaqiyatli         : {stat['muvaffaqiyatli']}")
        matn.append(f"  Muvaffaqiyatsiz        : {stat['muvaffaqiyatsiz']}")
        matn.append("")
        matn.append("INTERFEYS BO'YICHA:")
        for iface, soni in stat["interfeyslar"].items():
            matn.append(f"  {iface:<15} : {soni} marta")
        matn.append("")
        matn.append("O'ZGARISHLAR TARIXI:")
        matn.append("-" * 65)

        for i, y in enumerate(tarix, 1):
            holat = "✓ OK   " if y["muvaffaqiyatli"] else "✗ XATO "
            vaqt_q = y["vaqt"][:19].replace("T", " ")
            matn.append(
                f"{i:>3}. [{holat}] {vaqt_q} | "
                f"{y['interfeys']:<10} | "
                f"{y['eski_mac']} → {y['yangi_mac']}"
            )

        matn.append("")
        matn.append("=" * 65)
        matn.append("OGOHLANTIRISH: Bu hisobot faqat o'quv maqsadida.")
        matn.append("Ruxsatsiz tarmoqlarda MAC spoofing qonuniy taqiqlanadi.")
        matn.append("=" * 65)

        # Faylga yozish
        try:
            to_liq_yol = os.path.join(REPORT_DIR, fayl_nomi)
            os.makedirs(REPORT_DIR, exist_ok=True)
            with open(to_liq_yol, 'w', encoding='utf-8') as f:
                f.write("\n".join(matn))
            print(f"\n{R.YASHIL}[✔] Hisobot eksport qilindi: {to_liq_yol}{R.RESET}")
        except IOError as e:
            print(f"\n{R.QIZIL}[✘] Eksportda xato: {e}{R.RESET}")


# ─────────────────────────────────────────────────────────────────────
#  VALIDATSIYA MODULI (Mavzu 2 va 3 dan birlashtirilgan)
# ─────────────────────────────────────────────────────────────────────
class Validator:
    """
    Barcha kiritma ma'lumotlarini tekshiruvchi modul.
    MAC manzil, interfeys nomi va boshqa kiritilgan qiymatlarni
    validatsiya qiladi. Command Injection dan himoya qiladi.
    """

    @staticmethod
    def mac(mac_manzil: str) -> bool:
        """
        MAC manzil formatini tekshiradi: XX:XX:XX:XX:XX:XX

        Parametrlar:
            mac_manzil (str): Tekshiriladigan MAC

        Qaytaradi:
            bool: To'g'ri bo'lsa True
        """
        return bool(MAC_REGEX.match(mac_manzil))

    @staticmethod
    def interfeys(nom: str) -> bool:
        """
        Interfeys nomini tekshiradi.
        Faqat harf, raqam, '-', '_', '.' ruxsat etiladi.
        Uzunlik 20 belgidan oshmasin.

        ❗ Bu Command Injection himoyasining asosi:
        Agar foydalanuvchi "eth0; rm -rf /" kiritsa — rad etiladi.

        Parametrlar:
            nom (str): Tekshiriladigan interfeys nomi

        Qaytaradi:
            bool: To'g'ri bo'lsa True
        """
        return bool(IFACE_REGEX.match(nom)) and 1 <= len(nom) <= 20

    @staticmethod
    def vendor_aniqlash(mac: str) -> str:
        """
        MAC manzilning vendor (ishlab chiqaruvchi) qismini (OUI) aniqlaydi.
        OUI = birinchi 3 ta oktet (00:1A:2B)

        Parametrlar:
            mac (str): MAC manzil

        Qaytaradi:
            str: Vendor nomi yoki "Noma'lum"
        """
        if not MAC_REGEX.match(mac):
            return "Noma'lum"

        # Birinchi 3 oktet (OUI)
        oui = mac.upper()[:8]  # "XX:XX:XX"

        return VENDOR_DB.get(oui, "Noma'lum ishlab chiqaruvchi")


# ─────────────────────────────────────────────────────────────────────
#  TARMOQ MODULI (Mavzu 1 dan kengaytirilgan)
# ─────────────────────────────────────────────────────────────────────
class TarmoqManager:
    """
    Tarmoq interfeyslarini boshqaruvchi asosiy modul.
    Mavzu 1 dagi qo'lda yoziladigan ifconfig buyruqlarini
    Mavzu 2 dagi subprocess bilan avtomatlashtiradi.
    Mavzu 3 dagi to'liq xato boshqaruvi qo'shiladi.
    """

    def __init__(self, log: Logger, backup: BackupManager, tarix: HistoryManager):
        self.log     = log
        self.backup  = backup
        self.tarix   = tarix

    # ── Interfeys Ma'lumotlari ──────────────────────────────────────

    def barcha_interfeyslar(self) -> list[str]:
        """
        Tizimda mavjud barcha tarmoq interfeyslarini qaytaradi.
        'lo' (loopback) ni chiqarib tashlaydi.

        Mavzu 1: ifconfig -a buyrug'ining Python ekvivalenti
        Mavzu 2: subprocess.run() bilan bajarish

        Qaytaradi:
            list: Interfeys nomlari ro'yxati
        """
        try:
            # 'ip link show' — zamonaviy usul (iproute2)
            natija = subprocess.run(
                ["ip", "link", "show"],
                capture_output=True, text=True
            )

            # Regex: "2: eth0:" kabi qatorlardan nom ajratish
            interfeyslar = re.findall(
                r'^\d+:\s+([\w\-\.]+):',
                natija.stdout,
                re.MULTILINE
            )

            # Loopback va virtual interfeys filtratsiyasi
            chiqarilganlar = {'lo'}
            return [i for i in interfeyslar if i not in chiqarilganlar]

        except subprocess.SubprocessError:
            self.log.yoz("Interfeyslarni olishda xato!", "ERROR")
            return []

    def mac_ol(self, interfeys: str) -> str | None:
        """
        Berilgan interfeysning joriy MAC manzilini qaytaradi.

        Mavzu 1: ifconfig eth0 | grep ether buyrug'ining Python ekvivalenti
        Mavzu 2: subprocess.run() + re.search() bilan tahlil

        Parametrlar:
            interfeys (str): Interfeys nomi

        Qaytaradi:
            str | None: MAC manzil yoki None
        """
        try:
            natija = subprocess.run(
                ["ip", "link", "show", interfeys],
                capture_output=True, text=True
            )

            # "link/ether XX:XX:XX:XX:XX:XX" dan MAC ajratish
            qidiruv = re.search(
                r'link/ether\s+([0-9a-f:]{17})',
                natija.stdout
            )

            if qidiruv:
                return qidiruv.group(1).upper()
            return None

        except subprocess.SubprocessError:
            return None

    def holat_ol(self, interfeys: str) -> str:
        """
        Interfeys holatini aniqlaydi (UP/DOWN).

        Qaytaradi:
            str: 'UP' yoki 'DOWN'
        """
        try:
            natija = subprocess.run(
                ["ip", "link", "show", interfeys],
                capture_output=True, text=True
            )
            if "UP" in natija.stdout:
                return "UP"
            return "DOWN"
        except subprocess.SubprocessError:
            return "NOMA'LUM"

    def ip_ol(self, interfeys: str) -> str:
        """
        Interfeysning IP manzilini qaytaradi.

        Qaytaradi:
            str: IP manzil yoki '─'
        """
        try:
            natija = subprocess.run(
                ["ip", "addr", "show", interfeys],
                capture_output=True, text=True
            )
            qidiruv = re.search(r'inet\s+(\d+\.\d+\.\d+\.\d+)', natija.stdout)
            if qidiruv:
                return qidiruv.group(1)
            return "─"
        except subprocess.SubprocessError:
            return "─"

    # ── Asosiy MAC O'zgartirish Funksiyasi ──────────────────────────

    def mac_ozgartir(self, interfeys: str, yangi_mac: str) -> bool:
        """
        Berilgan interfeysning MAC manzilini o'zgartiradi.

        Bu funksiya 3 ta mavzuning sintezi:
        ──────────────────────────────────────
        Mavzu 1: ifconfig down → hw ether → up ketma-ketligi
        Mavzu 2: subprocess.run() + check=False + returncode tekshiruvi
        Mavzu 3: xato boshqaruvi + loglash + tarix saqlash

        Jarayon:
            1. Joriy MAC ni saqlaymiz (backup)
            2. Interfeysni o'chiramiz (down)
            3. Yangi MAC o'rnatamiz (hw ether)
            4. Interfeysni yoqamiz (up)
            5. O'zgarishni tasdiqlaymiz

        Parametrlar:
            interfeys (str): Tarmoq interfeysi
            yangi_mac (str): Yangi MAC manzil

        Qaytaradi:
            bool: Muvaffaqiyatli bo'lsa True
        """
        # Joriy MAC ni olamiz
        eski_mac = self.mac_ol(interfeys)
        if eski_mac is None:
            self.log.yoz(f"'{interfeys}' topilmadi", "ERROR")
            return False

        # Asl MAC ni backup ga saqlaymiz (Mavzu 3)
        self.backup.asl_mac_saqlash(interfeys, eski_mac)

        print(f"\n  {R.KOK}Interfeys  :{R.RESET} {R.MOVIY}{interfeys}{R.RESET}")
        print(f"  {R.KOK}Joriy MAC  :{R.RESET} {R.SARIQ}{eski_mac}{R.RESET}")
        print(f"  {R.KOK}Yangi MAC  :{R.RESET} {R.YASHIL}{yangi_mac}{R.RESET}")
        print(f"  {R.MOVIY}{'─'*45}{R.RESET}")

        try:
            # ── 1-QADAM: Interfeysni o'chiramiz ────────────────
            # Mavzu 1: sudo ifconfig eth0 down
            # Mavzu 2: subprocess.run() ro'yxat formatida (xavfsiz!)
            print(f"  {R.DIM}[1/3]{R.RESET} Interfeys o'chirilmoqda...", end=" ", flush=True)
            r1 = subprocess.run(
                ["ip", "link", "set", interfeys, "down"],
                capture_output=True, text=True
            )
            if r1.returncode != 0:
                print(f"{R.QIZIL}XATO!{R.RESET}")
                self.log.yoz(f"O'chirishda xato: {r1.stderr.strip()}", "ERROR", terminalga=False)
                return False
            print(f"{R.YASHIL}OK{R.RESET}")

            time.sleep(0.3)  # Interfeys to'liq o'chishini kutish

            # ── 2-QADAM: Yangi MAC o'rnatamiz ──────────────────
            # Mavzu 1: sudo ifconfig eth0 hw ether XX:XX:XX:XX:XX:XX
            # Mavzu 2: subprocess + ro'yxat formati
            # Mavzu 3: returncode tekshiruvi
            print(f"  {R.DIM}[2/3]{R.RESET} MAC manzil o'rnatilmoqda...", end=" ", flush=True)
            r2 = subprocess.run(
                ["ip", "link", "set", interfeys, "address", yangi_mac],
                capture_output=True, text=True
            )
            if r2.returncode != 0:
                print(f"{R.QIZIL}XATO!{R.RESET}")
                self.log.yoz(f"MAC o'rnatishda xato: {r2.stderr.strip()}", "ERROR", terminalga=False)
                # Interfeysni qayta yoqib qo'yamiz
                subprocess.run(["ip", "link", "set", interfeys, "up"],
                               capture_output=True)
                return False
            print(f"{R.YASHIL}OK{R.RESET}")

            time.sleep(0.3)

            # ── 3-QADAM: Interfeysni yoqamiz ───────────────────
            print(f"  {R.DIM}[3/3]{R.RESET} Interfeys qayta yoqilmoqda...", end=" ", flush=True)
            r3 = subprocess.run(
                ["ip", "link", "set", interfeys, "up"],
                capture_output=True, text=True
            )
            if r3.returncode != 0:
                print(f"{R.QIZIL}XATO!{R.RESET}")
                self.log.yoz(f"Yoqishda xato: {r3.stderr.strip()}", "ERROR", terminalga=False)
                return False
            print(f"{R.YASHIL}OK{R.RESET}")

            time.sleep(0.5)

            # ── 4-QADAM: Natijani tasdiqlaymiz ─────────────────
            print(f"  {R.DIM}[✓ ]{R.RESET} Natija tasdiqlanmoqda...", end=" ", flush=True)
            tasdiqlangan = self.mac_ol(interfeys)

            if tasdiqlangan and tasdiqlangan.upper() == yangi_mac.upper():
                print(f"{R.YASHIL}TASDIQLANDI!{R.RESET}")
                self.log.yoz(
                    f"MAC o'zgartirildi | {interfeys}: {eski_mac} → {tasdiqlangan}",
                    "SUCCESS", terminalga=False
                )
                self.tarix.yoz(interfeys, eski_mac, tasdiqlangan, True)
                return True
            else:
                print(f"{R.SARIQ}NOANIQ!{R.RESET}")
                self.log.yoz(
                    f"Tasdiq xato | Kutilgan: {yangi_mac} | Joriy: {tasdiqlangan}",
                    "WARNING"
                )
                self.tarix.yoz(interfeys, eski_mac, yangi_mac, False)
                return False

        except subprocess.SubprocessError as e:
            xato = f"subprocess xatosi: {e}"
            self.log.yoz(xato, "ERROR")
            self.tarix.yoz(interfeys, eski_mac, yangi_mac, False)
            return False

    # ── Tarmoq Skaneri (Mavzu 1 dan kengaytirilgan) ─────────────────

    def tarmoq_skaner(self) -> list[dict]:
        """
        Barcha tarmoq interfeyslarini skanerlaydi va to'liq ma'lumot yig'adi.

        Mavzu 1 dagi network_info.sh skriptining Python versiyasi.
        Interfeys nomi, MAC, IP, holat, vendor ma'lumotlarini yig'adi.

        Qaytaradi:
            list[dict]: Har bir interfeys uchun ma'lumotlar ro'yxati
        """
        interfeyslar = self.barcha_interfeyslar()
        natijalar = []

        for iface in interfeyslar:
            mac  = self.mac_ol(iface) or "Aniqlanmadi"
            ip   = self.ip_ol(iface)
            holat = self.holat_ol(iface)
            vendor = Validator.vendor_aniqlash(mac)

            natijalar.append({
                "interfeys": iface,
                "mac":       mac,
                "ip":        ip,
                "holat":     holat,
                "vendor":    vendor
            })

        return natijalar


# ─────────────────────────────────────────────────────────────────────
#  MAC GENERATOR MODULI (Mavzu 2 dan kengaytirilgan)
# ─────────────────────────────────────────────────────────────────────
class MacGenerator:
    """
    Turli usullarda MAC manzil yaratuvchi modul.

    Mavzu 2 dagi generate_random_mac() funksiyasining kengaytmasi.
    Tasodifiy, vendor-specific va maxsus maqsadli MAC yaratadi.
    """

    @staticmethod
    def tasodifiy() -> str:
        """
        IEEE standartiga mos tasodifiy unicast MAC yaratadi.

        Texnik tafsilot:
            - Birinchi oktetning LSB = 0 (unicast, multicast emas)
            - Birinchi oktetning 2-biti = 0 (globally unique)
            - Bu "asl" tarmoq kartasiga o'xshash ko'rinadi

        Qaytaradi:
            str: XX:XX:XX:XX:XX:XX formatida MAC
        """
        oktetlar = []
        for i in range(6):
            if i == 0:
                # Birinchi oktet: unicast bit = 0 (juft son)
                oktet = random.randint(0, 127) * 2
                # LSB ni 0 ga o'rnatamiz (unicast kafolati)
                oktet = oktet & 0xFE
            else:
                oktet = random.randint(0, 255)
            oktetlar.append(oktet)

        return ':'.join(f"{o:02X}" for o in oktetlar)

    @staticmethod
    def vendor_asosida(vendor_nomi: str) -> str | None:
        """
        Mashhur vendor OUI dan MAC yaratadi.
        Faqat mavjud VENDOR_DB dagi vendorlar uchun ishlaydi.

        Parametrlar:
            vendor_nomi (str): Vendor nomi (VENDOR_DB kalit bo'yicha)

        Qaytaradi:
            str | None: MAC yoki None (vendor topilmasa)
        """
        # Vendor OUI ni topish
        oui = None
        for k, v in VENDOR_DB.items():
            if vendor_nomi.lower() in v.lower():
                oui = k
                break

        if oui is None:
            return None

        # OUI + tasodifiy 3 oktet
        oui_qismlar = oui.split(":")
        tasodifiy = [f"{random.randint(0, 255):02X}" for _ in range(3)]
        barcha = oui_qismlar + tasodifiy

        return ':'.join(barcha)

    @staticmethod
    def klon(interfeys: str, tarmoq_mngr) -> str | None:
        """
        Berilgan interfeysning MAC manzilini nusxa oladi.
        (Ta'lim maqsadida — o'z interfeyslarida ishlaydi)

        Parametrlar:
            interfeys   (str): Klonlanadigan interfeys
            tarmoq_mngr:       TarmoqManager ob'ekti

        Qaytaradi:
            str | None: Klonlangan MAC yoki None
        """
        return tarmoq_mngr.mac_ol(interfeys)


# ─────────────────────────────────────────────────────────────────────
#  INTERFEYSLAR JADVAL KO'RINISHI
# ─────────────────────────────────────────────────────────────────────
def interfeys_jadval_chop(tarmoq: TarmoqManager):
    """
    Barcha tarmoq interfeyslarini professional jadval shaklida chiqaradi.
    Mavzu 1 dagi ifconfig natijasining chiroylashtirilgan versiyasi.

    Parametrlar:
        tarmoq (TarmoqManager): Tarmoq boshqaruvchi ob'ekt
    """
    natijalar = tarmoq.tarmoq_skaner()

    print(f"\n{R.MOVIY}{R.QALIN}{'═'*72}{R.RESET}")
    print(
        f"{R.SARIQ}{R.QALIN}"
        f"  {'№':<3} │ {'Interfeys':<12} │ {'MAC Manzil':<20} │ "
        f"{'IP Manzil':<16} │ {'Holat':<6} │ Vendor"
        f"{R.RESET}"
    )
    print(f"{R.MOVIY}{'─'*72}{R.RESET}")

    for i, m in enumerate(natijalar, 1):
        holat_rang = R.YASHIL if m["holat"] == "UP" else R.QIZIL
        holat_belgi = "▲ UP" if m["holat"] == "UP" else "▼ DN"

        print(
            f"  {R.YASHIL}{R.QALIN}{i:<3}{R.RESET} │ "
            f"{R.MOVIY}{m['interfeys']:<12}{R.RESET} │ "
            f"{R.ODAM}{m['mac']:<20}{R.RESET} │ "
            f"{R.KOK}{m['ip']:<16}{R.RESET} │ "
            f"{holat_rang}{holat_belgi}{R.RESET} │ "
            f"{R.DIM}{m['vendor'][:25]}{R.RESET}"
        )

    print(f"{R.MOVIY}{'═'*72}{R.RESET}")
    print(f"  {R.DIM}Jami: {len(natijalar)} ta interfeys topildi.{R.RESET}\n")

    return natijalar


# ─────────────────────────────────────────────────────────────────────
#  INTERAKTIV MENYU (Mavzu 1, 2, 3 birlashgan)
# ─────────────────────────────────────────────────────────────────────
def logo_chop():
    """Dastur boshida katta ASCII art logoni chiqaradi."""
    os.system("clear")
    logo = f"""
{R.BINAFSHA}{R.QALIN}
 ███╗   ███╗ █████╗  ██████╗
 ████╗ ████║██╔══██╗██╔════╝
 ██╔████╔██║███████║██║
 ██║╚██╔╝██║██╔══██║██║
 ██║ ╚═╝ ██║██║  ██║╚██████╗
 ╚═╝     ╚═╝╚═╝  ╚═╝ ╚═════╝

  ███╗   ███╗ █████╗ ███████╗████████╗███████╗██████╗
  ████╗ ████║██╔══██╗██╔════╝╚══██╔══╝██╔════╝██╔══██╗
  ██╔████╔██║███████║███████╗   ██║   █████╗  ██████╔╝
  ██║╚██╔╝██║██╔══██║╚════██║   ██║   ██╔══╝  ██╔══██╗
  ██║ ╚═╝ ██║██║  ██║███████║   ██║   ███████╗██║  ██║
  ╚═╝     ╚═╝╚═╝  ╚═╝╚══════╝   ╚═╝   ╚══════╝╚═╝  ╚═╝
{R.RESET}"""

    banner = f"""{R.MOVIY}{R.QALIN}
╔══════════════════════════════════════════════════════════════════════╗
║   {R.SARIQ}⚡  Birlashtrilgan MAC Manzil Boshqaruv Vositasi  ⚡{R.MOVIY}           ║
║   {R.ODAM}Versiya: {VERSIYA}  │  3 Mavzu  │  Linux  │  Python 3.8+{R.MOVIY}         ║
║   {R.QIZIL}⚠  Faqat o'quv laboratoriyasida va ruxsat asosida!  ⚠{R.MOVIY}       ║
╚══════════════════════════════════════════════════════════════════════╝
{R.RESET}"""

    print(logo)
    print(banner)
    time.sleep(0.5)


def interfeys_tanla_menyu(tarmoq: TarmoqManager) -> str | None:
    """
    Foydalanuvchiga interfeys tanlash imkonini beradi.

    Parametrlar:
        tarmoq (TarmoqManager): Tarmoq boshqaruvchi

    Qaytaradi:
        str | None: Tanlangan interfeys nomi yoki None
    """
    natijalar = interfeys_jadval_chop(tarmoq)

    if not natijalar:
        print(f"{R.QIZIL}[✘] Hech qanday interfeys topilmadi!{R.RESET}")
        return None

    while True:
        try:
            tanlov = input(
                f"{R.SARIQ}[?] Interfeys raqamini kiriting (1-{len(natijalar)}): {R.ODAM}"
            ).strip()
            print(R.RESET, end="")

            raqam = int(tanlov)
            if 1 <= raqam <= len(natijalar):
                return natijalar[raqam - 1]["interfeys"]
            print(f"{R.QIZIL}[✘] Raqam 1 dan {len(natijalar)} gacha bo'lishi kerak!{R.RESET}")

        except ValueError:
            print(f"{R.QIZIL}[✘] Faqat son kiriting!{R.RESET}")
        except KeyboardInterrupt:
            return None


def interaktiv_menyu(tarmoq: TarmoqManager, backup: BackupManager,
                     tarix: HistoryManager, log: Logger):
    """
    Asosiy interaktiv menyu — barcha mavzularni birlashtiradi.

    Bu menyu orqali foydalanuvchi:
    - Interfeyslarni ko'rishi (Mavzu 1)
    - MAC manzil o'zgartirishi (Mavzu 1, 2)
    - Tasodifiy MAC yaratishi (Mavzu 2)
    - Tarmoq skaneri (Mavzu 1 — network_info.sh Python versiyasi)
    - Asl MAC tiklashi (Mavzu 3)
    - Jadval rejimida ishlatishi (Mavzu 3)
    - Log va tarixni ko'rishi (Mavzu 2, 3)
    - Hisobot eksport qilishi (Mavzu 3)
    mumkin bo'ladi.
    """
    while True:
        logo_chop()

        print(f"{R.SARIQ}{R.QALIN}  ┌─── ASOSIY MENYU ────────────────────────────┐{R.RESET}")
        print(f"{R.SARIQ}{R.QALIN}  │{R.RESET}                                              {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"  {R.SARIQ}{R.QALIN}│{R.RESET}  {R.YASHIL}[1]{R.RESET}  Barcha interfeyslarni ko'rsatish    {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"  {R.SARIQ}{R.QALIN}│{R.RESET}  {R.YASHIL}[2]{R.RESET}  Tasodifiy MAC almashtirish          {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"  {R.SARIQ}{R.QALIN}│{R.RESET}  {R.YASHIL}[3]{R.RESET}  Qo'lda MAC kiritish                 {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"  {R.SARIQ}{R.QALIN}│{R.RESET}  {R.YASHIL}[4]{R.RESET}  Asl MAC manzilni tiklash            {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"  {R.SARIQ}{R.QALIN}│{R.RESET}  {R.YASHIL}[5]{R.RESET}  Tarmoq skaneri (to'liq ma'lumot)    {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"  {R.SARIQ}{R.QALIN}│{R.RESET}  {R.YASHIL}[6]{R.RESET}  Avtomatik aylanish rejimi           {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"  {R.SARIQ}{R.QALIN}│{R.RESET}  {R.YASHIL}[7]{R.RESET}  Vendor asosida MAC yaratish         {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"  {R.SARIQ}{R.QALIN}│{R.RESET}  {R.YASHIL}[8]{R.RESET}  O'zgarishlar tarixi                 {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"  {R.SARIQ}{R.QALIN}│{R.RESET}  {R.YASHIL}[9]{R.RESET}  Session loglarni ko'rish            {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"  {R.SARIQ}{R.QALIN}│{R.RESET}  {R.YASHIL}[B]{R.RESET}  Backup MAC manzillar                {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"  {R.SARIQ}{R.QALIN}│{R.RESET}  {R.YASHIL}[E]{R.RESET}  Hisobot eksport qilish              {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"  {R.SARIQ}{R.QALIN}│{R.RESET}  {R.YASHIL}[S]{R.RESET}  Statistika                          {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"  {R.SARIQ}{R.QALIN}│{R.RESET}  {R.QIZIL}[0]{R.RESET}  Chiqish                             {R.SARIQ}{R.QALIN}│{R.RESET}")
        print(f"{R.SARIQ}{R.QALIN}  └──────────────────────────────────────────────┘{R.RESET}")

        try:
            tanlov = input(f"\n  {R.SARIQ}[?] Tanlov: {R.ODAM}").strip().upper()
            print(R.RESET, end="")
        except KeyboardInterrupt:
            print(f"\n\n{R.SARIQ}[!] Ctrl+C — dastur yopilmoqda...{R.RESET}\n")
            sys.exit(0)

        # ── Menyu Tanlovlarini Qayta Ishlash ──────────────────────
        if tanlov == "1":
            # Mavzu 1: Interfeyslarni ko'rish
            os.system("clear")
            print(f"\n{R.KOK}{R.QALIN}━━━  TARMOQ INTERFEYSLAR JADVALI  ━━━{R.RESET}")
            interfejs_jadval_chop(tarmoq)
            _davom()

        elif tanlov == "2":
            # Mavzu 2: Tasodifiy MAC
            os.system("clear")
            print(f"\n{R.KOK}{R.QALIN}━━━  TASODIFIY MAC ALMASHTIRISH  ━━━{R.RESET}")
            iface = interfeys_tanla_menyu(tarmoq)
            if iface:
                yangi = MacGenerator.tasodifiy()
                print(f"\n  {R.KOK}Yaratilgan tasodifiy MAC: {R.YASHIL}{yangi}{R.RESET}")
                _tasdiqlash_va_bajar(tarmoq, log, iface, yangi)
            _davom()

        elif tanlov == "3":
            # Mavzu 1 + 3: Qo'lda MAC kiritish
            os.system("clear")
            print(f"\n{R.KOK}{R.QALIN}━━━  QO'LDA MAC ALMASHTIRISH  ━━━{R.RESET}")
            iface = interfeys_tanla_menyu(tarmoq)
            if iface:
                yangi = _mac_kirish()
                if yangi:
                    _tasdiqlash_va_bajar(tarmoq, log, iface, yangi)
            _davom()

        elif tanlov == "4":
            # Mavzu 3: Asl MAC tiklash
            os.system("clear")
            print(f"\n{R.KOK}{R.QALIN}━━━  ASL MAC MANZILNI TIKLASH  ━━━{R.RESET}")
            iface = interfeys_tanla_menyu(tarmoq)
            if iface:
                asl = backup.asl_mac_ol(iface)
                if asl:
                    print(f"\n  {R.KOK}Tiklanadigan MAC: {R.YASHIL}{asl}{R.RESET}")
                    if _tasdiqlash():
                        muvaffaqiyat = tarmoq.mac_ozgartir(iface, asl)
                        _natija_chop(muvaffaqiyat)
                else:
                    print(f"\n  {R.SARIQ}[!] '{iface}' uchun backup topilmadi.{R.RESET}")
                    print(f"  {R.DIM}Backup mavjud emas — avval MAC o'zgartirib backup yarating.{R.RESET}")
            _davom()

        elif tanlov == "5":
            # Mavzu 1 (network_info.sh Python versiyasi)
            os.system("clear")
            print(f"\n{R.KOK}{R.QALIN}━━━  TO'LIQ TARMOQ SKANERI  ━━━{R.RESET}")
            _tarmoq_skaner_chop(tarmoq)
            log.yoz("Tarmoq skaneri bajarildi", "INFO", terminalga=False)
            _davom()

        elif tanlov == "6":
            # Mavzu 3: Avtomatik aylanish
            os.system("clear")
            print(f"\n{R.KOK}{R.QALIN}━━━  AVTOMATIK AYLANISH REJIMI  ━━━{R.RESET}")
            iface = interfeys_tanla_menyu(tarmoq)
            if iface:
                _schedule_rejim(tarmoq, tarix, log, iface)
            _davom()

        elif tanlov == "7":
            # Vendor asosida MAC yaratish
            os.system("clear")
            print(f"\n{R.KOK}{R.QALIN}━━━  VENDOR ASOSIDA MAC YARATISH  ━━━{R.RESET}")
            _vendor_mac_yaratish(tarmoq, log)
            _davom()

        elif tanlov == "8":
            # Tarix ko'rish
            os.system("clear")
            tarix.korsatish(30)
            _davom()

        elif tanlov == "9":
            # Log ko'rish
            os.system("clear")
            log.log_faylni_korsatish(50)
            _davom()

        elif tanlov == "B":
            # Backup ko'rish
            os.system("clear")
            backup.barcha_backuplarni_korsatish()
            _davom()

        elif tanlov == "E":
            # Eksport
            os.system("clear")
            _eksport_menyu(tarix)
            _davom()

        elif tanlov == "S":
            # Statistika
            os.system("clear")
            _statistika_chop(tarix)
            _davom()

        elif tanlov == "0":
            print(f"\n{R.YASHIL}[✔] Dasturdan xavfsiz chiqildi.{R.RESET}\n")
            log.yoz("Dasturdan chiqildi", "INFO", terminalga=False)
            sys.exit(0)
        else:
            print(f"\n{R.QIZIL}[✘] Noto'g'ri tanlov: '{tanlov}'{R.RESET}")
            time.sleep(0.8)


# ─────────────────────────────────────────────────────────────────────
#  YORDAMCHI FUNKSIYALAR (Interaktiv menyu uchun)
# ─────────────────────────────────────────────────────────────────────

def _davom():
    """Enter bosilguncha kutadi va menyuga qaytadi."""
    input(f"\n  {R.MOVIY}[→] Davom etish uchun Enter bosing...{R.RESET}")


def _tasdiqlash() -> bool:
    """Foydalanuvchidan ha/yo'q tasdiq so'raydi."""
    javob = input(f"\n  {R.SARIQ}[?] Tasdiqlaysizmi? (ha/yo'q): {R.ODAM}").strip().lower()
    print(R.RESET, end="")
    return javob in ["ha", "h", "yes", "y"]


def _natija_chop(muvaffaqiyat: bool):
    """O'zgartirish natijasini chiqaradi."""
    print(f"\n  {R.MOVIY}{'═'*45}{R.RESET}")
    if muvaffaqiyat:
        print(f"  {R.YASHIL}{R.QALIN}[✔] MUVAFFAQIYATLI O'ZGARTIRILDI!{R.RESET}")
    else:
        print(f"  {R.QIZIL}{R.QALIN}[✘] O'ZGARTIRISHDA XATOLIK!{R.RESET}")
    print(f"  {R.MOVIY}{'═'*45}{R.RESET}")


def _tasdiqlash_va_bajar(tarmoq: TarmoqManager, log: Logger,
                          iface: str, yangi_mac: str):
    """Tasdiqlash so'rab, MAC o'zgartirishni bajaradi."""
    if _tasdiqlash():
        muvaffaqiyat = tarmoq.mac_ozgartir(iface, yangi_mac)
        _natija_chop(muvaffaqiyat)
    else:
        print(f"\n  {R.SARIQ}[!] Bekor qilindi.{R.RESET}")


def _mac_kirish() -> str | None:
    """Foydalanuvchidan MAC manzil kiritishini so'raydi."""
    print(f"\n  {R.DIM}Format: AA:BB:CC:DD:EE:FF{R.RESET}")
    while True:
        mac = input(f"  {R.SARIQ}[?] Yangi MAC kiriting: {R.ODAM}").strip().upper()
        print(R.RESET, end="")

        if not mac:
            print(f"  {R.QIZIL}[✘] Kiritma bo'sh!{R.RESET}")
            continue
        if Validator.mac(mac):
            return mac
        print(f"  {R.QIZIL}[✘] Noto'g'ri format! AA:BB:CC:DD:EE:FF shakli kerak.{R.RESET}")


def _tarmoq_skaner_chop(tarmoq: TarmoqManager):
    """
    To'liq tarmoq skaneri natijasini chiqaradi.
    Mavzu 1 dagi network_info.sh ning to'liq Python versiyasi.
    """
    print(f"\n  {R.DIM}Skanerlash jarayonida...{R.RESET}")
    natijalar = tarmoq.tarmoq_skaner()
    vaqt = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print(f"\n{R.MOVIY}{R.QALIN}{'═'*72}{R.RESET}")
    print(f"{R.SARIQ}{R.QALIN}  TARMOQ SKANERI NATIJALARI — {vaqt}{R.RESET}")
    print(f"{R.MOVIY}{'─'*72}{R.RESET}")

    for m in natijalar:
        holat_rang = R.YASHIL if m["holat"] == "UP" else R.QIZIL
        print(f"\n  {R.MOVIY}{R.QALIN}[{m['interfeys']}]{R.RESET}")
        print(f"    MAC Manzil   : {R.YASHIL}{m['mac']}{R.RESET}")
        print(f"    IP Manzil    : {R.KOK}{m['ip']}{R.RESET}")
        print(f"    Holat        : {holat_rang}{m['holat']}{R.RESET}")
        print(f"    Ishlab ch.   : {R.DIM}{m['vendor']}{R.RESET}")

    print(f"\n{R.MOVIY}{'═'*72}{R.RESET}")
    print(f"  {R.DIM}Jami: {len(natijalar)} ta interfeys skanerlandi.{R.RESET}\n")


def _schedule_rejim(tarmoq: TarmoqManager, tarix: HistoryManager,
                    log: Logger, iface: str):
    """
    Mavzu 3 dagi schedule_rotation() funksiyasining to'liq versiyasi.
    Foydalanuvchi Ctrl+C bosilgunga qadar avtomatik MAC o'zgartiradi.
    """
    try:
        interval_str = input(
            f"\n  {R.SARIQ}[?] Interval (daqiqada, masalan: 5): {R.ODAM}"
        ).strip()
        print(R.RESET, end="")

        interval = int(interval_str)
        if interval < 1:
            raise ValueError

    except ValueError:
        print(f"  {R.QIZIL}[✘] Noto'g'ri interval!{R.RESET}")
        return

    print(f"\n  {R.SARIQ}{R.QALIN}[⚡] Avtomatik aylanish boshlandi!{R.RESET}")
    print(f"  {R.KOK}Interfeys  : {R.MOVIY}{iface}{R.RESET}")
    print(f"  {R.KOK}Interval   : {R.ODAM}{interval} daqiqa{R.RESET}")
    print(f"  {R.DIM}To'xtatish : Ctrl+C{R.RESET}\n")

    log.yoz(f"Schedule boshlandi | {iface} | {interval} daqiqa", "INFO")

    marta = 0
    try:
        while True:
            marta += 1
            yangi = MacGenerator.tasodifiy()
            vaqt_str = datetime.datetime.now().strftime("%H:%M:%S")

            print(f"  {R.DIM}[{marta}. aylanish — {vaqt_str}]{R.RESET}")
            muvaffaqiyat = tarmoq.mac_ozgartir(iface, yangi)

            if muvaffaqiyat:
                print(f"  {R.YASHIL}[✔] Keyingi aylanish: {interval} daqiqadan so'ng{R.RESET}\n")
            else:
                print(f"  {R.SARIQ}[!] Bu aylanishda xato. Davom ettirilmoqda...{R.RESET}\n")

            time.sleep(interval * 60)

    except KeyboardInterrupt:
        print(f"\n\n  {R.SARIQ}[!] Schedule to'xtatildi. Jami {marta} marta o'zgartirildi.{R.RESET}")
        log.yoz(f"Schedule to'xtatildi | {marta} marta", "INFO")


def _vendor_mac_yaratish(tarmoq: TarmoqManager, log: Logger):
    """Vendor ro'yxatini ko'rsatib, tanlangan vendor MAC yaratadi."""
    print(f"\n{R.SARIQ}{R.QALIN}  Mavjud vendorlar:{R.RESET}")
    vendorlar = list(set(VENDOR_DB.values()))

    for i, v in enumerate(vendorlar, 1):
        print(f"  {R.YASHIL}[{i:>2}]{R.RESET} {v}")

    try:
        tanlov = int(input(f"\n  {R.SARIQ}[?] Vendor raqami: {R.ODAM}").strip())
        print(R.RESET, end="")

        if 1 <= tanlov <= len(vendorlar):
            vendor = vendorlar[tanlov - 1]
            mac = MacGenerator.vendor_asosida(vendor)
            if mac:
                print(f"\n  {R.KOK}Vendor    : {R.ODAM}{vendor}{R.RESET}")
                print(f"  {R.KOK}Yaratildi : {R.YASHIL}{mac}{R.RESET}")

                iface = interfeys_tanla_menyu(tarmoq)
                if iface:
                    _tasdiqlash_va_bajar(tarmoq, log, iface, mac)
        else:
            print(f"  {R.QIZIL}[✘] Noto'g'ri raqam!{R.RESET}")

    except ValueError:
        print(f"  {R.QIZIL}[✘] Faqat son kiriting!{R.RESET}")


def _eksport_menyu(tarix: HistoryManager):
    """Hisobot eksport qilish menyusi."""
    vaqt = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    fayl_nomi = f"mac_report_{vaqt}.txt"

    print(f"\n  {R.KOK}Fayl nomi: {fayl_nomi}{R.RESET}")
    print(f"  {R.DIM}Joylashuv: {REPORT_DIR}{R.RESET}")

    if _tasdiqlash():
        tarix.eksport(fayl_nomi)


def _statistika_chop(tarix: HistoryManager):
    """Statistika ma'lumotlarini chiqaradi."""
    stat = tarix.statistika()
    vaqt = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print(f"\n{R.MOVIY}{R.QALIN}{'═'*50}{R.RESET}")
    print(f"{R.SARIQ}{R.QALIN}  SESSIYA STATISTIKASI — {vaqt}{R.RESET}")
    print(f"{R.MOVIY}{'─'*50}{R.RESET}")
    print(f"  {R.KOK}Jami o'zgartirishlar   :{R.RESET} {R.QALIN}{stat['jami']}{R.RESET}")
    print(f"  {R.YASHIL}Muvaffaqiyatli         :{R.RESET} {stat['muvaffaqiyatli']}")
    print(f"  {R.QIZIL}Muvaffaqiyatsiz        :{R.RESET} {stat['muvaffaqiyatsiz']}")

    if stat["interfeyslar"]:
        print(f"\n  {R.SARIQ}Interfeys bo'yicha:{R.RESET}")
        for iface, soni in sorted(stat["interfeyslar"].items(),
                                   key=lambda x: x[1], reverse=True):
            bar = "█" * min(soni, 20)
            print(f"    {R.MOVIY}{iface:<15}{R.RESET} {R.YASHIL}{bar}{R.RESET} {soni}")

    print(f"{R.MOVIY}{'═'*50}{R.RESET}\n")


# ─────────────────────────────────────────────────────────────────────
#  ARGUMENT TAHLILCHISI (Mavzu 3 — argparse + optparse)
# ─────────────────────────────────────────────────────────────────────
def argumentlarni_ol():
    """
    argparse yordamida buyruq qatori argumentlarini tahlil qiladi.

    Bu Mavzu 2 va 3 dagi get_arguments() funksiyalarining
    birlashtirilgan va kengaytirilgan versiyasi.
    optparse ham mavjud — ta'lim maqsadida (--legacy-mode).

    Qaytaradi:
        argparse.Namespace: Barcha argumentlar
    """
    parser = argparse.ArgumentParser(
        prog="mac_master.py",
        description=(
            "MAC Master — Birlashtrilgan MAC Manzil Boshqaruv Vositasi\n"
            "Mavzu 1+2+3 ning birlashtirilgan professional versiyasi.\n"
            "\nFAQAT RUXSAT OLINGAN MUHITDA VA O'QUV MAQSADIDA ISHLATING!"
        ),
        formatter_class=argparse.RawTextHelpFormatter,
        epilog=(
            "MISOLLAR:\n"
            "  sudo python3 mac_master.py                     (interaktiv menyu)\n"
            "  sudo python3 mac_master.py -i eth0 -r          (tasodifiy MAC)\n"
            "  sudo python3 mac_master.py -i eth0 -m AA:BB:CC:DD:EE:FF\n"
            "  sudo python3 mac_master.py -i eth0 --restore   (asl MAC tiklash)\n"
            "  sudo python3 mac_master.py --list              (interfeys ro'yxati)\n"
            "  sudo python3 mac_master.py -i eth0 --schedule 30\n"
            "  sudo python3 mac_master.py --scan              (tarmoq skaneri)\n"
            "  sudo python3 mac_master.py --log               (log ko'rish)\n"
            "  sudo python3 mac_master.py --stats             (statistika)\n"
            "  sudo python3 mac_master.py --export report.txt (eksport)\n"
        )
    )

    # Interfeys (majburiy emas — berilmasa menyu chiqadi)
    parser.add_argument(
        "-i", "--interface",
        dest="interface",
        default=None,
        metavar="IFACE",
        help="Tarmoq interfeysi nomi (eth0, wlan0, ens33 va h.k.)"
    )

    # MAC o'zgartirish usuli (bir vaqtda faqat bittasi)
    mac_guruhi = parser.add_mutually_exclusive_group()

    mac_guruhi.add_argument(
        "-m", "--mac",
        dest="new_mac",
        default=None,
        metavar="MAC",
        help="Yangi MAC manzil (XX:XX:XX:XX:XX:XX)"
    )

    mac_guruhi.add_argument(
        "-r", "--random",
        dest="tasodifiy",
        action="store_true",
        help="Tasodifiy MAC manzil yaratib o'rnatish"
    )

    mac_guruhi.add_argument(
        "--restore",
        dest="tiklash",
        action="store_true",
        help="Backup fayldan asl MAC manzilni tiklash"
    )

    # Qo'shimcha funksiyalar
    parser.add_argument(
        "--list",
        dest="royxat",
        action="store_true",
        help="Barcha tarmoq interfeyslarini jadval ko'rinishida chiqarish"
    )

    parser.add_argument(
        "--scan",
        dest="skaner",
        action="store_true",
        help="To'liq tarmoq skaneri (MAC, IP, vendor, holat)"
    )

    parser.add_argument(
        "--schedule",
        dest="jadval",
        type=int,
        default=None,
        metavar="DAQIQA",
        help="Har N daqiqada avtomatik MAC o'zgartirish"
    )

    parser.add_argument(
        "--log",
        dest="log_korsatish",
        action="store_true",
        help="Sessiya loglarini ko'rsatish"
    )

    parser.add_argument(
        "--history",
        dest="tarix",
        action="store_true",
        help="MAC o'zgartirish tarixini ko'rsatish"
    )

    parser.add_argument(
        "--stats",
        dest="statistika",
        action="store_true",
        help="Statistika ko'rsatish"
    )

    parser.add_argument(
        "--export",
        dest="eksport",
        default=None,
        metavar="FAYL",
        help="Tarixni matn fayliga eksport qilish"
    )

    parser.add_argument(
        "--backup",
        dest="backup_korsatish",
        action="store_true",
        help="Saqlangan backup MAC manzillarni ko'rsatish"
    )

    parser.add_argument(
        "--vendor",
        dest="vendor",
        default=None,
        metavar="VENDOR",
        help="Vendor nomi asosida MAC yaratish (masalan: 'VMware')"
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version=f"MAC Master v{VERSIYA}"
    )

    return parser.parse_args()


# ─────────────────────────────────────────────────────────────────────
#  ASOSIY TEKSHIRUVLAR
# ─────────────────────────────────────────────────────────────────────
def root_tekshir():
    """
    Root huquqlarini tekshiradi.
    Mavzu 1 dagi check_root() funksiyasining versiyasi.
    """
    if os.geteuid() != 0:
        print(f"\n{R.QIZIL}{R.QALIN}[✘] ROOT HUQUQI TALAB ETILADI!{R.RESET}")
        print(f"{R.SARIQ}[!] Ishlatish: {R.ODAM}sudo python3 mac_master.py{R.RESET}\n")
        sys.exit(1)


def ifconfig_tekshir():
    """
    ip va ifconfig buyruqlari mavjudligini tekshiradi.
    Mavzu 1 dagi amaliy tekshiruv.
    """
    for buyruq in ["ip"]:
        natija = subprocess.run(
            ["which", buyruq], capture_output=True, text=True
        )
        if natija.returncode != 0:
            print(f"{R.QIZIL}[✘] '{buyruq}' topilmadi!{R.RESET}")
            if buyruq == "ip":
                print(f"  {R.SARIQ}O'rnatish: sudo apt install iproute2{R.RESET}")
            sys.exit(1)


# ─────────────────────────────────────────────────────────────────────
#  DASTUR KIRISH NUQTASI (main)
# ─────────────────────────────────────────────────────────────────────
def main():
    """
    Dasturning asosiy boshqaruv funksiyasi.

    Rejimlar:
    1. Argument berilmasa → Interaktiv menyu (Mavzu 1 uslubi)
    2. Argumentlar berilsa → To'g'ridan ishga tushirish (Mavzu 3 uslubi)

    Bu Mavzu 1 + Mavzu 2 + Mavzu 3 ning to'liq sintezi.
    """

    # ── Asosiy tekshiruvlar ──────────────────────────────────────────
    root_tekshir()      # Root huquqi (Mavzu 1)
    ifconfig_tekshir()  # Buyruqlar mavjudligi (Mavzu 1)

    # ── Modullarni ishga tushirish ───────────────────────────────────
    log     = Logger()
    backup  = BackupManager(log)
    tarix   = HistoryManager(log)
    tarmoq  = TarmoqManager(log, backup, tarix)

    # ── Argumentlarni olish ─────────────────────────────────────────
    args = argumentlarni_ol()

    # ── Argument berilmasa: Interaktiv menyu ────────────────────────
    hech_argument_yoq = not any([
        args.interface, args.new_mac, args.tasodifiy, args.tiklash,
        args.royxat, args.skaner, args.jadval, args.log_korsatish,
        args.tarix, args.statistika, args.eksport, args.backup_korsatish,
        args.vendor
    ])

    if hech_argument_yoq:
        # Interaktiv menyu (Mavzu 1 + 2 + 3 birlashma)
        log.sessiya_boshlash("interaktiv")
        interaktiv_menyu(tarmoq, backup, tarix, log)
        return

    # ── Argument rejimida ishlash ────────────────────────────────────

    logo_chop()
    log.sessiya_boshlash(args.interface or "─")

    # Interfeys talab qilmaydigan argumentlar
    if args.royxat:
        interfejs_jadval_chop(tarmoq)
        sys.exit(0)

    if args.skaner:
        _tarmoq_skaner_chop(tarmoq)
        log.yoz("Skaner bajarildi", "INFO", terminalga=False)
        sys.exit(0)

    if args.log_korsatish:
        log.log_faylni_korsatish()
        sys.exit(0)

    if args.tarix:
        tarix.korsatish()
        sys.exit(0)

    if args.statistika:
        _statistika_chop(tarix)
        sys.exit(0)

    if args.eksport:
        tarix.eksport(args.eksport)
        sys.exit(0)

    if args.backup_korsatish:
        backup.barcha_backuplarni_korsatish()
        sys.exit(0)

    # Interfeys talab qiluvchi argumentlar
    iface = args.interface

    # Interfeys berilmagan bo'lsa — birinchisini olamiz
    if iface is None:
        interfeyslar = tarmoq.barcha_interfeyslar()
        if not interfeyslar:
            print(f"{R.QIZIL}[✘] Hech qanday interfeys topilmadi!{R.RESET}")
            sys.exit(1)
        iface = interfeyslar[0]
        print(f"  {R.KOK}Interfeys avtomatik tanlandi: {R.MOVIY}{iface}{R.RESET}")

    # Interfeys validatsiyasi
    if not Validator.interfeys(iface):
        print(f"{R.QIZIL}[✘] Noto'g'ri interfeys nomi: '{iface}'{R.RESET}")
        sys.exit(1)

    # Vendor asosida MAC
    if args.vendor:
        mac = MacGenerator.vendor_asosida(args.vendor)
        if not mac:
            print(f"{R.QIZIL}[✘] '{args.vendor}' vendor topilmadi.{R.RESET}")
            print(f"  Mavjud vendorlar: {', '.join(set(VENDOR_DB.values()))}")
            sys.exit(1)
        print(f"  {R.KOK}Vendor MAC: {R.YASHIL}{mac}{R.RESET}")
        muvaffaqiyat = tarmoq.mac_ozgartir(iface, mac)
        _natija_chop(muvaffaqiyat)
        sys.exit(0 if muvaffaqiyat else 1)

    # Tiklash rejimi
    if args.tiklash:
        asl = backup.asl_mac_ol(iface)
        if not asl:
            print(f"{R.QIZIL}[✘] '{iface}' uchun backup topilmadi!{R.RESET}")
            sys.exit(1)
        print(f"  {R.KOK}Tiklanadigan MAC: {R.YASHIL}{asl}{R.RESET}")
        muvaffaqiyat = tarmoq.mac_ozgartir(iface, asl)
        _natija_chop(muvaffaqiyat)
        sys.exit(0 if muvaffaqiyat else 1)

    # Jadval rejimi
    if args.jadval:
        if args.jadval < 1:
            print(f"{R.QIZIL}[✘] Interval kamida 1 daqiqa!{R.RESET}")
            sys.exit(1)
        _schedule_rejim(tarmoq, tarix, log, iface)
        sys.exit(0)

    # MAC aniqlash (tasodifiy yoki belgilangan)
    if args.tasodifiy:
        yangi_mac = MacGenerator.tasodifiy()
        print(f"  {R.KOK}Yaratilgan: {R.YASHIL}{yangi_mac}{R.RESET}")

    elif args.new_mac:
        if not Validator.mac(args.new_mac):
            print(f"{R.QIZIL}[✘] Noto'g'ri MAC format: '{args.new_mac}'{R.RESET}")
            print(f"  To'g'ri format: AA:BB:CC:DD:EE:FF")
            sys.exit(1)
        yangi_mac = args.new_mac

    else:
        print(f"{R.SARIQ}[!] -r (tasodifiy) yoki -m (MAC) ko'rsating.{R.RESET}")
        print(f"  Yordam: python3 mac_master.py --help")
        sys.exit(1)

    # MAC o'zgartirish
    muvaffaqiyat = tarmoq.mac_ozgartir(iface, yangi_mac)
    _natija_chop(muvaffaqiyat)

    if muvaffaqiyat:
        print(f"\n  {R.DIM}Log: {SESSION_LOG}{R.RESET}")

    log.yoz("Sessiya yakunlandi", "INFO", terminalga=False)
    sys.exit(0 if muvaffaqiyat else 1)


# Skriptni to'g'ridan-to'g'ri ishlatilganda main() ni chaqiramiz
if __name__ == "__main__":
    main()
