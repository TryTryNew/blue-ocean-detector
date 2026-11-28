import re
import requests
import pandas as pd
import xml.etree.ElementTree as ET

URL = "https://free.taiwanjobs.gov.tw/webservice_taipei/Webservice.ashx"

resp = requests.get(URL, params={"count": 1000}, timeout=30)
resp.raise_for_status()

text = resp.content.decode("utf-8")
# 標籤名稱裡有全形括號，例如 <OCCU_DESC（職務名稱）>，XML 解析器不接受
# → 只把「標籤裡」的括號說明拿掉，變成 <OCCU_DESC>
text = re.sub(r"<(/?)(\w+)（[^）>]*）>", r"<\1\2>", text)

root = ET.fromstring(text)
rows = [{child.tag: child.text for child in data} for data in root.findall("Data")]
df = pd.DataFrame(rows)

df.to_csv("data/raw/jobs_raw.csv", index=False, encoding="utf-8-sig")

# ---- 先看一眼資料長什麼樣子 ----
print("筆數、欄位數：", df.shape)
print("\n職務大類別（前 15）：")
print(df["CJOB_NAME1"].value_counts().head(15))
print("\n核薪方式：")
print(df["SALARYCD"].value_counts())
print("\n薪資上限是「-」的筆數：", (df["NT_U"] == "-").sum())