"""Fill MP_M-04 self-check template with SP3 content."""
import sys
from copy import copy

import openpyxl
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

src, out = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(src)
cv, ws = wb.worksheets[0], wb.worksheets[1]

PASS, FAIL, NA = "符合 Pass", "不符合 Fail", "不適用 N/A"
S302 = "依 S3-02 遵循確認\nPer S3-02 compliance check"

# ---------------- cover ----------------
cv["A3"] = "Self-Check List"
cv["B6"] = "SP3_S3-03"
cv["B9"] = "子計畫三 Subproject 3"
cv["B11"] = cv["B11"].value.replace("S#-02", "S3-02").replace("S#-04", "S3-04")
cv["B16"] = "2026/11/06"
cv["D16"] = "鄭名陽"
cv["A20"] = None  # guidance notes (delete when filled)
cv["A21"] = None

# ---------------- check sheet header ----------------
ws["A1"] = "自我檢查表 Self-check｜文件編號 SP3_S3-03｜版次 v0.1"
ws["B3"] = "子計畫三 SP3"
ws["E3"] = "2026/11/02"
ws["H3"] = "（ ）"

# ---------------- common items 1–20: result / evidence ----------------
common = {
    1: (FAIL, "待規格定案：子三內外皆用 ROS2；跨機連線待決策 2（控制台連線）定案\nPending spec: ROS2 inside and outside SP3; cross-machine link awaits Decision 2"),
    2: (PASS, "子三不直接呼叫或訂閱 /nav/*，一律由主控串接（S3-01）\nSP3 never calls or subscribes to /nav/*; all links go via the main controller (S3-01)"),
    3: (FAIL, "未完成：心跳頻率與格式待介面規格 v1.0；錯誤碼依 M-01 §8 以 MAN-E-xxx 編碼，至少涵蓋「找不到物件」「抓取失敗」\nNot done: heartbeat rate and format await interface spec v1.0; error codes use MAN-E-xxx per M-01 §8 and must cover 'object not found' and 'grasp failed'"),
    4: (FAIL, "待規格定案：主控命令逾時值待任務狀態機規格 v1（G1）；急停硬體迴路屬子一，子三收到 /estop 後手臂與手部停止且不自行恢復\nPending spec: timeout awaits task state machine spec v1 (G1); the E-stop loop is SP1's; on /estop SP3 stops arms and hands and does not resume by itself"),
    5: (FAIL, "未完成：硬體抽象層以參數切換實機、子四孿生與模擬（S3-01）；需與子四確認 Isaac Sim 端介面\nNot done: the HAL switches robot, SP4 twin and simulation by parameter (S3-01); Isaac Sim interface to be agreed with SP4"),
    6: (FAIL, "未完成：每次測試需記錄 git commit、參數檔、辨識模型與 URDF 版本\nNot done: each test must log git commit, parameter files, detection model and URDF versions"),
    7: (PASS, "依 S3-02：Topic 全小寫底線、對外使用 /manip/*，單位 m、rad、s（REP-103）\nPer S3-02: snake_case topics, /manip/* externally, units m, rad, s (REP-103)"),
    8: (FAIL, "未完成：S3-05 介面設計文件尚未完成\nNot done: S3-05 ICD not finished"),
    9: (NA, "子三不直接連接 CAN FD 節點，屬子一與喜特（M-02 §8）\nSP3 has no CAN FD nodes; they belong to SP1 and CT Green (M-02 §8)"),
    10: (FAIL, "待規格定案：依 M-01（rosbag2＋事件檔）記錄，每次失敗皆有原因碼、可 100% 追溯\nPending spec: log per M-01 (rosbag2 + event file) with a reason code for every failure"),
    11: (FAIL, "未驗證\nNot verified"),
    12: (PASS, S302),
    13: (PASS, S302),
    14: (PASS, S302),
    15: (FAIL, "未完成：手臂末端速度上限值待定\nNot done: arm end-effector speed limit to be set"),
    16: (FAIL, "未完成：S3-04 草擬高風險 6 項，皆有建議措施，負責人尚未指派\nNot done: S3-04 drafts 6 high-risk items, all with actions; owners not yet assigned"),
    17: (FAIL, "未完成：取放 KR 量測報告尚未交出\nNot done: pick-and-place KR test report not delivered"),
    18: (FAIL, "未完成：需子四提供 Isaac Sim 醫院場景；G3 模擬、G5 實機\nNot done: SP4 must provide the hospital scene; G3 sim, G5 robot"),
    19: (PASS, "檔名依 M-05 命名規範\nFile names follow M-05"),
    20: (PASS, "S3-01～S3-03 皆依總計畫範本，含文件管制與修訂紀錄\nS3-01 to S3-03 use MP templates with control and revision tables"),
}

CODE, IF, MOD, DATA, FUNC, SAFE, KR = ("程式\nCode", "介面\nInterface", "模型與座標\nModel & frames",
                                       "資料\nData", "功能\nFunction", "安全\nSafety", "KR 驗收\nKR acceptance")
NOT_DONE = "未完成\nNot done"
PENDING = "待規格定案\nPending spec"
own = [
    (CODE, "套件命名：套件名稱符合「子計畫_模組」，例 sp3_bottle_detect\nPackage names follow subproject_module, e.g. sp3_bottle_detect", "p.12", PASS, S302),
    (CODE, "分支流程：main 受保護，功能分支經審查後合併\nProtected main; feature branches merged after review", "p.12", PASS, S302),
    (CODE, "介面版本管理：介面套件獨立版號，變更走介面變更單\nInterface packages versioned separately; changes need a change request", "p.13；p.32", PASS, S302),
    (IF, "提供 /manip/pick_place：Action 的 goal、feedback、result 欄位已定義並寫入介面套件\nProvide /manip/pick_place: action goal, feedback and result fields defined in the interface package", "p.19；p.29", FAIL, NOT_DONE),
    (IF, "取放重試：重試次數與條件寫在 Action 參數中，失敗時回傳原因碼\nRetry count and conditions are action parameters; failures return a reason code", "p.19；p.17", FAIL, NOT_DONE),
    (IF, "手部命令介面：已與子一、喜特確認 /hand/left、/hand/right 的提供方與訊息格式\nHand commands: provider and format of /hand/left and /hand/right agreed with SP1 and CT Green", "p.19；p.29；M-02 §8.2", FAIL,
     "待規格定案：第 19 頁寫子一提供，第 29 頁列在子三；M-02 §8.2 手部控制板屬喜特\nPending spec: p.19 says SP1 provides it, p.29 lists it under SP3; M-02 §8.2 assigns the hand boards to CT Green"),
    (IF, "手臂命令介面：已與子一、喜特確認手臂軌跡或關節命令的介面形式\nArm commands: form of the arm trajectory or joint command interface agreed with SP1 and CT Green", "p.18–19（未列）", FAIL,
     "待規格定案：介面表中沒有手臂命令介面\nPending spec: the interface table has no arm command interface"),
    (IF, "使用 /joint_states、/tf：已確認頻率與座標名稱\nUse of /joint_states and /tf: rates and frame names confirmed", "p.19", FAIL, PENDING),
    (IF, "RGB-D 影像：topic 名稱、解析度、頻率已寫入介面規格（L3 子二、子三共同負責）\nRGB-D images: topic names, resolution and rate written into the interface spec (L3, led by SP2 and SP3)", "p.15；M-02 §6", FAIL,
     "部分完成：測試平台使用 ZED X Mini（2mm P）；最終相機規格待整機規格書\nPartly done: test platform uses a ZED X Mini (2mm P); final camera spec awaits the robot specification"),
    (IF, "順應控制路徑：已確認 CST 扭矩指令（M-02 §8）由子三經主控送到驅動器的週期與延遲\nCompliance path: rate and latency of CST torque commands (M-02 §8) from SP3 via the main controller to the drives", "p.21；M-02 §8", FAIL, PENDING),
    (IF, "放置責任歸屬：已確認送達站點後的放置由子二或子三負責\nPlacing responsibility: SP2 or SP3 confirmed to place items at the station", "p.7", FAIL,
     "待規格定案：第 7 頁把放置寫在子二步驟\nPending spec: p.7 lists placing under SP2's steps"),
    (MOD, "使用唯一 URDF：規劃與 TF 使用子四製作的 URDF，不自行維護副本\nUse the single URDF made by SP4 for planning and TF; keep no private copy", "p.23", FAIL,
     "待規格定案：正式 URDF 由子四製作，尚未發行；目前使用測試平台 URDF\nPending spec: the final URDF is made by SP4 and not yet issued; the test-platform URDF is used for now"),
    (MOD, "手眼校正：camera_link 相對 torso_link 的外參已校正並發布到 /tf\nHand-eye calibration: camera_link to torso_link extrinsics calibrated and published on /tf", "p.23", FAIL, NOT_DONE),
    (DATA, "記錄取放結果：每次取放記錄成功或失敗、耗時、重試次數\nLog every pick: success or failure, duration, retries", "p.24", FAIL, NOT_DONE),
    (DATA, "記錄感測器快照：取放當下的影像與深度快照存檔，不含病患影像\nSave image and depth snapshots at each pick, without patient images", "p.24", FAIL, NOT_DONE),
    (FUNC, "藥瓶辨識：可辨識 4 類藥瓶並輸出 3D 中心座標\nBottle detection: 4 bottle types with 3D center output", "p.29", FAIL,
     "部分完成：已可辨識 4 類，3D 座標輸出待確認\nPartly done: 4 types detected; 3D output to be confirmed"),
    (FUNC, "藥瓶位姿估測：輸出可供抓取的 6D 位姿\nBottle pose estimation: output a 6D pose usable for grasping", "p.29；子三時程 #20", FAIL,
     "未完成：方法評估中（FoundationPose、Point2Pose）\nNot done: methods under evaluation (FoundationPose, Point2Pose)"),
    (FUNC, "雙臂運動規劃：可規劃手臂移動到抓取點且不碰撞藥櫃\nDual-arm planning: reach the grasp point without hitting the cabinet", "p.29 備註", FAIL,
     "未完成：第一年新增項目\nNot done: added for Year 1"),
    (FUNC, "四指手抓取：可抓取直徑 40–80 mm 的藥品容器（OKR A1-2 驗收情境）\nFour-finger grasp: containers 40–80 mm in diameter (OKR A1-2 acceptance scenario)", "p.3；p.29；OKR A1-2", FAIL,
     "未完成：測試平台使用 Linker Hand O6（五指），正式為四指手\nNot done: test platform uses a five-finger Linker Hand O6; the final hand has four fingers"),
    (FUNC, "順應控制：接觸時以 Kp、Kd 降低剛性，避免夾碎或撞擊\nCompliance: lower stiffness via Kp and Kd on contact to avoid crushing or impact", "p.21；p.29", FAIL, NOT_DONE),
    (FUNC, "失敗重試：抓取失敗後可自動重試，超過次數回報\nRetry: auto-retry after a failed grasp, report after the limit", "p.29", FAIL, NOT_DONE),
    (SAFE, "碰撞偵測：偵測到異常扭矩時停止\nCollision detection: stop on abnormal torque", "p.5", FAIL,
     "未完成：驅動器 TPDO 含實際扭矩 0x6077（M-02 §8），需經主控轉送\nNot done: drive TPDO carries actual torque 0x6077 (M-02 §8); must be relayed by the main controller"),
    (KR, "取放成功率：連續 20 次取放成功率 ≥85%\nPick success: ≥85% over 20 consecutive picks", "p.8；OKR A1-1～A1-3", FAIL,
     "未完成：G3 模擬量測、G5 實機量測\nNot done: measured in sim at G3, on the robot at G5"),
    (KR, "單次取放時間：每次取放 ≤30 秒\nPick time: ≤30 s per pick", "p.8", FAIL, NOT_DONE),
]

FIRST, N = 6, 20 + len(own)
LAST = FIRST + N - 1  # last item row
OLD_LAST = 35


def copy_style(dst, srcc):
    dst.font, dst.fill, dst.border = copy(srcc.font), copy(srcc.fill), copy(srcc.border)
    dst.alignment, dst.number_format, dst.protection = copy(srcc.alignment), srcc.number_format, copy(srcc.protection)


# capture summary block (rows 37–44) then clear it
summary = {}
for r in range(37, 45):
    for c in range(1, 11):
        cell = ws.cell(r, c)
        summary[(r, c)] = (cell.value, copy(cell.font), copy(cell.fill), copy(cell.border), copy(cell.alignment), cell.number_format)
        cell.value = None
        copy_style(cell, ws.cell(36, c))

# example row 6 -> normal input style (row 7)
for c in range(1, 11):
    copy_style(ws.cell(6, c), ws.cell(7, c))
# extra item rows styled like row 35
for r in range(OLD_LAST + 1, LAST + 1):
    ws.row_dimensions[r].height = ws.row_dimensions[OLD_LAST].height
    for c in range(1, 11):
        copy_style(ws.cell(r, c), ws.cell(OLD_LAST, c))


def closed(res):
    return "否 No" if res == FAIL else "是 Yes"


for no in range(1, 21):
    r = FIRST + no - 1
    ref = ws.cell(r, 4)
    if isinstance(ref.value, str):  # S# -> S3 per M-05
        ref.value = ref.value.replace("S#-", "S3-")
    res, ev = common[no]
    ws.cell(r, 5, res)
    ws.cell(r, 6, ev)
    ws.cell(r, 10, closed(res))
for i, (cat, item, ref, res, ev) in enumerate(own):
    r = FIRST + 20 + i
    ws.cell(r, 1, float(21 + i))
    ws.cell(r, 2, cat)
    ws.cell(r, 3, item)
    ws.cell(r, 4, ref)
    ws.cell(r, 5, res)
    ws.cell(r, 6, ev)
    ws.cell(r, 10, closed(res))

# summary block, shifted below the items
shift = (LAST + 2) - 37
for (r, c), (val, font, fill, border, align, fmt) in summary.items():
    cell = ws.cell(r + shift, c)
    if isinstance(val, str):
        val = val.replace("E6:E35", f"E6:E{LAST}").replace("C6:C35", f"C6:C{LAST}")
        val = val.replace("C38", f"C{38 + shift}").replace("C39", f"C{39 + shift}").replace("C40", f"C{40 + shift}")
    if (r, c) == (44, 2):  # template guidance note: delete when filled
        val = None
    cell.value = val
    cell.font, cell.fill, cell.border, cell.alignment, cell.number_format = font, fill, border, align, fmt

# data validations and conditional formatting over the full item range
for dv in ws.data_validations.dataValidation:
    s = str(dv.sqref)
    if s.startswith("E6"):
        dv.sqref = openpyxl.worksheet.cell_range.MultiCellRange(f"E6:E{LAST}")
    elif s.startswith("J6"):
        dv.sqref = openpyxl.worksheet.cell_range.MultiCellRange(f"J6:J{LAST}")
rules = [rule for cf in ws.conditional_formatting for rule in cf.rules]
ws.conditional_formatting = openpyxl.formatting.formatting.ConditionalFormattingList()
for rule in rules:
    ws.conditional_formatting.add(f"E6:E{LAST}", rule)

# page header: 總計畫 -> 子計畫三 (same as the S3-01/S3-02 Word headers)
for sh in wb.worksheets:
    sh.oddHeader.left.text = " 子計畫三 Subproject 3"


# row heights: fit the longest wrapped cell (CJK counts double width)
def lines(text, width):
    n = 0
    for part in str(text).split("\n"):
        w = sum(2 if ord(ch) > 0x2E80 else 1 for ch in part)
        n += max(1, -(-w // int(width * 1.1)))
    return n


widths = {c: ws.column_dimensions[c].width for c in "BCDF"}
for r in range(FIRST, LAST + 1):
    need = max(lines(ws[f"{c}{r}"].value or "", widths[c]) for c in widths)
    ws.row_dimensions[r].height = max(61.5, need * 15.5)

wb.calculation.fullCalcOnLoad = True  # Excel/LibreOffice recompute formulas when the file opens
wb.save(out)
print("items", N, "last row", LAST, "summary rows", 37 + shift, "-", 44 + shift)
