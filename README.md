# AutoMaster API

REST API для автоматизации работы автомобильной мастерской. Проект реализован на Django и Django REST Framework. Для хранения основных данных используется PostgreSQL, а для записи и получения показаний устройств — InfluxDB.

## Возможности

- ведение клиентов и их автомобилей;
- учёт сотрудников, должностей и ремонтных постов;
- управление справочником услуг;
- создание заказов-нарядов и добавление в них услуг и запчастей;
- расчёт стоимости работ и запчастей с учётом скидки;
- учёт складских остатков и складских операций: поступление, резервирование, снятие резерва, выдача в ремонт и списание;
- оформление заявок на закупку и учёт платежей;
- регистрация устройств и передача/получение показаний датчиков через InfluxDB;
- интерактивная документация API в Swagger UI и ReDoc.

## Технологии

- Python 3.11
- Django 4.2.3
- Django REST Framework 3.14.0
- PostgreSQL (в локальной среде разработки использовалась версия 17)
- InfluxDB 2.x (в локальной среде разработки использовалась версия 2.10.3)
- `influxdb-client`
- `django-filter`
- `drf-spectacular` и `drf-spectacular-sidecar` для OpenAPI, Swagger UI и ReDoc

## Структура проекта

```text
smarthome-drf/
├── devices/             # устройства и работа с показаниями InfluxDB
├── workshop_app/        # предметная область автомастерской
├── smarthome/           # настройки и URL-конфигурация Django
├── manage.py
├── requirements.txt
├── schema.yml           # сгенерированная OpenAPI-спецификация
└── README.md
```

## Требования

Для запуска потребуются:

- Python 3.11;
- PostgreSQL;
- InfluxDB 2.x;
- pip.

Ниже приведены команды для Windows PowerShell.

## Установка

1. Склонируйте репозиторий и перейдите в каталог проекта:

   ```powershell
   git clone <URL-репозитория>
   cd smarthome-drf
   ```

2. Создайте и активируйте виртуальное окружение:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Установите зависимости:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

## Настройка переменных окружения

В корне проекта, рядом с `manage.py`, создайте файл `.env`. Не добавляйте настоящий `.env` в Git: он содержит секретные параметры подключения.

Пример содержимого `.env`:

```dotenv
DJANGO_SECRET_KEY=replace-with-a-long-random-secret

DB_NAME=your_postgresql_database
DB_USER=your_postgresql_user
DB_PASSWORD=your_postgresql_password
DB_HOST=localhost
DB_PORT=5432

INFLUXDB_URL=http://localhost:8086
INFLUXDB_ORG=automaster
INFLUXDB_BUCKET=smarthome
INFLUXDB_TOKEN=replace-with-your-influxdb-api-token
```

Укажите фактические имя базы, пользователя и пароль PostgreSQL, созданные в вашей среде. Значения `INFLUXDB_ORG` и `INFLUXDB_BUCKET` должны совпадать с организацией и bucket, созданными в InfluxDB. Вместо примера `INFLUXDB_TOKEN` укажите собственный API-токен InfluxDB.

Django загружает переменные из `.env`. Конфигурация PostgreSQL использует `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST` и `DB_PORT`. Модуль `devices/influx.py` использует `INFLUXDB_URL`, `INFLUXDB_ORG`, `INFLUXDB_BUCKET` и `INFLUXDB_TOKEN`.

### PostgreSQL

1. Установите и запустите службу PostgreSQL.
2. Создайте базу данных и пользователя либо используйте уже созданные.
3. Внесите параметры подключения в `.env`.
4. Убедитесь, что пользователь имеет необходимые права на базу данных.

Для запуска тестов Django создаёт временную тестовую базу. Поэтому роль PostgreSQL, указанная в `DB_USER`, должна иметь право `CREATEDB`. При необходимости администратор PostgreSQL может выдать это право командой:

```sql
ALTER ROLE имя_пользователя CREATEDB;
```

### InfluxDB

1. Установите и запустите InfluxDB 2.x.
2. Откройте веб-интерфейс InfluxDB, обычно доступный по адресу `http://localhost:8086`.
3. Создайте или выберите организацию и bucket.
4. Создайте API-токен с правами, необходимыми приложению для записи и чтения данных.
5. Укажите URL, организацию, bucket и токен в `.env`.

В текущей конфигурации локальной разработки использовались URL `http://localhost:8086`, организация `automaster` и bucket `smarthome`. API-токен индивидуален для каждой установки и не должен публиковаться.

## Запуск приложения

1. Убедитесь, что PostgreSQL и InfluxDB запущены, а `.env` заполнен.
2. Выполните проверку конфигурации Django:

   ```powershell
   python manage.py check
   ```

3. Примените миграции:

   ```powershell
   python manage.py migrate
   ```

4. При необходимости создайте учётную запись администратора:

   ```powershell
   python manage.py createsuperuser
   ```

5. Запустите сервер разработки:

   ```powershell
   python manage.py runserver 8001
   ```

После запуска сервер будет доступен по адресу `http://127.0.0.1:8001/`.

## Документация API

После запуска Django-сервера доступны следующие адреса:

| Адрес | Назначение |
|---|---|
| `http://127.0.0.1:8001/api/` | Корневой список API-маршрутов |
| `http://127.0.0.1:8001/api/schema/` | OpenAPI-схема |
| `http://127.0.0.1:8001/api/docs/` | Swagger UI |
| `http://127.0.0.1:8001/api/redoc/` | ReDoc |

Файл `schema.yml` можно пересоздать из корневого каталога проекта:

```powershell
python manage.py spectacular --file schema.yml --validate
```

## Тестирование и проверки

Проверка конфигурации Django:

```powershell
python manage.py check
```

Проверка совместимости установленных Python-зависимостей:

```powershell
python -m pip check
```

Запуск тестов приложения `devices`:

```powershell
python manage.py test devices
```

В локальной проверке команда `python manage.py test devices` обнаружила и успешно выполнила 4 теста. Для запуска тестов роль PostgreSQL должна иметь право создавать тестовую базу данных.

## Безопасность

- Не публикуйте `.env`, API-токен InfluxDB, пароль PostgreSQL и секретный ключ Django.
- Храните реальные значения секретов только в переменных окружения.
- Не используйте `DEBUG = True` и тестовый `SECRET_KEY` в производственной среде.
- Для развёртывания настройте `ALLOWED_HOSTS`, HTTPS и отдельные секреты для целевого окружения.

## Примечание

`runserver` предназначен для локальной разработки. Для промышленного развёртывания потребуется отдельная конфигурация веб-сервера и процессного сервера, а также настройка безопасного хранения секретов.
