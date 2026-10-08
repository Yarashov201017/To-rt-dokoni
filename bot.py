import os
import django

# ==== SOZLAMALAR ====
BOT_TOKEN = "8616701435:AAFCGZ4ev4avjI_CC8SYj7T95QMeRzAy8bo"

# Loyihangizning asosiy papkasi nomini shu yerga yozing
# (manage.py yonidagi, settings.py joylashgan papka nomi)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tort_shop.settings')
django.setup()
# =====================

import telebot
from telebot import types
from tort.models import tortchi, Buyurtma
from tort.telegram_utils import notify_admin, yangi_buyurtma_xabari

bot = telebot.TeleBot(BOT_TOKEN)

# Har bir foydalanuvchining joriy holatini xotirada saqlab turamiz
# (oddiy loyihalar uchun yetarli; katta bot uchun bazaga saqlash kerak bo'ladi)
foydalanuvchi_holati = {}


def holat_tozalash(chat_id):
    foydalanuvchi_holati.pop(chat_id, None)


@bot.message_handler(commands=['start'])
def start(message):
    chat_id = message.chat.id
    holat_tozalash(chat_id)
    bot.send_message(
        chat_id,
        "🍰 <b>Tort Dokoni</b>ga xush kelibsiz!\n\n"
        "Bu yerdan to'g'ridan-to'g'ri tort buyurtma qilishingiz mumkin.",
        parse_mode="HTML"
    )
    tortlar_royxati(chat_id)


def tortlar_royxati(chat_id):
    tortlar = tortchi.objects.all()
    if not tortlar:
        bot.send_message(chat_id, "Hozircha tortlar mavjud emas.")
        return

    markup = types.InlineKeyboardMarkup()
    for tort in tortlar:
        markup.add(types.InlineKeyboardButton(
            f"{tort.nomi} — {tort.narxi} so'm",
            callback_data=f"tort_{tort.id}"
        ))
    bot.send_message(chat_id, "🎂 Menyudan tort tanlang:", reply_markup=markup)


@bot.callback_query_handler(func=lambda call: call.data.startswith("tort_"))
def tort_tanlandi(call):
    chat_id = call.message.chat.id
    tort_id = int(call.data.split("_")[1])
    tort = tortchi.objects.get(id=tort_id)

    foydalanuvchi_holati[chat_id] = {
        "bosqich": "miqdor",
        "tort_id": tort_id,
    }

    bot.send_message(
        chat_id,
        f"🎂 <b>{tort.nomi}</b>\n"
        f"Narxi: {tort.narxi} so'm\n"
        f"{tort.kishi_soni} kishiga yetadi\n\n"
        f"Nechta buyurtma qilmoqchisiz? (raqam kiriting, masalan: 1)",
        parse_mode="HTML"
    )


@bot.message_handler(func=lambda m: foydalanuvchi_holati.get(m.chat.id, {}).get("bosqich") == "miqdor")
def miqdor_qabul_qilish(message):
    chat_id = message.chat.id
    try:
        miqdor = int(message.text.strip())
        if miqdor < 1 or miqdor > 20:
            raise ValueError
    except ValueError:
        bot.send_message(chat_id, "Iltimos, 1 dan 20 gacha bo'lgan raqam kiriting.")
        return

    foydalanuvchi_holati[chat_id]["miqdor"] = miqdor
    foydalanuvchi_holati[chat_id]["bosqich"] = "ism"
    bot.send_message(chat_id, "Ismingizni kiriting:")


@bot.message_handler(func=lambda m: foydalanuvchi_holati.get(m.chat.id, {}).get("bosqich") == "ism")
def ism_qabul_qilish(message):
    chat_id = message.chat.id
    foydalanuvchi_holati[chat_id]["ism"] = message.text.strip()
    foydalanuvchi_holati[chat_id]["bosqich"] = "familiya"
    bot.send_message(chat_id, "Familiyangizni kiriting:")


@bot.message_handler(func=lambda m: foydalanuvchi_holati.get(m.chat.id, {}).get("bosqich") == "familiya")
def familiya_qabul_qilish(message):
    chat_id = message.chat.id
    foydalanuvchi_holati[chat_id]["familiya"] = message.text.strip()
    foydalanuvchi_holati[chat_id]["bosqich"] = "telefon"

    markup = types.ReplyKeyboardMarkup(one_time_keyboard=True, resize_keyboard=True)
    markup.add(types.KeyboardButton("📞 Raqamni yuborish", request_contact=True))
    bot.send_message(
        chat_id,
        "Telefon raqamingizni kiriting (masalan: +998901234567)\n"
        "yoki pastdagi tugma orqali yuboring:",
        reply_markup=markup
    )


@bot.message_handler(content_types=['contact'],
                      func=lambda m: foydalanuvchi_holati.get(m.chat.id, {}).get("bosqich") == "telefon")
def telefon_kontakt_orqali(message):
    chat_id = message.chat.id
    foydalanuvchi_holati[chat_id]["telefon"] = message.contact.phone_number
    foydalanuvchi_holati[chat_id]["bosqich"] = "manzil"
    bot.send_message(chat_id, "Yetkazib berish manzilini kiriting:",
                      reply_markup=types.ReplyKeyboardRemove())


@bot.message_handler(func=lambda m: foydalanuvchi_holati.get(m.chat.id, {}).get("bosqich") == "telefon")
def telefon_qabul_qilish(message):
    chat_id = message.chat.id
    foydalanuvchi_holati[chat_id]["telefon"] = message.text.strip()
    foydalanuvchi_holati[chat_id]["bosqich"] = "manzil"
    bot.send_message(chat_id, "Yetkazib berish manzilini kiriting:",
                      reply_markup=types.ReplyKeyboardRemove())


@bot.message_handler(func=lambda m: foydalanuvchi_holati.get(m.chat.id, {}).get("bosqich") == "manzil")
def manzil_qabul_qilish(message):
    chat_id = message.chat.id
    d = foydalanuvchi_holati[chat_id]
    d["manzil"] = message.text.strip()
    d["bosqich"] = "tasdiqlash"

    tort = tortchi.objects.get(id=d["tort_id"])
    jami = tort.narxi * d["miqdor"]
    oldindan = jami / 2
    d["jami"] = jami
    d["oldindan"] = oldindan

    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("✅ Tasdiqlash", callback_data="tasdiqlash"),
        types.InlineKeyboardButton("❌ Bekor qilish", callback_data="bekor")
    )

    bot.send_message(
        chat_id,
        f"📋 <b>Buyurtmangizni tekshiring:</b>\n\n"
        f"🎂 Tort: {tort.nomi}\n"
        f"🔢 Miqdor: {d['miqdor']} ta\n"
        f"👤 Ism familiya: {d['ism']} {d['familiya']}\n"
        f"📞 Telefon: {d['telefon']}\n"
        f"📍 Manzil: {d['manzil']}\n\n"
        f"💰 Jami: {jami} so'm\n"
        f"💳 Hozir to'lanadigan (50%): {oldindan} so'm\n\n"
        f"Buyurtmani tasdiqlaysizmi?",
        parse_mode="HTML",
        reply_markup=markup
    )


@bot.callback_query_handler(func=lambda call: call.data in ("tasdiqlash", "bekor"))
def yakunlash(call):
    chat_id = call.message.chat.id
    d = foydalanuvchi_holati.get(chat_id)

    if call.data == "bekor" or not d:
        holat_tozalash(chat_id)
        bot.send_message(chat_id, "Buyurtma bekor qilindi. /start bilan qaytadan boshlashingiz mumkin.")
        return

    tort = tortchi.objects.get(id=d["tort_id"])

    yangi = Buyurtma.objects.create(
        tort=tort,
        ism=d["ism"],
        familiya=d["familiya"],
        telefon=d["telefon"],
        manzil=d["manzil"],
        miqdor=d["miqdor"],
        jami_narx=d["jami"],
        oldindan_tolov=d["oldindan"],
        holat="Bot orqali qabul qilindi",
    )

    notify_admin(yangi_buyurtma_xabari(yangi))

    bot.send_message(
        chat_id,
        f"✅ Buyurtmangiz qabul qilindi!\n\n"
        f"Buyurtma raqami: #{yangi.id}\n"
        f"Tez orada operatorlarimiz siz bilan bog'lanadi.\n\n"
        f"Yana buyurtma berish uchun /start bosing."
    )
    holat_tozalash(chat_id)


if __name__ == "__main__":
    print("Bot ishga tushdi...")
    bot.infinity_polling()