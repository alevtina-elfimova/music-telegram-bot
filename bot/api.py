import requests


ITUNES_API_URL = "https://itunes.apple.com/search"


def search_tracks(query, country="RU", limit=10):
    """Поиск музыкальных композиций через iTunes Search API"""

    params = {
        "term": query,
        "entity": "song",
        "country": country,
        "limit": limit,
    }

    try:
        response = requests.get(
            ITUNES_API_URL,
            params=params,
            timeout=10,
        )
        response.raise_for_status()

        data = response.json()
        return data.get("results", [])

    except requests.exceptions.Timeout:
        print("Превышено время ожидания ответа от API.")
    except requests.exceptions.RequestException as error:
        print(f"Ошибка при обращении к API: {error}")
    except ValueError:
        print("Не удалось обработать ответ API.")

    return []
