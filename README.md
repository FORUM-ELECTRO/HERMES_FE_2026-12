<p align="center">
  <img src="assets/banner.svg" alt="Hermes Agent × Bitrix24" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-38bdf8.svg" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-5eead4.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Hermes-Agent-a78bfa.svg" alt="Hermes Agent">
  <img src="https://img.shields.io/badge/Bitrix24-REST%20API-f472b6.svg" alt="Bitrix24 REST API">
  <img src="https://img.shields.io/badge/dependencies-none-22c55e.svg" alt="No dependencies">
</p>

# HERMES_FE_2026-12

Минимальный набор **скиллов и скриптов для подключения Hermes Agent к корпоративному порталу Битрикс24** через входящий вебхук (REST API).

Репозиторий показывает, как дать агенту безопасный доступ к CRM, задачам и пользователям портала: без сторонних библиотек, без хранения секретов в коде и с понятным контрактом вызова.

## Схема работы

<p align="center">
  <img src="assets/flow.svg" alt="Архитектура: Hermes Agent → skill → bx24.py → webhook → Bitrix24" width="100%">
</p>

1. В Битрикс24 создаётся **входящий вебхук** от технического пользователя с минимальными правами (например, `crm`, `task`, `user`).
2. URL вебхука сохраняется в окружении Hermes как `BX24_WEBHOOK_URL` (в `/opt/data/.env` внутри Docker-контейнера Hermes).
3. Hermes загружает скилл `bitrix24` и вызывает скрипт `bx24.py` через инструмент терминала, чтобы читать и изменять CRM, задачи и пользователей портала.

Вебхук — это секрет. В репозиторий попадают только шаблоны и код; реальные URL, ключи и токены хранятся только на сервере.

## Пример сессии

<p align="center">
  <img src="assets/terminal.svg" alt="Пример вызовов bx24.py" width="100%">
</p>

## Что в репозитории

```text
.
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
├── assets/
│   ├── banner.svg
│   ├── flow.svg
│   └── terminal.svg
└── skills/
    └── bitrix24/
        ├── SKILL.md              # описание навыка для Hermes Agent
        └── scripts/
            └── bx24.py           # CLI-клиент REST API Битрикс24 (только stdlib Python)
```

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

## Возможности

- Любые REST-методы Битрикс24: `crm.*`, `tasks.*`, `user.*` и другие.
- Только стандартная библиотека Python — ничего ставить не нужно.
- Параметры JSON-строкой или через stdin (`-`).
- Несколько порталов через разные переменные окружения (`--webhook-env`).
- Понятные ошибки: HTTP-код, тело ответа и ненулевой exit code.
- Вебхук не печатается в вывод и не попадает в репозиторий.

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

MIT — см. [LICENSE](LICENSE).
