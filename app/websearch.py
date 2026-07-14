from ddgs import DDGS

from app.logging import logger


def search_web(query: str, max_results: int = 3) -> list[dict]:
    """
    Search the web using DuckDuckGo.

    Args:
        query: Search query string
        max_results: Maximum number of results to return

    Returns:
        List of dicts with 'title', 'href', and 'body' keys
    """
    try:
        ddg = DDGS()
        results = ddg.text(query, max_results=max_results)

        formatted = []
        for r in results:
            formatted.append({
                "title": r.get("title", ""),
                "url": r.get("href", ""),
                "snippet": r.get("body", "")
            })

        logger.info(f"Web search for '{query}' returned {len(formatted)} results")
        return formatted

    except Exception as e:
        logger.error(f"Web search error: {e}")
        return []


def format_search_results(results: list[dict]) -> str:
    """Format search results as a string for LLM context."""
    if not results:
        return "No web results found."

    formatted = "Web Search Results:\n\n"

    for i, r in enumerate(results, 1):
        formatted += f"{i}. {r['title']}\n"
        formatted += f"   URL: {r['url']}\n"
        formatted += f"   {r['snippet']}\n\n"

    return formatted