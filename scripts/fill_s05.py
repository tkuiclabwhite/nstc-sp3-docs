"""Fill MP_TPL-S05 (ICD) template, unpacked, with SP3's L2 interfaces."""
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
        set_cell(tcs[1], ("介面設計文件（L2）", "Interface Control Document (ICD), L2"))
    elif label.startswith("文件編號"):
        set_cell(tcs[1], "SP3_S3-05")
    elif label.startswith("制定單位"):
        set_cell(tcs[1], ("子計畫三", "Subproject 3"))
    elif label.startswith("對應表單"):
        for t in tcs[1].iter(q("t")):
            t.text = t.text.replace("S#-01", "S3-01")
tcs = tables[1].findall(q("tr"))[1].findall(q("tc"))
set_cell(tcs[1], "2026/11/06")
set_cell(tcs[3], "楊舒凱")

# --- 1 Purpose ---
insert_after(heading("1 目的"), bi(
    "本文件定義子計畫三（操作）在 L2（總主控 ↔ 操作）的所有介面：名稱、型別、方向、欄位、單位、頻率與逾時行為。總主控依本文件實作轉送；子一、喜特、子二、子四依本文件確認經主控往來的資料。",
    "This document defines every interface of Subproject 3 (Manipulation) on L2 (main controller ↔ manipulation): name, type, direction, fields, units, rate and timeout behavior. The main controller implements relaying per this document; SP1, CT Green, SP2 and SP4 confirm the data exchanged through the controller."))

# --- 2 Scope ---
insert_after(heading("2 適用範圍"),
    bi("層級：L2，ROS2 Topic／Service／Action（M-02 §6）。", "Layer: L2, ROS2 topics, services and actions (M-02 §6).")
    + bi("介面：IF-SP3-001、003～008，共 7 項（編號同 S3-01）。IF-SP3-002 RGB-D 屬 L3，與子二另訂。",
         "Interfaces: IF-SP3-001 and 003–008, seven in total (numbers as in S3-01). IF-SP3-002 RGB-D is on L3 and is defined separately with SP2.")
    + bi("模組：任務管理、藥瓶辨識、運動規劃（雙臂）、手部抓取、順應控制、硬體抽象層。",
         "Modules: task manager, bottle detection, dual-arm motion planning, hand grasping, compliance control, hardware abstraction layer.")
    + bi("期間：第一年 115/08/01–116/06/30。", "Period: Year 1, 2026/08/01–2027/06/30."))

# --- 3 References ---
rf = next_table(heading("3 參考文件"))
trs = rf.findall(q("tr"))
for tr in trs[1:3]:
    set_cell(tr.findall(q("tc"))[2], "v0.1")
proto = copy.deepcopy(trs[3])
r3 = trs[3].findall(q("tc"))
set_cell(r3[0], "SP3_S3-01")
set_cell(r3[1], ("系統架構說明書", "System architecture description"))
set_cell(r3[2], "v0.1")
tr = copy.deepcopy(proto)
strip_ids(tr)
a, b_, c = tr.findall(q("tc"))
set_cell(a, "CiA 402")
set_cell(b_, ("驅動器與運動控制規範", "Drives and motion control profile"))
set_cell(c, "—")
rf.append(tr)

# --- 4 Terms ---
tm = next_table(heading("4 名詞與縮寫"))
proto = copy.deepcopy(tm.findall(q("tr"))[1])
tm.remove(tm.findall(q("tr"))[2])
for term, zh, en in [
    ("Action", "ROS2 長時間任務介面：goal、feedback、result，可取消", "ROS2 long-task interface with goal, feedback and result; cancellable"),
    ("CSP／CST", "CiA 402 循環同步位置／扭矩模式", "CiA 402 cyclic synchronous position / torque mode"),
    ("RPDO／TPDO", "CANopen 接收／發送過程資料物件", "CANopen receive / transmit process data object"),
    ("MAN", "子三模組代碼（M-01 §8）", "SP3 module code (M-01 §8)"),
]:
    tr = copy.deepcopy(proto)
    strip_ids(tr)
    a, b_ = tr.findall(q("tc"))
    set_cell(a, term)
    set_cell(b_, (zh, en))
    tm.append(tr)

# --- 5 Overview: diagram placeholder kept (user will advise) ---

# --- 6 Interface list ---
MC = ("總主控", "Main controller")
fill_table(next_table(heading("6 介面清單")), [
    ["IF-SP3-001", ("取放任務、結果與狀態\n/manip/pick_place、/manip/status", "Pick-place task, result and status"),
     "Action＋Topic", ("主控 ⇄ 子三", "Controller ⇄ SP3"), ("子三", "SP3"), MC,
     (f"依任務；狀態 {NA}", "Per task; status (  )"), ("任務 30 s", "30 s per task")],
    ["IF-SP3-003", ("關節狀態、急停\n/joint_states、/estop", "Joint states, E-stop"),
     "Topic", ("主控 → 子三", "Controller → SP3"), ("總主控（來源：子一、喜特）", "Controller (from SP1, CT Green)"), ("子三", "SP3"),
     (f"{NA}（驅動器 500 Hz）", "(  ) (drives at 500 Hz)"), NA],
    ["IF-SP3-004", ("手部狀態\n/hand/left/state、/hand/right/state", "Hand state"),
     "Topic", ("主控 → 子三", "Controller → SP3"), ("總主控（來源：喜特）", "Controller (from CT Green)"), ("子三", "SP3"),
     (f"{NA}（手部 200 Hz）", "(  ) (hands at 200 Hz)"), NA],
    ["IF-SP3-005", ("底盤位姿 TF\n/tf、/tf_static", "Base pose TF"),
     "Topic (TF)", ("主控 → 子三", "Controller → SP3"), ("總主控（來源：子一、子二）", "Controller (from SP1, SP2)"), ("子三", "SP3"), NA, NA],
    ["IF-SP3-006", ("手臂關節指令\n/manip/joint_command、/manip/set_control_mode", "Arm joint commands"),
     "Topic＋Service", ("子三 → 主控", "SP3 → controller"), ("子三", "SP3"), ("總主控（去向：子一、喜特）", "Controller (to SP1, CT Green)"),
     (f"{NA}（驅動器 500 Hz）", "(  ) (drives at 500 Hz)"), NA],
    ["IF-SP3-007", ("手部指令\n/hand/left、/hand/right", "Hand commands"),
     "Topic", ("子三 → 主控", "SP3 → controller"), ("子一（簡報 p.19）", "SP1 (slides p.19)"), ("子三", "SP3"),
     (f"{NA}（手部 200 Hz）", "(  ) (hands at 200 Hz)"), NA],
    ["IF-SP3-008", ("模型、軌跡\n/manip/planned_trajectory", "Model, trajectory"),
     ("Topic＋檔案", "Topic + file"), ("子三 → 主控", "SP3 → controller"), ("子三", "SP3"), ("總主控（去向：子四）", "Controller (to SP4)"),
     ("每次規劃一筆", "Once per plan"), "—"],
])

# --- 7 Message definitions: one heading + intro + table per interface ---
URDF = ("依共用 URDF", "Per shared URDF")
defs = [
    ("7.1 IF-SP3-001 取放任務、結果與狀態",
     ("Action /manip/pick_place（sp3_interfaces/action/PickPlace）；Topic /manip/status（sp3_interfaces/msg/ManipStatus）。",
      "Action /manip/pick_place (sp3_interfaces/action/PickPlace); topic /manip/status (sp3_interfaces/msg/ManipStatus)."),
     [["goal.task_id", "string", "—", "T-YYYYMMDD-NNNN（M-01 §6）", ("任務編號", "Task ID")],
      ["goal.bottle_class", "string", "—", NA, ("藥瓶種類", "Bottle type")],
      ["goal.arm", "uint8", "—", "0 AUTO／1 LEFT／2 RIGHT", ("使用手臂", "Arm to use")],
      ["goal.place_target", "string", "—", NA, ("放置位置編號", "Place location ID")],
      ["goal.timeout_s", "float32", "s", "0–300，預設 30", ("任務時限（預設值＝KR 單次 ≤ 30 秒）", "Task time limit (default = KR, ≤ 30 s per pick)")],
      ["feedback.stage", "uint8", "—", "0–6", ("0 辨識、1 規劃、2 接近、3 抓取、4 驗證、5 放置、6 退回", "0 detect, 1 plan, 2 approach, 3 grasp, 4 verify, 5 place, 6 retreat")],
      ["feedback.retry_count", "uint8", ("次", "count"), "0–2", ("已重試次數（上限 2，OKR A1-3）", "Retries so far (max 2, OKR A1-3)")],
      ["result.success", "bool", "—", "—", ("是否成功", "Succeeded")],
      ["result.error_code", "string", "—", "MAN-x-nnn（M-01 §8）", ("失敗時的錯誤碼；成功時為空", "Error code on failure; empty on success")],
      ["result.message", "string", "—", "—", ("人可讀說明", "Human-readable message")],
      ["result.duration_s", "float32", "s", "≥ 0", ("任務耗時", "Task duration")],
      ["status.header.stamp", "builtin_interfaces/Time", "—", "—", ("時間戳", "Timestamp")],
      ["status.state", "uint8", "—", "0 IDLE／1 BUSY／2 ERROR／3 ESTOP", ("子三健康狀態", "SP3 health state")],
      ["status.error_code", "string", "—", "MAN-x-nnn", ("目前錯誤碼", "Current error code")],
      ["status.task_id", "string", "—", "—", ("目前任務編號", "Current task ID")],
      ["status.stage", "int8", "—", "−1 無任務／0–6", ("目前階段（同 feedback.stage）", "Current stage (as feedback.stage)")],
      ["status.feedback", "string", "—", "—", ("最新進度說明", "Latest progress text")],
      ["status.last_message", "string", "—", "—", ("上一個任務的 result.message", "result.message of the last task")],
      ["status.arm_speed", "float32", NA, NA, ("目前手臂速度設定", "Current arm speed setting")],
      ["status.wrist_tilt_deg", "float32", "°", "0–60", ("抓取時手腕往下角度", "Wrist down-tilt when grasping")],
      ["status.place_untilt_deg", "float32", "°", "≥ 0", ("放下時手腕回正角度", "Wrist un-tilt when placing")]]),
    ("7.2 IF-SP3-003 關節狀態、急停",
     ("Topic /joint_states（sensor_msgs/JointState），欄位對應驅動器 TPDO1（M-02 §8）；Topic /estop，型別待定。急停本身走硬體迴路，/estop 僅為通知。",
      "Topic /joint_states (sensor_msgs/JointState), fields map to drive TPDO1 (M-02 §8); topic /estop, type to be set. The E-stop itself is a hardware loop; /estop only notifies."),
     [["name", "string[]", "—", URDF, ("關節名稱", "Joint names")],
      ["position", "float64[]", "rad", ("依關節限制", "Per joint limits"), ("實際位置（0x6064）", "Actual position (0x6064)")],
      ["velocity", "float64[]", "rad/s", "—", ("實際速度（0x606C）", "Actual velocity (0x606C)")],
      ["effort", "float64[]", "N·m", "—", ("實際扭矩（0x6077）", "Actual torque (0x6077)")],
      ["/estop", NA, "—", "—", ("急停狀態", "E-stop state")]]),
    ("7.3 IF-SP3-004 手部狀態",
     ("Topic /hand/left/state、/hand/right/state（名稱待定；建議 sensor_msgs/JointState）。四指手關節數待喜特手部控制板定案。",
      "Topics /hand/left/state and /hand/right/state (names to be set; sensor_msgs/JointState proposed). Joint count awaits the CT Green hand board."),
     [["name", "string[]", "—", NA, ("手指關節名稱", "Finger joint names")],
      ["position", "float64[]", "rad", NA, ("手指位置", "Finger positions")],
      ["effort", "float64[]", NA, NA, ("握力或電流回饋", "Grip force or current feedback")]]),
    ("7.4 IF-SP3-005 底盤位姿 TF",
     ("Topic /tf、/tf_static（tf2_msgs/TFMessage），提供方子一（簡報 p.19）。子三需要 map → base_link（定位由子二）與機器人本體座標（子一）；座標系依共用 URDF（M-02 §7）。",
      "Topics /tf and /tf_static (tf2_msgs/TFMessage), provided by SP1 (slides p.19). SP3 needs map → base_link (localization by SP2) and the robot frames (SP1); frames follow the shared URDF (M-02 §7)."),
     [["transforms[].header.frame_id", "string", "—", URDF, ("父座標系，例 map", "Parent frame, e.g. map")],
      ["transforms[].child_frame_id", "string", "—", URDF, ("子座標系，例 base_link", "Child frame, e.g. base_link")],
      ["transforms[].transform.translation", "geometry_msgs/Vector3", "m", "—", ("位移", "Translation")],
      ["transforms[].transform.rotation", "geometry_msgs/Quaternion", "—", ("單位四元數", "Unit quaternion"), ("旋轉", "Rotation")]]),
    ("7.5 IF-SP3-006 手臂關節指令",
     ("Topic /manip/joint_command（sensor_msgs/JointState），欄位一對一對應驅動器 RPDO1（M-02 §8）；Service /manip/set_control_mode（sp3_interfaces/srv/SetControlMode）切換 CSP／CST，對應 0x6060。CST 目標扭矩 0x6071 的對應見 S3-01 待解決事項 6。",
      "Topic /manip/joint_command (sensor_msgs/JointState), fields map one-to-one to drive RPDO1 (M-02 §8); service /manip/set_control_mode (sp3_interfaces/srv/SetControlMode) switches CSP/CST via 0x6060. Mapping of the CST target torque 0x6071: see S3-01 open issue 6."),
     [["name", "string[]", "—", URDF, ("關節名稱", "Joint names")],
      ["position", "float64[]", "rad", ("依關節限制", "Per joint limits"), ("目標位置 → 0x607A", "Target position → 0x607A")],
      ["velocity", "float64[]", "rad/s", NA, ("速度前饋 → 0x60B1", "Velocity offset → 0x60B1")],
      ["effort", "float64[]", "N·m", NA, ("扭矩前饋 → 0x60B2", "Torque offset → 0x60B2")],
      ["request.mode", "int8", "—", "8 CSP／10 CST", ("操作模式（0x6060）", "Mode of operation (0x6060)")],
      ["request.joints", "string[]", "—", URDF, ("要切換的關節", "Joints to switch")],
      ["response.success", "bool", "—", "—", ("是否切換成功", "Switched")],
      ["response.message", "string", "—", "—", ("說明", "Message")]]),
    ("7.6 IF-SP3-007 手部指令",
     ("Topic /hand/left、/hand/right（型別待定；建議 sensor_msgs/JointState），介面提供方子一（簡報 p.19），子三發送指令，經總主控送往喜特手部控制板。",
      "Topics /hand/left and /hand/right (type to be set; sensor_msgs/JointState proposed); the interface is provided by SP1 (slides p.19), SP3 sends the commands, relayed by the main controller to the CT Green hand board."),
     [["name", "string[]", "—", NA, ("手指關節名稱", "Finger joint names")],
      ["position", "float64[]", "rad", NA, ("目標位置", "Target positions")],
      ["effort", "float64[]", NA, NA, ("握力上限", "Grip force limit")]]),
    ("7.7 IF-SP3-008 模型、軌跡",
     ("Topic /manip/planned_trajectory（trajectory_msgs/JointTrajectory），每次規劃完成發送一筆，供子四重播。模型交付內容與方式見 S3-01 待解決事項 7。",
      "Topic /manip/planned_trajectory (trajectory_msgs/JointTrajectory), one message per completed plan, for SP4 replay. Model content and delivery: see S3-01 open issue 7."),
     [["joint_names", "string[]", "—", URDF, ("關節名稱", "Joint names")],
      ["points[].positions", "float64[]", "rad", "—", ("各點位置", "Positions per point")],
      ["points[].velocities", "float64[]", "rad/s", "—", ("各點速度", "Velocities per point")],
      ["points[].time_from_start", "builtin_interfaces/Duration", "s", "—", ("距起點時間", "Time from start")]]),
]

h7 = heading("7 訊息定義")
sub_h = h7.getnext()
while text(sub_h).find("7.1") != 0:
    sub_h = sub_h.getnext()
sub_t = next_table(sub_h)
anchor = sub_t
for i, (title, intro, fields) in enumerate(defs):
    if i == 0:
        hh, tt = sub_h, sub_t
    else:
        hh, tt = copy.deepcopy(sub_h), copy.deepcopy(sub_t)
        strip_ids(hh)
        strip_ids(tt)
        anchor.addnext(hh)
    runs = hh.findall(q("r"))
    runs[0].find(q("t")).text = title
    for r in runs[1:]:
        hh.remove(r)
    intro_ps = bi(*intro)
    insert_after(hh, intro_ps)
    if i != 0:
        intro_ps[-1].addnext(tt)
    fill_table(tt, fields)
    anchor = tt

# --- 5 / 8 diagrams: embed into the placeholder cell when an image is provided ---
import os

R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
IMAGES = {"5 介面總覽": ("sp3_if_overview.png", "rIdSP3Overview", 101),
          "8 時序": ("sp3_sequence.png", "rIdSP3Sequence", 102)}


def embed(head_prefix, fname, rid, pid):
    path = f"{U}/word/media/{fname}"
    if not os.path.exists(path):
        return False
    from PIL import Image
    w_px, h_px = Image.open(path).size
    max_w, max_h = 6.3, 8.6  # inches available inside the cell
    scale = min(max_w / w_px, max_h / h_px)
    cx, cy = int(w_px * scale * 914400), int(h_px * scale * 914400)
    tc = next_table(heading(head_prefix)).find(f".//{q('tc')}")
    for p in tc.findall(q("p")):
        tc.remove(p)
    tc.append(etree.fromstring(
        f'<w:p xmlns:w="{W}"><w:pPr><w:spacing w:line="240" w:lineRule="auto"/><w:jc w:val="center"/></w:pPr><w:r><w:drawing>'
        f'<wp:inline xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{pid}" name="{fname}"/>'
        f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{pid}" name="{fname}"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip xmlns:r="{R}" r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
        f'</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'))
    rp = f"{U}/word/_rels/document.xml.rels"
    rels = open(rp, encoding="utf8").read()
    if rid not in rels:
        rels = rels.replace("</Relationships>", f'<Relationship Id="{rid}" Type="{R}/image" Target="media/{fname}"/></Relationships>')
        open(rp, "w", encoding="utf8").write(rels)
    cp = f"{U}/[Content_Types].xml"
    ct = open(cp, encoding="utf8").read()
    if 'Extension="png"' not in ct:
        open(cp, "w", encoding="utf8").write(ct.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1))
    return True


for head_prefix, (fname, rid, pid) in IMAGES.items():
    print(head_prefix, "embedded" if embed(head_prefix, fname, rid, pid) else "placeholder kept")

# --- 9 Error and timeout behavior ---
fill_table(next_table(heading("9 錯誤與逾時行為")), [
    [("任務逾時", "Task timeout"), ("任務管理計時超過 timeout_s", "Task manager timer exceeds timeout_s"),
     ("停止手臂，result 回報失敗", "Stop the arm; report failure in result"), "MAN-E-001"],
    [("資料超出範圍", "Out of range"), ("goal 欄位或關節目標超出範圍", "Goal field or joint target out of range"),
     ("拒絕 goal 或不送出該筆指令", "Reject the goal or drop the command"), "MAN-E-002"],
    [("找不到藥瓶", "Bottle not found"), (f"重試 {NA} 次仍未偵測到", "Not detected after (  ) retries"),
     ("中止任務並回報", "Abort and report"), "MAN-E-003"],
    [("抓取失敗", "Grasp failed"), (f"抓穩判定失敗且重試 {NA} 次", "Grasp check fails after (  ) retries"),
     ("中止任務並回報", "Abort and report"), "MAN-E-004"],
    [("關節狀態中斷", "Joint states lost"), (f"/joint_states {NA} ms 未更新", "No /joint_states for (  ) ms"),
     ("硬體抽象層停止輸出，中止任務", "HAL stops output; task aborts"), "MAN-E-005"],
    [("手部狀態中斷", "Hand state lost"), (f"手部狀態 {NA} ms 未更新", "No hand state for (  ) ms"),
     ("停止手部指令，中止任務", "Stop hand commands; task aborts"), "MAN-E-006"],
    [("驅動器錯誤", "Drive fault"), ("收到主控轉送的 DRV-E-xxx（M-01 §8）", "DRV-E-xxx relayed by the controller (M-01 §8)"),
     ("停止輸出，中止任務，訊息附原始碼", "Stop output; abort; include the original code in the message"), "MAN-E-007"],
    [("急停", "E-stop"), ("/estop 為啟動", "/estop active"),
     ("停止所有輸出，狀態 ESTOP，解除前不接受新任務", "Stop all output; state ESTOP; accept no task until release"), "MAN-E-008"],
])

# --- 10 Test and acceptance ---
fill_table(next_table(heading("10 測試與驗收")), [
    [("取放 Action 欄位與狀態轉換", "Pick-place action fields and state changes"), ("單元", "Unit"),
     ("goal／feedback／result 欄位與 stage 順序正確", "Goal, feedback and result fields and stage order correct"), NA],
    [("關節指令欄位對應", "Joint command field mapping"), ("基準", "Bench"),
     ("position／velocity／effort 與 0x607A／0x60B1／0x60B2 單位換算一致", "position/velocity/effort match 0x607A/0x60B1/0x60B2 after unit conversion"), NA],
    [("逾時與急停", "Timeouts and E-stop"), ("單元／實機", "Unit / robot"),
     (f"狀態中斷或急停時在 {NA} ms 內停止輸出並回報第 9 節錯誤碼", "Stops output within (  ) ms and reports the section 9 code"), NA],
    [("模擬 E2E", "Sim E2E"), ("模擬 E2E", "Sim E2E"),
     ("取放流程在 Isaac Sim 醫院場景跑通", "Pick-and-place runs end to end in the Isaac Sim hospital scene"), "G3"],
    [("實機 E2E", "Robot E2E"), ("實機", "Robot"),
     ("連續 20 次取放成功率 ≥ 85%、單次 ≤ 30 s", "≥ 85% success over 20 consecutive picks, ≤ 30 s each"), "G5"],
])

tree.write(doc_path, xml_declaration=True, encoding="UTF-8", standalone=True)

hp = f"{U}/word/header1.xml"
h = open(hp, encoding="utf8").read().replace(" □ Subproject □", "三 Subproject 3")
open(hp, "w", encoding="utf8").write(h)
print("ok")
