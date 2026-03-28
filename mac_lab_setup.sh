#!/bin/bash
# ═══════════════════════════════════════════════════════════════════
#  mac_lab_setup.sh — MAC Master Laboratoriya Muhitini Sozlash
#  Mavzu 1, 2, 3 uchun zarur papkalar va fayllarni yaratadi
# ═══════════════════════════════════════════════════════════════════
# Ishlatish: bash mac_lab_setup.sh
# ═══════════════════════════════════════════════════════════════════

# Ranglar
YASHIL="\033[92m"
QIZIL="\033[91m"
SARIQ="\033[93m"
MOVIY="\033[96m"
RESET="\033[0m"
QALIN="\033[1m"

# ── Sarlavha ───────────────────────────────────────────────────────
clear
echo -e "${MOVIY}${QALIN}"
echo "╔══════════════════════════════════════════════════════╗"
echo "║      MAC MASTER — Laboratoriya Sozlash Skripti      ║"
echo "║      Mavzu 1 + 2 + 3 muhiti tayyorlanmoqda...       ║"
echo "╚══════════════════════════════════════════════════════╝"
echo -e "${RESET}"
sleep 0.5

# ── Papkalar yaratish ──────────────────────────────────────────────
echo -e "${SARIQ}[1/6] Loyiha papkalari yaratilmoqda...${RESET}"

mkdir -p ~/pentesting-lab/mac-master/logs
mkdir -p ~/pentesting-lab/mac-master/reports
mkdir -p ~/pentesting-lab/mac-master/backups

echo -e "      ${YASHIL}✓ ~/pentesting-lab/mac-master/${RESET}"
echo -e "      ${YASHIL}✓ ~/pentesting-lab/mac-master/logs/${RESET}"
echo -e "      ${YASHIL}✓ ~/pentesting-lab/mac-master/reports/${RESET}"
echo -e "      ${YASHIL}✓ ~/pentesting-lab/mac-master/backups/${RESET}"
sleep 0.3

# ── Tizim talablarini tekshirish ───────────────────────────────────
echo -e "\n${SARIQ}[2/6] Tizim talablari tekshirilmoqda...${RESET}"

# Python 3 tekshiruvi
if command -v python3 &>/dev/null; then
    PY_VER=$(python3 --version 2>&1)
    echo -e "      ${YASHIL}✓ $PY_VER${RESET}"
else
    echo -e "      ${QIZIL}✗ Python 3 topilmadi!${RESET}"
    echo -e "        O'rnatish: sudo apt install python3"
fi

# ip buyrug'i tekshiruvi (iproute2)
if command -v ip &>/dev/null; then
    echo -e "      ${YASHIL}✓ iproute2 (ip buyrug'i) mavjud${RESET}"
else
    echo -e "      ${QIZIL}✗ iproute2 topilmadi!${RESET}"
    echo -e "        O'rnatish: sudo apt install iproute2"
fi

# ifconfig tekshiruvi (net-tools — Mavzu 1 uchun)
if command -v ifconfig &>/dev/null; then
    echo -e "      ${YASHIL}✓ net-tools (ifconfig) mavjud${RESET}"
else
    echo -e "      ${SARIQ}! net-tools (ifconfig) topilmadi${RESET}"
    echo -e "        O'rnatish: sudo apt install net-tools -y"
fi

# macchanger tekshiruvi (Mavzu 1 uchun)
if command -v macchanger &>/dev/null; then
    echo -e "      ${YASHIL}✓ macchanger mavjud${RESET}"
else
    echo -e "      ${SARIQ}! macchanger topilmadi (ixtiyoriy)${RESET}"
    echo -e "        O'rnatish: sudo apt install macchanger -y"
fi

sleep 0.3

# ── Fayllarni ko'chirish ───────────────────────────────────────────
echo -e "\n${SARIQ}[3/6] Asosiy skript ko'chirilmoqda...${RESET}"

MANBAA_DIR="$(dirname "$(realpath "$0")")"

if [ -f "$MANBAA_DIR/mac_master.py" ]; then
    cp "$MANBAA_DIR/mac_master.py" ~/pentesting-lab/mac-master/
    echo -e "      ${YASHIL}✓ mac_master.py ko'chirildi${RESET}"
else
    echo -e "      ${SARIQ}! mac_master.py topilmadi — qo'lda ko'chiring${RESET}"
fi
sleep 0.3

# ── Ijro huquqlari ─────────────────────────────────────────────────
echo -e "\n${SARIQ}[4/6] Ijro huquqlari o'rnatilmoqda...${RESET}"

chmod +x ~/pentesting-lab/mac-master/mac_master.py 2>/dev/null
echo -e "      ${YASHIL}✓ mac_master.py → executable${RESET}"
sleep 0.3

# ── Mavjud interfeyslarni ko'rsatish ──────────────────────────────
echo -e "\n${SARIQ}[5/6] Tizim tarmoq interfeyslar:${RESET}"

ip link show | grep -E "^[0-9]+:" | while read -r satr; do
    nom=$(echo "$satr" | awk -F': ' '{print $2}' | tr -d '@')
    if [ "$nom" != "lo" ]; then
        mac=$(ip link show "$nom" 2>/dev/null | grep "link/ether" | awk '{print $2}')
        echo -e "      ${MOVIY}▶ $nom${RESET} — ${YASHIL}${mac:-MAC aniqlanmadi}${RESET}"
    fi
done
sleep 0.3

# ── Yakuniy xabar ──────────────────────────────────────────────────
echo -e "\n${SARIQ}[6/6] Sozlash yakunlanmoqda...${RESET}"

# PATH ga qo'shish (ixtiyoriy)
ALIAS_STR='alias mac-master="sudo python3 ~/pentesting-lab/mac-master/mac_master.py"'
if ! grep -q "mac-master" ~/.bashrc 2>/dev/null; then
    echo "$ALIAS_STR" >> ~/.bashrc
    echo -e "      ${YASHIL}✓ .bashrc ga alias qo'shildi: mac-master${RESET}"
else
    echo -e "      ${YASHIL}✓ Alias allaqachon mavjud: mac-master${RESET}"
fi

echo -e "\n${MOVIY}${QALIN}"
echo "╔══════════════════════════════════════════════════════╗"
echo "║            SOZLASH MUVAFFAQIYATLI YAKUNLANDI!       ║"
echo "╠══════════════════════════════════════════════════════╣"
echo -e "║  ${YASHIL}Ishlatish usullari:${MOVIY}                               ║"
echo -e "║  ${RESET}  sudo python3 ~/pentesting-lab/mac-master/mac_master.py  ${MOVIY}║"
echo -e "║  ${RESET}  source ~/.bashrc && mac-master              ${MOVIY}║"
echo "╠══════════════════════════════════════════════════════╣"
echo -e "║  ${QIZIL}⚠ Faqat o'quv laboratoriyasida ishlating! ⚠  ${MOVIY}║"
echo "╚══════════════════════════════════════════════════════╝"
echo -e "${RESET}"
