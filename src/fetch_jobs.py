import argparse
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd
import requests

URL = "https://free.taiwanjobs.gov.tw/webservice_taipei/Webservice.ashx"
MAX_COUNT = 1000  # API 每次最多回傳的筆數
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"

parser = argparse.ArgumentParser(description="抓取台灣就業通指定郵遞區號的職缺")
parser.add_argument("--zipno", default="231", help="3 碼郵遞區號（預設 231 新店）")
args = parser.parse_args()
if not re.fullmatch(r"[0-9]{3}", args.zipno):
    parser.error("--zipno 要是 3 碼數字，例如 231")

resp = requests.get(URL, params={"count": MAX_COUNT, "zipno": args.zipno}, timeout=30)
resp.raise_for_status()

text = resp.content.decode("utf-8")
# 標籤名稱裡有全形括號，例如 <OCCU_DESC（職務名稱）>，XML 解析器不接受
# → 只把「標籤裡」的括號說明拿掉，變成 <OCCU_DESC>
text = re.sub(r"<(/?)(\w+)（[^）>]*）>", r"<\1\2>", text)

root = ET.fromstring(text)
rows = [{child.tag: child.text for child in data} for data in root.findall("Data")]
if not rows:
    raise SystemExit(f"郵遞區號 {args.zipno} 抓到 0 筆，沒有存檔")
df = pd.DataFrame(rows)

out_path = RAW_DIR / f"jobs_raw_{args.zipno}.csv"
RAW_DIR.mkdir(parents=True, exist_ok=True)
df.to_csv(out_path, index=False, encoding="utf-8-sig")

# ---- 先看一眼資料長什麼樣子 ----
print("已存檔：", out_path)
print("筆數、欄位數：", df.shape)
if len(df) >= MAX_COUNT:
    print(f"注意：已達 {MAX_COUNT} 筆上限，這一區可能沒有抓完整")
print("URL_QUERY 重複筆數：", df["URL_QUERY"].duplicated().sum())
print("\n工作地點（前 10）：")
print(df["CITYNAME"].value_counts().head(10))
print("\n職務大類別（前 15）：")
print(df["CJOB_NAME1"].value_counts().head(15))
print("\n核薪方式：")
print(df["SALARYCD"].value_counts())
print("\n薪資上限是「-」的筆數：", (df["NT_U"] == "-").sum())
