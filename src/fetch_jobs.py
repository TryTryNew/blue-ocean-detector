import argparse
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd
import requests

URL = "https://free.taiwanjobs.gov.tw/webservice_taipei/Webservice.ashx"
MAX_COUNT = 1000  # API 每次最多回傳的筆數
RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
WAIT_SECONDS = 1.5  # 每抓完一區休息幾秒，不要給政府網站太大負擔

# 雙北所有郵遞區號（台北市 12 區＋新北市 29 區）
TAIPEI = ["100", "103", "104", "105", "106", "108", "110", "111", "112", "114", "115", "116"]
NEW_TAIPEI = [
    "207", "208", "220", "221", "222", "223", "224", "226", "227", "228",
    "231", "232", "233", "234", "235", "236", "237", "238", "239", "241",
    "242", "243", "244", "247", "248", "249", "251", "252", "253",
]
SHUANGBEI = TAIPEI + NEW_TAIPEI


def parse_jobs(xml_bytes):
    """把 API 回傳的 XML 變成 DataFrame。"""
    text = xml_bytes.decode("utf-8")
    # 標籤名稱裡有全形括號，例如 <OCCU_DESC（職務名稱）>，XML 解析器不接受
    # → 只把「標籤裡」的括號說明拿掉，變成 <OCCU_DESC>
    text = re.sub(r"<(/?)(\w+)（[^）>]*）>", r"<\1\2>", text)
    root = ET.fromstring(text)
    rows = [{child.tag: child.text for child in data} for data in root.findall("Data")]
    return pd.DataFrame(rows)


def fetch_zip(zipno):
    """抓一個郵遞區號的職缺，存成 data/raw/jobs_raw_<郵遞區號>.csv，回傳 DataFrame。"""
    resp = requests.get(URL, params={"count": MAX_COUNT, "zipno": zipno}, timeout=30)
    resp.raise_for_status()
    df = parse_jobs(resp.content)
    if df.empty:
        print(f"{zipno}：0 筆，沒有存檔")
        return df
    df["ZIPNO"] = zipno  # 記下這筆是用哪個郵遞區號抓到的
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(RAW_DIR / f"jobs_raw_{zipno}.csv", index=False, encoding="utf-8-sig")
    note = "（已達上限，可能沒抓完整）" if len(df) >= MAX_COUNT else ""
    print(f"{zipno}：{len(df)} 筆{note}")
    return df


def fetch_all(zipnos):
    """逐區抓取，合併後用 URL_QUERY 去除重複，存成 jobs_raw_shuangbei.csv。"""
    frames = []
    for i, zipno in enumerate(zipnos, start=1):
        print(f"[{i}/{len(zipnos)}] ", end="")
        try:
            df = fetch_zip(zipno)
        except requests.RequestException as e:
            # 一區失敗不要整個停掉，記下來最後再補抓
            print(f"{zipno}：失敗，跳過（{e}）")
            df = pd.DataFrame()
        if not df.empty:
            frames.append(df)
        if i < len(zipnos):
            time.sleep(WAIT_SECONDS)

    if not frames:
        raise SystemExit("全部郵遞區號都抓到 0 筆，沒有存檔")
    all_df = pd.concat(frames, ignore_index=True)
    before = len(all_df)
    all_df = all_df.drop_duplicates(subset="URL_QUERY", keep="first")
    out_path = RAW_DIR / "jobs_raw_shuangbei.csv"
    all_df.to_csv(out_path, index=False, encoding="utf-8-sig")

    print("\n已存檔：", out_path)
    print(f"合併前 {before} 筆，去除重複 {before - len(all_df)} 筆，剩 {len(all_df)} 筆")
    return all_df


def summarize(df):
    """先看一眼資料長什麼樣子。"""
    print("筆數、欄位數：", df.shape)
    print("URL_QUERY 重複筆數：", df["URL_QUERY"].duplicated().sum())
    print("\n工作地點（前 10）：")
    print(df["CITYNAME"].value_counts().head(10))
    print("\n職務大類別（前 15）：")
    print(df["CJOB_NAME1"].value_counts().head(15))
    print("\n核薪方式：")
    print(df["SALARYCD"].value_counts())
    print("\n薪資上限是「-」的筆數：", (df["NT_U"] == "-").sum())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="抓取台灣就業通職缺（開放資料）")
    parser.add_argument("--zipno", default="231", help="3 碼郵遞區號（預設 231 新店）")
    parser.add_argument("--all", action="store_true", help="一次抓完雙北 41 個郵遞區號並合併")
    args = parser.parse_args()

    if args.all:
        summarize(fetch_all(SHUANGBEI))
    else:
        if not re.fullmatch(r"[0-9]{3}", args.zipno):
            parser.error("--zipno 要是 3 碼數字，例如 231")
        df = fetch_zip(args.zipno)
        if not df.empty:
            summarize(df)
