# Приватна поліклініка: PostgreSQL + Docker + Python

Проєкт виконує завдання для предметної області `Приватна поліклініка`.

## Склад

- `docker-compose.yml` - контейнери PostgreSQL, pgAdmin та Python-застосунку.
- `app/init_db.py` - створює базу `private_clinic_db`, таблиці, ключі, зв'язки, обмеження та дані.
- `app/print_report.py` - виводить структуру таблиць, дані та результати запитів у форматованому вигляді.
- `.gitignore` - виключає кеші, віртуальні середовища та локальні папки з даними Docker.

## Таблиці

### `doctors`

Лікарі: код лікаря, ПІБ, спеціалізація, стаж роботи.

Обмеження:

- `doctor_id` - первинний ключ, лічильник.
- `specialization` - тільки `лор`, `терапевт`, `хірург`; значення за замовченням `терапевт`.
- `experience_years` - від 0 до 60; значення за замовченням `0`.

### `patients`

Пацієнти: номер карточки, ПІБ, адреса, телефон, рік народження, категорія.

Обмеження:

- `patient_card_number` - первинний ключ, лічильник.
- `phone` - унікальний телефон за маскою `+380XXXXXXXXX`.
- `birth_year` - від 1900 до поточного року.
- `category` - тільки `дитяча` або `доросла`.

### `hospital_stays`

Прибування в стаціонарі: код прибування, пацієнт, дата надходження, кількість днів, вартість дня, пільга, лікар.

Обмеження:

- `stay_id` - первинний ключ, лічильник.
- `patient_card_number` - зовнішній ключ на `patients`.
- `doctor_id` - зовнішній ключ на `doctors`.
- `admission_date` - за замовченням поточна дата.
- `days_in_hospital` - більше 0.
- `daily_treatment_cost` - більше 0.
- `benefit_percent` - від 0 до 100; значення за замовченням `0`.

## Дані

Скрипт додає:

- 4 лікаря;
- 9 пацієнтів;
- 17 звернень до лікарні.

## Запити

У `print_report.py` реалізовано:

- пацієнти, які народилися після 1998 року, з сортуванням за прізвищем;
- кількість пацієнтів дитячої та дорослої категорій;
- сума лікування і сума з урахуванням пільги для кожного пацієнта;
- звернення до лікаря заданої спеціалізації через параметр `DOCTOR_SPECIALIZATION`;
- кількість звернень до кожного лікаря;
- перехресний запит: кількість пацієнтів категорій, які лікувалися у лора, терапевта, хірурга.

## Запуск

```bash
docker compose up --build
```

Python-контейнер створить і заповнить БД, після чого надрукує всі таблиці та запити в консоль.

Повторний запуск тільки Python-звіту та ініціалізації:

```bash
docker compose run --rm app
```

Запуск PostgreSQL і pgAdmin у фоні:

```bash
docker compose up -d postgres pgadmin
```

## pgAdmin

Адреса: <http://localhost:8080>

Дані входу:

- Email: `admin@example.com`
- Password: `admin`

Параметри підключення до PostgreSQL у pgAdmin:

- Host name/address: `postgres`
- Port: `5432`
- Maintenance database: `private_clinic_db`
- Username: `postgres`
- Password: `postgres`

## GitHub

```bash
git init
git add .
git commit -m "Add private clinic database project"
git branch -M main
git remote add origin https://github.com/<username>/<repo>.git
git push -u origin main
```
