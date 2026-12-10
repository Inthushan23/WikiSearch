import math
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)
import threading
import wikipediaapi as wk


# Creation of a local storage space for each thread
_wiki_local = threading.local()


def get_wiki():
    if not hasattr(_wiki_local, "wiki"):
        _wiki_local.wiki = wk.Wikipedia(user_agent="user123", language="fr")
    return _wiki_local.wiki


# We retrieve the introductory block of a page (a summary of the topic)
@retry(
    retry=retry_if_exception_type(wk.WikiConnectionError),
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    reraise=True,
)
def get_summary(title: str, p: float = 1.0, thresh: int = math.inf):
    """Retrieve a Wikipedia page summary with an optional length reduction.

    Args:
        title (str): Title of the Wikipedia page.
        p (float): Proportion of the summary to keep if the threshold is exceeded.
        thresh (int): Maximum number of characters before applying the reduction.

    Returns:
        str | None: Page summary, optionally shortened, or None if the page does not exist.
    """
    wiki = get_wiki()
    page_py = wiki.page(title)
    if page_py.exists():
        content = page_py.summary
        if len(content) > thresh:
            return content[: int(len(content) * p)]
        else:
            return content
    else:
        return None
