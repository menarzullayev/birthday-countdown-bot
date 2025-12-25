MESSAGES = {
    "en": {
        "welcome": "👋 **Hello! I am the Birthday Countdown Bot.**\n\nI can help you keep track of upcoming birthdays.\nPlease select your language to continue.",
        "language_selected": "Example: English selected.",
        "menu_main": "🛠 **Main Menu**",
        "btn_add": "➕ Add Birthday",
        "btn_list": "📅 List",
        "btn_settings": "⚙️ Settings",
        "select_year": "Select the **Year** of birth:",
        "select_month": "Now select the **Month**:",
        "select_day": "Now select the **Day**:",
        "ask_name": "Please enter the **Name** of the person:",
        "ask_date": "Selected: **{name}**\nNow, select the **Year** of birth:",
        "added_success": "✅ **Success!**\n\nAdded birthday for **{name}** on **{day}/{month}/{year}**.",
        "list_header": "📅 **Upcoming Birthdays:**\n\n",
        "list_empty": "📭 No birthdays found for this chat.\nUse /add to start tracking!",
        "err_session": "❌ Error: Session expired. Please start /add again.",
        "timezone_prompt": "🌍 **Timezone Settings**\n\nTo ensure I send notifications at the right time, I need to know your location.\nPlease click the button below.",
        "timezone_set": "✅ **Timezone Set!**\n\nYour timezone is: {timezone}",
        "select_lang": "🏳️ Please select your language:",
        "lang_saved": "✅ Language changed to: **{lang}**",
        "days_left": "{days} days",
        "today": "Today! 🎉",
        "tomorrow": "Tomorrow! ⏰",
        "help_text": "🛠 **Available Commands:**\n\n"
                     "/start - Start the bot\n"
                     "/add - Add a new birthday\n"
                     "/list - Show upcoming birthdays\n"
                     "/timezone - Set your local timezone\n"
                     "/help - Show this help message\n"
                     "/milestones - Check smart milestones calculations",
        "milestone_header": "🌟 **Next Milestones for {name}:**\n\n",
        "milestone_row": "🔹 **{type}**: {value} \n   📅 {date} ({diff} days left)\n",
        "milestone_empty": "📭 No upcoming milestones found for this year.",
        "milestone_select": "Please select a person to view milestones:",
        
        # Manage handlers
        "btn_delete": "🗑 Delete",
        "age_years": "{age} years old",
        "error_name_length": "❌ Name is too short or too long. Please try again:",
        "select_month_prompt": "✅ Year: **{year}**\n\nNow select the **Month**:",
        "select_day_prompt": "✅ {year} / {month}\n\nNow select the **Day**:",
        "delete_select": "❌ **Select birthday to delete:**",
        "deleted_success": "✅ Birthday deleted.",
        "delete_confirmed": "✅ Deleted!",
        
        # Settings
        "settings_menu": "⚙️ **Settings**\n\nYou can configure:\n/language - Change language\n/timezone - Set timezone"
    },
    "uz": {
        "welcome": "👋 **Salom! Men Tug'ilgan kun botiman.**\n\nTug'ilgan kunlarni eslab qolishda yordam beraman.\nDavom etish uchun tilni tanlang.",
        "language_selected": "O'zbek tili tanlandi.",
        "menu_main": "🛠 **Asosiy Menyu**",
        "btn_add": "➕ Qo'shish",
        "btn_list": "📅 Ro'yxat",
        "btn_settings": "⚙️ Sozlamalar",
        "select_year": "Tug'ilgan **Yilini** tanlang:",
        "ask_name": "Iltimos, insonning **Ismini** kiriting:",
        "ask_date": "Tanlandi: **{name}**\nEndi tug'ilgan **Yilini** tanlang:",
        "added_success": "✅ **Muvaffaqiyatli!**\n\n**{name}** uchun **{day}/{month}/{year}** sanasi qo'shildi.",
        "list_header": "📅 **Yaqinlashayotgan tug'ilgan kunlar:**\n\n",
        "list_empty": "📭 Hozircha hech kim yo'q.\n/add buyrug'i orqali qo'shing!",
        "err_session": "❌ Xato: Sessiya vaqti tugadi. Qaytadan /add bosing.",
        "timezone_prompt": "🌍 **Vaqt mintaqasi**\n\nTabriklarni o'z vaqtida yuborishim uchun lokatsiyangiz kerak.\nQuyidagi tugmani bosing.",
        "timezone_set": "✅ **Mintaqa saqlandi!**\n\nSizning vaqtingiz: {timezone}",
        "select_lang": "🏳️ Iltimos, tilni tanlang:",
        "lang_saved": "✅ Til o'zgartirildi: **{lang}**",
        "days_left": "{days} kun qoldi",
        "today": "Bugun! 🎉",
        "tomorrow": "Ertaga! ⏰",
        "help_text": "🛠 **Mavjud buyruqlar:**\n\n"
                     "/start - Botni ishga tushirish\n"
                     "/add - Yangi tug'ilgan kun qo'shish\n"
                     "/list - Yaqinlashayotgan tug'ilgan kunlar\n"
                     "/timezone - Vaqt mintaqasini sozlash\n"
                     "/language - Tilni o'zgartirish\n"
                     "/help - Yordam\n"
                     "/milestones - Aqlli sanalarni hisoblash",
        "milestone_header": "🌟 **{name} uchun navbatdagi sanalar:**\n\n",
        "milestone_row": "🔹 **{type}**: {value} \n   📅 {date} ({diff} kun qoldi)\n",
        "milestone_empty": "📭 Yaqin orada maxsus sanalar yo'q.",
        "milestone_select": "Milestonelarni ko'rish uchun odamni tanlang:",
        
        # Manage handlers
        "btn_delete": "🗑 O'chirish",
        "age_years": "{age} yosh",
        "error_name_length": "❌ Ism juda qisqa yoki uzun. Qaytadan kiriting:",
        "select_month_prompt": "✅ Yil: **{year}**\n\nEndi **Oyni** tanlang:",
        "select_day_prompt": "✅ {year} / {month}\n\nEndi **Kunni** tanlang:",
        "delete_select": "❌ **O'chirish uchun tanlang:**",
        "deleted_success": "✅ Tug'ilgan kun o'chirildi.",
        "delete_confirmed": "✅ O'chirildi!",
        
        # Settings
        "settings_menu": "⚙️ **Sozlamalar**\n\nQuyidagilarni sozlashingiz mumkin:\n/language - Tilni o'zgartirish\n/timezone - Vaqt mintaqasi",
        
        # Navigation buttons
        "btn_cancel": "❌ Bekor qilish",
        "btn_home": "🏠 Bosh sahifa",
        "btn_back": "◀️ Orqaga",
        "cancelled": "❌ Bekor qilindi.",
        "welcome_back": "🏠 Bosh menyuga xush kelibsiz!"
    },
    "ru": {
        "welcome": "👋 **Привет! Я бот для Дней Рождения.**\n\nЯ помогу не забыть о важных датах.\nПожалуйста, выберите язык.",
        "language_selected": "Выбран Русский язык.",
        "menu_main": "🛠 **Главное меню**",
        "btn_add": "➕ Добавить",
        "btn_list": "📅 Список",
        "btn_settings": "⚙️ Настройки",
        "select_year": "Выберите **Год** рождения:",
        "ask_name": "Пожалуйста, введите **Имя**:",
        "ask_date": "Выбрано: **{name}**\nТеперь выберите **Год** рождения:",
        "added_success": "✅ **Успешно!**\n\nДобавлен день рождения для **{name}** на **{day}/{month}/{year}**.",
        "list_header": "📅 **Ближайшие дни рождения:**\n\n",
        "list_empty": "📭 Список пуст.\nИспользуйте /add чтобы добавить!",
        "err_session": "❌ Ошибка: Сессия истекла. Начните /add снова.",
        "timezone_prompt": "🌍 **Часовой пояс**\n\nЧтобы уведомления приходили вовремя, отправьте свою локацию.",
        "timezone_set": "✅ **Часовой пояс установлен!**\n\nВаша зона: {timezone}",
        "select_lang": "🏳️ Пожалуйста, выберите язык:",
        "lang_saved": "✅ Язык изменен на: **{lang}**",
        "days_left": "осталось {days} дн.",
        "today": "Сегодня! 🎉",
        "tomorrow": "Завтра! ⏰",
        "help_text": "🛠 **Доступные команды:**\n\n"
                     "/start - Запустить бота\n"
                     "/add - Добавить день рождения\n"
                     "/list - Список дней рождения\n"
                     "/timezone - Настроить часовой пояс\n"
                     "/language - Изменить язык\n"
                     "/help - Показать это сообщение\n"
                     "/milestones - Умные даты",
        "milestone_header": "🌟 **Ближайшие даты для {name}:**\n\n",
        "milestone_row": "🔹 **{type}**: {value} \n   📅 {date} ({diff} дн. осталось)\n",
        "milestone_empty": "📭 Нет ближайших дат.",
        "milestone_select": "Выберите человека:",
        
        # Manage handlers
        "btn_delete": "🗑 Удалить",
        "age_years": "{age} лет",
        "error_name_length": "❌ Имя слишком короткое или длинное. Попробуйте снова:",
        "select_month_prompt": "✅ Год: **{year}**\n\nТеперь выберите **Месяц**:",
        "select_day_prompt": "✅ {year} / {month}\n\nТеперь выберите **День**:",
        "delete_select": "❌ **Выберите день рождения для удаления:**",
        "deleted_success": "✅ День рождения удален.",
        "delete_confirmed": "✅ Удалено!",
        
        # Settings
        "settings_menu": "⚙️ **Настройки**\n\nВы можете настроить:\n/language - Изменить язык\n/timezone - Часовой пояс",
        
        # Navigation buttons
        "btn_cancel": "❌ Отменить",
        "btn_home": "🏠 Главная",
        "btn_back": "◀️ Назад",
        "cancelled": "❌ Отменено.",
        "welcome_back": "🏠 Добро пожаловать в главное меню!"
    },
    "uz_cyrl": {
        "welcome": "👋 **Салом! Мен Туғилган кун ботиман.**\n\nТуғилган кунларни эслаб қолишда ёрдам бераман.\nДавом этиш учун тилни танланг.",
        "language_selected": "Ўзбек тили (Кирилл) танланди.",
        "menu_main": "🛠 **Асосий Меню**",
        "btn_add": "➕ Қўшиш",
        "btn_list": "📅 Рўйхат",
        "btn_settings": "⚙️ Созламалар",
        "select_year": "Туғилган **Йилини** танланг:",
        "ask_name": "Илтимос, инсоннинг **Исмини** киритинг:",
        "ask_date": "Танланди: **{name}**\nЭнди туғилган **Йилини** танланг:",
        "added_success": "✅ **Муваффақиятли!**\n\n**{name}** учун **{day}/{month}/{year}** санаси қўшилди.",
        "list_header": "📅 **Яқинлашаётган туғилган кунлар:**\n\n",
        "list_empty": "📭 Ҳозирча ҳеч ким йўқ.\n/add буйруғи орқали қўшинг!",
        "err_session": "❌ Хато: Сессия вақти тугади. Қайтадан /add босинг.",
        "timezone_prompt": "🌍 **Вақт минтақаси**\n\nТабрикларни ўз вақтида юборишим учун локациянгиз керак.\nҚуйидаги тугмани босинг.",
        "timezone_set": "✅ **Минтақа сақланди!**\n\nСизнинг вақтингиз: {timezone}",
        "select_lang": "🏳️ Илтимос, тилни танланг:",
        "lang_saved": "✅ Тил ўзгартирилди: **{lang}**",
        "days_left": "{days} кун қолди",
        "today": "Бугун! 🎉",
        "tomorrow": "Эртага! ⏰",
        "help_text": "🛠 **Мавжуд буйруқлар:**\n\n"
                     "/start - Ботни ишга тушириш\n"
                     "/add - Янги туғилган кун қўшиш\n"
                     "/list - Яқинлашаётган туғилган кунлар\n"
                     "/timezone - Вақт минтақасини созлаш\n"
                     "/language - Тилни ўзгартириш\n"
                     "/help - Ёрдам\n"
                     "/milestones - Ақлли саналар",
        "milestone_header": "🌟 **{name} учун навбатдаги саналар:**\n\n",
        "milestone_row": "🔹 **{type}**: {value} \n   📅 {date} ({diff} кун қолди)\n",
        "milestone_empty": "📭 Яқин орада махсус саналар йўқ.",
        "milestone_select": "Милестонеларни кўриш учун одамни танланг:",
        
        # Manage handlers
        "btn_delete": "🗑 Ўчириш",
        "age_years": "{age} ёш",
        "error_name_length": "❌ Исм жуда қисқа ёки узун. Қайтадан киритинг:",
        "select_month_prompt": "✅ Йил: **{year}**\n\nЭнди **Ойни** танланг:",
        "select_day_prompt": "✅ {year} / {month}\n\nЭнди **Кунни** танланг:",
        "delete_select": "❌ **Ўчириш учун танланг:**",
        "deleted_success": "✅ Туғилган кун ўчирилди.",
        "delete_confirmed": "✅ Ўчирилди!",
        
        # Settings
        "settings_menu": "⚙️ **Созламалар**\n\nҚуйидагиларни созлашингиз мумкин:\n/language - Тилни ўзгартириш\n/timezone - Вақт минтақаси",
        
        # Navigation buttons
        "btn_cancel": "❌ Бекор қилиш",
        "btn_home": "🏠 Бош саҳифа",
        "btn_back": "◀️ Орқага",
        "cancelled": "❌ Бекор қилинди.",
        "welcome_back": "🏠 Бош менюга хуш келибсиз!"
    }
}
