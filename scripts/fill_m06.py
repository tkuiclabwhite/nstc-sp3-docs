"""Fill MP_M-06 data file table template with SP3 content (SP3_M-06).

子三要回傳總計畫的資料：第 1–10 項是子三模組自己產生的；第 11–20 項是中控（CAN↔ROS）那一層，
喜特的 CT_M-06 把 ROS 層留給子三（中控），對應的 CAN 列寫在備註。喜特那份檔案不改（使用者 2026-11-16）；
傳輸方式、頻率、保存期限沿用喜特在 CT_M-06 ROS 層的建議值。

頻率與單筆大小：依 ROS 訊息型別估算、頻率依規劃值，備註一律標「估計」（使用者 2026-11-16 決定）。
"""
import sys
from copy import copy

import openpyxl

src, out = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(src)
cv, ws = wb.worksheets[0], wb.worksheets[2]

OWNER, DATE = "楊舒凱", "2026/11/16"

# ---------------- cover ----------------
cv["A3"] = "Data File Table"
cv["B6"] = "SP3_M-06"
cv["B9"] = "子計畫三 Subproject 3"
cv["B11"] = cv["B11"].value.replace("S#-05", "S3-05")
cv["B15"] = OWNER
cv["D15"] = DATE
cv["B21"] = DATE
cv["D21"] = OWNER
cv["A25"] = None  # 填寫說明（填完刪除）
cv["A26"] = None

# ---------------- table header ----------------
ws["A1"] = "資料檔案表格 Data file table｜文件編號 SP3_M-06｜版次 v0.1"
ws["B3"] = "子計畫三 SP3"
ws["E3"] = DATE
ws["H3"] = OWNER

# 欄位：資料編號, 名稱, 來源模組, 類型, 格式, Topic／路徑, 單位與座標系, Hz, bytes, 傳輸方式, 傳輸頻率, 保存, 個資, 備註
TASK, DET, PLAN = "子三｜任務管理\nSP3 | Task manager", "子三｜藥瓶辨識\nSP3 | Bottle detection", \
    "子三｜運動規劃\nSP3 | Motion planning"
CTRL = "子三｜機器人中控（硬體抽象層）\nSP3 | Robot controller (HAL)"
EST = "估計值，規格定案後修正。Estimate; update once the spec is fixed."
rows = [
    ("SP3-001", "取放任務、進度與結果\nPick-and-place goal, feedback, result", TASK, "任務 Task", "rosbag2 MCAP",
     "/manip/pick_place（Action）", "無單位；task_id\nNo unit; task_id", 1, 300,
     "事件觸發 On event", "即時 Real-time", "1 年 1 y", "否 No",
     "IF-SP3-001。每個任務一組 goal／result，執行中約 1 Hz feedback。" + EST),
    ("SP3-002", "子三健康狀態\nSP3 health status", TASK, "狀態 State", "JSON",
     "/manip/status", "IDLE／BUSY／ERROR／ESTOP", 1, 500,
     "即時串流 Stream", "每秒 1 s", "30 天 30 d", "否 No",
     "IF-SP3-001，遠端監控用；含階段、最新進度說明、手臂速度與手腕角度。" + EST),
    ("SP3-003", "錯誤碼與事件\nError codes and events", TASK, "事件 Event", "JSON",
     "事件檔（M-01，決策 5）\nEvent file (M-01, Decision 5)", "MAN-x-nnn、時間戳\nMAN-x-nnn, timestamp", 0.1, 200,
     "事件觸發 On event", "即時 Real-time", "1 年 1 y", "否 No",
     "M-01 §8 錯誤碼；頻率為最壞情況估計。Worst-case rate estimate."),
    ("SP3-004", "取放紀錄\nPick-and-place log", TASK, "任務 Task", "CSV",
     "logs/pick_place.csv（提議）\n(proposed)", "成功／失敗、耗時 s、重試次數、錯誤碼\nResult, duration s, retries, error code",
     0.033, 200, "批次上傳 Batch", "每日 Daily", "1 年 1 y", "否 No",
     "取放 KR 驗收用（≥85%、≤30 s），每 30 秒一筆。" + EST),
    ("SP3-005", "RGB 影像\nRGB image", DET, "影像 Image", "H.264",
     "（L3，待與子二訂定）\n(L3, to be set with SP2)", "px、camera_link", 15, 16667,
     "事件觸發 On event", "事件 On event", "7 天 7 d", "是 Yes",
     "IF-SP3-002（L3，子二、子三共同）；若子二已列請刪除此列。約 2 Mbps 壓縮後。可能拍到人臉，只上傳取放失敗前後片段。" + EST),
    ("SP3-006", "深度影像\nDepth image", DET, "影像 Image", "PNG",
     "（L3，待與子二訂定）\n(L3, to be set with SP2)", "mm、camera_link", 15, 200000,
     "事件觸發 On event", "事件 On event", "7 天 7 d", "否 No",
     "IF-SP3-002；640×360、16 位元 PNG。只在取放任務期間記錄，表內以連續記錄估上限。" + EST),
    ("SP3-007", "藥瓶辨識結果\nBottle detections", DET, "感測 Sensor", "rosbag2 MCAP",
     "/manip/bottle_detections（提議）\n(proposed)", "m、base_link；種類、尺寸\nm, base_link; class, size", 15, 650,
     "批次上傳 Batch", "每日 Daily", "30 天 30 d", "否 No",
     "vision_msgs/Detection3DArray，4 瓶。" + EST),
    ("SP3-008", "規劃軌跡\nPlanned trajectory", PLAN, "命令 Command", "rosbag2 MCAP",
     "/manip/planned_trajectory", "rad、s、base_link", 0.2, 12000,
     "即時串流 Stream", "即時 Real-time", "30 天 30 d", "否 No",
     "IF-SP3-008（經主控到子四）。trajectory_msgs/JointTrajectory，7 軸約 50 點，每 5 秒一條。" + EST),
    ("SP3-009", "藥瓶辨識模型\nBottle detection model", DET, "模型 Model", "其他 Other",
     "models/bottle_detect/<版本>.onnx（提議）\n(proposed)", "—", 0.00001, 10000000,
     "事件觸發 On event", "事件 On event", "永久 Permanent", "否 No",
     "ONNX，約 10 MB；變更時上傳，版本號寫入 Log（M-01）。Upload on change."),
    ("SP3-010", "參數與校正檔\nParameters and calibration", TASK, "模型 Model", "YAML",
     "config/*.yaml（提議）\n(proposed)", "手眼外參 m、rad；抓取與放置參數\nHand-eye extrinsics m, rad; grasp and place parameters",
     0.00001, 20000, "事件觸發 On event", "事件 On event", "永久 Permanent", "否 No",
     "變更時上傳，版本號寫入 Log（M-01）。Upload on change."),
    # ---- 中控（CAN↔ROS）：喜特 CT_M-06 的 ROS-001～010 ----
    ("SP3-011", "關節狀態\nJoint states", CTRL, "狀態 State", "rosbag2 MCAP",
     "/joint_states（IF-SP3-003）", "rad、rad/s、N·m；14 軸", 500, 600,
     "不上傳 Local only", "每日 Daily", "30 天 30 d", "否 No",
     "對應喜特 CT_M-06 CAN-001、CAN-002（ROS-001）。sensor_msgs/JointState；異常前後 30 秒另存。" + EST),
    ("SP3-012", "關節命令\nJoint commands", CTRL, "命令 Command", "rosbag2 MCAP",
     "/manip/joint_command（IF-SP3-006）", "rad、rad/s、N·m；14 軸", 500, 600,
     "不上傳 Local only", "每日 Daily", "30 天 30 d", "否 No",
     "對應 CAN-003、CAN-004（ROS-002）。JointState：position→0x607A、velocity→0x60B1、effort→0x60B2；"
     "與 SP3-011 成對記錄。" + EST),
    ("SP3-013", "手部狀態\nHand state", CTRL, "狀態 State", "rosbag2 MCAP",
     "/hand/left/state、/hand/right/state（IF-SP3-004）", "rad、N、A；每手 6 軸", 200, 560,
     "不上傳 Local only", "每日 Daily", "30 天 30 d", "否 No",
     "對應 CAN-005、CAN-006（ROS-003）。兩手合計，型別待喜特確認。" + EST),
    ("SP3-014", "手部命令\nHand commands", CTRL, "命令 Command", "rosbag2 MCAP",
     "/hand/left、/hand/right（IF-SP3-007）", "rad、N、模式；每手 6 軸", 200, 560,
     "不上傳 Local only", "每日 Daily", "30 天 30 d", "否 No",
     "對應 CAN-007、CAN-008（ROS-004）。兩手合計，型別待定（S3-05）。" + EST),
    ("SP3-015", "驅動器健康\nDrive health", CTRL, "狀態 State", "JSON",
     "/manip/drive_health（提議）\n(proposed)", "°C、V、A、降額旗標；16 個驅動器", 1, 2000,
     "即時串流 Stream", "每秒 1 s", "30 天 30 d", "否 No",
     "對應 CAN-009、CAN-010、CAN-019（ROS-005）。遠端監控用。" + EST),
    ("SP3-016", "驅動器錯誤與事件\nDrive errors and events", CTRL, "事件 Event", "JSON",
     "事件檔（M-01，決策 5）\nEvent file (M-01, Decision 5)", "DRV-E-xxx（保留原始 EMCY 碼）、節點 ID、時間戳", 0.1, 200,
     "事件觸發 On event", "即時 Real-time", "1 年 1 y", "否 No",
     "對應 CAN-013、CAN-014、CAN-021（ROS-006）。M-01 §8：EMCY 轉成 DRV-E-xxx。最壞情況估計。"),
    ("SP3-017", "節點狀態統計\nNode status statistics", CTRL, "狀態 State", "CSV",
     "logs/node_status.csv（提議）\n(proposed)", "心跳逾時次數、最後 NMT 狀態", 10, 150,
     "不上傳 Local only", "每日 Daily", "30 天 30 d", "否 No",
     "對應 CAN-011、CAN-012、CAN-020（ROS-007）。每日彙整。" + EST),
    ("SP3-018", "驅動器參數與韌體版本\nDrive config and firmware", CTRL, "模型 Model", "YAML",
     "config/drives/*.yaml（提議）\n(proposed)", "EDS、韌體、參數、馬達型號；18 個節點", 0.00001, 40000,
     "事件觸發 On event", "事件 On event", "永久 Permanent", "否 No",
     "對應 CAN-022（ROS-008）。開機與變更時上傳，版本號寫入 Log（M-01）。" + EST),
    ("SP3-019", "頭部關節狀態\nHead joint states", CTRL, "狀態 State", "rosbag2 MCAP",
     "/head/joint_states（提議）\n(proposed)", "rad、rad/s、N·m；2 軸", 200, 120,
     "不上傳 Local only", "每日 Daily", "30 天 30 d", "否 No",
     "對應 CAN-017（ROS-009）。sensor_msgs/JointState。" + EST),
    ("SP3-020", "頭部關節命令\nHead joint commands", CTRL, "命令 Command", "rosbag2 MCAP",
     "/head/joint_command（提議）\n(proposed)", "rad、rad/s、N·m；2 軸", 200, 120,
     "不上傳 Local only", "每日 Daily", "30 天 30 d", "否 No",
     "對應 CAN-018（ROS-010）。與 SP3-019 成對記錄。" + EST),
]

FILL_COLS = ["B", "C", "D", "E", "F", "G", "H", "I", "J", "N", "O", "Q", "R", "T"]
style_row = 8  # 一般填寫列（範例列 6、7 是藍灰色，覆寫後改成一般列的樣式）
for i, vals in enumerate(rows):
    r = 6 + i
    for col, v in zip(FILL_COLS, vals):
        c = ws[f"{col}{r}"]
        c.value = v
        ref = ws[f"{col}{style_row}"]
        c.fill, c.font, c.alignment, c.border = copy(ref.fill), copy(ref.font), copy(ref.alignment), copy(ref.border)

ws["B75"] = ("第 1–10 項為子三模組資料；第 11–20 項為中控（CAN↔ROS）資料，對應喜特 CT_M-06 的 CAN 層與 ROS-001～010。"
             "Items 1–10: SP3 module data; items 11–20: controller (CAN↔ROS) data, matching CT_M-06 CAN rows and ROS-001–010.")

wb.calculation.fullCalcOnLoad = True
wb.save(out)
