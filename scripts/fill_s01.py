"""Fill MP_TPL-S01 template (unpacked) with SP3 system architecture content."""
import copy
import re
import sys

from lxml import etree

U = sys.argv[1]  # unpacked dir
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W14 = "http://schemas.microsoft.com/office/word/2010/wordml"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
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


def mkp(t, color="000000", after=None, jc=None):
    p = etree.Element(q("p"))
    ppr = etree.SubElement(p, q("pPr"))
    sp = etree.SubElement(ppr, q("spacing"))
    if after is not None:
        sp.set(q("after"), str(after))
    sp.set(q("line"), "288")
    sp.set(q("lineRule"), "auto")
    if jc:
        etree.SubElement(ppr, q("jc")).set(q("val"), jc)
    r = etree.SubElement(p, q("r"))
    rpr = etree.SubElement(r, q("rPr"))
    etree.SubElement(rpr, q("color")).set(q("val"), color)
    tt = etree.SubElement(r, q("t"))
    tt.text = t
    tt.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return p


def bi(zh, en):
    """Body paragraph pair: Chinese black, English gray (template convention)."""
    return [mkp(zh), mkp(en, "4B5563", after=100)]


def cell_lines(item):
    if isinstance(item, tuple):
        return [mkp(item[0]), mkp(item[1], "4B5563")]
    return [mkp(item)]


def set_cell(tc, item):
    for p in tc.findall(q("p")):
        tc.remove(p)
    for p in cell_lines(item):
        tc.append(p)


def strip_ids(el):
    for e in el.iter():
        for a in list(e.attrib):
            if a.startswith(f"{{{W14}}}"):
                del e.attrib[a]


def fill_table(tbl, rows, proto_index=1):
    """Replace data rows (all but header) with rows built from a prototype row."""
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
        if el.tag == q("p") and style(el) == "1" and text(el).startswith(prefix):
            return el
    raise KeyError(prefix)


def is_guidance(el):
    if el.tag != q("p"):
        return False
    t = text(el).strip()
    return t.startswith("【填寫說明】") or (t.startswith("Note:") and el.find(f".//{q('i')}") is not None)


def insert_after(anchor, els):
    for e in reversed(els):
        anchor.addnext(e)


def next_table(h):
    el = h.getnext()
    while el is not None and el.tag != q("tbl"):
        el = el.getnext()
    return el


# --- remove every guidance paragraph (template: delete when done) ---
for el in [e for e in body if is_guidance(e)]:
    body.remove(el)

tables = body.findall(q("tbl"))

# --- document control ---
dc = tables[0]
for tr in dc.findall(q("tr")):
    tcs = tr.findall(q("tc"))
    label = text(tcs[0])
    if label.startswith("文件編號"):
        set_cell(tcs[1], "SP3_S3-01")
    elif label.startswith("制定單位"):
        set_cell(tcs[1], ("子計畫三", "Subproject 3"))
    elif label.startswith("對應表單"):
        for t in tcs[1].iter(q("t")):
            t.text = t.text.replace("S#-05", "S3-05")

# --- revision history: first data row ---
rv = tables[1]
row = rv.findall(q("tr"))[1]
tcs = row.findall(q("tc"))
set_cell(tcs[1], "2026/11/06")
set_cell(tcs[3], "楊舒凱")

# --- 1 Purpose ---
insert_after(heading("1 目的"), bi(
    "本文件說明子計畫三（操作）的模組組成、資料流向與計畫邊界。子三依本文件實作各模組；總主控依本文件串接子三的對外資料；介面細節見 S3-05 介面設計文件。",
    "This document describes the modules, data flow and boundary of Subproject 3 (Manipulation). SP3 implements its modules per this document; the MP main controller connects SP3's external data per this document; interface details are in the S3-05 interface control document."))

# --- 2 Scope ---
insert_after(heading("2 適用範圍"),
    bi("子系統：子計畫三 操作（Manipulation）。", "Subsystem: Subproject 3, Manipulation.")
    + bi("模組：任務管理、藥瓶辨識、運動規劃（雙臂）、手部抓取、順應控制、硬體抽象層。",
         "Modules: task manager, bottle detection, dual-arm motion planning, hand grasping, compliance control, hardware abstraction layer.")
    + bi("硬體：雙七軸手臂與四指手 ×2 的設計、製作與驅動不屬子三（第 2 層，子一與喜特綠能；簡報 p.10、p.30、p.36），子三只使用其介面。RGB-D 相機經 L3 連接主控，由子二、子三共同負責（M-02 §6）；感測與語音套件（LiDAR、RGB-D、麥克風、喇叭）硬體由子二、子三共同負責（簡報 p.31）。",
         "Hardware: design, build and drives of the two 7-DoF arms and two four-finger hands are not SP3's (layer 2, SP1 and CT Green; slides p.10, p.30, p.36); SP3 only uses their interfaces. The RGB-D camera links to the controller over L3, led jointly by SP2 and SP3 (M-02 §6); the sensor and voice kit hardware (LiDAR, RGB-D, mic, speaker) is led jointly by SP2 and SP3 (slides p.31).")
    + bi("期間：第一年 115/08/01–116/06/30。", "Period: Year 1, 2026/08/01–2027/06/30."))

# --- 3 References: third (blank) row ---
rf = next_table(heading("3 參考文件"))
r3 = rf.findall(q("tr"))[3].findall(q("tc"))
set_cell(r3[0], "SP3_S3-05")
set_cell(r3[1], ("介面設計文件", "Interface control document"))
set_cell(r3[2], NA)
for tr in rf.findall(q("tr"))[1:3]:  # MP_M-01, MP_M-02 are both v0.1 (2026/10/30)
    set_cell(tr.findall(q("tc"))[2], "v0.1")

# --- 4 Terms: keep MP row, replace blank row ---
tm = next_table(heading("4 名詞與縮寫"))
mp_row = tm.findall(q("tr"))[1]
proto = copy.deepcopy(mp_row)
tm.remove(tm.findall(q("tr"))[2])
for term, zh, en in [
    ("HAL", "硬體抽象層", "Hardware abstraction layer"),
    ("IK", "逆運動學", "Inverse kinematics"),
    ("TF", "ROS2 座標轉換樹", "ROS2 coordinate transform tree"),
    ("CSP／CST", "CiA 402 循環同步位置／扭矩模式", "CiA 402 cyclic synchronous position / torque mode"),
]:
    tr = copy.deepcopy(proto)
    strip_ids(tr)
    a, b = tr.findall(q("tc"))
    set_cell(a, term)
    set_cell(b, (zh, en))
    tm.append(tr)

# --- 5 Overview ---
insert_after(heading("5 系統概述"),
    bi("子三負責機器人的雙臂取放：總主控接收取放任務，將 RGB-D 影像、關節狀態、急停、手部狀態與底盤位姿 TF 傳入子三；子三辨識藥瓶，以雙臂與四指手完成取放，再將結果與狀態、手臂關節指令、手部指令及模型軌跡回傳主控。",
       "SP3 handles dual-arm pick and place. The MP main controller receives the task and passes RGB-D images, joint states, E-stop, hand state and the base pose TF to SP3; SP3 detects the bottle, picks and places it with the arms and four-finger hands, and returns result and status, arm joint commands, hand commands and model/trajectory to the main controller.")
    + bi("子三對外只經總主控連接：任務、指令與結果走 L2；RGB-D 感測器到主控走 L3，由子二、子三共同負責（M-02 §6）。子二導航、子四孿生及子一、喜特的手臂手指控制皆由總主控串接，子計畫間不直接互傳。",
         "SP3 connects only through the main controller: tasks, commands and results over L2; the RGB-D sensor link to the controller is L3, led jointly by SP2 and SP3 (M-02 §6). SP2 navigation, the SP4 twin and SP1/CT Green arm and hand control are all relayed by the main controller, with no direct links between subprojects.")
    + bi("對應五層分工：第 4 層「操作與執行」，主責子計畫三（簡報 p.10）。",
         "Five-layer role: layer 4, manipulation and execution, led by SP3 (slides p.10).")
    + bi("第一年功能：藥瓶辨識、雙臂取放、雙臂運動規劃、順應控制、失敗重試（簡報 p.10、p.29）；另與子二共同負責感測與語音套件（G4 2/26），並協作任務狀態機規格 v1 與設計審查包（G1 11/27）。",
         "Year-1 functions: bottle detection, dual-arm picking, dual-arm motion planning, compliance control, retry on failure (slides p.10, p.29); also co-lead the sensor and voice kit with SP2 (G4, 2/26) and support the task state machine v1 and design review pack (G1, 11/27).")
    + bi("OKR：取放成功率 ≥ 85%、單次 ≤ 30 秒。", "OKR: ≥85% pick success, ≤30 s per pick."))

# --- 6 Architecture diagram: image into the placeholder cell ---
dg = next_table(heading("6 架構圖"))
tc = dg.find(f".//{q('tc')}")
for p in tc.findall(q("p")):
    tc.remove(p)
cx, cy = int(4.0 * 914400 * 454 / 574), int(4.0 * 914400)
drawing = f'''<w:p xmlns:w="{W}"><w:pPr><w:spacing w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr><w:r><w:drawing><wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="101" name="SP3 architecture"/><a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="101" name="sp3_arch.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip xmlns:r="{R}" r:embed="rIdSP3Arch"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'''
tc.append(etree.fromstring(drawing))

# --- 7 Module list ---
fill_table(next_table(heading("7 模組清單")), [
    [("任務管理", "Task manager"), ("串接流程、逾時、重試、中止及錯誤碼", "Sequencing, timeout, retry, abort and error codes"),
     ("主控取放任務；各模組結果", "Task from main controller; module results"), ("辨識請求；結果與狀態回主控", "Detection request; result and status to main controller"), NA, NA],
    [("藥瓶辨識", "Bottle detection"), ("目標辨識與深度三維定位", "Detection and 3D localization from depth"),
     ("RGB-D；底盤位姿 TF；辨識請求", "RGB-D; base pose TF; detection request"), ("位置到規劃；種類及尺寸到抓取", "Position to planning; type and size to grasping"), NA, NA],
    [("運動規劃（雙臂）", "Motion planning (dual-arm)"), ("選臂、IK、接近及放置路徑規劃", "Arm selection, IK, approach and place paths"),
     ("藥瓶位置；關節狀態", "Bottle position; joint states"), ("軌跡到順應控制；經主控到子四", "Trajectory to compliance control; to SP4 via main controller"), NA, NA],
    [("手部抓取", "Hand grasping"), ("選手勢並依感測確認抓取", "Choose grasp and confirm it by sensing"),
     ("種類與尺寸；手部狀態", "Type and size; hand state"), ("手勢及握力；抓穩結果", "Grasp pose and force; grasp result"), NA, NA],
    [("順應控制", "Compliance control"), ("調整剛性以處理接觸", "Adjust stiffness to handle contact"),
     ("軌跡；手勢及握力；關節狀態", "Trajectory; grasp pose and force; joint states"), ("帶剛性設定的關節指令", "Joint commands with stiffness"), NA, NA],
    [("硬體抽象層", "Hardware abstraction layer"), ("真機、子四孿生及模擬介面切換；急停停止輸出", "Switch robot, SP4 twin and simulation; stop output on E-stop"),
     ("關節指令；狀態及急停", "Joint commands; states and E-stop"), ("手臂與手部指令到主控", "Arm and hand commands to main controller"), NA, NA],
])

# --- 8 External interfaces ---
mc = ("總主控", "MP main controller")
fill_table(next_table(heading("8 對外介面")), [
    ["IF-SP3-001", ("取放任務、結果與狀態", "Pick-place task, result and status"), mc, "L2"],
    ["IF-SP3-002", ("RGB-D 影像", "RGB-D images"), ("感測器 → 總主控（子二、子三共同負責）", "Sensors → main controller (SP2 and SP3)"), "L3"],
    ["IF-SP3-003", ("關節狀態、急停", "Joint states, E-stop"), ("總主控（來源：子一、喜特）", "Main controller (from SP1, CT Green)"), "L2"],
    ["IF-SP3-004", ("手部狀態", "Hand state"), ("總主控（來源：喜特）", "Main controller (from CT Green)"), "L2"],
    ["IF-SP3-005", ("底盤位姿 TF", "Base pose TF"), ("總主控（來源：子一、子二）", "Main controller (from SP1, SP2)"), "L2"],
    ["IF-SP3-006", ("手臂關節指令", "Arm joint commands"), ("總主控（去向：子一、喜特）", "Main controller (to SP1, CT Green)"), "L2"],
    ["IF-SP3-007", ("手部指令", "Hand commands"), ("總主控（去向：子一、喜特）", "Main controller (to SP1, CT Green)"), "L2"],
    ["IF-SP3-008", ("模型、軌跡", "Model, trajectory"), ("總主控（去向：子四）", "Main controller (to SP4)"), "L2"],
])

# --- 9 States and error handling ---
insert_after(heading("9 狀態與錯誤處理"),
    bi("健康狀態：IDLE（待命）、BUSY（執行中）、ERROR（錯誤）、ESTOP（急停），由任務管理回報主控。",
       "Health states: IDLE, BUSY, ERROR, ESTOP, reported by the task manager to the main controller.")
    + bi(f"心跳：L2 心跳週期與逾時{NA}，依 M-02 §9。", "Heartbeat: L2 period and timeout (  ), per M-02 §9.")
    + bi("錯誤碼：依 M-01 §8，子三模組代碼 MAN，格式為「MAN-等級-三位序號」（例 MAN-E-001），等級 I 資訊、W 警告、E 錯誤、F 致命。",
         "Error codes: per M-01 §8, SP3 module code MAN, format MAN-level-number (e.g. MAN-E-001); levels I info, W warning, E error, F fatal.")
    + bi("任務逾時：單次取放超過任務時限 timeout_s（預設 30 秒），中止並回報錯誤碼。", "Task timeout: abort and report an error code if a pick exceeds timeout_s (default 30 s).")
    + bi("抓取失敗：最多重試 2 次（OKR A1-3 重試上限 ≤2），仍失敗則中止並回報錯誤碼。", "Grasp failure: retry up to 2 times (OKR A1-3: at most 2), then abort and report an error code.")
    + bi(f"關節狀態中斷：{NA} ms 未更新，停止輸出指令並中止任務。", "Joint states lost: no update for (  ) ms stops output and aborts the task.")
    + bi(f"影像中斷：{NA}秒無影像，辨識失敗並回報錯誤碼。", "Image lost: no image for (  ) s fails detection and reports an error code.")
    + bi("急停：硬體抽象層停止所有輸出，任務中止，解除前不接受新任務。", "E-stop: the HAL stops all output, the task aborts, and no new task is accepted until release."))

# --- 10 Hardware and computing ---
insert_after(heading("10 硬體與運算資源"),
    bi("感測器：RGB-D 相機經 L3 連接主控；感測與語音套件（LiDAR、RGB-D、麥克風、喇叭）由子二、子三共同負責（簡報 p.31，G4 2/26）；關節與手部狀態由子計畫一與喜特綠能經總主控提供。",
       "Sensors: the RGB-D camera links to the controller over L3; the sensor and voice kit (LiDAR, RGB-D, mic, speaker) is led jointly by SP2 and SP3 (slides p.31, G4 2/26); joint and hand states come from SP1 and CT Green via the main controller.")
    + bi("手臂與四指手：雙七軸手臂、四指手 ×2，硬體與驅動屬子計畫一與喜特綠能（M-02 §8），子三不直接連接。",
         "Arms and hands: two 7-DoF arms and two four-finger hands; hardware and drives belong to SP1 and CT Green (M-02 §8), and SP3 does not connect to them directly.")
    + bi("現階段測試平台（正式硬體確定後移植）：手臂 Dynamixel XM540-W270-R ×14；手 Linker Hand O6 ×2（五指，計畫為四指手）；相機 ZED X Mini（2mm P）；運算 Jetson AGX Orin。",
         "Current test platform (to be ported once the final hardware is set): arms with 14 Dynamixel XM540-W270-R; two Linker Hand O6 (five-finger; the project uses four-finger hands); ZED X Mini camera (2mm P); Jetson AGX Orin computer.")
    + bi("運算平台：機器人主控 NVIDIA Jetson AGX Thor（總計畫提供，簡報 p.4）；測試期間為 Jetson AGX Orin（測試平台）。",
         "Computing platform: the robot main computer, NVIDIA Jetson AGX Thor (provided by the MP, slides p.4); Jetson AGX Orin during testing (test platform).")
    + bi(f"記憶體與頻寬：{NA}", "Memory and bandwidth: (  )")
    + bi(f"功耗：{NA}", "Power: (  )"))

# --- 11 Simulation and robot ---
insert_after(heading("11 模擬與實機切換"),
    bi("任務管理、藥瓶辨識、運動規劃、手部抓取與順應控制的程式不變，只由硬體抽象層以 launch 參數切換執行端：",
       "The task manager, bottle detection, motion planning, hand grasping and compliance control stay the same; only the HAL switches the execution target by a launch parameter:")
    + bi("實機：手臂與手部指令經總主控送往子計畫一與喜特綠能的驅動器。", "Robot: arm and hand commands go to the SP1 and CT Green drives via the main controller.")
    + bi("子四孿生：指令經總主控送往子計畫四的 Isaac Sim。", "SP4 twin: commands go to SP4's Isaac Sim via the main controller.")
    + bi("模擬：子三內部的純運動學模擬，無物理，用於規劃功能測試。",
         "Simulation: SP3's internal kinematics-only simulation, without physics, for planning tests."))

# --- 12 Open issues ---
fill_table(next_table(heading("12 待解決事項")), [
    ["1", ("手臂命令格式", "Arm command format"), NA, NA],
    ["2", ("TF 頻率", "TF rate"), NA, NA],
    ["3", ("Kp/Kd 路徑", "Kp/Kd path"), NA, NA],
    ["4", ("急停反應條件", "E-stop response conditions"), NA, NA],
    ["5", ("順應控制依 M-02 §8 採 CST 模式（手臂 SYNC 500 Hz），子三扭矩指令經總主控送到驅動器的週期與延遲",
           "Compliance uses CST per M-02 §8 (arm SYNC 500 Hz): rate and latency of SP3 torque commands through the main controller to the drives"), NA, NA],
    ["6", ("M-02 §8 的 RPDO1 只有扭矩前饋 0x60B2，未含 CST 目標扭矩 0x6071，需總計畫補充",
           "M-02 §8 RPDO1 carries only torque offset 0x60B2, not the CST target torque 0x6071; the MP needs to add it"), NA, NA],
    ["7", ("IF-SP3-008 子三交給子四的「模型」內容與交付方式（正式 URDF 由子四製作）",
           "Content and delivery of the 'model' SP3 gives SP4 under IF-SP3-008 (the final URDF is made by SP4)"), NA, NA],
])

tree.write(doc_path, xml_declaration=True, encoding="UTF-8", standalone=True)

# --- header: 子計畫 □ Subproject □ -> 子計畫三 Subproject 3 ---
hp = f"{U}/word/header1.xml"
h = open(hp, encoding="utf8").read().replace(" □ Subproject □", "三 Subproject 3")
open(hp, "w", encoding="utf8").write(h)

# --- image relationship + content type ---
rp = f"{U}/word/_rels/document.xml.rels"
rels = open(rp, encoding="utf8").read()
if "rIdSP3Arch" not in rels:
    rels = rels.replace("</Relationships>",
        '<Relationship Id="rIdSP3Arch" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/sp3_arch.png"/></Relationships>')
    open(rp, "w", encoding="utf8").write(rels)
cp = f"{U}/[Content_Types].xml"
ct = open(cp, encoding="utf8").read()
if 'Extension="png"' not in ct:
    ct = ct.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1)
    open(cp, "w", encoding="utf8").write(ct)
print("ok")
