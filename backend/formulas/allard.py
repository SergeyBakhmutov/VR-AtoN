import math
from typing import Optional


def calculate_allard_visibility(I: float, tau_mile: float, L_phi: float, is_flashing: bool = False, flash_duration: Optional[float] = None):
    """
    Рассчитывает дальность видимости.

    Аргументы:
    I -- Сила света (кд)
    tau_mile -- Прозрачность на 1 морскую милю
    L_phi -- Яркость фона (кд/м2)
    is_flashing -- Проблесковый огонь (True/False)
    flash_duration -- Длительность проблеска t, секунды (для проблесковых)

    Возвращает словарь.
    """

    # Конвертация миля - км
    tau_km = tau_mile ** (1 / 1.852)

    # Порог освещенности
    if L_phi == 0.2:  # Белый
        E_base = 0.2
    elif L_phi == 0.5:  # Красный огонь
        E_base = 0.5
    elif L_phi == 1.2:  # Желтый огонь
        E_base = 1.2
    elif L_phi == 1.5:  # Зеленый огонь
        E_base = 1.5
    elif L_phi == 7:  # Синий огонь
        E_base = 7
    else:
        term = math.sqrt(0.4 * L_phi)
        E_base = 0.25 * ((1 + term) ** 2)
    
    # Для проблесковых огней
    if is_flashing and flash_duration is not None and flash_duration > 0:
        t = flash_duration
        E_required = E_base * (0.2 + t) / t
    else:
        E_required = E_base

    # Бинарный поиск
    low, high = 0.001, 80.0

    if I <= 0 or tau_mile <= 0:
        return None  # TODO:добавить выброс ошибки

    mid = 0
    for _ in range(30):
        mid = (low + high) / 2
        # E = I / D^2 * tau^D
        E_current = I * (mid ** -2) * (tau_km ** mid)

        if E_current > E_required:
            low = mid
        else:
            high = mid

    dist_km = mid
    dist_miles = dist_km / 1.852

    # Берем дистанцию решения и добавляем 20%
    max_dist_km = dist_km * 1.2
    if max_dist_km < 3.7: max_dist_km = 3.7

    graph_points_x = []  # Дистанция (мили)
    graph_points_y = []  # Сила света (кд)

    # график от 1 до 40 миль
    # Шаг 0.5 мили

    current_mile = 1.0
    while current_mile <= 40.0:
        # Переводим милю графика в км для формулы
        d_km_graph = current_mile * 1.852

        # I = E * D^2 / tau^D
        try:
            # защита от деления на 0
            denom = tau_km ** d_km_graph
            if denom == 0: denom = 0.0000001

            I_needed = (E_required * (d_km_graph ** 2)) / denom
        except:
            I_needed = 0

        # Добавляем в список
        graph_points_x.append(current_mile)

        # Округляем I до целых
        graph_points_y.append(round(I_needed))

        current_mile += 0.5

    return {
        "distance_km": round(dist_km, 2),
        "distance_miles": round(dist_miles, 2),
        "threshold_E": round(E_required, 4),
        "graph_x": graph_points_x,
        "graph_y": graph_points_y,
        # Точка
        "user_I": I,
        "max_dist_miles": round(max_dist_km / 1.852, 2)
    }

