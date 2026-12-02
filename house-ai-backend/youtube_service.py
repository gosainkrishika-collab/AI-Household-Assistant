# youtube.py
from urllib.parse import quote_plus

# ---------- Category detection ----------
CATEGORY_KEYWORDS = {
    "appliance": ["fridge", "refrigerator", "washing machine", "washer", "ac",
                  "air conditioner", "microwave", "oven", "geyser", "water heater",
                  "mixer", "grinder", "dishwasher", "fan", "not working",
                  "not cooling", "leaking", "noise", "broken", "repair"],
    "energy":    ["electricity", "power", "bill", "energy", "save", "solar",
                  "inverter", "units", "consumption", "watt", "led"],
    "food":      ["recipe", "cook", "make", "bake", "fry", "boil", "rice", "dal",
                  "curry", "roti", "paneer", "soup", "cake", "breakfast", "dinner"],
}

def detect_category(query: str) -> str:
    q = query.lower()
    scores = {
        cat: sum(1 for kw in kws if kw in q)
        for cat, kws in CATEGORY_KEYWORDS.items()
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "general"


# ---------- Search query builder ----------
def build_search_query(query: str, category: str) -> str:
    suffix = {
        "food": "recipe step by step",
        "appliance": "fix troubleshooting",
        "energy": "tips save electricity at home",
        "general": "how to",
    }[category]
    return f"{query} {suffix}"


# ---------- Always-works fallback (your original function, kept) ----------
def get_youtube_link(recipe_name, category="food"):
    search_query = build_search_query(recipe_name, category)
    return f"https://www.youtube.com/results?search_query={quote_plus(search_query)}"


def _search_link_result(query: str, category: str):
    return [{
        "title": "Watch related videos on YouTube",
        "url": get_youtube_link(query, category),
    }]


# ---------- Curated videos (optional: add your own vetted links) ----------
CURATED = {
    "fridge not cooling": [("Fridge not cooling: causes and fixes", "https://www.youtube.com/watch?v=REPLACE_ME")],
    "how to make rice":   [("Perfect rice every time", "https://www.youtube.com/watch?v=REPLACE_ME")],
    "save electricity":   [("Ways to cut your electricity bill", "https://www.youtube.com/watch?v=REPLACE_ME")],
}

def curated_videos(query: str):
    q = query.lower()
    for phrase, vids in CURATED.items():
        if phrase in q:
            return [{"title": t, "url": u} for t, u in vids if "REPLACE_ME" not in u]
    return []


# ---------- Live results, no API key (pip install yt-dlp) ----------
def live_videos(search_query: str, n: int = 3):
    from yt_dlp import YoutubeDL
    opts = {"quiet": True, "extract_flat": True, "skip_download": True}
    with YoutubeDL(opts) as ydl:
        info = ydl.extract_info(f"ytsearch{n}:{search_query}", download=False)
    return [
        {"title": e["title"], "url": f"https://www.youtube.com/watch?v={e['id']}"}
        for e in info.get("entries", [])
    ]


# ---------- Main entry point ----------
def get_video_suggestions(query: str, category: str = None):
    """Returns a list of {'title', 'url'} dicts. Pass category if you already know it."""
    category = category or detect_category(query)

    vids = curated_videos(query)
    if vids:
        return vids

    try:
        vids = live_videos(build_search_query(query, category))
        if vids:
            return vids
    except Exception:
        pass  # yt-dlp missing or YouTube changed something

    return _search_link_result(query, category)


def format_videos(videos) -> str:
    lines = ["\n🎥 Helpful videos:"]
    lines += [f"- {v['title']}: {v['url']}" for v in videos]
    return "\n".join(lines)