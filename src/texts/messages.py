from config import Languages

MAIN_MENU = {
    Languages.RUS: "Привет, я бот Такси Иннополис 👨🏻‍✈️️ я могу помочь найти для Вас такси",
    Languages.ENG: "Hi, I am a bot Taxi Innopolis 👨🏻‍✈️️ I can help you find a taxi for you",
    Languages.TAT: "Сәлам, Мин бот такси Иннополис 👨🏻‍✈️️ Мин ярдәм итә алам табарга, сезнең өчен такси",
    Languages.CHINESE: "嗨，我是机器人出租车 Innopolis 👨🏻‍✈️️ 我会帮你找出租车",
}

USE_ONLY_BUTTONS = {
    Languages.RUS: "На данном этапе используйте только кнопки",
    Languages.ENG: "At this stage, use only buttons",
    Languages.TAT: "Бу этапта используйте гына өчен элемтә чарасы урнаштырырга бурычлы",
    Languages.CHINESE: "在这个阶段，只使用按钮",
}

SEND_DEPARTURE_POINT = {
    Languages.RUS: "Откуда забрать? (Например: г. Иннополис, ул. Спортивная, дом 114, 1 подьезд)",
    Languages.ENG: "Where to pick it up from? (For example: Innopolis, street Sportivnaya, house 114, entrance 1)",
    Languages.TAT: "Каян алырга? (Мәсәлән: Иннополис ш., Спорт ур., 114 йорт, 1 подьезд)",
    Languages.CHINESE: "从哪里取？ （例如：Innopolis, Sportivnaya st., House 114, entry 1）",
}

LEN_ERROR = {
    Languages.RUS: "Максимальная длина не должна превышать {max_len} символов!",
    Languages.ENG: "The maximum length must not exceed {max_len} characters!",
    Languages.TAT: "Максималь озынлыгы тиеш түгел артып китәргә {max_len} символ символлар!",
    Languages.CHINESE: "最大长度不得超过 {max_len} 个字符！",
}

SEND_ARRIVAL_POINT = {
    Languages.RUS: "Куда поедете? (Например: г. Казань, ул. Кремлёвская, дом 1)",
    Languages.ENG: "Where are you going? (For example: Kazan, st.Kremlevskaya, building 1)",
    Languages.TAT: "Кая барасыз? (Казан шәһәре, Кремль ур., 1 нче йорт)",
    Languages.CHINESE: "你要去哪里？ （例如：喀山，st.Kremlevskaya，1 号楼）",
}

SEND_TIME = {
    Languages.RUS: "Ко скольки необходимо подать машину? Отправьте в формате ЧЧ:ММ",
    Languages.ENG: "When do you need to drive the car? Send in HH:MM format",
    Languages.TAT: "Машинаны күпме бирергә кирәк? ЧЧ:ММ форматында җибәрегез",
    Languages.CHINESE: "你什么时候需要开车？以 HH:MM 格式发送",
}

TRIP_CREATED = {
    Languages.RUS: "Заказ №{trip_id} создан!\n\nИщем для Вас машину, чуточку терпения 😇",
    Languages.ENG: "Order №{trip_id} has been created!\n\nWe are looking for a car for you, a little patience 😇",
    Languages.TAT: "Заказ №{trip_id} булдырылган!\n\nЭзлибез, сезнең өчен машинаны, бераз сабырлык 😇",
    Languages.CHINESE: "订单号 №{trip_id} 已创建!\n\n我们正在为您找车，有点耐心 😇",
}

TRIP_INFO = {
    Languages.RUS: "Пункт отправления: {departure_point}\nПункт прибытия: {arrival_point}\n\nДата подачи автомобиля: {date}\nВремя подачи автомобиля: {time}\n\nДополнительная информация:\n{additional_info}",
    Languages.ENG: "Departure point: {departure_point}\nArrival point: {arrival_point}\n\nDate of pick-up: {date}\nTime of pickup: {time}\n\nAdditional information:\n{additional_info}",
    Languages.TAT: "Пункты итте:{departure_point}\nПункты килү: {arrival_point}\n\nБирү датасы һәм автомобильне: {date}\nВакытында бирү автомобиле: {time}\n\nМәгълүмат:\n{additional_info}",
    Languages.CHINESE: "出发点：{departure_point}\n到达点：{arrival_point}\n\n取车日期：{date}\n取车时间：{time}\n\n附加信息：\n{additional_info}",
}

NOT_SPECIFIED = {
    Languages.RUS: "Не указано",
    Languages.ENG: "Not specified",
    Languages.TAT: "Күрсәтелмәгән",
    Languages.CHINESE: "未指定",
}

SEND_ADDITIONAL_INFO = {
    Languages.RUS: "Отправьте дополнительную информацию о поездке",
    Languages.ENG: "Send additional information about your trip",
    Languages.TAT: "Җибәрү өстәмә мәгълүмат турында сәфәр",
    Languages.CHINESE: "发送有关您旅行的其他信息",
}

CONTINUE_WITHOUT_PRICE = {
    Languages.RUS: "Бот не смог автоматически назначить стоимость вашей поездки. Продолжить?",
    Languages.ENG: "The bot was unable to automatically assign the cost of your trip. Proceed?",
    Languages.TAT: "Бот алмады автомат рәвештә билгеләргә бәясе сезнең сәфәр. Дәвам итәргә?",
    Languages.CHINESE: "机器人无法自动分配您的旅行费用。继续？",
}

ORDER_CREATION_CANCELED = {
    Languages.RUS: "Создание заказа отменено!",
    Languages.ENG: "Order creation canceled!",
    Languages.TAT: "Булдыру заказ гамәлдән чыгарылды!",
    Languages.CHINESE: "订单创建取消！",
}

SEND_DATE = {
    Languages.RUS: "В какую дату будет поездка?",
    Languages.ENG: "What date will the trip be?",
    Languages.TAT: "Нинди датага бару булачак?",
    Languages.CHINESE: "旅行将在哪一天？",
}

WRONG_TIME_FORMAT = {
    Languages.RUS: "Вы отправляете время не в формате ЧЧ:ММ. Пожалуйста, попробуйте снова",
    Languages.ENG: "You are sending time in a format other than HH:MM. Please try again",
    Languages.TAT: "Сез отправляете вакытта түгел форматында ЧЧ:ММ. Зинһар, карагыз әле янә",
    Languages.CHINESE: "您以 HH:MM 以外的格式发送时间。请再试一次",
}

TRIP_PRICE = {
    Languages.RUS: "Бот определил стоимость поездки. Она составит {price}₽. Продолжить?",
    Languages.ENG: "The bot has determined the cost of the trip. It will be {price}₽. Proceed?",
    Languages.TAT: "Бот юл бәясен билгеләде. Ул булачак {price}₽. Дәвам итәргә?",
    Languages.CHINESE: "机器人已经确定了旅行的费用。它将是 {price} ₽。继续？",
}

CHOOSE_TAXI_CLASS = {
    Languages.RUS: "Выберите класс такси",
    Languages.ENG: "Choose a taxi class",
    Languages.TAT: "Такси классын сайлагыз",
    Languages.CHINESE: "请选择出租车类型",
}

TAXI_CLASS_UNAVAILABLE = {
    Languages.RUS: "Сейчас нет доступных машин класса {taxi_class}. Переключиться на {alternative_class}?",
    Languages.ENG: "No available cars for {taxi_class} right now. Switch to {alternative_class}?",
    Languages.TAT: "Хәзер {taxi_class} классы машиналары юк. {alternative_class} классына күчәргә?",
    Languages.CHINESE: "当前没有 {taxi_class} 可用车辆。切换到 {alternative_class} 吗？",
}

NO_CARS_ANY_CLASS = {
    Languages.RUS: "Сейчас нет доступных машин ни в одном классе. Заказ будет создан, когда появится водитель.",
    Languages.ENG: "There are no available cars in any class now. The order will be created anyway.",
    Languages.TAT: "Хәзер бер класс та буш түгел. Заказ барыбер булдырылачак.",
    Languages.CHINESE: "当前所有类型都没有可用车辆。订单仍会创建。",
}

SEND_PHONE_NUMBER = {
    Languages.RUS: "Пожалуйста, отправьте номер телефона, в формате +(код страны) номер телефона, чтобы оператор смог с вами связаться",
    Languages.ENG: "Please send your phone number, in the format +(country code) phone number, so that the operator can contact you",
    Languages.TAT: "Зинһар, отправьте телефон номеры, форматында +(ил коды) телефон номеры, оператор алды, Сезнең белән элемтәгә керергә",
    Languages.CHINESE: "请发送您的电话号码，格式为 +(国家/地区代码）电话号码，以便接线员与您联系",
}

WRONG_PHONE_NUMBER_FORMAT = {
    Languages.RUS: "Вы отправляете телефон не в формате +(код страны) номер телефона",
    Languages.ENG: "You are sending the phone not in the format +(country code) phone number",
    Languages.TAT: "Сез отправляете телефон түгел форматында +(ил коды) телефон номеры",
    Languages.CHINESE: "您发送的电话格式不正确 +(国家/地区代码）电话号码",
}

YOUR_CAR_IS = {
    Languages.RUS: "На ваш заказ №{trip_id} назначен автомобиль {car_info}",
    Languages.ENG: "Your order №{trip_id} has been assigned a car {car_info}",
    Languages.TAT: "Сезнең заказга №{trip_id} автомобиль <b>{car_info}</b> билгеләнде",
    Languages.CHINESE: "您的订单号 №{trip_id} 已分配到一辆汽车 {car_info}",
}

NO_CARS_FOR_YOUR_TRIP = {
    Languages.RUS: "К сожалению, нет свободных машин для Вашего заказа №{trip_id}",
    Languages.ENG: "Unfortunately, there are no available cars for your order №{trip_id}",
    Languages.TAT: "Кызганычка каршы, юк, буш машиналар өчен Сезнең заказ №{trip_id}",
    Languages.CHINESE: "很遗憾，您的订单号 №{trip_id} 没有可用的汽车",
}

CLIENT_CAR_ASSIGNED_CANCELED = {
    Languages.RUS: "На ваш заказ №{trip_id} приедет другой автомобиль\n\nИщем новую машину, чуточку терпения 😇",
    Languages.ENG: "Another car will arrive for your order №{trip_id}\n\nWe are looking for a new car, a little patience 😇",
    Languages.TAT: "Сезнең заказга №{trip_id} башка автомобиль киләчәк. Яңа машина эзлибез, түземлек сизгерлеге эзлибез 😇",
    Languages.CHINESE: "您的订单号 №{trip_id}\n\n 我们正在寻找新车，有点耐心😇",
}

SETTINGS = {
    Languages.RUS: "Вы в меню настроек",
    Languages.ENG: "You are in the settings menu",
    Languages.TAT: "Нәрсә үзгәртергә теләсәгез?",
    Languages.CHINESE: "您在设置菜单中",
}

NO_PHONE_NUMBER = {
    Languages.RUS: "У вас не введен номер телефона. Пожалуйста, укажите его в настройках",
    Languages.ENG: "You have not entered a phone number. Please enter it in the settings",
    Languages.TAT: "Сезнең телефон номеры кертелмәгән. Зинһар, языгыз, аны бу настройках",
    Languages.CHINESE: "您尚未输入电话号码。请在设置中输入",
}

CHANGE_LANGUAGE = """
Пожалуйста, выберите язык
Зинһар, сайлагыз тел
Please select a language
请选择语言
"""

ADMIN_MAIN_MENU = {
    Languages.RUS: "Вы в главном меню администратора",
}

ROUTES_MENU = {
    Languages.RUS: "Вы в меню маршрутов\n\nТекущие маршруты:\n",
}

SEND_FIRST_ROUTE_POINT = {
    Languages.RUS: "Отправьте первую точку маршрута",
}

CARS_MENU = {
    Languages.RUS: "Вы в меню автомобилей\n\nТекущий список автомобилей:\n",
}

CAR_INFO_MAX_LEN = {
    Languages.RUS: "Максимально допустимое количество символов - {max_len}\n\nПожалуйста, попробуйте снова",
}

CAR_ADDED = {
    Languages.RUS: "Автомобиль добавлен!",
}

SEND_CAR_INFO = {
    Languages.RUS: "Отправьте информацию об автомобиле",
}

CHOOSE_CAR_CLASS = {
    Languages.RUS: "Выберите класс для нового автомобиля",
}

CHOICE_CAR_FOR_DELETING = {
    Languages.RUS: "Выберите автомобиль для удаления",
}

CAR_DELETED = {
    Languages.RUS: "Автомобиль удален!",
}

CHOICE_ROUTE_FOR_DELETING = {
    Languages.RUS: "Выберите маршрут для удаления",
}

ROUTE_DELETED = {
    Languages.RUS: "Маршрут удален",
}

EDIT_PRICE_MENU = {
    Languages.RUS: "Вы в меню изменения стоимости маршрута {route}\n\nЦена за дневную поездку - {day_time_price} ₽\nЦена за ночную поездку - {night_time_price} ₽",
}

SEND_NEW_PRICE = {
    Languages.RUS: "Отправьте новую стоимость",
}

NOT_NUMBER = {
    Languages.RUS: "Вы отправляете не число",
}

PRICE_EDITED = {
    Languages.RUS: "Цена изменена!",
}

CHOICE_ROUTE_FOR_CONTINUE = {
    Languages.RUS: "Выберите маршрут для продолжения",
}

SEND_SECOND_ROUTE_POINT = {
    Languages.RUS: "Отправьте вторую точку маршрута",
}

SEND_PRICE_DURING_THE_DAY = {
    Languages.RUS: "Какая цена будет в течение дня?",
}

SEND_PRICE_DURING_THE_NIGHT = {
    Languages.RUS: "Какая цена будет в течение ночи?",
}

ROUTE_CREATED = {
    Languages.RUS: "Маршрут создан!",
}

NEW_ORDER = {
    Languages.RUS: """Новый заказ! Пожалуйста, проверьте вкладку "Заказы" в главном меню""",
    Languages.ENG: 'New order! Please check the "Orders" tab in the main menu',
    Languages.TAT: 'Яңа заказ! Баш менюдагы "Заказлар" бүлеген тикшерегез',
    Languages.CHINESE: '新订单！请在主菜单中查看“订单”标签',
}

NO_ORDERS = {
    Languages.RUS: "Нет ни одного заказа!",
    Languages.ENG: "There are no orders yet!",
    Languages.TAT: "Әлегә заказлар юк!",
    Languages.CHINESE: "暂无订单！",
}

ORDERS_MENU = {
    Languages.RUS: "Вы в меню заказов",
    Languages.ENG: "You are in the orders menu",
    Languages.TAT: "Сез заказлар менюсында",
    Languages.CHINESE: "您在订单菜单中",
}

ORDERS_LIST = {
    Languages.RUS: "Список заказов:",
    Languages.ENG: "Orders list:",
    Languages.TAT: "Заказлар исемлеге:",
    Languages.CHINESE: "订单列表：",
}

CAR_ASSIGNED = {
    Languages.RUS: "Машина назначена!",
    Languages.ENG: "Car assigned!",
    Languages.TAT: "Машина билгеләнде!",
    Languages.CHINESE: "车辆已分配！",
}

ADMIN_NO_CARS = {
    Languages.RUS: "Нет автомобилей для этого заказа!",
    Languages.ENG: "No cars available for this order!",
    Languages.TAT: "Бу заказ өчен машиналар юк!",
    Languages.CHINESE: "该订单暂无可用车辆！",
}

CAR_ASSIGNED_CANCELED = {
    Languages.RUS: "Назначение автомобиля отменено",
    Languages.ENG: "Car assignment canceled",
    Languages.TAT: "Машина билгеләү гамәлдән чыгарылды",
    Languages.CHINESE: "车辆分配已取消",
}

TRIP_STATUS_WAIT_FOR_CAR_ASSIGN = {
    Languages.RUS: "Ожидает назначения машины",
    Languages.ENG: "Waiting for car assignment",
    Languages.TAT: "Машина билгеләнүен көтә",
    Languages.CHINESE: "等待分配车辆",
}

TRIP_STATUS_CAR_ASSIGNED = {
    Languages.RUS: "Машина назначена",
    Languages.ENG: "Car assigned",
    Languages.TAT: "Машина билгеләнде",
    Languages.CHINESE: "车辆已分配",
}

TRIP_STATUS_NO_CARS = {
    Languages.RUS: "Нет свободных машин",
    Languages.ENG: "No free cars",
    Languages.TAT: "Буш машиналар юк",
    Languages.CHINESE: "无空闲车辆",
}

TRIP_STATUS_UNKNOWN = {
    Languages.RUS: "Неизвестный статус",
    Languages.ENG: "Unknown status",
    Languages.TAT: "Билгесез статус",
    Languages.CHINESE: "未知状态",
}

ORDER_FILTER_CLASS = {
    Languages.RUS: "Класс: {taxi_class}",
    Languages.ENG: "Class: {taxi_class}",
    Languages.TAT: "Класс: {taxi_class}",
    Languages.CHINESE: "类型：{taxi_class}",
}

ORDER_CARD_HEADER = {
    Languages.RUS: "Заказ №{trip_id}",
    Languages.ENG: "Order #{trip_id}",
    Languages.TAT: "Заказ №{trip_id}",
    Languages.CHINESE: "订单 #{trip_id}",
}

ORDER_CARD_STATUS = {
    Languages.RUS: "Статус: {status}",
    Languages.ENG: "Status: {status}",
    Languages.TAT: "Статус: {status}",
    Languages.CHINESE: "状态：{status}",
}

ORDER_CARD_CLASS = {
    Languages.RUS: "Класс: {taxi_class}",
    Languages.ENG: "Class: {taxi_class}",
    Languages.TAT: "Класс: {taxi_class}",
    Languages.CHINESE: "类型：{taxi_class}",
}

ORDER_CARD_PRICE = {
    Languages.RUS: "Стоимость: {price} ₽",
    Languages.ENG: "Price: {price} ₽",
    Languages.TAT: "Бәя: {price} ₽",
    Languages.CHINESE: "价格：{price} ₽",
}

ORDER_CARD_PRICE_UNAVAILABLE = {
    Languages.RUS: "Стоимость не удалось посчитать автоматически",
    Languages.ENG: "Could not calculate the price automatically",
    Languages.TAT: "Бәяне автоматик исәпләп булмады",
    Languages.CHINESE: "无法自动计算价格",
}

ORDER_CARD_PHONE = {
    Languages.RUS: "Телефон для связи: {phone_number}",
    Languages.ENG: "Phone number: {phone_number}",
    Languages.TAT: "Элемтә өчен телефон: {phone_number}",
    Languages.CHINESE: "联系电话：{phone_number}",
}

ORDER_CARD_TELEGRAM = {
    Languages.RUS: "Telegram клиента: @{username}",
    Languages.ENG: "Client Telegram: @{username}",
    Languages.TAT: "Клиент Telegram: @{username}",
    Languages.CHINESE: "客户 Telegram：@{username}",
}

ORDER_CARD_CAR = {
    Languages.RUS: "Машина: {car_info}",
    Languages.ENG: "Car: {car_info}",
    Languages.TAT: "Машина: {car_info}",
    Languages.CHINESE: "车辆：{car_info}",
}

ORDER_CARD_CAR_NONE = {
    Languages.RUS: "не назначена",
    Languages.ENG: "not assigned",
    Languages.TAT: "билгеләнмәгән",
    Languages.CHINESE: "未分配",
}

ORDER_CARD_AVAILABLE_CARS = {
    Languages.RUS: "Свободных машин этого класса: {cars_count}",
    Languages.ENG: "Free cars in this class: {cars_count}",
    Languages.TAT: "Бу класс өчен буш машиналар: {cars_count}",
    Languages.CHINESE: "该类型空闲车辆：{cars_count}",
}

NEW_UPDATE = """
<b>У нас обновление</b>!

- Добавлено меню настроек
- Теперь не нужно каждый раз вводить номер телефона при создании заявки. Номер телефона можно установить в настройках и менять при надобности
- Добавлена <b>поддержка 4 языков</b>: русский, английский, татарский и китайский!
"""
