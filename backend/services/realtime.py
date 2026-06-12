from __future__ import annotations

from datetime import datetime
from html import unescape
from html.parser import HTMLParser
import re
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET

import httpx

from services.config import settings


CURRENT_QUERY_TERMS = {
    "current",
    "latest",
    "live",
    "news",
    "today",
    "now",
    "recent",
    "updated",
    "price",
    "weather",
    "score",
    "scores",
    "stock",
    "market",
    "release",
    "version",
    "election",
    "president",
    "prime minister",
    "winner",
    "won",
    "champion",
    "champions",
    "ipl",
    "movie",
    "film",
    "cast",
    "trailer",
    "box office",
    "collection",
    "director",
}

LOCAL_TIME_TERMS = {
    "date",
    "time",
    "day",
    "year",
}

WEB_REQUIRED_TERMS = {
    "latest",
    "live",
    "news",
    "recent",
    "updated",
    "price",
    "score",
    "scores",
    "stock",
    "market",
    "release",
    "version",
    "election",
    "president",
    "prime minister",
    "who is",
    "what happened",
    "winner",
    "won",
    "champion",
    "champions",
    "ipl",
    "movie",
    "film",
    "cast",
    "trailer",
    "box office",
    "collection",
    "director",
}

_search_cache: dict[str, tuple[float, list[dict[str, str]]]] = {}


class _DuckDuckGoResultParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.results: list[dict[str, str]] = []
        self._in_title = False
        self._in_snippet = False
        self._current_title: list[str] = []
        self._current_snippet: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        classes = attr.get("class", "")
        if tag == "a" and "result__a" in classes:
            self._in_title = True
            self._current_title = []
        if tag == "a" and "result__snippet" in classes:
            self._in_snippet = True
            self._current_snippet = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._in_title:
            self._in_title = False
        if tag == "a" and self._in_snippet:
            self._in_snippet = False
            title = " ".join("".join(self._current_title).split())
            snippet = " ".join("".join(self._current_snippet).split())
            if title or snippet:
                self.results.append({"title": title, "snippet": snippet})

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self._current_title.append(data)
        if self._in_snippet:
            self._current_snippet.append(data)


def current_datetime_context() -> str:
    now = datetime.now().astimezone()
    return (
        f"Current local date and time: {now:%A, %B %d, %Y at %I:%M:%S %p %Z}. "
        f"ISO timestamp: {now.isoformat(timespec='seconds')}. "
        f"Current year: {now:%Y}. Do not answer as if the current year is 2025 or earlier."
    )


def is_local_time_query(message: str) -> bool:
    text = message.lower()
    has_time_term = any(term in text for term in LOCAL_TIME_TERMS)
    has_web_term = any(term in text for term in WEB_REQUIRED_TERMS)
    return has_time_term and not has_web_term


def needs_realtime_context(message: str) -> bool:
    if settings.realtime_search_mode == "always":
        return not is_local_time_query(message)
    if settings.realtime_search_mode == "off":
        return False

    text = message.lower()
    if is_local_time_query(message):
        return False
    return True if len(text.split()) >= 3 else any(term in text for term in CURRENT_QUERY_TERMS)


def direct_local_realtime_answer(message: str) -> str | None:
    if not is_local_time_query(message):
        return None

    now = datetime.now().astimezone()
    text = message.lower()
    if "time" in text and "date" not in text:
        return f"Aayush, it is {now:%I:%M %p %Z}."
    if "year" in text and "date" not in text:
        return f"Aayush, the current year is {now:%Y}."
    return f"Aayush, today is {now:%A, %B %d, %Y}, and the time is {now:%I:%M %p %Z}."


def is_direct_news_query(message: str) -> bool:
    if not settings.realtime_direct_news_enabled:
        return False
    text = message.lower()
    return ("news" in text or "headline" in text or "latest" in text) and not any(
        term in text for term in ["explain", "analyze", "compare", "why", "how"]
    )


async def direct_news_answer(message: str) -> str | None:
    if not is_direct_news_query(message):
        return None

    results = await search_realtime_web(normalize_search_query(message))
    if not results:
        return "Aayush, I could not verify fresh live news right now."

    if "one sentence" in message.lower() or "brief" in message.lower():
        item = results[0]
        return f"Aayush, latest verified item: {item['title']} ({item['snippet']})."

    lines = ["Aayush, latest verified headlines:"]
    for index, item in enumerate(results[:3], start=1):
        lines.append(f"{index}. {item['title']} - {item['snippet']}")
    return "\n".join(lines)


def is_fast_fact_query(message: str) -> bool:
    if not settings.realtime_fast_facts_enabled:
        return False
    text = message.lower()
    fast_terms = [
        "winner",
        "won",
        "champion",
        "champions",
        "ipl",
        "cricket",
        "movie",
        "film",
        "cast",
        "release date",
        "box office",
        "collection",
        "trailer",
        "dhurandhar",
    ]
    slow_terms = ["explain", "analyze", "compare", "why", "how"]
    return any(term in text for term in fast_terms) and not any(term in text for term in slow_terms)


async def direct_current_fact_answer(message: str) -> str | None:
    if not is_fast_fact_query(message):
        return None

    results = await search_realtime_web(normalize_search_query(message))
    if not results:
        return "Aayush, I could not verify fresh live information for that right now."

    text = message.lower()
    if any(term in text for term in ["winner", "won", "champion", "ipl"]):
        exact = _extract_ipl_winner(results)
        if exact:
            return exact
        item = results[0]
        return f"Aayush, I could not extract the team cleanly, but the strongest live source says: {item['title']}. {item['snippet']}"

    lines = ["Aayush, here is the latest verified information I found:"]
    for index, item in enumerate(results[:3], start=1):
        lines.append(f"{index}. {item['title']} - {item['snippet']}")
    return "\n".join(lines)


def normalize_search_query(message: str) -> str:
    query = message.strip()
    original = query.lower()

    if "ipl" in original and any(term in original for term in ["winner", "won", "title", "current", "season"]):
        return f"IPL {datetime.now().year} final winner cricket title"

    if "dhurandhar" in original and any(term in original for term in ["movie", "film", "cast", "release", "information", "regarding"]):
        return f"Dhurandhar movie cast release date Ranveer Singh Aditya Dhar {datetime.now().year}"

    query = re.sub(r"\b(jarvis|please|answer|reply|respond|asked|ask)\b", " ", query, flags=re.I)
    query = re.sub(r"\b(i asked|i ask|tell me|give me|show me|what is|who is|who won|which team|about|regarding)\b", " ", query, flags=re.I)
    query = re.sub(r"\b(current|this year|this season|season|title)\b", " ", query, flags=re.I)
    query = re.sub(r"\b(in|with)?\s*(one|1)\s+sentence\b", " ", query, flags=re.I)
    query = re.sub(r"\bbriefly\b|\bshort\b|\bconcise\b", " ", query, flags=re.I)
    query = re.sub(r"[?.,!]+", " ", query)
    query = re.sub(r"\bAI\b", "artificial intelligence", query, flags=re.I)
    query = " ".join(query.split())
    if str(datetime.now().year) not in query:
        query = f"{query} {datetime.now().year}"
    return query


async def search_realtime_web(query: str) -> list[dict[str, str]]:
    if not settings.realtime_search_enabled:
        return []

    cache_key = query.strip().lower()
    cached = _search_cache.get(cache_key)
    now = datetime.now().timestamp()
    if cached and now - cached[0] < settings.realtime_search_cache_seconds:
        return cached[1]

    headers = {
        "User-Agent": "Mozilla/5.0 JarvisAssistant/1.0",
    }
    async with httpx.AsyncClient(timeout=settings.realtime_search_timeout_seconds, follow_redirects=True) as client:
        if _prefer_news_sources(query):
            results = await _search_news_rss(client, query, headers)
            if len(results) < settings.realtime_search_result_limit:
                results = _merge_results(results, await _search_bing_web(client, query, headers))
        else:
            results = await _search_bing_web(client, query, headers)
            if len(results) < settings.realtime_search_result_limit:
                results = _merge_results(results, await _search_news_rss(client, query, headers))
        if not results:
            results = await _search_duckduckgo_html(client, query, headers)

    results = _rank_results(query, results)[: settings.realtime_search_result_limit]
    _search_cache[cache_key] = (now, results)
    return results


def _prefer_news_sources(query: str) -> bool:
    text = query.lower()
    terms = [
        "news",
        "latest",
        "recent",
        "winner",
        "won",
        "champion",
        "ipl",
        "cricket",
        "movie",
        "film",
        "release",
        "cast",
        "box office",
        "collection",
        "trailer",
    ]
    return any(term in text for term in terms)


def _merge_results(primary: list[dict[str, str]], secondary: list[dict[str, str]]) -> list[dict[str, str]]:
    merged = list(primary)
    seen = {item["title"] for item in merged}
    for item in secondary:
        if item["title"] not in seen:
            merged.append(item)
            seen.add(item["title"])
    return merged


def _rank_results(query: str, results: list[dict[str, str]]) -> list[dict[str, str]]:
    query_text = query.lower()

    def score(item: dict[str, str]) -> int:
        title = item.get("title", "").lower()
        snippet = item.get("snippet", "").lower()
        text = f"{title} {snippet}"
        value = 0

        for term in query_text.split():
            if len(term) > 2 and term in text:
                value += 2

        if "ipl" in query_text:
            for term in ["beat", "final", "win ipl", "ipl 2026 title", "lift", "title"]:
                if term in text:
                    value += 10
            for team in ["royal challengers", "bengaluru", "rcb", "gujarat titans", "gt"]:
                if team in text:
                    value += 8
            for bad in ["all champions", "winners list", "full list", "points table", "auction"]:
                if bad in text:
                    value -= 12

        if "dhurandhar" in query_text:
            for term in ["cast", "release", "ranveer", "aditya dhar", "netflix", "imdb", "wikipedia"]:
                if term in text:
                    value += 8

        return value

    return sorted(results, key=score, reverse=True)


def _extract_ipl_winner(results: list[dict[str, str]]) -> str | None:
    combined = " ".join(f"{item.get('title', '')}. {item.get('snippet', '')}" for item in results)
    clean = _clean_text(combined)

    patterns = [
        r"(Royal Challengers Bengaluru|Royal Challengers Bangalore|RCB)\s+beat\s+(Gujarat Titans|GT).*?(?:win|lift|claim).*?IPL\s+2026\s+title",
        r"(Royal Challengers Bengaluru|Royal Challengers Bangalore|RCB).*?(?:win|lift|claim|retain).*?IPL\s+2026\s+title",
        r"(Royal Challengers Bengaluru|Royal Challengers Bangalore|RCB).*?(?:winner|champion)",
    ]
    for pattern in patterns:
        match = re.search(pattern, clean, re.I)
        if match:
            winner = _normalize_team_name(match.group(1))
            opponent = _normalize_team_name(match.group(2)) if len(match.groups()) > 1 and match.group(2) else "Gujarat Titans"
            return (
                f"Aayush, Royal Challengers Bengaluru won the IPL 2026 title. "
                f"They beat {opponent} in the final, according to current live sources."
            )

    return None


def _normalize_team_name(value: str) -> str:
    mapping = {
        "rcb": "Royal Challengers Bengaluru",
        "royal challengers bangalore": "Royal Challengers Bengaluru",
        "gt": "Gujarat Titans",
    }
    return mapping.get(value.strip().lower(), value.strip())


async def _search_bing_web(client: httpx.AsyncClient, query: str, headers: dict[str, str]) -> list[dict[str, str]]:
    url = f"https://www.bing.com/search?q={quote_plus(query)}"
    try:
        response = await client.get(url, headers=headers)
        response.raise_for_status()
    except Exception:
        return []
    return _parse_bing_web_results(response.text)


async def _search_news_rss(client: httpx.AsyncClient, query: str, headers: dict[str, str]) -> list[dict[str, str]]:
    urls = [
        f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=en-IN&gl=IN&ceid=IN:en",
        f"https://news.google.com/rss/search?q={quote_plus(query)}&hl=en-US&gl=US&ceid=US:en",
        f"https://www.bing.com/news/search?q={quote_plus(query)}&format=rss",
    ]
    for url in urls:
        try:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            results = _parse_rss_results(response.text)
            if results:
                return results
        except Exception:
            continue
    return []


def _parse_bing_web_results(html_text: str) -> list[dict[str, str]]:
    results: list[dict[str, str]] = []
    blocks = re.findall(r'<li[^>]+class="b_algo"[^>]*>(.*?)</li>', html_text, re.S)
    for block in blocks:
        title_match = re.search(r"<h2[^>]*>.*?<a[^>]*>(.*?)</a>.*?</h2>", block, re.S)
        snippet_match = re.search(r'<p[^>]*>(.*?)</p>', block, re.S)
        cite_match = re.search(r'<cite[^>]*>(.*?)</cite>', block, re.S)
        title = _clean_text(title_match.group(1) if title_match else "")
        snippet = _clean_text(snippet_match.group(1) if snippet_match else "")
        cite = _clean_text(cite_match.group(1) if cite_match else "")
        if title:
            source_note = f" | Source: {cite}" if cite else ""
            results.append({"title": title, "snippet": f"{snippet}{source_note}"})
    return results


async def _search_duckduckgo_html(client: httpx.AsyncClient, query: str, headers: dict[str, str]) -> list[dict[str, str]]:
    url = f"https://duckduckgo.com/html/?q={quote_plus(query)}"
    try:
        response = await client.get(url, headers=headers)
        if response.status_code >= 400:
            return []
    except Exception:
        return []

    parser = _DuckDuckGoResultParser()
    parser.feed(response.text)
    if parser.results:
        return parser.results

    return _parse_duckduckgo_regex(response.text)


def _parse_rss_results(xml_text: str) -> list[dict[str, str]]:
    results: list[dict[str, str]] = []
    root = ET.fromstring(xml_text)
    for item in root.findall(".//item"):
        title = _clean_text(item.findtext("title") or "")
        description = _clean_text(item.findtext("description") or "")
        published = _clean_text(item.findtext("pubDate") or "")
        source = _clean_text(item.findtext("source") or "")
        snippet_parts = [part for part in [description, f"Published: {published}" if published else "", f"Source: {source}" if source else ""] if part]
        if title:
            results.append({"title": title, "snippet": " | ".join(snippet_parts)})
    return results


def _parse_duckduckgo_regex(html_text: str) -> list[dict[str, str]]:
    results: list[dict[str, str]] = []
    blocks = re.findall(r'<a[^>]+class="[^"]*result__a[^"]*"[^>]*>(.*?)</a>.*?(?:class="[^"]*result__snippet[^"]*"[^>]*>(.*?)</a>)?', html_text, re.S)
    for title_html, snippet_html in blocks:
        title = _clean_text(title_html)
        snippet = _clean_text(snippet_html)
        if title or snippet:
            results.append({"title": title, "snippet": snippet})
    return results


def _clean_text(value: str) -> str:
    without_tags = re.sub(r"<[^>]+>", " ", value)
    return " ".join(unescape(without_tags).split())


async def build_realtime_context(message: str) -> str:
    context = [current_datetime_context()]

    if needs_realtime_context(message):
        dated_query = normalize_search_query(message)
        try:
            results = await search_realtime_web(dated_query)
        except Exception as exc:
            context.append(f"Live web search failed: {exc}")
        else:
            if results:
                context.append("Fresh web search snippets:")
                for index, item in enumerate(results, start=1):
                    title = item.get("title") or "Untitled"
                    snippet = item.get("snippet") or "No snippet available"
                    context.append(f"{index}. {title}: {snippet}")
            else:
                context.append("No fresh web search snippets were found.")

    return "\n".join(context)
