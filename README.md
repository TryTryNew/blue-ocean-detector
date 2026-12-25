# blue-ocean-detector

用台灣就業通的政府開放資料（[data.gov.tw 44062](https://data.gov.tw/dataset/44062)，政府資料開放授權條款第 1 版），找出雙北「職缺多、薪資高、競爭少」的職類。

## 怎麼執行

```bash
source .venv/bin/activate
pip install -r requirements.txt

python src/fetch_jobs.py --zipno 231   # 只抓一區（231 新店）
python src/fetch_jobs.py --all         # 一次抓完雙北 41 區並合併去重
```

- 每區存成 `data/raw/jobs_raw_<郵遞區號>.csv`
- `--all` 會再合併成 `data/raw/jobs_raw_shuangbei.csv`，用 `URL_QUERY` 去除重複
- 每區之間休息 1.5 秒，避免造成政府網站負擔

## 分析

```bash
python src/analyze.py
```

讀 `data/raw/jobs_raw_shuangbei.csv`，輸出到 `data/clean/`：

| 檔案 | 內容 |
| --- | --- |
| `jobs_clean.csv` | 一列一個職缺，含換算好的月薪 |
| `category_summary.csv` | 22 個大類的徵才人數、月薪中位數、藍海分數 |
| `subcategory_summary.csv` | 中類的同一組指標 |

畫圖：`python src/charts.py`（輸出到 `images/`）。

## 目前的發現（雙北 5695 筆、19703 個名額）

![藍海分數排行](images/score_ranking.png)

![藍海矩陣](images/blue_ocean_matrix.png)

- 徵才人數和月薪都偏高的是「營建／製圖／施作」（1003 人、月薪中位數 40000），分數最高。
- 「醫療／美容／保健」缺最多人（3996 人），但月薪中位數偏低（33500）。
- 「資訊／軟體／系統」月薪中位數高（40000），但只有 163 個名額，免經驗比例 48%。

這些結果只反映台灣就業通上的職缺，也還沒算競爭程度。

**藍海分數**（0～100）＝ 徵才人數的名次百分比與月薪中位數的名次百分比取平均。薪資樣本少於 20 筆的類別不給分。目前還沒有納入競爭程度（求供倍數）。

儀表板做法見 [docs/powerbi.md](docs/powerbi.md)。
