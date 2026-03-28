═══════════════════════════════════════════════════════════════════════
   MAC MASTER — BIRLASHTRILGAN VOSITA (MAVZU 1 + 2 + 3)
   Amaliy Kiberxavfsizlik Darsligi — To'liq Qo'llanma
═══════════════════════════════════════════════════════════════════════

⚠  MUHIM OGOHLANTIRISH:
   Ushbu vosita FAQAT o'quv laboratoriyasida va yozma ruxsatnoma
   asosida ishlatilishi shart. Ruxsatsiz tarmoqlarda MAC spoofing
   qonuniy jihatdan taqiqlanadi va jinoiy javobgarlikka olib keladi.
═══════════════════════════════════════════════════════════════════════


1. MAVZULAR BIRLASHMA XARITASI
──────────────────────────────────────────────────────────────────────

  Mavzu 1: Terminal Asoslari va MAC Manzilni O'zgartirish
  ─────────────────────────────────────────────────────────
  Kod qismi        : class TarmoqManager.mac_ozgartir()
  Buyruqlar        : ip link set down/up, ip link set address
  O'rganiladi      : ifconfig, MAC tushunchasi, interfeys boshqaruvi
  Shell ekvivalenti: mac_master.py --list, --scan

  Mavzu 2: subprocess + Python Avtomatlashtirish
  ─────────────────────────────────────────────────────────
  Kod qismi        : Logger, BackupManager, MacGenerator
  Buyruqlar        : subprocess.run() ro'yxat formati (xavfsiz)
  O'rganiladi      : subprocess moduli, MAC yaratish, loglash
  Shell ekvivalenti: mac_master.py -i eth0 -r

  Mavzu 3: argparse, optparse, To'liq Avtomatlashtirish
  ─────────────────────────────────────────────────────────
  Kod qismi        : argumentlarni_ol(), HistoryManager, schedule
  Buyruqlar        : argparse (zamonaviy), optparse (ta'lim)
  O'rganiladi      : Argument tahlili, JSON backup, schedule
  Shell ekvivalenti: mac_master.py --schedule 30, --restore


2. LOYIHA PAPKALAR TUZILMASI
──────────────────────────────────────────────────────────────────────

  ~/pentesting-lab/
  └── mac-master/
      ├── mac_master.py          ← Asosiy birlashtrilgan tool
      ├── mac_lab_setup.sh       ← Muhit sozlash skripti
      ├── README.txt             ← Ushbu fayl
      ├── logs/
      │   ├── sessions.log       ← Barcha sessiya loglari
      │   ├── mac_backup.json    ← Asl MAC manzillar (JSON)
      │   └── mac_history.json   ← O'zgarishlar tarixi (JSON)
      └── reports/
          └── mac_report_*.txt   ← Eksport qilingan hisobotlar


3. ISHGA TUSHIRISH
──────────────────────────────────────────────────────────────────────

  O'rnatish:
    bash mac_lab_setup.sh

  Interaktiv menyu (Mavzu 1 uslubi):
    sudo python3 mac_master.py

  Tasodifiy MAC (Mavzu 2 uslubi):
    sudo python3 mac_master.py -i eth0 -r

  Qo'lda MAC (Mavzu 1 + 3 birlashma):
    sudo python3 mac_master.py -i eth0 -m AA:BB:CC:DD:EE:FF

  Asl MAC tiklash (Mavzu 3):
    sudo python3 mac_master.py -i eth0 --restore

  Interfeys ro'yxati (Mavzu 1 — ifconfig -a ekvivalenti):
    sudo python3 mac_master.py --list

  Tarmoq skaneri (Mavzu 1 — network_info.sh ekvivalenti):
    sudo python3 mac_master.py --scan

  Avtomatik aylanish (Mavzu 3 — schedule):
    sudo python3 mac_master.py -i eth0 --schedule 30

  Log ko'rish (Mavzu 2 — loglash):
    sudo python3 mac_master.py --log

  O'zgarishlar tarixi:
    sudo python3 mac_master.py --history

  Statistika:
    sudo python3 mac_master.py --stats

  Hisobot eksport:
    sudo python3 mac_master.py --export hisobot.txt

  Vendor asosida MAC (VMware, Cisco, Apple va h.k.):
    sudo python3 mac_master.py -i eth0 --vendor VMware

  Backup ko'rish:
    sudo python3 mac_master.py --backup


4. MENYU TARKIBI (Interaktiv rejim)
──────────────────────────────────────────────────────────────────────

  [1] Barcha interfeyslarni ko'rsatish    → Mavzu 1 (ifconfig -a)
  [2] Tasodifiy MAC almashtirish          → Mavzu 2 (generate_random_mac)
  [3] Qo'lda MAC kiritish                 → Mavzu 1 + validatsiya
  [4] Asl MAC manzilni tiklash            → Mavzu 3 (restore)
  [5] Tarmoq skaneri                      → Mavzu 1 (network_info.sh)
  [6] Avtomatik aylanish rejimi           → Mavzu 3 (schedule)
  [7] Vendor asosida MAC yaratish         → Qo'shimcha funksiya
  [8] O'zgarishlar tarixi                 → Mavzu 2 + 3 (history)
  [9] Session loglarni ko'rish            → Mavzu 2 (loglash)
  [B] Backup MAC manzillar                → Mavzu 3 (JSON backup)
  [E] Hisobot eksport qilish              → Mavzu 3 (eksport)
  [S] Statistika                          → Birlashtrilgan
  [0] Chiqish


5. UCHTA MAVZU QANDAY BIRLASHTIRILDI?
──────────────────────────────────────────────────────────────────────

  Muammo:
    Mavzu 1 — MAC ni qo'lda o'zgartirish (ifconfig buyruqlari)
    Mavzu 2 — subprocess bilan avtomatlashtirish
    Mavzu 3 — argparse/optparse, backup, schedule
    → Uchala mavzu bir xil maqsad: MAC o'zgartirish

  Yechim:
    Barcha funksiyalar alohida class larга ajratildi:
    ┌─────────────────────────────────────────────────────────┐
    │  Logger          → Mavzu 2 (write_log → ob'ekt)         │
    │  BackupManager   → Mavzu 3 (save/load backup → ob'ekt)  │
    │  HistoryManager  → Mavzu 2+3 (yangi funksiya)           │
    │  Validator       → Mavzu 2+3 (birlashtirilgan)          │
    │  TarmoqManager   → Mavzu 1+2 (asosiy logika)            │
    │  MacGenerator    → Mavzu 2 (kengaytirilgan)             │
    └─────────────────────────────────────────────────────────┘

  Natija:
    Bitta skript → barcha 3 mavzu funksiyasi + qo'shimcha tools


6. MUHIM TEXNIK TAFSILOTLAR
──────────────────────────────────────────────────────────────────────

  MAC Format:     XX:XX:XX:XX:XX:XX (hex, 6 oktet)
  Unicast MAC:    Birinchi oktetning LSB = 0 (juft son)
  Globally unique: Birinchi oktetning 2-biti = 0
  OUI (vendor):   Birinchi 3 oktet (00:1A:2B)
  Subnet:         MAC faqat lokal tarmoq segmentida ko'rinadi

  subprocess xavfsizlik qoidasi:
    ❌ subprocess.call("ifconfig " + iface, shell=True)   ← XAVFLI
    ✓  subprocess.run(["ifconfig", iface, "down"])        ← XAVFSIZ

  Python 2 → Python 3 farqi:
    raw_input()  →  input()
    print "matn" →  print("matn")
    optparse     →  argparse (tavsiya)


7. KENG TARQALGAN XATOLAR
──────────────────────────────────────────────────────────────────────

  Xato                          │ Sababi           │ Yechim
  ──────────────────────────────┼──────────────────┼────────────────────
  PermissionError               │ Root huquqi yo'q │ sudo bilan ishlatish
  No such device                │ Noto'g'ri iface  │ --list bilan tekshirish
  Invalid argument              │ MAC format xato  │ AA:BB:CC:DD:EE:FF
  ModuleNotFoundError           │ Python import    │ python3 ishlatish
  RTNETLINK: Operation not perm │ VM adapter       │ VM settings tekshirish
  ip: command not found         │ iproute2 yo'q    │ apt install iproute2


8. TERMINAL OYNALARI REJASI
──────────────────────────────────────────────────────────────────────

  ┌──────────────────────────┬──────────────────────────┐
  │   TERMINAL 1             │   TERMINAL 2             │
  │   (Asosiy boshqaruv)     │   (Monitoring)           │
  │                          │                          │
  │   mac_master.py          │   watch -n1 ip link show │
  │   Barcha funksiyalar     │   tail -f sessions.log   │
  └──────────────────────────┴──────────────────────────┘

  Terminal 1 buyruqlari:
    sudo python3 mac_master.py
    sudo python3 mac_master.py -i eth0 -r

  Terminal 2 monitoring:
    watch -n 1 "ip link show | grep 'link/ether'"
    tail -f ~/pentesting-lab/mac-master/logs/sessions.log


9. XAVFSIZLIK QOIDALARI
──────────────────────────────────────────────────────────────────────

  ✅ RUXSAT ETILGAN:
     - O'z virtual mashinangizda test qilish
     - Izolyatsiya qilingan lab tarmog'ida sinash
     - Yozma ruxsatnoma bilan korporativ audit
     - Bug Bounty dasturlari doirasida test

  ❌ TAQIQLANGAN:
     - Ruxsatsiz tarmoqlarda MAC spoofing
     - Ommaviy Wi-Fi cheklovlarini aylanib o'tish
     - Boshqa qurilma MACini klonlash
     - Qonuniy bloklangan resurslarga kirish

═══════════════════════════════════════════════════════════════════════
  Amaliy Kiberxavfsizlik Darsligi — Bilim + Mas'uliyat = Professional
═══════════════════════════════════════════════════════════════════════
