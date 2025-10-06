import psycopg2
from config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT


def create_tables() -> None:
    """
    Создаёт таблицы в базе данных PostgreSQL для хранения работодателей и их вакансий.

    Функция выполняет следующие действия:
        1. Подключается к базе данных, параметры подключения берутся из config.py (.env).
        2. Удаляет таблицы `vacancies` и `employers`, если они уже существуют.
        3. Создаёт таблицу `employers` для хранения информации о работодателях.
        4. Создаёт таблицу `vacancies` для хранения информации о вакансиях.
           Таблица `vacancies` связана с `employers` через внешний ключ (employer_id).

    Структура таблиц:
        employers:
            - employer_id (INT, PK) — уникальный идентификатор работодателя (из hh.ru)
            - name (VARCHAR) — название компании
            - url (TEXT) — ссылка на страницу работодателя

        vacancies:
            - vacancy_id (SERIAL, PK) — уникальный идентификатор вакансии
            - employer_id (INT, FK) — идентификатор работодателя из таблицы employers
            - name (VARCHAR) — название вакансии
            - salary_from (INT) — минимальная зарплата
            - salary_to (INT) — максимальная зарплата
            - alternate_url (TEXT) — ссылка на вакансию на hh.ru

    После успешного создания таблиц выводит сообщение в консоль:
        "✅ Таблицы успешно созданы!"
    """
    conn = psycopg2.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )
    cur = conn.cursor()

    # Таблица работодателей
    cur.execute("""
        DROP TABLE IF EXISTS vacancies;
        DROP TABLE IF EXISTS employers;
        CREATE TABLE employers (
            employer_id INT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            url TEXT
        );
    """)

    # Таблица вакансий
    cur.execute("""
        CREATE TABLE vacancies (
            vacancy_id SERIAL PRIMARY KEY,
            employer_id INT REFERENCES employers(employer_id),
            name VARCHAR(255),
            salary_from INT,
            salary_to INT,
            alternate_url TEXT
        );
    """)

    conn.commit()
    cur.close()
    conn.close()
    print("✅ Таблицы успешно созданы!")
