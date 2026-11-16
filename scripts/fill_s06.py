"""Fill MP_TPL-S06 (quarterly report) template, unpacked, with SP3's Q1 report."""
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
    zh, en = item if isinstance(item, tuple) else (item, None)
    lines = [mkp(part) for part in zh.split("\n")]
    if en is not None:
        lines.append(mkp(en, "4B5563"))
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


def clear_section_text(h):
    """Remove the template's placeholder paragraphs between a heading and the next heading/table."""
    el = h.getnext()
    while el is not None and el.tag == q("p") and style(el) not in ("1", "Heading1"):
        nxt = el.getnext()
        body.remove(el)
        el = nxt


def is_guidance(el):
    if el.tag != q("p"):
        return False
    t = text(el).strip()
    return t.startswith("【填寫說明】") or (t.startswith("Note:") and el.find(f".//{q('i')}") is not None)


for el in [e for e in body if is_guidance(e)]:
    body.remove(el)

tables = body.findall(q("tbl"))

# --- document control / revision ---
for tr in tables[0].findall(q("tr")):
    tcs = tr.findall(q("tc"))
    label = text(tcs[0])
    if label.startswith("文件名稱"):
        set_cell(tcs[1], ("季報（Q1）", "Quarterly Progress Report (Q1)"))
    elif label.startswith("文件編號"):
        set_cell(tcs[1], "SP3_S3-06")
    elif label.startswith("制定單位"):
        set_cell(tcs[1], ("子計畫三", "Subproject 3"))
tcs = tables[1].findall(q("tr"))[1].findall(q("tc"))
set_cell(tcs[1], "2026/11/06")
set_cell(tcs[3], "蔡承恩")

# --- 1 Purpose: template text is already the purpose; keep ---

# --- 2 Scope ---
h = heading("2 適用範圍")
clear_section_text(h)
insert_after(h, bi("報告期間：Q1：2026/08/01 – 2026/10/31。範圍：子計畫三（操作）。",
                   "Reporting period: Q1, 2026/08/01 – 2026/10/31. Scope: Subproject 3 (Manipulation)."))

# --- 3 References ---
rf = next_table(heading("3 參考文件"))
trs = rf.findall(q("tr"))
for tr in trs[1:3]:
    set_cell(tr.findall(q("tc"))[2], "v0.1")
proto = copy.deepcopy(trs[3])
r3 = trs[3].findall(q("tc"))
set_cell(r3[0], "—")
set_cell(r3[1], ("第一年度專案進度確認：系統架構與整合辦法", "Year-1 progress review: system architecture and integration"))
set_cell(r3[2], "V2")
for no, title, ver in [("—", ("子計畫三專案時程（初步規劃）", "SP3 project schedule (initial plan)"), "2026/10/12"),
                       ("SP3_S3-01～S3-05", ("子三交付文件", "SP3 deliverables"), "v0.1")]:
    tr = copy.deepcopy(proto)
    strip_ids(tr)
    a, b_, c = tr.findall(q("tc"))
    set_cell(a, no)
    set_cell(b_, title)
    set_cell(c, ver)
    rf.append(tr)

# --- 4 Terms ---
tm = next_table(heading("4 名詞與縮寫"))
proto = copy.deepcopy(tm.findall(q("tr"))[1])
tm.remove(tm.findall(q("tr"))[2])
for term, zh, en in [
    ("OKR／KR", "目標與關鍵結果", "Objectives and key results"),
    ("E2E", "端到端任務測試", "End-to-end task test"),
    ("Real-to-Sim", "依實體建立模擬模型並校正", "Build and calibrate a simulation model from the real hardware"),
    ("G0–G6", "每月底整合查核閘門", "Monthly integration gates"),
]:
    tr = copy.deepcopy(proto)
    strip_ids(tr)
    a, b_ = tr.findall(q("tc"))
    set_cell(a, term)
    set_cell(b_, (zh, en))
    tm.append(tr)

# --- 5 Summary ---
insert_after(heading("5 本季摘要"),
    bi("本季完成藥瓶位置辨識。為了在正式硬體到位前開發取放，子三自建測試平台，完成測試平台七軸手臂的設計、Real-to-Sim 建模與位置控制，並以 Linker Hand O6 完成靈巧手 Real-to-Sim 與位置控制測試（正式手臂與四指手屬子一與喜特，Real-to-Sim 屬子四）。",
       "This quarter we finished bottle position detection. To develop picking before the final hardware arrives, SP3 built a test platform and finished its 7-DoF arm design, real-to-sim model and position control, and completed real-to-sim and position-control tests with a Linker Hand O6 (the final arms and hands belong to SP1 and CT Green; real-to-sim belongs to SP4).")
    + bi("七軸手臂順應控制進度 20%，藥瓶姿態估測與靈巧手抓取模擬 40%；FIRA 手臂（測試平台）取放測試與藥瓶模型建置尚未完成。",
         "Arm compliance control is 20% done; bottle pose estimation and hand grasp simulation are 40% done; FIRA-arm (test platform) pick tests and the bottle model are not finished.")
    + bi("需總計畫確認順應控制的 CST 指令路徑（RPDO1 未含 0x6071）與 HMI 主責；需子一、喜特確認手臂與四指手的指令格式。另已交付 S3-01～S3-05 v0.1。",
         "We need the MP to confirm the CST command path for compliance (RPDO1 lacks 0x6071) and the HMI lead, and SP1 and CT Green to confirm the arm and four-finger hand command formats. S3-01 to S3-05 v0.1 have been delivered."))

# --- 6 OKR progress ---
fill_table(next_table(heading("6 OKR 進度")), [
    ["A1-1～A1-3", ("取放成功率 ≥ 85%、單次 ≤ 30 秒", "Pick success ≥ 85%, ≤ 30 s each"), ("尚未量測", "Not yet measured"), NA,
     ("落後", "Late"), ("G3 模擬、G5 實機量測；Q1 預定的 FIRA 手臂取放測試（時程 #18）未完成", "Measured at G3 (sim) and G5 (robot); the Q1 FIRA-arm pick test (schedule #18) is not done")],
    ["A1-1～A1-3", ("E2E 連續 20 次成功率 ≥ 80%", "≥ 80% success over 20 E2E runs"), ("尚未量測", "Not yet measured"), NA,
     ("正常", "On track"), ("總計畫主責，G5、G6 量測；子三提供取放", "MP lead, measured at G5/G6; SP3 provides picking")],
    ["A1-3", ("失敗 100% 可追溯", "100% of failures traceable"), ("錯誤碼草案 MAN-E-001～008", "Draft error codes MAN-E-001 to 008"), NA,
     ("正常", "On track"), ("依 M-01 §8 編碼，見 S3-05 第 9 章", "Coded per M-01 §8; see S3-05 section 9")],
])

# --- 7 Gates ---
fill_table(next_table(heading("7 閘門與查核點")), [
    ["G0", "11/13", ("回覆介面增刪；S3-05 介面設計（L2）配合介面規格 v1.0", "Interface changes reply; S3-05 (L2) for interface spec v1.0"), NA],
    ["G1", "11/27", ("協作任務狀態機規格 v1、設計審查包", "Support the task state machine v1 and design review pack"), NA],
    ["G3", "1/29", ("模組測試報告（取放 KR）、模擬 E2E", "Module test report (pick KR), sim E2E"), NA],
    ["G4", "2/26", ("感測與語音套件：LiDAR、RGB-D、麥克風、喇叭（與子二共同負責）", "Sensor and voice kit: LiDAR, RGB-D, mic, speaker (with SP2)"), NA],
])

# --- 8 Deliverables ---
DRAFT = ("草稿", "Draft")
fill_table(next_table(heading("8 交付物清單")), [
    ["S3-01", ("系統架構說明書", "System architecture"), "v0.1", DRAFT],
    ["S3-02", ("Code rule 規範與遵循確認", "Code rules and compliance"), "v0.1", DRAFT],
    ["S3-03", ("自我檢查表", "Self-check list"), "v0.1", DRAFT],
    ["S3-04", ("失效分析表", "FMEA"), "v0.1", DRAFT],
    ["S3-05", ("介面設計文件（L2）", "Interface control document (L2)"), "v0.1", DRAFT],
    ["S3-06", ("季報（Q1）", "Quarterly report (Q1)"), "v0.1", DRAFT],
])

# --- 9 Budget: no data yet, keep template row of （ ） ---

# --- 10 Issues and risks ---
fill_table(next_table(heading("10 問題與風險")), [
    ["1", ("子三的四指手取放依賴正式四指手（子一、喜特，G3 1/29 交付）", "SP3's four-finger picking depends on the final hands (SP1, CT Green, due G3 1/29)"),
     ("交期延後會延後 G3 四指手取放測試", "A late delivery delays the G3 hand picking tests"),
     ("期間以測試平台 Linker Hand O6 開發；向子一、喜特確認四指手規格與交期", "Develop on the test-platform Linker Hand O6 meanwhile; confirm hand spec and delivery with SP1 and CT Green"), NA, "1/29"],
    ["2", ("FIRA 手臂取放測試（#16–#18）與藥瓶模型建置（#19）未完成", "FIRA-arm pick tests (#16–#18) and the bottle model (#19) not done"),
     ("取放 KR 驗證延後", "Pick KR verification delayed"), ("Q2 重新排程", "Reschedule in Q2"), NA, NA],
    ["3", ("順應控制進度 20%；驅動器依 CiA 402 以 CST 實作，扭矩指令週期、延遲與 0x6071 未定（S3-01 待解決 #5、#6）",
           "Compliance 20% done; drives use CST per CiA 402, but torque-command rate, latency and 0x6071 are open (S3-01 issues #5, #6)"),
     ("順應控制無法在實機架構下驗證", "Compliance cannot be verified on the final architecture"),
     ("依 M-02 以 CST 設計；向總計畫確認指令路徑", "Design for CST per M-02; confirm the command path with the MP"), NA, "11/27"],
    ["4", ("介面 11/13 凍結 v1.0，子三手臂與手部指令格式等 7 項待解決", "Interfaces freeze at v1.0 on 11/13 with 7 SP3 items open, incl. arm and hand command formats"),
     ("凍結後變更需走介面變更單", "Changes after the freeze need a change request"),
     ("G0 前與總計畫、子一、喜特確認", "Confirm with the MP, SP1 and CT Green before G0"), "楊舒凱", "11/13"],
    ["5", ("HMI 主責衝突：計畫書列總計畫，OKR A1-2 列子三（簡報 p.36 決策 6；p.16、p.29 稱決策 7）", "HMI lead conflict: the proposal lists the MP, OKR A1-2 lists SP3 (decision 6 on slides p.36; called decision 7 on p.16 and p.29)"),
     ("若歸子三需新增人力與工作", "If assigned to SP3, more staff and work are needed"),
     ("請總主持人定案", "Ask the overall PI to decide"), "楊舒凱", NA],
    ["6", ("測試平台與正式硬體不同：五指 Linker Hand O6 對四指手、XM540 對 CAN FD 驅動器、AGX Orin 對 AGX Thor、Humble 對決策 1",
           "Test platform differs from the final hardware: five-finger Linker Hand O6 vs four-finger hand, XM540 vs CAN FD drives, AGX Orin vs AGX Thor, Humble vs decision 1"),
     ("正式硬體到位後需移植", "Porting needed once the final hardware arrives"),
     ("以硬體抽象層隔離硬體差異，模擬與實機同一套程式", "Isolate hardware differences in the HAL; one codebase for sim and robot"), NA, NA],
    ["7", ("測試平台手臂酬載上限約 336 g（肩關節空手最差姿態已用 74% 扭矩）", "Test-platform arm payload limit about 336 g (shoulder uses 74% of torque unloaded in the worst pose)"),
     ("較重藥瓶無法在測試平台驗證", "Heavier bottles cannot be tested on the test platform"),
     ("測試選用輕藥瓶；正式關節規格依子一、喜特", "Test with light bottles; final joint spec from SP1 and CT Green"), NA, NA],
])

# --- 11 Lessons learned ---
YES = ("是", "Yes")
fill_table(next_table(heading("11 失效分享")), [
    ["2026/10/29", ("測試平台模擬跑不到即時（約 30%），MoveIt 軌跡超前手臂，誤判扭矩飽和", "Test-platform simulation ran at ~30% real time; MoveIt trajectories ran ahead and looked like torque saturation"),
     ("單一機器人使用 GPU 物理，且每步都渲染", "GPU physics for a single robot, rendering every step"),
     ("改用 CPU 物理（每步 < 5 ms），渲染限 30 Hz", "CPU physics (< 5 ms per step), rendering capped at 30 Hz"), YES],
    ["2026/10/29", ("只重啟模擬端時，手臂一步跳回舊姿態，扭矩頂到上限", "Restarting only the simulator made the arm jump to an old pose and hit the torque limit"),
     ("通訊序號重新起算，橋接把新狀態當舊封包丟棄", "The message sequence restarted and the bridge dropped new states as stale"),
     ("兩端在逾時 0.5 s 後重設序號基準", "Both ends reset the sequence baseline after a 0.5 s timeout"), YES],
    ["2026/10/29", ("模擬中手臂靜止時振盪並頂到扭矩上限", "In simulation the arm oscillated at rest and hit the torque limit"),
     ("顯式 PD 增益依最大慣量推算，最小慣量姿態下阻尼項不穩定", "Explicit PD gains sized for maximum inertia became unstable at minimum inertia"),
     ("改用隱式致動器；推增益時同時檢查最小慣量", "Switched to an implicit actuator; check minimum inertia when sizing gains"), YES],
])

# --- 12 Next quarter (Q2: 11–1 月) ---
insert_after(heading("12 下季計畫"),
    bi("Q2（2026/11–2027/01）目標與交付：", "Q2 (2026/11–2027/01) goals and deliverables:")
    + bi("11/13 G0：介面增刪回覆，S3-05 介面設計（L2）配合介面規格 v1.0 凍結。",
         "11/13 G0: interface changes reply; S3-05 (L2) aligned with the interface spec v1.0 freeze.")
    + bi("11/27 G1：協作任務狀態機規格 v1 與設計審查包；與子二訂定 L3（RGB-D）介面文件。",
         "11/27 G1: support the task state machine v1 and design review pack; define the L3 (RGB-D) interface with SP2.")
    + bi("七軸手臂順應控制（至 11/19）、靈巧手順應控制（11/19–12/18）。",
         "Arm compliance control (to 11/19); hand compliance control (11/19–12/18).")
    + bi("藥瓶模型建置（至 11/26）、藥瓶姿態估測與靈巧手抓取模擬（至 12/31）、靈巧手藥瓶取放（11/12–12/31）；重新排程 FIRA 手臂取放測試。",
         "Bottle model (to 11/26); bottle pose estimation and hand grasp simulation (to 12/31); hand bottle picking (11/12–12/31); reschedule FIRA-arm pick tests.")
    + bi("1/29 G3：模組測試報告（取放 KR）與模擬 E2E。", "1/29 G3: module test report (pick KR) and sim E2E."))

tree.write(doc_path, xml_declaration=True, encoding="UTF-8", standalone=True)

hp = f"{U}/word/header1.xml"
h = open(hp, encoding="utf8").read().replace(" □ Subproject □", "三 Subproject 3")
open(hp, "w", encoding="utf8").write(h)
print("ok")
