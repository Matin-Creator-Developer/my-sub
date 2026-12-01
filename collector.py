import urllib.request
import re
import base64
import html
import os
import random

CHANNELS_FILE = "channels.txt"
OUT_FILE = "sub.txt"
MAX_CONFIGS = 200  # تعداد کانفیگ خروجی تا اپ Xrayng سریع تست بگیره
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 Chrome/120.0.0.0 Mobile Safari/537.36"
}

def load_urls():
    if not os.path.exists(CHANNELS_FILE):
        print(f"⚠️ فایل {CHANNELS_FILE} پیدا نشد!")
        return []
    urls = []
    with open(CHANNELS_FILE, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("@"):
                urls.append(f"https://t.me/s/{line[1:]}")
            elif "t.me/" in line and "/s/" not in line:
                name = line.rstrip("/").split("/")[-1]
                urls.append(f"https://t.me/s/{name}")
            elif line.startswith("http"):
                urls.append(line)
            else:
                urls.append(f"https://t.me/s/{line}")
    return urls

def fetch_configs(urls):
    tg_found = set()
    other_found = set()
    pattern = re.compile(r'(?:vless|vmess|trojan)://[^\s<>"\']+')

    for url in urls:
        try:
            print(f"📥 در حال دریافت از: {url[:50]}...")
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=12) as resp:
                text = html.unescape(resp.read().decode("utf-8", errors="ignore"))
                is_tg = "t.me/s/" in url
                if "://" not in text[:100] and not is_tg:
                    try:
                        text = base64.b64decode(text.strip() + "===").decode("utf-8", errors="ignore")
                    except Exception:
                        pass
                target = tg_found if is_tg else other_found
                for m in pattern.findall(text):
                    target.add(m.strip())
        except Exception as e:
            print(f"⚠️ رد شد ({url[:30]}): {e}")

    return list(tg_found), list(other_found)

def main():
    urls = load_urls()
    if not urls:
        return

    print(f"🔍 شروع جمع‌آوری از {len(urls)} منبع...\n")
    tg_configs, other_configs = fetch_configs(urls)

    other_only = [c for c in other_configs if c not in tg_configs]
    random.shuffle(tg_configs)
    random.shuffle(other_only)

    # اولویت با کانفیگ‌های تازه تلگرام
    final_configs = (tg_configs + other_only)[:MAX_CONFIGS]

    if not final_configs:
        print("⚠️ هیچ کانفیگی پیدا نشد! (مطمئن شو فیلترشکنت برای باز کردن تلگرام روشنه)")
        return

    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(final_configs) + "\n")

    print(f"\n✅ تمام! {len(final_configs)} کانفیگ تمیز در {OUT_FILE} ذخیره شد.")
    print(f"   (تلگرام: {min(len(tg_configs), MAX_CONFIGS)} | گیت‌هاب/سایر: {max(0, len(final_configs) - len(tg_configs))})")

if __name__ == "__main__":
    main()
