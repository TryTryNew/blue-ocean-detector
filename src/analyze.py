"""把抓回來的原始職缺整理成 Power BI 好用的表，並算「藍海分數」。"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "jobs_raw_shuangbei.csv"
CLEAN_DIR = ROOT / "data" / "clean"
MIN_SALARY_SAMPLES = 20  # 有薪資數字的月薪職缺太少，中位數不可靠，就不給分


def clean_jobs(raw):
    """一列一個職缺：欄位改成中文，算出可比較的月薪。"""
    low = pd.to_numeric(raw["NT_L"], errors="coerce")  # 「-」會變成空值
    high = pd.to_numeric(raw["NT_U"], errors="coerce")
    # 有上下限就取中間值，只有下限就用下限
    mid = (low + high.fillna(low)) / 2
    # 只有「月薪」職缺放在一起比；時薪、日薪、論件不換算
    monthly = mid.where(raw["SALARYCD"] == "月薪")

    return pd.DataFrame({
        "職務名稱": raw["OCCU_DESC"].fillna(raw["CJOB_NAME2"]),
        "公司": raw["COMPNAME"],
        "大類": raw["CJOB_NAME1"],
        "中類": raw["CJOB_NAME2"],
        "縣市": raw["CITYNAME"].str[:3],
        "行政區": raw["CITYNAME"].str[3:],
        "全兼職": raw["WK_TYPE"],
        "徵才人數": pd.to_numeric(raw["JOB_PERSON"], errors="coerce").fillna(1).astype(int),
        "經驗要求": raw["EXPERIENCE"],
        "免經驗": (raw["EXPERIENCE"] == "無").astype(int),
        "學歷": raw["EDGRDESC"],
        "核薪方式": raw["SALARYCD"],
        "月薪": monthly,
        "連結": raw["URL_QUERY"],
    })


def summarize(jobs, level):
    """依大類或中類彙整，再算藍海分數（0～100）。"""
    table = jobs.groupby(level).agg(
        職缺筆數=("連結", "count"),
        徵才人數=("徵才人數", "sum"),
        月薪中位數=("月薪", "median"),
        薪資樣本數=("月薪", "count"),
        免經驗比例=("免經驗", "mean"),
    ).reset_index()

    ok = table["薪資樣本數"] >= MIN_SALARY_SAMPLES
    # 名次百分比：1 代表最高。人數和薪資各占一半
    demand = table.loc[ok, "徵才人數"].rank(pct=True)
    pay = table.loc[ok, "月薪中位數"].rank(pct=True)
    table.loc[ok, "藍海分數"] = ((demand + pay) / 2 * 100).round(1)
    table["免經驗比例"] = table["免經驗比例"].round(3)
    return table.sort_values("藍海分數", ascending=False)


if __name__ == "__main__":
    jobs = clean_jobs(pd.read_csv(RAW, dtype=str))
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    outputs = {
        "jobs_clean.csv": jobs,
        "category_summary.csv": summarize(jobs, "大類"),
        "subcategory_summary.csv": summarize(jobs, "中類"),
    }
    for name, table in outputs.items():
        table.to_csv(CLEAN_DIR / name, index=False, encoding="utf-8-sig")
        print(f"{name}：{len(table)} 列")
