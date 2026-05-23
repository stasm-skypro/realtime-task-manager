# Диспетчер задач в режиме реального времени #

## Структура проекта ##

```json
project/
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── endpoints/
│   │   │   ├── __init__.py
│   │   │   ├── tasks.py
│   │   │   └── users.py
│   │   └── schemas/
│   │       ├── __init__.py
│   │       ├── task.py
│   │       └── user.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   └── security.py
│   ├── db/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   └── database.py
│   └── __init__.py
├── tests/
│   ├── __init__.py
│   ├── test_endpoints.py
│   └── test_models.py
├── .env
├── .gitignore
├── main.py
├── pyproject.toml
├── README.md
└── requirements.txt
```