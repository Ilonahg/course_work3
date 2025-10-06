import psycopg2
from typing import List, Tuple, Optional, cast
from config import DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT


class DBManager:
    """
    Класс для работы с базой данных hh_vacancies.

    Обеспечивает подключение к PostgreSQL и выполнение SQL-запросов
    для получения аналитических данных о работодателях и вакансиях.
    """

    def __init__(self) -> None:
        """Инициализация подключения к базе данных PostgreSQL."""
        self.conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            host=DB_HOST,
            port=DB_PORT
        )

    def get_companies_and_vacancies_count(self) -> List[Tuple[str, int]]:
        """
        Получает список всех компаний и количество вакансий у каждой.

        Returns:
            List[Tuple[str, int]]: список кортежей (название компании, количество вакансий)
        """
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, COUNT(v.vacancy_id)
                FROM employers e
                LEFT JOIN vacancies v ON e.employer_id = v.employer_id
                GROUP BY e.name;
            """)
            return cast(List[Tuple[str, int]], cur.fetchall())

    def get_all_vacancies(self) -> List[Tuple[str, str, Optional[int], Optional[int], str]]:
        """
        Получает список всех вакансий с указанием компании, зарплаты и ссылки.

        Returns:
            List[Tuple[str, str, Optional[int], Optional[int], str]]:
                (компания, вакансия, зарплата от, зарплата до, ссылка)
        """
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.name, v.salary_from, v.salary_to, v.alternate_url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id;
            """)
            return cast(List[Tuple[str, str, Optional[int], Optional[int], str]], cur.fetchall())

    def get_avg_salary(self) -> Optional[float]:
        """
        Вычисляет среднюю зарплату по всем вакансиям, где указаны salary_from и salary_to.

        Returns:
            Optional[float]: средняя зарплата, если данные есть, иначе None.
        """
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT AVG((salary_from + salary_to)/2)
                FROM vacancies
                WHERE salary_from IS NOT NULL AND salary_to IS NOT NULL;
            """)
            result = cur.fetchone()
            return result[0] if result and result[0] is not None else None

    def get_vacancies_with_higher_salary(self) -> List[Tuple[str, str, float, str]]:
        """
        Получает список вакансий, у которых зарплата выше средней по всем вакансиям.

        Returns:
            List[Tuple[str, str, float, str]]:
                (вакансия, компания, средняя зарплата, ссылка)
        """
        avg = self.get_avg_salary()
        if avg is None:
            return []

        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT v.name, e.name, (v.salary_from + v.salary_to)/2 AS avg_salary, v.alternate_url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                WHERE (v.salary_from + v.salary_to)/2 > %s;
            """, (avg,))
            return cast(List[Tuple[str, str, float, str]], cur.fetchall())

    def get_vacancies_with_keyword(self, keyword: str) -> List[Tuple[str, str, str]]:
        """
        Получает список всех вакансий, в названии которых содержится указанное ключевое слово.

        Args:
            keyword (str): слово или часть слова для поиска.

        Returns:
            List[Tuple[str, str, str]]:
                (компания, вакансия, ссылка)
        """
        with self.conn.cursor() as cur:
            cur.execute("""
                SELECT e.name, v.name, v.alternate_url
                FROM vacancies v
                JOIN employers e ON v.employer_id = e.employer_id
                WHERE LOWER(v.name) LIKE %s;
            """, (f"%{keyword.lower()}%",))
            return cast(List[Tuple[str, str, str]], cur.fetchall())
