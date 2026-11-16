"""檢查 output/ 內各份文件的口徑是否一致（S3-01～06、M-06）。

用法（在工具包根目錄）：
    .venv/bin/python scripts/check.py          # 文字檢查＋xlsx 公式重算檢查
    .venv/bin/python scripts/check.py --pdf    # 另轉 PDF 到 output/pdf/ 供目視檢查

需要 LibreOffice（soffice）才能做公式重算與轉 PDF；沒有的話只做文字檢查。
新增「不得出現的字」或「必須一致的名稱」時，改下面的清單即可。
"""
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
sys.path.insert(0, str(ROOT / "scripts"))
from build import VERSION  # noqa: E402

# 不得出現（範本殘留或已決定不寫的詞）
BANNED = ["□", "S#", "【填寫說明】", "Fasl", "MIT", "ros2_adult", "HuroCup", "相對名稱", "子一發行", "屬總計畫",
          "DBC", "med_detect", "bottle_detect_v2", "Main Project", "— template",
          # 測試程式（nstc）的套件、型別與內部 topic
          "handpackage", "motionpackage", "imageprocess", "bottle_localization", "armpackage", "motor_control",
          "head_tf", "nstc_msgs", "tku_msgs", "ExecuteTaskPlan", "task_plan_demo", "seven_axis_arm",
          "/arm_move", "/hand/cmd", "/hand/status", "bottle_detections_3d", "dry_run"]
# 只能在「測試平台」脈絡出現
TEST_HW = ["XM540", "Linker Hand", "ZED X Mini", "U2D2", "Jetson AGX Orin"]
TEST_MARK = ["測試平台", "Test platform", "test platform", "test-platform"]
MODULES = ["任務管理", "藥瓶辨識", "運動規劃", "手部抓取", "順應控制", "硬體抽象層"]
IFS = [f"IF-SP3-00{i}" for i in range(1, 9)]
XL_ERRORS = ["#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "#NUM!", "#NULL!"]


def docx_text(p):
    x = zipfile.ZipFile(p).read("word/document.xml").decode()
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", x))


def xlsx_text(p):
    import openpyxl
    wb = openpyxl.load_workbook(p)
    return " ".join(str(c.value) for ws in wb for r in ws.iter_rows() for c in r
                    if isinstance(c.value, str) and not c.value.startswith("="))


def recalc_errors(p):
    """LibreOffice 重算後找錯誤值；回傳 None 表示沒有 soffice。"""
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return None
    import openpyxl
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([soffice, "--headless", "--convert-to", "xlsx", "--outdir", tmp, str(p)],
                       check=True, capture_output=True)
        wb = openpyxl.load_workbook(Path(tmp) / p.name, data_only=True)
        return [f"{ws.title}!{c.coordinate}={c.value}" for ws in wb for r in ws.iter_rows() for c in r
                if isinstance(c.value, str) and c.value in XL_ERRORS]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", action="store_true", help="轉 PDF 到 output/pdf/")
    args = ap.parse_args()

    files = sorted(OUT.glob("SP3_*"))
    if not files:
        sys.exit("output/ 沒有文件，先執行 scripts/build.py")
    problems = 0
    texts = {}
    for f in files:
        key = f.name.split("_")[1]
        t = docx_text(f) if f.suffix == ".docx" else xlsx_text(f)
        texts[key] = t
        issues = []
        for w in BANNED:
            if w in t:
                issues.append(f"出現不得使用的字「{w}」×{t.count(w)}")
        for hw in TEST_HW:
            for m in re.finditer(re.escape(hw), t):
                ctx = t[max(0, m.start() - 300):m.start()]
                if not any(mark in ctx for mark in TEST_MARK):
                    issues.append(f"「{hw}」前面沒有測試平台標示：…{t[max(0, m.start() - 30):m.end()]}…")
        ver = re.search(r"_(v\d+\.\d+)_", f.name).group(1)
        if ver not in t:
            issues.append(f"檔名版次 {ver} 沒出現在文件內")
        if ver != VERSION:
            issues.append(f"檔名版次 {ver} 與 build.py 的 VERSION {VERSION} 不同")
        if f.suffix == ".xlsx":
            errs = recalc_errors(f)
            if errs is None:
                print(f"  （沒有 LibreOffice，略過 {f.name} 公式檢查）")
            elif errs:
                issues.append(f"公式錯誤 {len(errs)} 處：{errs[:5]}")
        print(f"[{key}] {'OK' if not issues else '有問題'}　（ ）待填 {t.count('（ ）')} 處")
        for i in issues:
            print("   -", i)
        problems += len(issues)

    # 口徑：S3-01 與 S3-05 的模組與介面編號要齊全
    for key, need, what in [("S3-01", MODULES + IFS, "模組／介面"), ("S3-05", MODULES + [i for i in IFS if i != "IF-SP3-002"], "模組／介面")]:
        if key in texts:
            missing = [n for n in need if n not in texts[key]]
            if missing:
                print(f"[{key}] 缺少{what}：{missing}")
                problems += 1

    if args.pdf:
        soffice = shutil.which("soffice") or shutil.which("libreoffice")
        if soffice:
            (OUT / "pdf").mkdir(exist_ok=True)
            for f in files:
                subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(OUT / "pdf"), str(f)],
                               check=True, capture_output=True)
            print("PDF 已輸出到 output/pdf/")
        else:
            print("沒有 LibreOffice，無法轉 PDF")

    print("全部通過" if problems == 0 else f"共 {problems} 個問題")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
