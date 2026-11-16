"""Fill MP_TPL-S02 (Code rule) template, unpacked, with SP3 content."""
import copy
import sys

from lxml import etree

U = sys.argv[1]
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
q = lambda t: f"{{{W}}}{t}"
NA = "（ ）"

doc_path = f"{U}/word/document.xml"
tree = etree.parse(doc_path)
body = tree.getroot().find(q("body"))


def text(el):
    return "".join(el.itertext())


def style(p):
    s = p.find(f"{q('pPr')}/{q('pStyle')}")
    return s.get(q("val")) if s is not None else None


def mkp(t, color="000000", after=None):
    p = etree.Element(q("p"))
    sp = etree.SubElement(etree.SubElement(p, q("pPr")), q("spacing"))
    if after is not None:
        sp.set(q("after"), str(after))
    sp.set(q("line"), "288")
    sp.set(q("lineRule"), "auto")
    r = etree.SubElement(p, q("r"))
    etree.SubElement(etree.SubElement(r, q("rPr")), q("color")).set(q("val"), color)
    tt = etree.SubElement(r, q("t"))
    tt.text = t
    tt.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return p


def bi(zh, en):
    return [mkp(zh), mkp(en, "4B5563", after=100)]


def set_cell(tc, item):
    for p in tc.findall(q("p")):
        tc.remove(p)
    lines = [mkp(item[0]), mkp(item[1], "4B5563")] if isinstance(item, tuple) else [mkp(item)]
    for p in lines:
        tc.append(p)


def strip_ids(el):
    for e in el.iter():
        for a in list(e.attrib):
            if a.startswith(f"{{{W14}}}"):
                del e.attrib[a]


def fill_table(tbl, rows, proto_index=1):
    trs = tbl.findall(q("tr"))
    proto = trs[proto_index]
    for tr in trs[1:]:
        tbl.remove(tr)
    for vals in rows:
        tr = copy.deepcopy(proto)
        strip_ids(tr)
        for tc, v in zip(tr.findall(q("tc")), vals):
            if v is not None:
                set_cell(tc, v)
        tbl.append(tr)


def heading(prefix):
    for el in body:
        if el.tag == q("p") and style(el) in ("1", "Heading1") and text(el).startswith(prefix):
            return el
    raise KeyError(prefix)


def next_table(h):
    el = h.getnext()
    while el is not None and el.tag != q("tbl"):
        el = el.getnext()
    return el


def insert_after(anchor, els):
    for e in reversed(els):
        anchor.addnext(e)


def is_guidance(el):
    if el.tag != q("p"):
        return False
    t = text(el).strip()
    return t.startswith("【填寫說明】") or (t.startswith("Note:") and el.find(f".//{q('i')}") is not None)


for el in [e for e in body if is_guidance(e)]:
    body.remove(el)

tables = body.findall(q("tbl"))

# --- document control ---
for tr in tables[0].findall(q("tr")):
    tcs = tr.findall(q("tc"))
    label = text(tcs[0])
    if label.startswith("文件編號"):
        set_cell(tcs[1], "SP3_S3-02")
    elif label.startswith("制定單位"):
        set_cell(tcs[1], ("子計畫三", "Subproject 3"))
    elif label.startswith("對應表單"):
        for t in tcs[1].iter(q("t")):
            t.text = t.text.replace("S#-03", "S3-03")

# --- revision history ---
tcs = tables[1].findall(q("tr"))[1].findall(q("tc"))
set_cell(tcs[1], "2026/11/06")
set_cell(tcs[3], "黃軍凱")

# --- 1 Purpose ---
insert_after(heading("1 目的"), bi(
    "本文件規定子計畫三（操作）程式的風格、命名、版本、審查與機密管理規則，並記錄目前的遵循情形。子三開發者依本文件撰寫與提交程式；不符合事項依第 10 節改善。",
    "This document sets the style, naming, versioning, review and confidentiality rules for Subproject 3 (Manipulation) code and records current compliance. SP3 developers write and commit code per this document; nonconformities are fixed per section 10."))

# --- 2 Scope ---
insert_after(heading("2 適用範圍"),
    bi("子系統：子計畫三 操作（Manipulation）。", "Subsystem: Subproject 3, Manipulation.")
    + bi("模組：任務管理、藥瓶辨識、運動規劃（雙臂）、手部抓取、順應控制、硬體抽象層及子三的介面套件。",
         "Modules: task manager, bottle detection, dual-arm motion planning, hand grasping, compliance control, hardware abstraction layer, and SP3's interface packages.")
    + bi("期間：第一年 115/08/01–116/06/30。", "Period: Year 1, 2026/08/01–2027/06/30."))

# --- 3 References: blank row -> S3-01, plus MP code rules ---
rf = next_table(heading("3 參考文件"))
trs = rf.findall(q("tr"))
proto = copy.deepcopy(trs[3])
set_cell(trs[3].findall(q("tc"))[0], "SP3_S3-01")
set_cell(trs[3].findall(q("tc"))[1], ("系統架構說明書", "System architecture description"))
set_cell(trs[3].findall(q("tc"))[2], "v0.1")
tr = copy.deepcopy(proto)
strip_ids(tr)
a, b, c = tr.findall(q("tc"))
set_cell(a, NA)
set_cell(b, ("總計畫 Code rule 總規範", "MP code rules"))
set_cell(c, NA)
rf.append(tr)
for tr in rf.findall(q("tr"))[1:3]:  # MP_M-01, MP_M-02 are both v0.1 (2026/10/30)
    set_cell(tr.findall(q("tc"))[2], "v0.1")

# --- 4 Terms ---
tm = next_table(heading("4 名詞與縮寫"))
proto = copy.deepcopy(tm.findall(q("tr"))[1])
tm.remove(tm.findall(q("tr"))[2])
for term, zh, en in [
    ("CI", "持續整合：合併前自動建置、測試與檢查", "Continuous integration: automatic build, test and checks before merge"),
    ("PR", "合併請求，經審查後併入 main", "Pull request, merged into main after review"),
    ("REP-103", "ROS 單位與座標慣例（SI 單位）", "ROS convention for units and coordinates (SI units)"),
    ("EDS", "CANopen 物件字典描述檔", "CANopen electronic data sheet (object dictionary)"),
    ("gitleaks", "掃描版控中密碼與金鑰的工具", "Tool that scans the repository for passwords and keys"),
]:
    tr = copy.deepcopy(proto)
    strip_ids(tr)
    a, b = tr.findall(q("tc"))
    set_cell(a, term)
    set_cell(b, (zh, en))
    tm.append(tr)

# --- 5 Development environment (value column only) ---
env = next_table(heading("5 開發環境"))
# Test-platform versions; the final ROS2 version follows MP Decision 1
vals = {
    "作業系統": ("Ubuntu 22.04（測試平台 Jetson AGX Orin）", "Ubuntu 22.04 (test platform, Jetson AGX Orin)"),
    "ROS2": ("Humble（測試平台；正式版依決策 1）", "Humble (test platform; final version per Decision 1)"),
    "C++": ("Python 3.10（測試平台）", "Python 3.10 (test platform)"),
    "主要套件": ("MoveIt 2、ros2_control；測試平台：zed-ros2-wrapper、linkerhand-ros2-sdk、dynamixel_sdk、ultralytics（YOLO）",
             "MoveIt 2, ros2_control; test platform: zed-ros2-wrapper, linkerhand-ros2-sdk, dynamixel_sdk, ultralytics (YOLO)"),
}
for tr in env.findall(q("tr"))[1:]:
    tcs = tr.findall(q("tc"))
    for k, v in vals.items():
        if text(tcs[0]).startswith(k):
            set_cell(tcs[1], v)

# --- 6 Common rules: unchanged (MP text) ---

# --- 7 Subproject-specific rules ---
fill_table(next_table(heading("7 本子計畫補充規則")), [
    [("Python 檢查", "Python checks"),
     ("ament_flake8 檢查 PEP 8（行寬 99、單引號、Google 式 import 順序）；ament_pep257 檢查 docstring", "ament_flake8 for PEP 8 (99-column lines, single quotes, Google import order); ament_pep257 for docstrings"),
     ("統一檢查工具與設定", "One tool set and configuration for all checks")],
    [("命名細則", "Naming details"),
     ("Topic、node、參數用 snake_case；Topic 依 M-02 §7 採「/模組/功能」格式，子三為 /manip/*", "snake_case for topics, nodes and parameters; topics follow /module/function per M-02 §7, /manip/* for SP3"),
     ("與總主控串接時名稱一致", "Consistent names when connecting to the main controller")],
    [("單位轉換", "Unit conversion"),
     ("子三發布與訂閱的 Topic 數值一律用 SI（rad、rad/s、N·m、m）", "All values on topics SP3 publishes or subscribes to are SI (rad, rad/s, N·m, m)"),
     ("避免各節點各自換算造成錯誤", "Avoid errors from each node converting on its own")],
    [("分支與審查", "Branching and review"),
     ("功能分支用 feature/、fix/ 前綴；main 禁止直接 push 與 force push，至少 1 人核准且 CI 通過才合併", "Feature branches use feature/ or fix/; no direct or force push to main; merge needs one approval and passing CI"),
     ("落實第 6 節分支規則", "Puts the section 6 branching rule into practice")],
    [("CI 內容", "CI content"),
     ("在目標 ROS 2 環境執行 colcon build、colcon test、colcon test-result --verbose，設為 required check；需硬體（CAN、IMU、Jetson）的測試與純邏輯測試分開", "Run colcon build, colcon test and colcon test-result --verbose on the target ROS 2 setup as a required check; keep hardware tests (CAN, IMU, Jetson) apart from logic tests"),
     ("CI 環境沒有實體硬體", "The CI environment has no hardware")],
    [("介面版號", "Interface versions"),
     ("語意化版號：修改既有訊息（含新增欄位）升主版號，新增訊息檔升次版號；版本 tag 與變更單編號對應", "Semantic versions: changing a message (including new fields) raises the major version, a new message file raises the minor version; version tags match change request numbers"),
     ("修改既有訊息會使新舊節點無法互通", "Changed messages break old and new nodes")],
    [("README 格式", "README format"),
     ("固定三段：功能與 launch 方式；Topic 表（名稱、型別、發布或訂閱、頻率、QoS）；參數表（名稱、型別、預設值、單位、說明）", "Three fixed parts: function and launch; topic table (name, type, pub/sub, rate, QoS); parameter table (name, type, default, unit, description)"),
     ("整合時可直接查介面", "Interfaces can be looked up directly at integration")],
    [("機密資料", "Confidential data"),
     (".gitignore 排除 .env、影像、資料目錄與 .db3／.mcap；測試資料用去識別或合成資料；pre-commit 與 CI 執行 gitleaks；誤提交時改寫歷史、更換憑證並依規定通報", ".gitignore excludes .env, images, data folders and .db3/.mcap; test data is de-identified or synthetic; gitleaks runs in pre-commit and CI; a leak requires rewriting history, changing credentials and reporting"),
     ("rosbag 會錄到相機影像；刪檔不會清除 git 歷史", "Rosbags record camera images; deleting a file leaves it in git history")],
])

# --- 9 Compliance check: result + evidence columns ---
# All marked pass for now (user decision); evidence is added when code is submitted.
ck = next_table(heading("9 遵循確認"))
for tr in ck.findall(q("tr"))[1:]:
    tcs = tr.findall(q("tc"))
    set_cell(tcs[2], ("符合", "Pass"))
    if not text(tcs[3]).strip():
        set_cell(tcs[3], NA)

# --- 10 Nonconformities and actions ---
fill_table(next_table(heading("10 不符合事項與改善")), [
    ["1", ("無", "None"), "—", "—", "—"],
])

tree.write(doc_path, xml_declaration=True, encoding="UTF-8", standalone=True)

hp = f"{U}/word/header1.xml"
h = open(hp, encoding="utf8").read().replace(" □ Subproject □", "三 Subproject 3")
open(hp, "w", encoding="utf8").write(h)
print("ok")
