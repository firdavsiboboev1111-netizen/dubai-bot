import logging
import re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, CallbackQueryHandler, ChatJoinRequestHandler, filters

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = "8777927061:AAG7DqO6DNHwxrtEdoCFScthZsje5_2MB9o"
ADMIN_ID = 966306831
AED_TO_TJS = 2.65

LANG_TEXTS = {
   "ru": {
       "welcome": (
           "Добро пожаловать! 👋\n\n"
           "⚠️ **ВАЖНОЕ ПРЕДУПРЕЖДЕНИЕ:**\n"
           "Телефоны, планшеты, парфюмерия, жидкое мыло, стиральные порошки и любые товары, содержащие жидкости — **ЗАПРЕЩЕНЫ к авиадоставке**.\n"
           "Эти товары доступны **ТОЛЬКО для наземной доставки**.\n\n"
           "Мы поможем вам заказать товар прямо из маркетплейсов Дубая (Amazon и Noon).\n\n"
           "🌐 **Официальные сайты:**\n"
           "• [Amazon ОАЭ](https://www.amazon.ae)\n"
           "• [Noon ОАЭ](https://www.noon.com/uae-en)\n\n"
           "Как сделать заказ:\n"
           "Отправьте **название товара, ссылку и цену в AED** одним сообщением."
       ),
       "ask_details": "Укажите, пожалуйста, количество, город (Душанбе или Худжанд) и ваш номер телефона (например: 2 шт, Худжанд, +992921234567):",
       "calc_result_air": (
           "📦 **Расчёт стоимости:**\n\n"
           "Товар: {item_name}\n"
           "Количество: {quantity} шт.\n"
           "Цена за 1 шт: {unit_price_aed} AED\n"
           "Общая цена товара: {item_price_aed_total} AED\n"
           "Доставка до склада в Дубае: +11 AED\n"
           "Услуга бота: {service_fee_tjs} TJS\n"
           "Итого за товар и услуги: {total_tjs} TJS\n\n"
           "✈️ **Авиадоставка:** 6.5$ за 1 кг (4-6 дней) — оплачивается отдельно при получении в Таджикистане."
       ),
       "calc_result_ground": (
           "📦 **Расчёт стоимости:**\n\n"
           "Товар: {item_name}\n"
           "Количество: {quantity} шт.\n"
           "Цена за 1 шт: {unit_price_aed} AED\n"
           "Общая цена товара: {item_price_aed_total} AED\n"
           "Доставка до склада в Дубае: +11 AED\n"
           "Услуга бота: {service_fee_tjs} TJS\n"
           "Итого за товар и услуги: {total_tjs} TJS\n\n"
           "🚛 **Наземная доставка:** 310$ за 1 куб. м (30-35 дней) — оплачивается при получении."
       ),
       "btn_pay": "Оплатить",
       "btn_cancel": "Отменить",
       "btn_support": "Служба поддержки",
       "support_text": "По всем вопросам и для связи с поддержкой пишите менеджеру: @Fed_112",
       "payment_info": (
           "Реквизиты для оплаты:\n\n"
           "Банк: Dushanbe City\n"
           "Номер карты: 5058270376037494\n"
           "Получатель: Бобоев Фирдавс\n\n"
           "Сумма к оплате: {total_tjs} TJS\n\n"
           "После оплаты отправьте сюда скриншот чека."
       ),
       "error_price": "Не удалось распознать цену. Пожалуйста, отправьте название, ссылку и цену (например: Название 96 AED).",
       "cancelled": "Заказ отменен."
   },
   "tj": {
       "welcome": (
           "Хуш омадед! 👋\n\n"
           "⚠️ **ОГОҲИИ МУҲИМ:**\n"
           "Телефонҳо, планшетҳо, атриёт, собуни моеъ, порошок ва ҳама гуна молҳои моеъ — **барои интиқоли ҳавоӣ МАЪЛУМ НЕСТАНД (манъ аст)**.\n"
           "Ин молҳо **ТАНҲО бо интиқоли заминӣ** дастрас мебошанд.\n\n"
           "Мо ба шумо кӯмак мекунем, ки молҳоро мустақиман аз маркетплейсҳои Дубай (Amazon ва Noon) фармоиш диҳед.\n\n"
           "🌐 **Сомонаҳои расмӣ:**\n"
           "• [Amazon ААЭ](https://www.amazon.ae)\n"
           "• [Noon ААЭ](https://www.noon.com/uae-en)\n\n"
           "Чӣ тавр фармоиш диҳед:\n"
           "**Номи мол, истинод ва нархро бо дирҳам (AED)** дар як паём фиристед."
       ),
       "ask_details": "Лутфан миқдор, шаҳр (Душанбе ё Хуҷанд) ва рақами телефонатонро нависед (мисол: 2 дона, Хуҷанд, +992921234567):",
       "calc_result_air": (
           "📦 **Ҳисоби арзиш:**\n\n"
           "Мол: {item_name}\n"
           "Миқдор: {quantity} адад\n"
           "Нархи 1 адад: {unit_price_aed} AED\n"
           "Нархи умумии мол: {item_price_aed_total} AED\n"
           "Интиқол то анбори Дубай: +11 AED\n"
           "Хизмати бот: {service_fee_tjs} TJS\n"
           "Ҷамъ барои мол ва хизматрасонӣ: {total_tjs} TJS\n\n"
           "✈️ **Интиқоли ҳавоӣ:** 6.5$ барои 1 кг (4-6 рӯз) — ҳангоми қабул дар Тоҷикистон пардохта мешавад."
       ),
       "calc_result_ground": (
           "📦 **Ҳисоби арзиш:**\n\n"
           "Мол: {item_name}\n"
           "Миқдор: {quantity} адад\n"
           "Нархи 1 адад: {unit_price_aed} AED\n"
           "Нархи умумии мол: {item_price_aed_total} AED\n"
           "Интиқол то анбори Дубай: +11 AED\n"
           "Хизмати бот: {service_fee_tjs} TJS\n"
           "Ҷамъ барои мол ва хизматрасонӣ: {total_tjs} TJS\n\n"
           "🚛 **Интиқоли заминӣ:** 310$ барои 1 куб. м (30-35 рӯз) — ҳангоми қабул пардохта мешавад."
       ),
       "btn_pay": "Пардохт кардан",
       "btn_cancel": "Бекор кардан",
       "btn_support": "Хадамоти дастгирӣ",
       "support_text": "Барои тамос ва саволҳо ба менеҷер нависед: @Fed_112",
       "payment_info": (
           "Реквизитҳо барои пардохт:\n\n"
           "Бонк: Dushanbe City\n"
           "Рақами карта: 5058270376037494\n"
           "Гиранда: Бобоев Фирдавс\n\n"
           "Маблағи пардохт: {total_tjs} TJS\n\n"
           "Пас аз пардохт скриншоти чекро ба ин ҷо фиристед."
       ),
       "error_price": "Нарх ёфт нашуд. Лутфан ном, истинод ва нархро фиристед.",
       "cancelled": "Фармоиш бекор карда шуд."
   }
}

def get_sites_keyboard():
   return InlineKeyboardMarkup([
       [InlineKeyboardButton("🔗 Amazon UAE", url="https://www.amazon.ae"),
        InlineKeyboardButton("🔗 Noon UAE", url="https://www.noon.com/uae-en")]
   ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
   reply_markup = ReplyKeyboardMarkup(
       [[KeyboardButton("🇷🇺 Русский"), KeyboardButton("🇹🇯 Тоҷикӣ")]],
       resize_keyboard=True
   )
   await update.message.reply_text(
       "Пожалуйста, выберите язык / Лутфан забонро интихоб кунед:",
       reply_markup=reply_markup
   )

async def approve_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
   """Автоматически одобряет заявку и пишет приветствие в саму группу"""
   request = update.chat_join_request
   user_id = request.from_user.id
   chat_id = request.chat.id
   user_name = request.from_user.first_name
   
   try:
       await context.bot.approve_chat_join_request(
           chat_id=chat_id,
           user_id=user_id
       )
   except Exception as e:
       logger.error(f"Не удалось одобрить заявку: {e}")

   welcome_text = (
       f"👋 Хуш омадед, [{user_name}](tg://user?id={user_id})! / Добро пожаловать!\n\n"
       "🇷🇺 Если хотите заказать товар из Дубая с маркетплейсов **Amazon** и **Noon**, нажимайте на ссылку ниже, и наш бот ответит вам:\n"
       "👉 **@tj_shop_express_bot**\n\n"
       "🇹🇯 Агар хоҳед, ки молу маҳсулотро аз Дубай аз маркетплейсҳои **Amazon** ва **Noon** фармоиш диҳед, ба боти мо гузаред:\n"
       "👉 **@tj_shop_express_bot**"
   )
   
   try:
       await context.bot.send_message(
           chat_id=chat_id,
           text=welcome_text,
           parse_mode="Markdown"
       )
   except Exception as e:
       logger.error(f"Не удалось отправить сообщение в группу: {e}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
   text = update.message.text or update.message.caption or ""
   user = update.effective_user
   user_id = user.id
   
   lang = context.user_data.get('lang', 'ru')
   texts = LANG_TEXTS[lang]

   if text == "🇷🇺 Русский":
       context.user_data['lang'] = 'ru'
       reply_markup = ReplyKeyboardMarkup(
           [[KeyboardButton("🇷🇺 Русский"), KeyboardButton("🇹🇯 Тоҷикӣ")],
            [KeyboardButton("🆘 Служба поддержки")]],
           resize_keyboard=True
       )
       await update.message.reply_text(LANG_TEXTS['ru']['welcome'], reply_markup=get_sites_keyboard(), parse_mode="Markdown")
       await update.message.reply_text("Главное меню:", reply_markup=reply_markup)
       return
   elif text == "🇹🇯 Тоҷикӣ":
       context.user_data['lang'] = 'tj'
       reply_markup = ReplyKeyboardMarkup(
           [[KeyboardButton("🇷🇺 Русский"), KeyboardButton("🇹🇯 Тоҷикӣ")],
            [KeyboardButton("🆘 Хадамоти дастгирӣ")]],
           resize_keyboard=True
       )
       await update.message.reply_text(LANG_TEXTS['tj']['welcome'], reply_markup=get_sites_keyboard(), parse_mode="Markdown")
       await update.message.reply_text("Менюи асосӣ:", reply_markup=reply_markup)
       return

   if text in ["🆘 Служба поддержки", "🆘 Хадамоти дастгирӣ"]:
       await update.message.reply_text(texts["support_text"])
       return

   current_step = context.user_data.get('step')

   if (update.message.photo or update.message.document) and current_step == 'ready_to_pay':
       order = context.user_data.get('pending_order', {})
       
       item_name = order.get('item_name', 'Не указано')
       link_text = order.get('link_text', 'Не указано')
       unit_price = order.get('unit_price_aed', 0)
       quantity = order.get('quantity', 1)
       total_tjs = order.get('total_tjs', 0)
       service_fee = order.get('service_fee_tjs', 0)
       user_details = order.get('user_details', 'Не указано')
       delivery_type = "✈️ Авиа" if order.get('delivery_type') == 'air' else "🚛 Наземная"

       await update.message.reply_text("Ваш чек проверяет наш менеджер и в ближайший минут напишет вам")

       if ADMIN_ID:
           await update.message.forward(chat_id=ADMIN_ID)

           manager_report = (
               f"🚨 **Новый заказ! Получен чек об оплате.**\n\n"
               f"👤 **Клиент (Ник):** @{user.username or user.first_name} (ID: `{user_id}`)\n"
               f"📋 **Данные клиента:**\n{user_details}\n\n"
               f"📦 **Товар:** {item_name}\n"
               f"🔗 **Ссылка:** {link_text}\n"
               f"🔢 **Количество:** {quantity} шт.\n"
               f"💵 **Цена товара:** {unit_price * quantity} AED\n"
               f"⚙️ **Услуга бота:** {service_fee} TJS\n"
               f"💰 **Итого к оплате:** {total_tjs} TJS\n"
               f"🚚 **Тип доставки:** {delivery_type}\n\n"
               f"👉 *Проверьте оплату и свяжитесь с клиентом.*"
           )
           await context.bot.send_message(chat_id=ADMIN_ID, text=manager_report, parse_mode="Markdown")

       context.user_data.clear()
       return

   if current_step == 'waiting_details':
       user_details = text
       order = context.user_data.get('pending_order', {})
       unit_price_aed = order.get('unit_price_aed', 0)
       is_restricted = order.get('is_restricted', False)

       qty_match = re.search(r'(\d+)\s*(?:шт|штук|адад|дона|pcs)?', text, re.IGNORECASE)
       quantity = int(qty_match.group(1)) if qty_match else 1
       if quantity < 1:
           quantity = 1

       delivery_type = "ground" if is_restricted else "air"

       item_price_aed_total = unit_price_aed * quantity
       total_aed = item_price_aed_total + 11.0  
       item_price_tjs = total_aed * AED_TO_TJS

       if item_price_tjs <= 500:
           service_fee_tjs = 50.0
       else:
           service_fee_tjs = item_price_tjs * 0.10

       total_tjs = round(item_price_tjs + service_fee_tjs, 2)
       service_fee_tjs = round(service_fee_tjs, 2)

       order['total_tjs'] = total_tjs
       order['quantity'] = quantity
       order['item_price_aed_total'] = item_price_aed_total
       order['service_fee_tjs'] = service_fee_tjs
       order['delivery_type'] = delivery_type
       order['user_details'] = user_details

       calc_template = texts["calc_result_air"] if delivery_type == "air" else texts["calc_result_ground"]

       response_text = calc_template.format(
           item_name=order.get('item_name', 'Товар'),
           quantity=quantity,
           unit_price_aed=unit_price_aed,
           item_price_aed_total=item_price_aed_total,
           service_fee_tjs=service_fee_tjs,
           total_tjs=total_tjs
       )

       keyboard = [[InlineKeyboardButton(texts["btn_pay"], callback_data="proceed_pay"),
                    InlineKeyboardButton(texts["btn_cancel"], callback_data="cancel_order")]]
       reply_markup = InlineKeyboardMarkup(keyboard)

       await update.message.reply_text(response_text, reply_markup=reply_markup, parse_mode="Markdown")
       context.user_data['step'] = 'ready_to_pay'
       return

   price_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:AED|дирхам)?$', text, re.IGNORECASE)
   if not price_match:
       price_match = re.search(r'(\d+(?:\.\d+)?)', text)

   is_link = "http" in text.lower() or "www." in text.lower() or "amzn" in text.lower() or "noon" in text.lower()

   if price_match and is_link:
       try:
           unit_price_aed = float(price_match.group(1))
       except ValueError:
           await update.message.reply_text(texts["error_price"])
           return

       lower_text = text.lower()
       
       restricted_keywords = [
           'perfume', 'parfum', 'eau de', 'toilette', 'spray', 'духи', 'парфюмер', 'туалетная', 'парфюм',
           'fragrance', 'cologne', 'aroma', 'mist', 'body mist', 'deodorant', 'antiperspirant', 'дезодорант',
           'edp', 'edt', 'rasasi', 'calvin klein', 'beauty', 'bodyspray', 'bodymist',
           'oil', 'soap', 'detergent', 'powder', 'liquid', 'dishwashing', 'capsules', 'gel', 'shampoo',
           'масло', 'мыло', 'порошок', 'жидкост', 'моющее', 'fairy', 'гель', 'шампунь', 'гели', 'стиральный',
           'laundry', 'fabric softener', 'conditioner', 'ополаскиватель', 'кондиционер', 'cleaning', 'очиститель',
           'lotion', 'cream', 'moisturizer', 'лосьон', 'крем', 'сыворотка', 'serum', 'toner', 'тоник',
           'phone', 'mobile', 'smartphone', 'tablet', 'ipad', 'телефон', 'смартфон', 'планшет', 'iphone',
           'samsung', 'redmi', 'xiaomi', 'oppo', 'vivo', 'realme', 'oneplus', 'huawei', 'honor'
       ]
       
       is_restricted = any(w in lower_text for w in restricted_keywords)

       context.user_data['pending_order'] = {
           'item_name': text[:50] + "..." if len(text) > 50 else text,
           'link_text': text,
           'unit_price_aed': unit_price_aed,
           'is_restricted': is_restricted
       }

       await update.message.reply_text(texts["ask_details"])
       context.user_data['step'] = 'waiting_details'
       return

   if is_link:
       await update.message.reply_text(
           "Пожалуйста, отправьте **название товара, ссылку вместе с ценой в AED** в одном сообщении."
       )
       return

   await update.message.reply_text("Пожалуйста, отправьте название товара, ссылку и цену в AED.")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
   query = update.callback_query
   await query.answer()
   lang = context.user_data.get('lang', 'ru')
   texts = LANG_TEXTS[lang]

   if query.data == "proceed_pay":
       order = context.user_data.get('pending_order', {})
       total_tjs = order.get('total_tjs', 0)
       pay_text = texts["payment_info"].format(total_tjs=total_tjs)
       await query.edit_message_text(pay_text)
   elif query.data == "cancel_order":
       await query.edit_message_text(texts["cancelled"])

def main():
   application = ApplicationBuilder().token(TOKEN).build()
   
   application.add_handler(CommandHandler("start", start))
   application.add_handler(ChatJoinRequestHandler(approve_request))
   application.add_handler(MessageHandler((filters.TEXT | filters.PHOTO | filters.Document.ALL) & ~filters.COMMAND, handle_message))
   application.add_handler(CallbackQueryHandler(button_handler))
   
   print("Бот успешно запущен...")
   application.run_polling()

if __name__ == '__main__':
   main()
