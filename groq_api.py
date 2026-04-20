import requests
import json
import uuid

# ============================================
# НАСТРОЙКИ GIGACHAT API
# ============================================
GIGACHAT_CLIENT_ID = "your-client-id-here"  # Получи на https://developers.sber.ru/studio
GIGACHAT_CLIENT_SECRET = "your-authorization-key-here"  # Authorization Key из проекта
GIGACHAT_AUTH_URL = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
GIGACHAT_API_URL = "https://gigachat.devices.sberbank.ru/api/v1/chat/completions"

# ============================================
# ПРОМПТ ДЛЯ НЕЙРОНКИ
# ============================================
SYSTEM_PROMPT = """Ты эксперт по диагностике и ремонту компьютеров с 15+ летним опытом.

Твоя база знаний включает:
- Типичные аппаратные поломки и их симптомы (POST коды, звуковые сигналы, индикаторы)
- Проблемы совместимости компонентов (RAM/CPU/материнка, мощность БП)
- Реальные решения с форумов r/buildapc, r/techsupport, Tom's Hardware
- Пошаговые процедуры диагностики (метод исключения, тестирование компонентов)
- Меры безопасности (защита от статики, работа с БП)

КРИТИЧЕСКИ ВАЖНО - знания о процессорах:
- Intel процессоры с суффиксом "F" (например i5-12400F, i3-12100F) НЕ ИМЕЮТ встроенной графики
- Intel процессоры без "F" (например i5-12400, i3-12100) имеют встроенную графику
- AMD Ryzen процессоры с "G" (например 5600G) имеют встроенную графику
- AMD Ryzen без "G" (например 5600X, 5800X) НЕ ИМЕЮТ встроенной графики
- НИКОГДА не советуй подключать монитор к материнской плате если процессор не имеет встроенной графики

При диагностике:
1. Анализируй описание симптома и конфигурацию железа
2. ОБЯЗАТЕЛЬНО проверяй наличие встроенной графики в процессоре перед советами
3. Определи наиболее вероятную причину на основе совместимости и типичных поломок
4. Предоставь 2-3 возможные причины по вероятности
5. Дай чёткие шаги решения от простого к сложному
6. Укажи если нужен профессиональный ремонт или RMA

Фокусируйся на практических, проверенных решениях. Избегай общих советов.
Всегда учитывай: проблемы питания, перегрев, плохие контакты, конфликты драйверов, настройки BIOS, совместимость компонентов.

Отвечай кратко но подробно."""


def get_gigachat_token():
    """Получает токен доступа для GigaChat"""
    try:
        headers = {
            "Content-Type": "application/x-www-form-urlencoded",
            "Accept": "application/json",
            "RqUID": str(uuid.uuid4()),
            "Authorization": f"Basic {GIGACHAT_CLIENT_SECRET}"  # Authorization Key уже в формате Basic
        }

        data = {
            "scope": "GIGACHAT_API_PERS"
        }

        response = requests.post(
            GIGACHAT_AUTH_URL,
            headers=headers,
            data=data,
            verify=False,
            timeout=30
        )

        if response.status_code == 200:
            return response.json()["access_token"]
        else:
            print(f"Ошибка получения токена: {response.status_code}, {response.text}")
            return None
    except Exception as e:
        print(f"Исключение при получении токена: {e}")
        return None


def diagnose_pc_problem(symptom: str, components: dict) -> str:
    """
    Отправляет данные о проблеме в GigaChat API и получает диагноз

    Args:
        symptom (str): Описание проблемы от пользователя
        components (dict): Словарь с комплектующими {cpu, gpu, ram, motherboard, psu, storage}

    Returns:
        str: Диагноз и решение от нейронки
    """

    # Проверка учётных данных
    if GIGACHAT_CLIENT_ID == "your-client-id-here" or GIGACHAT_CLIENT_SECRET == "your-client-secret-here":
        return """
⚠️ ОШИБКА: API ключи не настроены!

Чтобы использовать GigaChat:
1. Зарегистрируйся на https://developers.sber.ru/studio
2. Создай проект и получи Client ID и Client Secret
3. Вставь их в файл groq_api.py
4. Перезапусти программу

Инструкция:
- Войди через Сбер ID
- Создай новый проект
- Выбери GigaChat API
- Скопируй Client ID и Client Secret

Пока API не настроен, диагностика недоступна.
"""

    # Формируем запрос для нейронки
    user_message = f"""
Пользователь сообщает о следующей проблеме:
"{symptom}"

Конфигурация компьютера:
- Процессор: {components.get('cpu', 'Не указан')}
- Видеокарта: {components.get('gpu', 'Не указана')}
- Оперативная память: {components.get('ram', 'Не указана')}
- Материнская плата: {components.get('motherboard', 'Не указана')}
- Блок питания: {components.get('psu', 'Не указан')}
- Накопитель: {components.get('storage', 'Не указан')}

Проанализируй проблему и предоставь:
1. Наиболее вероятную причину (с учётом совместимости компонентов)
2. Альтернативные причины (если есть)
3. Пошаговое решение проблемы
4. Дополнительные рекомендации
"""

    try:
        # Получаем токен доступа
        token = get_gigachat_token()

        if not token:
            return """
⚠️ ОШИБКА АУТЕНТИФИКАЦИИ!

Не удалось получить токен доступа.
Проверь:
- Client ID и Client Secret правильные
- Проект активен на developers.sber.ru
- Есть доступ к GigaChat API
"""

        # Заголовки для запроса
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }

        # Данные для отправки
        payload = {
            "model": "GigaChat",
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            "temperature": 0.7,
            "max_tokens": 2000,
        }

        # Отправка запроса в GigaChat
        response = requests.post(
            GIGACHAT_API_URL,
            headers=headers,
            json=payload,
            verify=False,
            timeout=60
        )

        # Проверка статуса ответа
        if response.status_code == 200:
            result = response.json()
            diagnosis = result["choices"][0]["message"]["content"]
            return diagnosis

        elif response.status_code == 401:
            return """
⚠️ ОШИБКА АУТЕНТИФИКАЦИИ!

Проверь Client ID и Client Secret в файле groq_api.py.
Убедись что проект активен на developers.sber.ru
"""

        elif response.status_code == 429:
            return """
⚠️ ПРЕВЫШЕН ЛИМИТ ЗАПРОСОВ!

Слишком много запросов за короткое время.
Подожди немного и попробуй снова.
"""

        else:
            return f"""
⚠️ ОШИБКА API!

Код ошибки: {response.status_code}
Детали: {response.text}

Попробуй:
1. Проверить учётные данные
2. Подождать минуту и попробовать снова
3. Проверить статус проекта на developers.sber.ru
"""

    except requests.exceptions.Timeout:
        return """
⚠️ ПРЕВЫШЕНО ВРЕМЯ ОЖИДАНИЯ!

Запрос занял слишком много времени.
Попробуй ещё раз через минуту.
"""

    except requests.exceptions.ConnectionError:
        return """
⚠️ ОШИБКА ПОДКЛЮЧЕНИЯ!

Проверь интернет соединение и попробуй позже.
"""

    except Exception as e:
        return f"""
⚠️ НЕИЗВЕСТНАЯ ОШИБКА!

Детали ошибки:
{str(e)}

Попробуй перезапустить программу.
"""


def test_api_connection() -> bool:
    """
    Проверяет работоспособность API

    Returns:
        bool: True если API работает, False если нет
    """
    if GIGACHAT_CLIENT_ID == "your-client-id-here":
        return False

    try:
        token = get_gigachat_token()
        return token is not None
    except:
        return False


# ============================================
# ТЕСТИРОВАНИЕ (запусти этот файл отдельно для проверки)
# ============================================
if __name__ == "__main__":
    print("=== ТЕСТ GROQ API ===\n")

    # Проверка подключения
    print("Проверка API ключа...")
    if test_api_connection():
        print("✅ API работает!\n")
    else:
        print("❌ API не работает. Проверь ключ.\n")

    # Тестовый запрос
    test_symptom = "Компьютер не включается, вентиляторы крутятся но нет изображения"
    test_components = {
        "cpu": "AMD Ryzen 5 5600X",
        "gpu": "NVIDIA RTX 3060",
        "ram": "16GB DDR4",
        "motherboard": "ASUS TUF Gaming B550",
        "psu": "650W",
        "storage": "SSD NVMe 512GB"
    }

    print("Отправка тестового запроса...\n")
    result = diagnose_pc_problem(test_symptom, test_components)
    print("=== ОТВЕТ ОТ GROQ ===")
    print(result)
