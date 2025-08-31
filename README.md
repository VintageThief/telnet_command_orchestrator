# Telnet Command Orchestrator

**Telnet Command Orchestrator** — это API на FastAPI для асинхронного выполнения команд через Telnet. Проект позволяет отправлять список команд на удалённый Telnet-сервер, отслеживать статус выполнения и получать результаты.

Подходит для автоматизации взаимодействия с устаревшими или специализированными системами, поддерживающими Telnet.

---

## Стек

- **FastAPI** — современный веб-фреймворк с поддержкой асинхронности и автоматической документацией (Swagger UI)
- **Celery + Redis** — фоновые задачи для асинхронного выполнения команд
- **PostgreSQL** — хранение истории выполнения команд
- **Docker & Docker Compose** — контейнеризация и оркестрация сервисов
- **SQLAlchemy 2.0 (Async)** — ORM для работы с БД
- **telnetlib3** — асинхронный Telnet-клиент

---

## Бытрый старт

### 1. Клонируй репозиторий

```bash
git clone https://github.com/VintageThief/telnet_command_orchestrator.git
cd telnet_command_orchestrator
```

### 2. Настройка через .env
Для удобства и безопасности все конфигурационные параметры вынесены в файл '.env'

Необходимо создать .env файл в корне проекта перед началом работы.

Пример содержимого файла:
```bash
# База данных
POSTGRES_USER=user
POSTGRES_PASSWORD=password
POSTGRES_DB=commands_db

# SQLAlchemy
DATABASE_URL=postgresql+asyncpg://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres:5432/${POSTGRES_DB}

# Redis
REDIS_URL=redis://redis:6379/0

# Telnet-сервер
TELNET_HOST=telnet-test-server
TELNET_PORT=23
TELNET_USERNAME=testuser
TELNET_PASSWORD=testpass
```

### 3. Запусти сервисы через Docker Compose
```bash
docker-compose up --build
```

После запуска будут доступны:
- **API** - http://localhost:8000
- **SwaggerUI** - http://localhost:8000/docs
- **Redis** - redis://redis:6379/0
- **PostgreSQL** - postgresql://user:password@localhost:5432/commands_db


---

## API Endpoints

### Выполнить команды (асинхронно)

```bash
curl -X POST "http://localhost:8000/command?async=1" \
     -H "Content-Type: application/json" \
     -d '{"userId": 1, "commands": ["ls", "echo Hello", "pwd"]}'
```

### Получить результат выполнения команды

```bash
curl -X GET "http://localhost:8000/command/<executionId>"
```
Пример ответа:
```bash
{
  "executionId": "uuid",
  "userId": 1,
  "result": ["file1.txt", "Hello", "/home/testuser"],
  "status": "Success"
}
```

### Получить список выполненных команд (с пагинацией)
```bash
curl -X GET "http://localhost:8000/command?page=1&size=10"
```

---

## Конфигурация

Переменные окружения задаются в `docker-compose.yml`, но при необходимости можно использовать `.env` файл (уже добавлен в `.gitignore`).

| Переменная         | Описание             | По умолчанию |
|--------------------|----------------------|-------------|
| `DATABASE_URL`     | Адрес PostgreSQL     | `postgresql+asyncpg://user:password@postgres:5432/commands_db` |
| `REDIS_URL`        | Адрес Redis          | `redis://redis:6379/0` |
| `TELNET_HOST`      | Telnet-сервер        | `telnet-test-server` |
| `TELNET_PORT`      | Порт Telnet          | `23` |
| `TELNET_USERNAME`  | Логин                | `testuser` |
| `TELNET_PASSWORD`  | Пароль               | `testpass` |

---

## Тестовый Telnet-сервер

Проект включает тестовый Telnet-сервер (через `telnet-test-server`), который:
- Принимает логин/пароль
- Обрабатывает команды `ls`, `pwd`, `echo`
- Имитирует стандартный Unix-терминал

---

## ⚙️ Конфигурация

Переменные окружения задаются в `docker-compose.yml`, но при необходимости можно использовать `.env` файл (уже добавлен в `.gitignore`).

| Переменная         | Описание             | По умолчанию |
|--------------------|----------------------|-------------|
| `DATABASE_URL`     | Адрес PostgreSQL     | `postgresql+asyncpg://user:password@postgres:5432/commands_db` |
| `REDIS_URL`        | Адрес Redis          | `redis://redis:6379/0` |
| `TELNET_HOST`      | Telnet-сервер        | `telnet-test-server` |
| `TELNET_PORT`      | Порт Telnet          | `23` |
| `TELNET_USERNAME`  | Логин                | `testuser` |
| `TELNET_PASSWORD`  | Пароль               | `testpass` |

---

## 🧪 Тестовый Telnet-сервер

Проект включает тестовый Telnet-сервер (через `telnet-test-server`), который:
- Принимает логин/пароль
- Обрабатывает команды `ls`, `pwd`, `echo`
- Имитирует стандартный Unix-терминал

---

## 📂 Структура проекта

```bash
.
├── app/
│ ├── main.py # FastAPI приложение
│ ├── models.py # Модели SQLAlchemy
│ ├── schemas.py # Pydantic-схемы
│ ├── database.py # Подключение к БД
│ ├── tasks.py # Celery-задачи
│ └── telnet_client.py # Асинхронный Telnet-клиент
├── docker-compose.yml # Оркестрация сервисов
├── Dockerfile # Сборка приложения
├── requirements.txt # Зависимости
├── .gitignore # Игнорируемые файлы
└── README.md # Этот файл
```

---

## Игнорируемые файлы

Файл `.gitignore` уже настроен и включает:
- Временные и системные файлы
- IDE-файлы (например, `.idea/`)
- Виртуальные окружения (`.venv/`, `env/`)
- Логи и кэш Python

---

## Автор

Спасибо за интерес к проекту если будут какие-то вопросы -- обращайтесь :)


