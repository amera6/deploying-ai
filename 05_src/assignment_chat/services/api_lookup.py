import requests
from urllib.parse import quote

OPENALEX_WORKS_URL = "https://api.openalex.org/works"


def _reconstruct_abstract(abstract_inverted_index: dict | None) -> str | None:
    """
    OpenAlex often stores abstracts as an inverted index: {word: [positions]}.
    This reconstructs a readable abstract string.
    """
    if not abstract_inverted_index:
        return None

    positions: dict[int, str] = {}
    for word, idxs in abstract_inverted_index.items():
        for i in idxs:
            positions[i] = word
    return " ".join(positions[i] for i in sorted(positions))


def _summarize_work(w: dict) -> dict:
    authors = []
    for a in (w.get("authorships") or [])[:5]:
        author = (a.get("author") or {}).get("display_name")
        if author:
            authors.append(author)

    concepts = []
    for c in (w.get("concepts") or [])[:5]:
        name = c.get("display_name")
        if name:
            concepts.append(name)

    abstract = _reconstruct_abstract(w.get("abstract_inverted_index"))

    return {
        "id": w.get("id"),  # usually https://openalex.org/W...
        "openalex_id": (w.get("id") or "").split("/")[-1] if w.get("id") else None,
        "title": w.get("title"),
        "year": w.get("publication_year"),
        "doi": w.get("doi"),
        "venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name"),
        "authors": authors,
        "concepts": concepts,
        "abstract": abstract,  # do NOT print verbatim in UI; use for LLM takeaways
    }


def openalex_search(query: str, n: int = 3) -> list[dict]:
    """
    Returns lightweight work summaries for display + picking.
    """
    r = requests.get(OPENALEX_WORKS_URL, params={"search": query, "per_page": n}, timeout=20)
    r.raise_for_status()
    return [_summarize_work(w) for w in r.json().get("results", [])]


def openalex_get_work(work_id_or_doi: str) -> dict:
    """
    Fetch full work details by OpenAlex ID/URL or DOI.
    Accepts:
      - "W123..." (OpenAlex ID)
      - "https://openalex.org/W123..."
      - "10.xxxx/xxxx" (DOI) or "https://doi.org/10.xxxx/xxxx"
    """
    key = work_id_or_doi.strip()

    if key.lower().startswith("https://openalex.org/"):
        key = key.split("/")[-1]  # W...
    elif key.lower().startswith("http") and "doi.org/" in key.lower():
        # OpenAlex supports lookup by DOI URL
        key = key
    elif key.startswith("10."):
        key = f"https://doi.org/{key}"
    # else: assume already "W..." or something OpenAlex can parse

    # If key is a URL, it must be URL-encoded in the path
    encoded = quote(key, safe="")
    r = requests.get(f"{OPENALEX_WORKS_URL}/{encoded}", timeout=20)
    r.raise_for_status()
    return _summarize_work(r.json())