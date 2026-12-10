import json
import urllib.request
from datetime import datetime, timezone

JSON_FILE = "channels.json"

def is_stream_alive(url: str) -> bool:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            return resp.status == 200
    except Exception:
        return False

def main():
    with open(JSON_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    # 如果你有外部 m3u / json 來源，可以喺呢度 fetch 並合併入 data["categories"]
    # 同時自動把正常運作嘅直播源排喺前面，失效嘅排後面
    for cat in data.get("categories", []):
        for ch in cat.get("channels", []):
            urls = ch.get("urls", [])
            alive = [u for u in urls if is_stream_alive(u)]
            dead = [u for u in urls if u not in alive]
            if alive:
                ch["urls"] = alive + dead

    data["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    with open(JSON_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
