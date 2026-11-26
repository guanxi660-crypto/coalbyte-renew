import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

BASE = "https://coalbyte.com"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:160.0) Gecko/20100101 Firefox/160.0"
SERVER_ID = os.environ.get("CB_SERVER_ID", "00ee67b1")
EMAIL = os.environ.get("CB_EMAIL", "camera4fun@gmail.com")
TG_TOKEN = os.environ.get("TG_BOT_TOKEN", "")
TG_CHAT = os.environ.get("TG_CHAT_ID", "")
RETRIES = 3
RETRY_WAIT = 20
BJ = timezone(timedelta(hours=8))


def tg_send(text):
    if not TG_TOKEN or not TG_CHAT:
        return
    body = json.dumps({"chat_id": TG_CHAT, "text": text}).encode()
    req = urllib.request.Request(
        "https://api.telegram.org/bot" + TG_TOKEN + "/sendMessage",
        data=body, method="POST", headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=15).read()
    except Exception as ex:
        print("TG notify failed: " + str(ex))


def mask(email):
    if len(email) <= 2:
        return email
    return email[0] + "****" + email[-1]


def fmt_remaining(seconds):
    days = int(seconds) // 86400
    hours = (int(seconds) % 86400) // 3600
    return str(days) + "j " + str(hours) + "h"


def request(url, data=None):
    headers = {
        "User-Agent": UA,
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Origin": BASE,
        "Referer": BASE + "/en/dashboard/server?id=" + SERVER_ID + "&tab=overview",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(data).encode()
    method = "POST" if data is not None else "GET"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.status, r.read().decode("utf-8", "replace")


def main():
    try:
        _, raw = request(BASE + "/api/maintenance")
        info = json.loads(raw)
        if info.get("maintenance"):
            print("SKIP maintenance=" + str(info.get("message")))
            return 0
    except Exception as ex:
        print("maintenance check failed: " + str(ex))

    payload = {"serverId": SERVER_ID, "email": EMAIL}
    last = ""
    for attempt in range(1, RETRIES + 1):
        try:
            status, raw = request(BASE + "/api/pelican/renew", payload)
            res = json.loads(raw)
            if res.get("success"):
                remaining = int(res.get("remainingSeconds", 0))
                expires = str(res.get("expiresAt", ""))[:16].replace("T", " ")
                now_bj = datetime.now(BJ).strftime("%Y-%m-%d %H:%M:%S")
                print("OK remaining=" + str(remaining) + " expires=" + str(res.get("expiresAt")) + " days=" + str(res.get("renewalDays")))
                tg_send("✅ CoalByte 续期成功\n⏱️ 过期时间 " + fmt_remaining(remaining) + "（" + expires + " UTC）\n👤 账号 " + mask(EMAIL) + "\n⏱️ 运行时间 " + now_bj + "（北京时间）")
                return 0
            last = raw[:200]
        except urllib.error.HTTPError as ex:
            last = "HTTP " + str(ex.code) + " " + ex.read().decode("utf-8", "replace")[:200]
        except Exception as ex:
            last = type(ex).__name__ + " " + str(ex)[:200]
        print("attempt " + str(attempt) + " failed: " + last)
        if attempt < RETRIES:
            time.sleep(RETRY_WAIT)
    print("FAILED " + last)
    now_bj = datetime.now(BJ).strftime("%Y-%m-%d %H:%M:%S")
    tg_send("❌ CoalByte 续期失败\n👤 账号 " + mask(EMAIL) + "\n⏱️ 运行时间 " + now_bj + "（北京时间）\n🔧 " + last[:150])
    return 1


if __name__ == "__main__":
    sys.exit(main())
