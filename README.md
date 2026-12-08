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
