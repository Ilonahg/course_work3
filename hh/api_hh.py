import requests
from typing import List, Dict, Any


class HHAPI:
    """
    Класс для работы с публичным API hh.ru.

    Позволяет получать данные о работодателях и их вакансиях.
    Использует библиотеку `requests` для выполнения HTTP-запросов.

    Атрибуты:
        BASE_URL (str): базовый URL API hh.ru.
    """

    BASE_URL = "https://api.hh.ru"

    def get_employers(self, employer_ids: List[int]) -> List[Dict[str, Any]]:
        """
        Получает данные о работодателях по их ID.

        Выполняет последовательные GET-запросы к эндпоинту `/employers/{id}`.
        Если запрос успешен (код 200), добавляет данные работодателя в список.

        Args:
            employer_ids (List[int]): список идентификаторов работодателей на hh.ru.

        Returns:
            List[Dict[str, Any]]: список словарей с данными о работодателях.
            Пример элемента списка:
            {
                "id": 1740,
                "name": "Яндекс",
                "alternate_url": "https://hh.ru/employer/1740",
                ...
            }
        """
        employers: List[Dict[str, Any]] = []
        for emp_id in employer_ids:
            resp = requests.get(f"{self.BASE_URL}/employers/{emp_id}")
            if resp.status_code == 200:
                employers.append(resp.json())
        return employers

    def get_vacancies(self, employer_id: int) -> List[Dict[str, Any]]:
        """
        Получает список вакансий конкретного работодателя.

        Делает запрос к эндпоинту `/vacancies` с параметром `employer_id`.
        Возвращает только нужные поля для проекта: id, name, salary, alternate_url.

        Args:
            employer_id (int): идентификатор работодателя на hh.ru.

        Returns:
            List[Dict[str, Any]]: список словарей с данными о вакансиях.
            Пример элемента списка:
            {
                "id": "123456",
                "name": "Python разработчик",
                "salary_from": 100000,
                "salary_to": 150000,
                "alternate_url": "https://hh.ru/vacancy/123456"
            }
        """
        vacancies: List[Dict[str, Any]] = []
        url = f"{self.BASE_URL}/vacancies"
        params = {"employer_id": employer_id, "per_page": 50}

        resp = requests.get(url, params=params)
        if resp.status_code == 200:
            data = resp.json()
            for item in data.get("items", []):
                salary = item.get("salary")
                vacancies.append({
                    "id": item["id"],
                    "name": item["name"],
                    "salary_from": salary["from"] if salary else None,
                    "salary_to": salary["to"] if salary else None,
                    "alternate_url": item["alternate_url"],
                })
        return vacancies
