import os
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

# Безпечне отримання налаштувань із сервера
BOT_TOKEN = os.environ.get("BOT_TOKEN")
WEBAPP_URL = os.environ.get("WEBAPP_URL")
RENDER_URL = os.environ.get("RENDER_EXTERNAL_URL")
PORT = int(os.environ.get("PORT", 10000))

QUESTIONS = [
    "Який тип масажу мені підходить?",
    "Скільки триває сеанс?",
    "Як часто варто робити масаж?",
    "Чи можна приходити на масаж при болю/синцях/травмах?",
    "Чим відрізняється класичний масаж від спортивного чи лікувального?",
    "Чи можна мені масаж при… (вагітності, гіпертонії, варикозі, грижах, онкології тощо)?",
    "Чи масаж допоможе при болях у спині/шиї/голові?",
    "Чи можуть бути побічні ефекти після масажу?",
    "Чому після масажу болить тіло? Це нормально?",
    "Чи можна поєднувати масаж з фізичними вправами або лікуванням?",
    "Чи потрібно якось готуватись до масажу?",
    "Чи треба голитися перед масажем?",
    "Що вдягати на масаж?",
    "Чи можна їсти перед масажем?",
    "Чи потрібно приймати душ до/після сеансу?",
    "Чи потрібно повністю роздягатись?",
    "Чи будуть інтимні зони прикриті?",
    "Що робити, якщо мені незручно або щось болить під час масажу?",
    "Чи можна говорити під час масажу?",
    "Чи можна заснути під час масажу?",
    "Скільки коштує сеанс?",
    "Чи є абонементи чи знижки?",
    "Чи потрібно записуватись заздалегідь?",
    "Чи можна скасувати або перенести запис?",
    "Чи виїжджаєте на дім?",
]

ANSWERS = [
    "Тип масажу залежить від вашого стану здоров’я та мети...",
    "Зазвичай від 30 хвилин до 1,5 години...",
    "Для профілактики — раз на 1–2 тижні для найшвидшого результату 1 - 2 дні...",
    "При гострому болю чи свіжих травмах масаж протипоказаний...",
    "Класичний — для тонусу, спортивний — для м’язів, лікувальний — для полегшення стану...",
    "Ні...",
    "Так, часто допомагає, але причину має визначити лікар...",
    "Можлива легка втома чи чутливість м’язів — це нормально...",
    "Так, це реакція м’язів, біль минає за 1–2 дні...",
    "Так, масаж добре поєднується з вправами та лікуванням...",
    "Спеціальної підготовки не потрібно...",
    "Ні, голитися не обов’язково...",
    "Зручний одяг, який легко зняти...",
    "Бажано не їсти щільно за 1–2 години...",
    "Рекомендується прийняти душ перед масажем...",
    "Ні, знімаєте лише одяг який скаже майстер. Виглядає це так: клієнт роздягається в кабінеті та вкривається підготовленим рушником, коли він готовий, то про це повідомляє майстру. І лише тоді масажист заходить і розпочинає масаж...",
    "Так, інтимні зони завжди прикриті...",
    "Скажіть майстру — він змінить техніку...",
    "Так, якщо вам комфортно...",
    "Так, це нормально...",
    "Ціна залежить від виду масажу та тривалості...",
    "Так, часто є абонементи та знижки...",
    "Так, краще домовитись заздалегідь...",
    "Так, але обов'язково попередити майстра...",
    "Ні...",
]


def get_main_keyboard() -> InlineKeyboardMarkup:
    buttons = []
    if WEBAPP_URL:
        buttons.append(
            [InlineKeyboardButton("💆‍♀️ Каталог процедур", web_app=WebAppInfo(url=WEBAPP_URL))]
        )
    buttons.append([InlineKeyboardButton("📋 Часті питання (FAQ)", callback_data="show_questions")])
    return InlineKeyboardMarkup(buttons)


async def start(update: Update, _: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Вітаю! Оберіть потрібний розділ нижче:",
        reply_markup=get_main_keyboard(),
    )


async def button(update: Update, _: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    if query.data == "show_questions":
        question_list = "\n".join([f"{i + 1}. {q}" for i, q in enumerate(QUESTIONS)])
        back_kb = InlineKeyboardMarkup(
            [[InlineKeyboardButton("⬅️ Назад у меню", callback_data="back_home")]]
        )
        await query.edit_message_text(
            text=(
                "Ось список питань:\n\n"
                f"{question_list}\n\n"
                "Напишіть **номер питання** у чаті (від 1 до 25), щоб отримати відповідь."
            ),
            reply_markup=back_kb,
            parse_mode="Markdown",
        )
    elif query.data == "back_home":
        await query.edit_message_text(
            text="Вітаю! Оберіть потрібний розділ нижче:",
            reply_markup=get_main_keyboard(),
        )
    elif query.data.isdigit():
        num = int(query.data)
        if 1 <= num <= len(ANSWERS):
            await query.edit_message_text(text=f"{QUESTIONS[num - 1]}\n\n{ANSWERS[num - 1]}")


async def handle_message(update: Update, _: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return

    text = update.message.text.strip()
    if text.isdigit():
        num = int(text)
        if 1 <= num <= len(ANSWERS):
            back_kb = InlineKeyboardMarkup(
                [
                    [InlineKeyboardButton("📋 Усі питання", callback_data="show_questions")],
                    [InlineKeyboardButton("⬅️ Головне меню", callback_data="back_home")],
                ]
            )
            await update.message.reply_text(
                f"❓ {QUESTIONS[num - 1]}\n\n💬 {ANSWERS[num - 1]}",
                reply_markup=back_kb,
            )
        else:
            await update.message.reply_text("Немає питання з таким номером. Введіть число від 1 до 25.")
    else:
        await update.message.reply_text(
            "Оберіть дію з меню або введіть номер питання (1–25):",
            reply_markup=get_main_keyboard(),
        )


def main() -> None:
    if not BOT_TOKEN:
        raise ValueError("Не задано BOT_TOKEN у змінних оточення!")

    # Створюємо цикл подій для сумісності з Python 3.14 на Render
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(CallbackQueryHandler(button))

    if RENDER_URL:
        application.run_webhook(
            listen="0.0.0.0",
            port=PORT,
            url_path=BOT_TOKEN,
            webhook_url=f"{RENDER_URL}/{BOT_TOKEN}",
        )
    else:
        application.run_polling()


if __name__ == "__main__":
    main()
