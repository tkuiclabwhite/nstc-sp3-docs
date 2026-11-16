"""產生子三交付文件（S3-01～06、M-06 資料檔案表）。

用法（在工具包根目錄）：
    .venv/bin/python scripts/build.py                     # 產生到 output/
    .venv/bin/python scripts/build.py --only S3-05        # 只產生一份（M-06 同理）
    .venv/bin/python scripts/build.py --archive           # 產生後另存一份到 versions/<版次>_<日期>/

檔名依 MP_M-05：SP3_S3-0x_<標準名稱>_<版次>_<日期>.<副檔名>；M-06 為 SP3_M-06_…
版次與日期改 VERSION、DATE（文件內的版次與修訂紀錄要在各 fill_s0x.py 同步改，check.py 會比對）。
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

VERSION = "v0.1"
DATE = "20261106"

ROOT = Path(__file__).resolve().parent.parent
TPL, ASSETS, OUT, VERS, SCRIPTS = (ROOT / d for d in ("templates", "assets", "output", "versions", "scripts"))

# 文件 -> (範本, 填表腳本, 標準名稱, 副檔名, 要放進 word/media 的圖 [(來源, 檔名, 寬 px)])
DOCS = {
    "S3-01": ("MP_TPL-S01_SystemArch-Template_v0.1_20261030.docx", "fill_s01.py", "SystemArch", "docx",
              [("S3-01_系統架構圖.png", "sp3_arch.png", None)]),
    "S3-02": ("MP_TPL-S02_CodeRule-Template_v0.1_20261030.docx", "fill_s02.py", "CodeRule", "docx", []),
    "S3-03": ("MP_M-04_SelfCheck-Template_v0.1_20261030.xlsx", "fill_s03.py", "SelfCheck", "xlsx", []),
    "S3-04": ("MP_M-03_FMEA-Template_v0.1_20261030.xlsx", "fill_s04.py", "FMEA", "xlsx", []),
    "S3-05": ("MP_TPL-S05_Interface-Template_v0.1_20261030.docx", "fill_s05.py", "Interface-L2", "docx",
              [("S3-05_介面總覽圖.png", "sp3_if_overview.png", 3200),
               ("S3-05_時序圖.png", "sp3_sequence.png", 2400)]),
    "S3-06": ("MP_TPL-S06_QReport-Template_v0.1_20261030.docx", "fill_s06.py", "QReport-Q1", "docx", []),
    "M-06": ("MP_M-06_DataFileTable-Template_v0.1_20261116.xlsx", "fill_m06.py", "DataFileTable", "xlsx", []),
}

# 文件日期與 DATE 不同的（後來才加入的文件）
DOC_DATES = {"M-06": "20261116"}


def out_name(key, name, ext, version=VERSION, date=None):
    date = date or DOC_DATES.get(key, DATE)
    return f"SP3_{key}_{name}_{version}_{date}.{ext}"


def put_image(src, dst, width):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(src).convert("RGB")
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(dst, optimize=True)


def build_docx(key, tpl, script, images, out_path):
    with tempfile.TemporaryDirectory() as tmp:
        u = Path(tmp) / "u"
        with zipfile.ZipFile(TPL / tpl) as z:
            z.extractall(u)
        media = u / "word" / "media"
        media.mkdir(parents=True, exist_ok=True)
        for src, fname, width in images:
            if (ASSETS / src).exists():
                put_image(ASSETS / src, media / fname, width)
            else:
                print(f"  [{key}] 找不到 assets/{src}，保留範本貼圖框")
        subprocess.run([sys.executable, str(SCRIPTS / script), str(u)], check=True)
        out_path.unlink(missing_ok=True)
        with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(u.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(u).as_posix())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=DOCS, help="只產生指定文件")
    ap.add_argument("--archive", action="store_true", help="另存到 versions/<版次>_<日期>/")
    ap.add_argument("--force", action="store_true", help="versions/ 已有同版次時覆蓋")
    args = ap.parse_args()

    OUT.mkdir(exist_ok=True)
    built = []
    for key, (tpl, script, name, ext, images) in DOCS.items():
        if args.only and key != args.only:
            continue
        out_path = OUT / out_name(key, name, ext)
        print(f"[{key}] {out_path.name}")
        if ext == "docx":
            build_docx(key, tpl, script, images, out_path)
        else:
            subprocess.run([sys.executable, str(SCRIPTS / script), str(TPL / tpl), str(out_path)], check=True)
        built.append(out_path)

    if args.archive:
        dest = VERS / f"{VERSION}_{DATE}"
        if dest.exists() and not args.force:
            sys.exit(f"{dest} 已存在。確定要覆蓋請加 --force；要留新版請先改 build.py 的 VERSION／DATE。")
        dest.mkdir(parents=True, exist_ok=True)
        for p in built:
            shutil.copy2(p, dest / p.name)
        print(f"已另存到 {dest.relative_to(ROOT)}")
    print("完成。接著執行 scripts/check.py 檢查。")


if __name__ == "__main__":
    main()
