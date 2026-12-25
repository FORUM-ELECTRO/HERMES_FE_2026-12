# HERMES_FE_2026-12

Минимальный набор скиллов и скриптов для подключения **Hermes Agent** к корпоративному порталу **Битрикс24** через входящий вебхук (REST API).

## Что в репозитории

```text
.
├── .env.example
├── .gitignore
├── README.md
└── skills/
    └── bitrix24/
        ├── SKILL.md              # описание навыка для Hermes Agent
        └── scripts/
            └── bx24.py           # CLI-клиент REST API Битрикс24 (только stdlib Python)
```

## Как это работает

1. В Битрикс24 создаётся **входящий вебхук** от технического пользователя с минимальными правами (например, `crm`, `task`, `user`).
2. URL вебхука сохраняется в окружении Hermes как `BX24_WEBHOOK_URL` (в `/opt/data/.env` внутри Docker-контейнера Hermes).
3. Hermes загружает скилл `bitrix24` и вызывает скрипт `bx24.py` через инструмент терминала, чтобы читать и изменять CRM, задачи и пользователей портала.

Вебхук — это секрет. В репозиторий попадают только шаблоны и код; реальные URL, ключи и токены хранятся только на сервере.

## Установка

1. Создайте входящий вебхук в Битрикс24 с нужными scope и скопируйте его URL:

   ```text
   https://<your-portal>/rest/<user_id>/<token>/
   ```

2. Добавьте URL в `.env` Hermes:

   ```dotenv
   BX24_WEBHOOK_URL=https://<your-portal>/rest/<user_id>/<token>/
   ```

   Для второго портала (например, тестового) можно использовать отдельную переменную:

   ```dotenv
   BX24_TEST_WEBHOOK_URL=https://<test-portal>/rest/<user_id>/<token>/
   ```

3. Скопируйте скилл в каталог скиллов Hermes:

   ```bash
   # Docker-установка: хост-каталог данных Hermes — /opt/hermes
   cp -r skills/bitrix24 /opt/hermes/skills/bitrix24
   ```

   Внутри контейнера Hermes скилл будет доступен как `/opt/data/skills/bitrix24/`.

4. Проверьте подключение:

   ```bash
   python3 /opt/data/skills/bitrix24/scripts/bx24.py profile
   ```

## Примеры вызовов

```bash
# Текущий пользователь вебхука
python3 bx24.py profile

# Список сделок
python3 bx24.py crm.deal.list '{"select":["ID","TITLE","STAGE_ID"],"filter":{"STAGE_ID":"NEW"}}'

# Создать сделку
python3 bx24.py crm.deal.add '{"fields":{"TITLE":"Тестовая сделка","STAGE_ID":"NEW"}}'

# Обновить сделку
python3 bx24.py crm.deal.update '{"id":123,"fields":{"STAGE_ID":"WON"}}'

# Задачи
python3 bx24.py tasks.task.list '{"filter":{"RESPONSIBLE_ID":1}}'

# Второй портал через отдельную переменную окружения
python3 bx24.py --webhook-env BX24_TEST_WEBHOOK_URL profile
```

Параметры можно передать JSON-строкой или через stdin (`-`):

```bash
echo '{"filter":{"ID":1}}' | python3 bx24.py crm.deal.list -
```

## Безопасность

- Не коммитьте `.env`, вебхуки, токены и реальные домены внутренних порталов.
- Выдавайте вебхуку только необходимые права; не используйте администратора портала.
- Используйте только HTTPS.
- При утечке вебхука немедленно удалите/перевыпустите его в Битрикс24.

## Лицензия

MIT
