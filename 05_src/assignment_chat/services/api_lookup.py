import requests

def openalex_search(query: str, n: int = 3) -> list[dict]:
    url = "https://api.openalex.org/works"
    r = requests.get(url, params={"search": query, "per_page": n}, timeout=20)
    r.raise_for_status()
    out = []
    for w in r.json().get("results", []):
        out.append({
            "title": w.get("title"),
            "year": w.get("publication_year"),
            "doi": w.get("doi"),
            "venue": (w.get("primary_location") or {}).get("source", {}).get("display_name"),
        })
    return out