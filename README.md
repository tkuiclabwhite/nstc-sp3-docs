# 子計畫三 交付文件工具包

用程式從總計畫範本產生子三的 S3-01～S3-06、M-06 資料檔案表，確保六個人用 AI 改出來的文件口徑一致。
**規則全部在 `CLAUDE.md`**——用 Claude 改文件前它會自動讀；人也請先讀一次。

## 第一次使用（Ubuntu）

```bash
sudo apt install libreoffice fonts-noto-cjk python3-venv     # 公式重算、轉 PDF、中文字型
cd SP3_文件工具包
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/build.py        # 產生全部到 output/
.venv/bin/python scripts/check.py --pdf  # 檢查口徑＋轉 PDF 到 output/pdf/
```

## 用 Claude 改文件

在本資料夾開 Claude Code，直接說要改什麼，例如：
「S3-03 第 15 項子一回覆了扭矩上限，請更新並重新產生」。
Claude 會照 CLAUDE.md 的流程：改 `scripts/fill_s0x.py` → build → check → 記 `docs/decisions.md`。
**不要直接手改 output/ 裡的 docx／xlsx**，下次 build 會被覆蓋。

## 資料夾

| 位置 | 內容 |
|---|---|
| `CLAUDE.md` | AI 工作規範：原則、口徑、各文件決定、格式、流程 |
| `docs/decisions.md` | 決策紀錄（為什麼這樣寫） |
| `docs/open-issues.md` | 待解決事項、要向各單位要的資訊 |
| `docs/okr-sp3-quarterly.md` | 子三各季 OKR 與測試項目（總計畫 OKR 黃底＝主責、綠底＝配合） |
| `docs/test-q2-results-20261208.md`、`docs/test-q2-steps-20261208.md` | 子三 Q2 測試結果與步驟（2026-12-08，從 nstc 複製；季報 Q2、FMEA 用） |
| `scripts/` | `build.py` 產生、`check.py` 檢查、`fill_s01～06.py`、`fill_m06.py` 各文件內容、`seq_diagram.py` 時序圖草稿 |
| `templates/` | 總計畫範本（只讀，不要改） |
| `specs/` | 總計畫規範 M-01 Log、M-02 通訊、M-05 命名（判斷依據） |
| `references/` | 總計畫完整簡報（pptx）與截圖、子三專案時程表（pdf）、喜特 CT_M-06（對照用，不改） |
| `sources/` | 子三成員的原稿（內容來源） |
| `assets/` | 文件要貼的圖；換圖就用同檔名覆蓋 |
| `code/` | 測試平台程式（nstc 快照），只供查事實。**不放進 git**（含明文密碼、體積大），clone 後照 `code/README.md` 自己複製 |
| `output/` | build 產出（會被覆蓋） |
| `versions/` | 歷代定版，例如 `v0.1_20261106/`（不要覆蓋） |

## 定新版本

版次目前一律 v0.1，送審修訂後才往上加。要出 v0.2 時請 Claude「準備 v0.2」：
它會改 `build.py` 的 VERSION／DATE 與各文件內的版次和修訂紀錄，再 `build.py --archive`
存到 `versions/v0.2_<日期>/`。

## 注意

- 本工具包放在**公開** GitHub repo（2026-11-16 使用者決定）。任何密碼、token、Wi-Fi 設定都不得放進來；`code/` 已用 `.gitignore` 排除。
- 檔名規則依 M-05：`SP3_S3-0x_<標準名稱>_<版次>_<YYYYMMDD>`（資料檔案表 `SP3_M-06_…`），上傳共用空間時直接用 output 的檔名。
