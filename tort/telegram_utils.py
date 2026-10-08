import requests

# BotFather'dan olingan tokenni shu yerga qo'ying
TELEGRAM_BOT_TOKEN = "8616701435:AAFCGZ4ev4avjI_CC8SYj7T95QMeRzAy8bo"

# @userinfobot orqali o'z Telegram chat_id'ingizni bilib oling
TELEGRAM_ADMIN_CHAT_ID = "6413123740"


def notify_admin(text: str):
    """Adminga Telegram orqali xabar yuboradi. Xatolik bo'lsa,
    sayt ishlashiga xalaqit bermasligi uchun jim o'tkazib yuboriladi."""
    if TELEGRAM_BOT_TOKEN == "BU_YERGA_TOKENINGIZNI_YOZING":
        # Token hali sozlanmagan bo'lsa, hech narsa qilmaymiz
        return

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        requests.post(url, data={
            "chat_id": TELEGRAM_ADMIN_CHAT_ID,
            "text": text,
            "parse_mode": "HTML"
        }, timeout=5)
    except requests.RequestException:
        pass


def yangi_buyurtma_xabari(buyurtma):
    """Buyurtma obyektidan chiroyli formatlangan xabar matni tuzadi."""
    return (
        f"🎂 <b>Yangi buyurtma!</b>\n\n"
        f"Tort: <b>{buyurtma.tort.nomi}</b>\n"
        f"Miqdor: {buyurtma.miqdor} ta\n"
        f"Mijoz: {buyurtma.ism} {buyurtma.familiya}\n"
        f"Telefon: {buyurtma.telefon}\n"
        f"Manzil: {buyurtma.manzil}\n\n"
        f"Jami: {buyurtma.jami_narx} so'm\n"
        f"Oldindan to'lov (50%): {buyurtma.oldindan_tolov} so'm\n"
        f"Holat: {buyurtma.holat}"
    )