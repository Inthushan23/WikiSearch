import requests

from config import URL_API


def sanity_check():
    try:
        sanity = requests.get(url=f"{URL_API}/health").json()
        if sanity.get("status") == "200":
            return True
        else:
            return False

    except Exception as e:
        print(f"Error - {e}")
        return False
