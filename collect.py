import csv
import os
import sys
from datetime import datetime, timezone, timedelta

import requests

URL = "https://apis.youbike.com.tw/json/station-yb2.json"
STATION_NOS = [
    "500304017",   # 元智大學
    "500301064",   # 元智大學(七館)
    "500301065",   # 元智大學(二館)
    "500301066",   # 元智大學(體育館)
    "500304044",   # 興仁公園
    "500304019",   # 莊敬廣場（內壢火車站後站）
]
OUT = "data/youbike_log.csv"
TW = timezone(timedelta(hours=8))


def main():
    r = requests.get(URL, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    data = r.json()

    now = datetime.now(TW).strftime("%Y-%m-%d %H:%M:%S")
    rows = []
    for s in data:
        if s.get("station_no") in STATION_NOS:
            detail = s.get("available_spaces_detail") or {}
            rows.append([
                now,
                s.get("station_no"),
                s.get("name_tw"),
                s.get("available_spaces"),
                s.get("empty_spaces"),
                s.get("parking_spaces"),
                detail.get("yb2"),
                detail.get("eyb"),
                s.get("status"),
                s.get("updated_at"),
            ])

    if len(rows) != len(STATION_NOS):
        print(f"警告：只找到 {len(rows)} / {len(STATION_NOS)} 個站")
    if not rows:
        sys.exit(1)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    new_file = not os.path.exists(OUT)
    with open(OUT, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["抓取時間", "站號", "站名", "可借數", "空位數", "總車格",
                        "YB2數量", "電輔車數量", "狀態", "來源更新時間"])
        w.writerows(rows)
    print(f"寫入 {len(rows)} 筆")


if __name__ == "__main__":
    main()
