# MAX Demo Safe (anti-production)

Минимальная тестовая версия бота для демонстрации заказчику.

## Что умеет
- Только анкету: `/start` -> имя -> телефон -> цель
- В каждом сообщении префикс `[DEMO ONLY]`
- Работа только в демо-режиме (`DEMO_MODE=true`)
- Истечение по дате (`DEMO_EXPIRES_AT`)
- Лимит диалогов в день (`DEMO_MAX_DIALOGS_PER_DAY`)
- Whitelist по `chat_id` (`DEMO_ALLOWED_CHAT_IDS`)

## Что специально отключено
- CRM интеграции
- AI ответы
- прод-флоу передачи оператору
- постоянное хранение данных (состояние только в памяти)

## Быстрый запуск

```powershell
cd C:\Users\ivino\Downloads\MAX\MAX_DEMO_SAFE
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Заполните в `.env`:
- `MAX_BOT_TOKEN`
- `MAX_WEBHOOK_SECRET`
- `DEMO_ALLOWED_CHAT_IDS` (ваш тестовый chat_id)
- при необходимости скорректируйте `DEMO_EXPIRES_AT`

Запуск:
```powershell
uvicorn app.main:app --host 0.0.0.0 --port 8010 --reload
```

Проверка:
- `http://127.0.0.1:8010/health`

Webhook:
- URL: `https://<your-domain>/max/webhook`
- Header: `X-Webhook-Secret: <MAX_WEBHOOK_SECRET>`

## Почему это неудобно для продакшна
- не работает без `DEMO_MODE=true`
- блокируется после даты истечения
- блокируется без whitelist
- нет CRM/AI/персистентной базы
- есть жесткий суточный лимит

## Передача заказчику
- Передавайте только доступ к демо-боту, не исходники.
- Исходники и полный проект — только после оплаты.
- Все токены и сервер остаются у вас.
