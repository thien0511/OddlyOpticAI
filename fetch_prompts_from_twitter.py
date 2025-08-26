# fetch_veo3_prompts_csv.py
# Fetch tweets likely containing Veo3 prompts for ad generation
# Save them to CSV with longer text preserved

import os, requests, csv, time, re
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("TWITTERAPI_API_KEY")
HEADERS = {"X-API-Key": API_KEY}

# Search queries tuned for prompt-like tweets
QUERIES = [
    '("Veo 3" OR "Veo-3" OR "Veo3") prompt',
    '("Veo 3" OR "Veo3") ("JSON" OR "script" OR "shot list" OR "timeline")',
    '#veo3 prompt'
]

# Regex to validate tweets that actually contain prompt-like content
PROMPT_REGEX = re.compile(
    r'(?i)(prompt\s*:)|(```)|("prompt"\s*:)'
)

def advanced_search(query, cursor=""):
    url = "https://api.twitterapi.io/twitter/tweet/advanced_search"
    params = {"query": query, "queryType": "Latest", "cursor": cursor}
    r = requests.get(url, headers=HEADERS, params=params, timeout=30)
    r.raise_for_status()
    return r.json()

def fetch_prompts(max_pages=5, max_results=50):
    """Fetch tweets across multiple queries and pages, return only valid prompt-like tweets."""
    all_results = []
    for q in QUERIES:
        cursor = ""
        for page in range(max_pages):
            data = advanced_search(q, cursor)
            tweets = data.get("tweets", [])
            if not tweets:
                break
            for t in tweets:
                text = t.get("text", "")
                if PROMPT_REGEX.search(text):  # keep only prompt-like content
                    all_results.append({
                        "id": t.get("id"),
                        "author": t.get("author", {}).get("userName"),
                        "created_at": t.get("createdAt"),
                        "text": text,
                        "url": t.get("url"),
                        "retweets": t.get("retweetCount"),
                        "likes": t.get("likeCount"),
                    })
                    if len(all_results) >= max_results:
                        return all_results
            if not data.get("has_next_page"):
                break
            cursor = data.get("next_cursor", "")
            time.sleep(0.4)  # avoid hammering the API
    return all_results

if __name__ == "__main__":
    tweets = fetch_prompts(max_pages=10, max_results=100)

    if not tweets:
        print("⚠️ No prompt-like tweets found. Try adjusting keywords or time window (_UTC).")
    else:
        out_file = "veo3_prompt_tweets.csv"
        with open(out_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(
                f, fieldnames=["id","author","created_at","text","url","retweets","likes"]
            )
            writer.writeheader()
            writer.writerows(tweets)
        print(f"✅ Saved {len(tweets)} prompt-like tweets to {out_file}")
