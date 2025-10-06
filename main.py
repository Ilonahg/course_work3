from hh.api_hh import HHAPI
from hh.data_loader import insert_employers, insert_vacancies
from db.create_db import create_tables
from db.db_manager import DBManager


def main() -> None:
    """
    Главная функция проекта по сбору и анализу данных о вакансиях с hh.ru.

    Основные шаги выполнения программы:
        1. Создаёт таблицы в базе данных PostgreSQL.
        2. Получает данные о работодателях с помощью API hh.ru.
        3. Сохраняет работодателей и их вакансии в базу данных.
        4. Выполняет аналитические SQL-запросы через класс DBManager:
           - Выводит компании и количество вакансий у каждой.
           - Выводит среднюю зарплату по всем вакансиям.
           - Находит вакансии с зарплатой выше средней.
           - Выводит вакансии по ключевому слову "Python".

    Returns:
        None
    """
    print("Создание таблиц...")
    create_tables()

    # Получение данных через API hh.ru
    hh = HHAPI()
    employer_ids = [1740, 3529, 78638, 2748, 7864, 4934, 2500, 3676, 733, 4219]  # 10 компаний

    employers = hh.get_employers(employer_ids)
    insert_employers(employers)

    # Получение и запись вакансий для каждой компании
    for emp_id in employer_ids:
        vacancies = hh.get_vacancies(emp_id)
        insert_vacancies(vacancies, emp_id)

    # Работа с базой данных
    db = DBManager()

    print("\n📊 Компании и количество вакансий:")
    for name, count in db.get_companies_and_vacancies_count():
        print(f"{name}: {count}")

    avg_salary = db.get_avg_salary()
    print(f"\n💰 Средняя зарплата: {avg_salary:.2f}" if avg_salary else "\n💰 Средняя зарплата: нет данных")

    print("\n📈 Вакансии с зарплатой выше средней:")
    for vacancy in db.get_vacancies_with_higher_salary():
        title, company, salary, link = vacancy
        print(f"{title} — {company}: {salary:.0f} руб. ({link})")

    print("\n🔍 Вакансии по ключевому слову 'Python':")
    for company, title, link in db.get_vacancies_with_keyword("Python"):
        print(f"{company} — {title} ({link})")


if __name__ == "__main__":
    """
    Точка входа в программу.
    При запуске модуля напрямую (через `python main.py`) вызывается функция main().
    """
    main()
