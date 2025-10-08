import pytest
from decimal import Decimal
from db.db_manager import DBManager


@pytest.fixture
def db():
    """Создаёт экземпляр класса DBManager с подключением к базе данных"""
    return DBManager()


def test_get_companies_and_vacancies_count(db):
    """Проверка, что метод возвращает список компаний и количества вакансий"""
    result = db.get_companies_and_vacancies_count()
    assert isinstance(result, list)


def test_get_avg_salary(db):
    """Проверка, что метод возвращает число (int, float, Decimal) или None"""
    avg_salary = db.get_avg_salary()
    assert (isinstance(avg_salary, (int, float, Decimal)) or avg_salary is None)


def test_get_vacancies_with_keyword(db):
    """Проверка поиска вакансий по ключевому слову"""
    result = db.get_vacancies_with_keyword('python')
    assert isinstance(result, list)
