import logging
import requests
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


class CodeforcesParser:
    """
    Класс для получения данных о задачах с официального API Codeforces.
    Использует метод problemset.problems.
    """

    BASE_URL = "https://codeforces.com/api/problemset.problems"

    def __init__(self):
        self.session = requests.Session()

    def fetch_problems(self) -> List[Dict[str, Any]]:
        """
        Загружает список всех задач с Codeforces.
        Объединяет информацию о задачах (problems) и статистику (problemStatistics).
        """
        try:
            logger.info("Отправка запроса к API Codeforces...")
            response = self.session.get(self.BASE_URL, timeout=15)
            response.raise_for_status()

            data = response.json()

            if data.get("status") != "OK":
                logger.error(
                    f"Ошибка API Codeforces: "
                    f"{data.get('comment', 'Неизвестная ошибка')}"
                )
                return []

            result = data.get("result", {})
            problems = result.get("problems", [])
            stats = result.get("problemStatistics", [])

            # Создаем словарь для быстрого поиска статистики по (contestId, index)
            stats_dict = {
                (s.get("contestId"), s.get("index")): s.get("solvedCount", 0)
                for s in stats
            }

            parsed_tasks = []
            for p in problems:
                contest_id = p.get("contestId")
                index = p.get("index")

                # Если у задачи нет contestId (например, задачи из gym), пропускаем
                if contest_id is None:
                    continue

                # Получаем количество решений из словаря
                solved_count = stats_dict.get((contest_id, index), 0)

                # Извлекаем сложность (rating). Если нет, ставим 0 или пропускаем
                difficulty = p.get("rating", 0)

                parsed_tasks.append(
                    {
                        "contest_id": contest_id,
                        "index": index,
                        "name": p.get("name", ""),
                        "difficulty": difficulty,
                        "solved_count": solved_count,
                        "topics": p.get("tags", []),
                    }
                )

            logger.info(f"Успешно обработано {len(parsed_tasks)} задач.")
            return parsed_tasks

        except requests.exceptions.RequestException as e:
            logger.error(f"Ошибка сети при запросе к Codeforces: {e}")
            return []
        except Exception as e:
            logger.error(f"Неизвестная ошибка при парсинге: {e}")
            return []


# Блок для ручной проверки
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    parser = CodeforcesParser()
    tasks = parser.fetch_problems()
    if tasks:
        print(f"Пример первой задачи: {tasks[0]}")
        print(f"Всего задач: {len(tasks)}")
