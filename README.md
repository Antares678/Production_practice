# GIS Building API

REST API для работы с геоданными зданий на базе Django + PostGIS.

## Стек

- Python 3.13
- Django 6
- Django REST Framework
- djangorestframework-gis
- PostgreSQL 18 + PostGIS 3.6.2
- GDAL 3.12.4 (через OSGeo4W)

## Установка

1. Клонировать репозиторий
2. Создать и активировать виртуальное окружение
3. Установить зависимости:
pip install django djangorestframework djangorestframework-gis psycopg2-binary django-filter python-dotenv
4. Создать базу данных PostgreSQL и подключить расширение PostGIS
5. Создать файл `.env` в корне проекта:
DB_PASSWORD=твой_пароль
6. Применить миграции:
python manage.py migrate

## API

Base URL: `/api/buildings/`

| Метод | URL | Описание |
|-------|-----|----------|
| GET | /api/buildings/ | Список всех зданий (FeatureCollection) |
| POST | /api/buildings/ | Создать здание |
| GET | /api/buildings/{id}/ | Получить здание (Feature) |
| PUT | /api/buildings/{id}/ | Обновить здание |
| DELETE | /api/buildings/{id}/ | Удалить здание |

## Фильтры

| Параметр | Описание |
|----------|----------|
| `min_area` | Минимальная площадь в кв. метрах |
| `max_area` | Максимальная площадь в кв. метрах |
| `lon` | Долгота точки |
| `lat` | Широта точки |
| `radius` | Радиус в метрах |

## Тесты
python manage.py test buildings