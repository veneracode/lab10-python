import os

from db import connect


TABLES = ["doctors", "patients", "hospital_stays"]

REPORT_QUERIES = {
    "Пацієнти, які народилися після 1998 року": """
        SELECT
            patient_card_number,
            last_name,
            first_name,
            patronymic,
            birth_year,
            category,
            phone
        FROM patients
        WHERE birth_year > 1998
        ORDER BY last_name
    """,
    "Кількість пацієнтів кожної категорії": """
        SELECT
            category,
            COUNT(*) AS patients_count
        FROM patients
        GROUP BY category
        ORDER BY category
    """,
    "Сума лікування для кожного пацієнта": """
        SELECT
            p.patient_card_number,
            p.last_name,
            p.first_name,
            ROUND(SUM(h.days_in_hospital * h.daily_treatment_cost), 2) AS total_cost,
            ROUND(SUM(h.days_in_hospital * h.daily_treatment_cost * (1 - h.benefit_percent / 100)), 2) AS total_with_benefit
        FROM patients p
        JOIN hospital_stays h ON h.patient_card_number = p.patient_card_number
        GROUP BY p.patient_card_number, p.last_name, p.first_name
        ORDER BY p.last_name
    """,
    "Кількість звернень до кожного лікаря": """
        SELECT
            d.doctor_id,
            d.last_name,
            d.first_name,
            d.specialization,
            COUNT(h.stay_id) AS visits_count
        FROM doctors d
        LEFT JOIN hospital_stays h ON h.doctor_id = d.doctor_id
        GROUP BY d.doctor_id, d.last_name, d.first_name, d.specialization
        ORDER BY visits_count DESC, d.last_name
    """,
    "Кількість пацієнтів категорій за спеціалізаціями": """
        SELECT
            p.category,
            COUNT(DISTINCT p.patient_card_number) FILTER (WHERE d.specialization = 'лор') AS lor,
            COUNT(DISTINCT p.patient_card_number) FILTER (WHERE d.specialization = 'терапевт') AS therapist,
            COUNT(DISTINCT p.patient_card_number) FILTER (WHERE d.specialization = 'хірург') AS surgeon
        FROM patients p
        JOIN hospital_stays h ON h.patient_card_number = p.patient_card_number
        JOIN doctors d ON d.doctor_id = h.doctor_id
        GROUP BY p.category
        ORDER BY p.category
    """,
}

PARAMETER_QUERY = """
    SELECT
        h.stay_id,
        h.admission_date,
        p.last_name AS patient_last_name,
        p.first_name AS patient_first_name,
        d.last_name AS doctor_last_name,
        d.first_name AS doctor_first_name,
        d.specialization,
        h.days_in_hospital
    FROM hospital_stays h
    JOIN patients p ON p.patient_card_number = h.patient_card_number
    JOIN doctors d ON d.doctor_id = h.doctor_id
    WHERE d.specialization = %s
    ORDER BY h.admission_date, p.last_name
"""


def stringify(value):
    return "" if value is None else str(value)


def print_table(title, headers, rows):
    rows = [[stringify(value) for value in row] for row in rows]
    headers = [stringify(header) for header in headers]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in rows)) if rows else len(headers[index])
        for index in range(len(headers))
    ]

    separator = "+-" + "-+-".join("-" * width for width in widths) + "-+"
    header_line = "| " + " | ".join(headers[index].ljust(widths[index]) for index in range(len(headers))) + " |"

    print()
    print(title)
    print(separator)
    print(header_line)
    print(separator)
    for row in rows:
        print("| " + " | ".join(row[index].ljust(widths[index]) for index in range(len(headers))) + " |")
    print(separator)


def fetch_all(cursor, query, params=None):
    cursor.execute(query, params or ())
    headers = [column.name for column in cursor.description]
    rows = cursor.fetchall()
    return headers, rows


def print_structure(cursor, table_name):
    cursor.execute(
        """
        SELECT
            c.column_name,
            c.data_type,
            c.character_maximum_length,
            c.numeric_precision,
            c.numeric_scale,
            c.is_nullable,
            c.column_default,
            COALESCE(tc.constraint_type, '') AS constraint_type
        FROM information_schema.columns c
        LEFT JOIN information_schema.key_column_usage kcu
            ON c.table_schema = kcu.table_schema
            AND c.table_name = kcu.table_name
            AND c.column_name = kcu.column_name
        LEFT JOIN information_schema.table_constraints tc
            ON kcu.constraint_schema = tc.constraint_schema
            AND kcu.constraint_name = tc.constraint_name
        WHERE c.table_schema = 'public' AND c.table_name = %s
        ORDER BY c.ordinal_position, tc.constraint_type
        """,
        (table_name,),
    )
    headers = [column.name for column in cursor.description]
    print_table(f"Структура таблиці: {table_name}", headers, cursor.fetchall())


def print_data(cursor, table_name):
    headers, rows = fetch_all(cursor, f"SELECT * FROM {table_name} ORDER BY 1")
    print_table(f"Дані таблиці: {table_name}", headers, rows)


def main():
    specialization = os.getenv("DOCTOR_SPECIALIZATION", "терапевт")

    with connect() as connection:
        with connection.cursor() as cursor:
            for table_name in TABLES:
                print_structure(cursor, table_name)
                print_data(cursor, table_name)

            for title, query in REPORT_QUERIES.items():
                headers, rows = fetch_all(cursor, query)
                print_table(f"Запит: {title}", headers, rows)

            headers, rows = fetch_all(cursor, PARAMETER_QUERY, (specialization,))
            print_table(f"Запит з параметром: звернення до спеціалізації '{specialization}'", headers, rows)


if __name__ == "__main__":
    main()
