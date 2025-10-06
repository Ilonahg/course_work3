import psycopg2
from typing import List, Dict, Any
from config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT


def insert_employers(employers: List[Dict[str, Any]]) -> None:
    """
    Добавляет список работодателей в таблицу `employers` базы данных PostgreSQL.

    Для каждого работодателя выполняется INSERT-запрос с обработкой конфликта по первичному ключу:
    если работодатель уже существует, данные не вставляются повторно.

    Args:
        employers (List[Dict[str, Any]]): список работодателей, полученных из API hh.ru.
            Каждый элемент содержит ключи:
                - id (int): идентификатор работодателя на hh.ru.
                - name (str): название компании.
                - alternate_url (str): ссылка на страницу компании на hh.ru.

    Returns:
        None
    """
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )
    cur = conn.cursor()

    for emp in employers:
        cur.execute("""
            INSERT INTO employers (employer_id, name, url)
            VALUES (%s, %s, %s)
            ON CONFLICT (employer_id) DO NOTHING;
        """, (
            int(emp["id"]),
            emp["name"],
            emp.get("alternate_url", None)
        ))

    conn.commit()
    cur.close()
    conn.close()


def insert_vacancies(vacancies: List[Dict[str, Any]], employer_id: int) -> None:
    """
    Добавляет список вакансий в таблицу `vacancies` для конкретного работодателя.

    Args:
        vacancies (List[Dict[str, Any]]): список вакансий работодателя.
            Каждый элемент содержит ключи:
                - name (str): название вакансии.
                - salary_from (int | None): минимальная зарплата.
                - salary_to (int | None): максимальная зарплата.
                - alternate_url (str): ссылка на вакансию.
        employer_id (int): идентификатор работодателя, которому принадлежат вакансии.

    Returns:
        None
    """
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )
    cur = conn.cursor()

    for v in vacancies:
        cur.execute("""
            INSERT INTO vacancies (employer_id, name, salary_from, salary_to, alternate_url)
            VALUES (%s, %s, %s, %s, %s);
        """, (
            employer_id,
            v["name"],
            v.get("salary_from"),
            v.get("salary_to"),
            v["alternate_url"]
        ))

    conn.commit()
    cur.close()
    conn.close()
