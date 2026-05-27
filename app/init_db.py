from db import DB_CONFIG, DB_NAME, connect
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT


DOCTORS = [
    ("Петренко", "Олег", "Іванович", "лор", 14),
    ("Ковальчук", "Марина", "Степанівна", "терапевт", 11),
    ("Гнатюк", "Сергій", "Петрович", "хірург", 18),
    ("Мельник", "Ірина", "Василівна", "терапевт", 7),
]

PATIENTS = [
    ("Андрущенко", "Максим", "Олегович", "м. Київ, вул. Лісова, 12", "+380501112233", 2015, "дитяча"),
    ("Бондар", "Софія", "Ігорівна", "м. Київ, вул. Садова, 7", "+380671234501", 2012, "дитяча"),
    ("Гриценко", "Артем", "Русланович", "м. Бровари, вул. Незалежності, 4", "+380931234502", 2018, "дитяча"),
    ("Данилюк", "Олена", "Петрівна", "м. Київ, просп. Перемоги, 44", "+380501234503", 1996, "доросла"),
    ("Євтушенко", "Іван", "Миколайович", "м. Вишневе, вул. Європейська, 18", "+380631234504", 1985, "доросла"),
    ("Коваленко", "Наталія", "Сергіївна", "м. Київ, вул. Антоновича, 21", "+380971234505", 2001, "доросла"),
    ("Лисенко", "Дмитро", "Андрійович", "м. Ірпінь, вул. Центральна, 9", "+380661234506", 1978, "доросла"),
    ("Мороз", "Катерина", "Вікторівна", "м. Київ, вул. Драгоманова, 15", "+380991234507", 2005, "доросла"),
    ("Шевчук", "Павло", "Богданович", "м. Київ, вул. Ревуцького, 31", "+380501234508", 1999, "доросла"),
]

STAYS = [
    (1, "2026-01-10", 4, 1250.00, 15, 1),
    (2, "2026-01-12", 6, 1350.00, 20, 2),
    (3, "2026-01-20", 3, 1100.00, 10, 1),
    (4, "2026-02-02", 8, 1600.00, 0, 3),
    (5, "2026-02-08", 5, 1400.00, 5, 2),
    (6, "2026-02-11", 7, 1500.00, 0, 4),
    (7, "2026-02-19", 10, 1800.00, 10, 3),
    (8, "2026-03-01", 4, 1300.00, 0, 2),
    (9, "2026-03-05", 6, 1450.00, 25, 1),
    (1, "2026-03-12", 5, 1280.00, 15, 2),
    (2, "2026-03-18", 3, 1180.00, 20, 1),
    (4, "2026-04-03", 9, 1700.00, 0, 3),
    (6, "2026-04-09", 4, 1500.00, 0, 4),
    (8, "2026-04-16", 7, 1420.00, 5, 2),
    (9, "2026-04-22", 6, 1550.00, 10, 3),
    (5, "2026-05-04", 5, 1380.00, 0, 4),
    (3, "2026-05-14", 4, 1190.00, 10, 1),
]


def create_database():
    connection = psycopg2.connect(dbname="postgres", **DB_CONFIG)
    connection.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (DB_NAME,))
            if not cursor.fetchone():
                cursor.execute(f'CREATE DATABASE "{DB_NAME}"')
    finally:
        connection.close()


def create_schema(cursor):
    cursor.execute("""
        DROP TABLE IF EXISTS hospital_stays;
        DROP TABLE IF EXISTS patients;
        DROP TABLE IF EXISTS doctors;

        CREATE TABLE doctors (
            doctor_id SERIAL PRIMARY KEY,
            last_name VARCHAR(50) NOT NULL,
            first_name VARCHAR(50) NOT NULL,
            patronymic VARCHAR(50) NOT NULL,
            specialization VARCHAR(20) NOT NULL DEFAULT 'терапевт',
            experience_years INTEGER NOT NULL DEFAULT 0,
            CONSTRAINT doctors_specialization_check
                CHECK (specialization IN ('лор', 'терапевт', 'хірург')),
            CONSTRAINT doctors_experience_check
                CHECK (experience_years BETWEEN 0 AND 60)
        );

        CREATE TABLE patients (
            patient_card_number SERIAL PRIMARY KEY,
            last_name VARCHAR(50) NOT NULL,
            first_name VARCHAR(50) NOT NULL,
            patronymic VARCHAR(50) NOT NULL,
            address VARCHAR(200) NOT NULL,
            phone VARCHAR(13) NOT NULL UNIQUE,
            birth_year INTEGER NOT NULL,
            category VARCHAR(10) NOT NULL,
            CONSTRAINT patients_phone_mask_check
                CHECK (phone ~ '^\\+380[0-9]{9}$'),
            CONSTRAINT patients_birth_year_check
                CHECK (birth_year BETWEEN 1900 AND EXTRACT(YEAR FROM CURRENT_DATE)::INTEGER),
            CONSTRAINT patients_category_check
                CHECK (category IN ('дитяча', 'доросла'))
        );

        CREATE TABLE hospital_stays (
            stay_id SERIAL PRIMARY KEY,
            patient_card_number INTEGER NOT NULL,
            admission_date DATE NOT NULL DEFAULT CURRENT_DATE,
            days_in_hospital INTEGER NOT NULL,
            daily_treatment_cost NUMERIC(10, 2) NOT NULL,
            benefit_percent NUMERIC(5, 2) NOT NULL DEFAULT 0,
            doctor_id INTEGER NOT NULL,
            CONSTRAINT hospital_stays_patient_fk
                FOREIGN KEY (patient_card_number)
                REFERENCES patients(patient_card_number)
                ON UPDATE CASCADE
                ON DELETE RESTRICT,
            CONSTRAINT hospital_stays_doctor_fk
                FOREIGN KEY (doctor_id)
                REFERENCES doctors(doctor_id)
                ON UPDATE CASCADE
                ON DELETE RESTRICT,
            CONSTRAINT hospital_stays_days_check
                CHECK (days_in_hospital > 0),
            CONSTRAINT hospital_stays_cost_check
                CHECK (daily_treatment_cost > 0),
            CONSTRAINT hospital_stays_benefit_check
                CHECK (benefit_percent BETWEEN 0 AND 100)
        );
    """)


def seed_data(cursor):
    for last_name, first_name, patronymic, specialization, experience_years in DOCTORS:
        cursor.execute(
            """
            INSERT INTO doctors
                (last_name, first_name, patronymic, specialization, experience_years)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (last_name, first_name, patronymic, specialization, experience_years),
        )

    for last_name, first_name, patronymic, address, phone, birth_year, category in PATIENTS:
        cursor.execute(
            """
            INSERT INTO patients
                (last_name, first_name, patronymic, address, phone, birth_year, category)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (last_name, first_name, patronymic, address, phone, birth_year, category),
        )

    for patient_card_number, admission_date, days, daily_cost, benefit, doctor_id in STAYS:
        cursor.execute(
            """
            INSERT INTO hospital_stays
                (patient_card_number, admission_date, days_in_hospital,
                 daily_treatment_cost, benefit_percent, doctor_id)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (patient_card_number, admission_date, days, daily_cost, benefit, doctor_id),
        )


def main():
    create_database()
    with connect() as connection:
        with connection.cursor() as cursor:
            create_schema(cursor)
            seed_data(cursor)
        connection.commit()
    print(f"Базу даних {DB_NAME} створено та заповнено.")


if __name__ == "__main__":
    main()
