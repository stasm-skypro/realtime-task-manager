# Диспетчер задач в режиме реального времени #

## Структура проекта ##

```json
project/
├── app/
│   ├── db/
│   │   └── database.py
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   ├── tasks/
│   │   ├── api/
│   │   ├── service/
│   │   ├── repository/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── exceptions/
│   │   └── websocket/
│   ├── users/
│   │   ├── api/
│   │   ├── service/
│   │   ├── repository/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── exceptions/
│   └── __init__.py
│
├── tests/
│   ├── conftest
│   ├── models/
│   └── api/
│
├── .env
├── .gitignore
├── main.py
├── requirements.txt
├── README.md
├── pyrightconfig.json
└── pyproject.toml
```
