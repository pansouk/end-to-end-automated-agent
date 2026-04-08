import requests


def fetch_tool(url: str):
    try:
        r = requests.get(url, timeout=5)
        return r.text[:300]
    except Exception:
        return "ERROR: fetch failed"


def summarize_tool(text: str):
    return "SUMMARY: " + text[:50]


def store_tool(content: str, filename="output.txt"):
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Stored output in {filename}"
