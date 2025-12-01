markdown
# Мини-CRM для распределения лидов

## Быстрый запуск
```bash
# Установка зависимостей
poetry install

# Запуск сервера
poetry run uvicorn app.main:app --reload
Модели данных
Оператор (Operator)
id: уникальный идентификатор

name: имя оператора

is_active: активен ли оператор (true/false)

max_load: максимальное количество активных лидов

current_load: текущее количество активных лидов

Лид (Lead)
id: уникальный идентификатор

external_id: внешний идентификатор (номер телефона/email)

name: имя лида (опционально)

Источник (Source)
id: уникальный идентификатор

name: название источника (например, telegram_main_bot)

description: описание

Распределение (Distribution)
id: уникальный идентификатор

operator_id: ID оператора

source_id: ID источника

weight: вес оператора для этого источника

Контакт (Contact)
id: уникальный идентификатор

lead_id: ID лида

source_id: ID источника

operator_id: ID назначенного оператора

message: сообщение от лида

created_at: время создания

Алгоритм распределения
1. Определение лида
Лид определяется по external_id (номер телефона в примере)

Если лид с таким ID существует - используется существующий

Если нет - создаётся новый лид

2. Поиск доступных операторов
Для конкретного источника система:

Находит всех операторов, назначенных на этот источник через таблицу Distribution

Фильтрует только активных операторов (is_active = true)

Фильтрует операторов, у которых current_load < max_load

3. Выбор оператора по весам
Используется вероятностный выбор

Вероятность = вес оператора / сумма всех весов

Пример: оператор1 вес=30, оператор2 вес=70 → 30% и 70% трафика соответственно

4. Обработка перегруженных операторов
Если выбранный оператор достиг лимита нагрузки - контакт создаётся без оператора

В ответе operator_assigned и operator_id будут null

API Endpoints
Основные эндпоинты
POST /contacts/ - регистрация нового обращения (основной)

GET /contacts/ - список всех обращений

GET /contacts/{id} - детали обращения

Управление операторами
POST /operators/ - создать оператора

GET /operators/ - список операторов

GET /operators/{id} - детали оператора

PUT /operators/{id} - обновить оператора

Управление источниками
POST /sources/ - создать источник

GET /sources/ - список источников

Настройка распределения
POST /distributions/ - настроить вес оператора для источника

GET /distributions/ - список всех распределений

Статистика
GET /stats/operators - статистика по операторам

GET /stats/sources - статистика по источникам

Лиды
GET /leads/ - список лидов

GET /leads/{id}/contacts - обращения конкретного лида

Пример использования
bash
# 1. Создать оператора
curl -X POST http://localhost:8000/operators/ \
  -H "Content-Type: application/json" \
  -d '{"name": "Иван Петров", "is_active": true, "max_load": 5}'

# 2. Создать источник
curl -X POST http://localhost:8000/sources/ \
  -H "Content-Type: application/json" \
  -d '{"name": "telegram_main_bot", "description": "Главный телеграм бот"}'

# 3. Настроить распределение
curl -X POST http://localhost:8000/distributions/ \
  -H "Content-Type: application/json" \
  -d '{"operator_id": 1, "source_id": 1, "weight": 30}'

# 4. Зарегистрировать обращение
curl -X POST http://localhost:8000/contacts/ \
  -H "Content-Type: application/json" \
  -d '{"external_id": "+79161234567", "source_name": "telegram_main_bot", "message": "Здравствуйте!"}'