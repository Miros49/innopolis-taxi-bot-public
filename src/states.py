from aiogram.fsm.state import State, StatesGroup


class AdminStates(StatesGroup):
    main_menu = State()
    routes_menu = State()
    cars_menu = State()
    orders_menu = State()
    send_first_route_point = State()
    send_second_route_point = State()
    send_price_for_day = State()
    send_price_for_night = State()
    delete_route = State()
    choice_route_for_edit = State()
    add_car = State()
    add_car_info = State()
    delete_car = State()
    edit_route_price_menu = State()
    send_day_price_for_editing = State()
    send_night_price_for_editing = State()


class ClientStates(StatesGroup):
    main_menu = State()
    send_departure_point = State()
    send_arrival_point = State()
    send_date = State()
    send_time = State()
    choose_taxi_class = State()
    confirm_alternative_taxi_class = State()
    send_additional_info = State()
    continue_without_price = State()
    continue_with_price = State()
    send_phone_number = State()
    settings = State()
    change_language = State()
    register_choose_language = State()
