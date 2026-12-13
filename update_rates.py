import json
import re
from datetime import datetime, timezone, timedelta
import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def fetch_city_rates(url):
    try:
        res = requests.get(url, headers=HEADERS, timeout=15)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, "html.parser")
        text = soup.get_text(" ", strip=True)

        # Extract 10g prices for 24K and 22K
        prices = re.findall(r"₹\s?[\d,]+", text)
        # Filter realistic 10g gold prices (between 50,000 and 3,00,000)
        ten_gram = []
        for p in prices:
            num = int(p.replace("₹", "").replace(",", "").strip())
            if 50000 <= num <= 300000:
                formatted = f"₹{num:,}"
                if formatted not in ten_gram:
                    ten_gram.append(formatted)
        if len(ten_gram) >= 2:
            # Higher is 24K, lower is 22K
            vals = sorted(ten_gram[:2], key=lambda x: int(x.replace("₹", "").replace(",", "")), reverse=True)
            return {"k24": vals[0], "k22": vals[1]}
    except Exception as e:
        print(f"Error fetching {url}: {e}")
    return None

def main():
    ist = timezone(timedelta(hours=5, minutes=30))
    now_str = datetime.now(ist).strftime("%d %b, %I:%M %p")

    # Load previous data as fallback
    try:
        with open("data.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = {
            "datia": {"k24": "--", "k22": "--"},
            "jhansi": {"k24": "--", "k22": "--"}
        }

    datia = fetch_city_rates("https://www.goodreturns.in/gold-rates/datia.html")
    jhansi = fetch_city_rates("https://www.goodreturns.in/gold-rates/jhansi.html")

    if datia:
        data["datia"] = datia
    if jhansi:
        data["jhansi"] = jhansi

    data["updated_at"] = now_str

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    main()
