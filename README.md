# Мини-CRM для лидов

Простая веб-форма добавления лида с сохранением в SQLite.  
Бэкенд — Python + Flask, фронтенд — чистый HTML/CSS/JS.

## Скриншоты

![Главное окно](screenshots/site_crm_for_leads.png)
![Главное окно](screenshots/terminal.png)

## 🚀 Быстрый старт

### 1. Требования

- Python 3.8+
- pip

### 2. Установка

```bash
cd lead-crm
python -m venv venv

# Windows(bash):
source .venv/Scripts/activate
# Windows(PS):
.venv/Scripts/activate
# macOS / Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Запуск

```bash
python server.py
```

Открой в браузере: **<http://localhost:5000>**

База данных `leads.db` создастся автоматически при первом запуске.

## 📋 Что умеет

- ✅ Добавление лида (имя, телефон, источник, ответственный, этап, ТЗ)
- ✅ Валидация обязательных полей (на клиенте и на сервере)
- ✅ Сохранение в SQLite — данные не пропадают после обновления страницы
- ✅ Смена этапа сделки прямо в карточке (доп. задание из ТЗ)
- ✅ Fallback на localStorage, если API недоступен

## 🛠 API

```bash
| Метод  | URL                     | Описание                |
|--------|-------------------------|-------------------------|
| `GET`  | `/api/leads`            | Список всех лидов       |
| `POST` | `/api/leads`            | Создать лид (JSON body) |
| `PATCH`| `/api/leads/<id>/stage` | Сменить этап            |
```

### Пример запроса

```bash
curl -X POST http://localhost:5000/api/leads \
  -H "Content-Type: application/json" \
  -d '{"name":"Иван Иванов","phone":"+7 999 123-45-67","source":"Тёплый","owner":"МОП","stage":"Новый лид","tzRequested":true}'
```

## 📂 Структура проекта

```bach
lead-crm/
├── server.py            ← Flask + SQLite (бэкенд)
├── requirements.txt
├── README.md
├── leads.db             ← БД (создаётся автоматически)
└── static/
    ├── index.html       ← интерфейс (форма + список)
    ├── styles.css       ← оформление
    └── app.js           ← логика + работа с API
```

### Где что находится

- **Интерфейс** → `static/index.html`
- **Логика кнопки «Сохранить»** → `static/app.js`, функция `handleSubmit`
- **Сохранение данных** → `server.py`, эндпоинт `POST /api/leads` + SQLite-таблица `leads`

## 🧪 Проверка

1. Открыть <http://localhost:5000>
2. Оставить имя пустым → нажать «Сохранить» → ошибка
3. Заполнить всё → «Сохранить» → карточка появилась
4. Обновить страницу (F5) → лид на месте
5. В карточке поменять этап через select → сохранилось
6. Посмотреть БД: `sqlite3 leads.db "SELECT * FROM leads;"