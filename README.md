# Диспетчер задач в режиме реального времени #

## Структура проекта ##

```json
project/
├── app/
│   ├── api/
│   │   ├── endpoints/
│   │   │   ├── tasks.py
│   │   │   └── users.py
│   │   └── schemas/
│   │       ├── task.py
│   │       └── user.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── tasks.py
│   │   └── users.py
│   │
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── tasks.py
│   │   └── users.py
│   │
│   ├── db/
│   │   ├── database.py
│   │   ├── models.py
│   │   └── session.py
│   │
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   │
│   └── __init__.py
│
├── tests/
│   ├── repositories/
│   ├── services/
│   ├── api/
│   └── ...
│
├── .env
├── .gitignore
├── main.py
├── requirements.txt
├── README.md
├── pyrightconfig.json
└── pyproject.toml
```