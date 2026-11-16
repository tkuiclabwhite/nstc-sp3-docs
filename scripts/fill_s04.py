"""Fill MP_M-03 FMEA template with SP3 content (S/O/D are draft ratings)."""
import sys
from copy import copy

import openpyxl
import openpyxl.formatting.formatting
import openpyxl.worksheet.cell_range

src, out = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(src)
cv, ws, rt = wb.worksheets

NA = "（ ）"


def b(zh, en):
    return f"{zh}\n{en}"


# ---------------- cover ----------------
cv["A3"] = "Failure Mode and Effects Analysis (ref. IEC 60812)"
cv["B6"] = "SP3_S3-04"
cv["B9"] = "子計畫三 Subproject 3"
cv["B11"] = cv["B11"].value.replace("S#-06", "S3-06")
cv["B16"] = "2026/11/06"
cv["C16"] = "依範本建立初稿；S、O、D 為草擬值 Initial draft from template; S, O, D are draft ratings"
cv["D16"] = "郭承霖"
cv["A20"] = None
cv["A21"] = None

# ---------------- FMEA header ----------------
ws["A1"] = "失效分析表 FMEA｜文件編號 SP3_S3-04｜版次 v0.1"
ws["B3"] = b("子三六模組（第 1–25 項）；測試平台硬體（第 26–40 項，正式架構屬子一與喜特）；測試平台模擬驗證（第 41–43 項，Q1 實際失效）",
             "SP3 modules (items 1–25); test-platform hardware (items 26–40, SP1's and CT Green's in the final architecture); test-platform sim verification (items 41–43, Q1 failures)")
ws["F3"] = "2026/11/02"
ws["I3"] = f"郭承霖、{NA}"

# module labels (S3-01 names)
DET = b("藥瓶辨識", "Bottle detection")
PLAN = b("運動規劃（雙臂）", "Motion planning (dual-arm)")
HAND = b("手部抓取", "Hand grasping")
TASK = b("任務管理", "Task manager")
HAL = b("硬體抽象層", "Hardware abstraction layer")
ALL = b("子三各模組", "All SP3 modules")


def tp(zh, en):
    return b(f"測試平台｜{zh}", f"Test platform | {en}")


E = None  # empty cell
# (module, function, mode, effect, S, cause, O, prevention, detection, D, action)
rows = [
    # ---- SP3 modules (final architecture) ----
    (DET, b("辨識藥瓶種類", "Classify bottle type"), b("藥瓶種類誤判", "Wrong bottle type"),
     b("抓取並遞送錯誤藥瓶（用藥錯誤風險）", "Wrong bottle picked and delivered (medication error risk)"), 9,
     b("外觀相似類別、訓練資料不足", "Look-alike types; too little training data"), 5,
     b("以混淆矩陣找出易混淆類別並補資料", "Use a confusion matrix to find confusable types and add data"),
     b("信心門檻，低於門檻不抓並重新拍攝", "Confidence threshold; below it, do not pick and re-capture"), 5,
     b("在不同藥瓶組合下量測誤判率並訂定門檻", "Measure misclassification across bottle sets and set the threshold")),
    (DET, b("偵測藥瓶位置", "Locate bottles"), b("藥瓶在畫面中未被偵測", "Bottle in view but not detected"),
     b("任務無法開始或卡住", "Task cannot start or stalls"), 6,
     b("視角不佳、遮擋、資料不足", "Poor view, occlusion, too little data"), 5,
     b("擴充訓練資料", "Expand training data"), b("偵測逾時", "Detection timeout"), 3,
     b("加入重試與逾時；必要時移動手臂換視角", "Add retry and timeout; move the arm for another view if needed")),
    (DET, b("偵測藥瓶位置", "Locate bottles"), b("把背景物件當成藥瓶", "Background object detected as a bottle"),
     b("手臂移到錯誤位置抓空或撞擊", "Arm goes to the wrong place, misses or collides"), 8,
     b("背景物件外觀相近", "Background objects look similar"), 4,
     b("背景負樣本加入訓練", "Add background negatives to training"),
     b("以深度檢查物件尺寸是否合理", "Check object size against depth"), 5, E),
    (DET, b("辨識藥瓶", "Detect bottles"), b("光照變化或反光使辨識率下降", "Lighting changes or glare lower detection rate"),
     b("誤判、漏偵測增加", "More misclassification and misses"), 5,
     b("場域光照變化、瓶身反光", "Changing site lighting; reflective bottles"), 6,
     b("亮度與反光資料增強；固定補光", "Brightness and glare augmentation; fixed lighting"),
     b("監控辨識信心值", "Monitor detection confidence"), 5,
     b("在不同光照下分別測試辨識率", "Test detection rate under each lighting condition")),
    (DET, b("計算藥瓶 3D 位置", "Compute bottle 3D position"), b("深度值缺失或錯誤", "Missing or wrong depth"),
     b("3D 位置錯誤，撞倒藥瓶或抓空", "Wrong 3D position; bottle knocked over or missed"), 8,
     b("透明或反光瓶身、邊緣深度缺失", "Clear or shiny bottles; missing depth at edges"), 5,
     b("取框內有效深度中位數並排除 0", "Use the median of valid depth in the box, excluding 0"),
     b("檢查深度合理範圍；以已知藥瓶尺寸交叉驗證", "Check depth range; cross-check with known bottle size"), 4, E),
    (DET, b("選取抓取目標點", "Pick the target point"), b("取點落在背景或藥瓶邊緣", "Point falls on background or bottle edge"),
     b("距離算錯，抓取點偏移", "Wrong distance; grasp point offset"), 6,
     b("以偵測框中心單點取深度", "Depth taken at the single box-center point"), 5,
     b("取中位數而非單點", "Use the median, not a single point"), E, 6,
     b("改用分割模型遮罩區域取深度", "Use segmentation masks to sample depth")),
    (DET, b("RGB 與深度對齊", "Align RGB and depth"), b("彩色與深度影像未對齊", "Color and depth images misaligned"),
     b("座標固定偏移，越靠畫面邊緣越嚴重", "Fixed offset, worse toward image edges"), 6,
     b("未使用對齊後的深度", "Unaligned depth used"), 3,
     b("使用對齊到彩色影像的深度", "Use depth aligned to the color image"),
     b("以已知位置物件驗證 3D 誤差", "Verify 3D error with objects at known positions"), 3, E),
    (DET, b("多藥瓶場景偵測", "Detect in crowded scenes"), b("藥瓶緊靠或遮擋，偵測框合併或偏移", "Bottles touch or occlude; boxes merge or shift"),
     b("抓到兩瓶中間或推倒旁邊藥瓶", "Grasp between two bottles or knock one over"), 8,
     b("藥櫃擺放密集", "Densely packed cabinet"), 6,
     b("加入遮擋情境訓練資料；調整 NMS", "Add occlusion training data; tune NMS"),
     b("抓取前檢查目標周圍淨空距離", "Check clearance around the target before grasping"), 5,
     b("建立密集與遮擋擺放的測試情境並量測取放成功率", "Build dense and occluded test layouts and measure pick success")),
    (DET, b("即時推論", "Real-time inference"), b("推論延遲過大或 FPS 不足", "Inference too slow or low FPS"),
     b("手臂依過時位置移動", "Arm moves to a stale position"), 6,
     b("模型過大、運算平台過熱降頻", "Model too large; computer throttles when hot"), 4,
     b("模型量化或 TensorRT 加速", "Quantize the model or use TensorRT"),
     b("影像與偵測結果附時間戳並檢查新舊；監控運算平台溫度", "Timestamp images and detections and check age; monitor computer temperature"), 3, E),
    (DET, b("取得 RGB-D 影像", "Receive RGB-D images"), b("RGB-D 影像中斷", "RGB-D images stop"),
     b("沒有影像，任務停止", "No images; task stops"), 6,
     b("相機或 L3 連線異常", "Camera or L3 link fault"), 3, E,
     b("影像逾時偵測", "Image timeout detection"), 2,
     b("影像中斷時中止任務並回報錯誤碼", "Abort the task and report an error code when images stop")),
    (DET, b("選擇指定藥瓶", "Select the requested bottle"), b("多個藥瓶中選錯目標", "Wrong target among several bottles"),
     b("抓取非指定藥瓶", "Non-requested bottle picked"), 9,
     b("未依指定類別篩選偵測結果", "Detections not filtered by the requested type"), 3,
     b("依指定藥瓶類別篩選偵測結果", "Filter detections by the requested type"),
     b("抓取前記錄目標類別與位置供追溯", "Log target type and position before grasping for tracing"), 5,
     b("抓取前顯示目標類別與位置", "Show the target type and position before grasping")),
    (PLAN, b("規劃手臂軌跡", "Plan arm trajectories"), b("IK 無解或接近奇異點", "No IK solution or near a singularity"),
     b("動作中斷，或關節速度瞬間暴增", "Motion stops, or joint speed spikes"), 8,
     b("目標超出工作空間、冗餘臂姿態選擇不當", "Target outside workspace; poor redundant-arm posture"), 5,
     b("執行前檢查目標是否在工作空間內", "Check the target is in the workspace before execution"),
     b("限制關節速度", "Limit joint speed"), 4,
     b("奇異點附近改用替代姿態", "Use an alternative posture near singularities")),
    (PLAN, b("避免碰撞", "Avoid collisions"), b("關節限制或碰撞模型設定錯誤", "Wrong joint limits or collision model"),
     b("手臂自我碰撞或撞到藥櫃、相機支架", "Arm hits itself, the cabinet or the camera mount"), 8,
     b("限制值或碰撞模型與實機不符", "Limits or collision model differ from the robot"), 3,
     b("軟體端碰撞檢查；使用子四製作的 URDF", "Software collision checking; use the URDF made by SP4"),
     b("新動作先低速試跑", "Run new motions slowly first"), 4, E),
    (PLAN, b("座標轉換", "Transform coordinates"), b("TF frame 或單位設定錯誤", "Wrong TF frame or units"),
     b("目標大幅偏移，手臂高速移到錯誤位置並撞擊", "Large target offset; arm moves fast to the wrong place and collides"), 9,
     b("frame 名稱或單位不一致", "Inconsistent frame names or units"), 3,
     b("統一使用 SI 單位", "Use SI units throughout"),
     b("移動前檢查目標是否在工作空間內", "Check the target is in the workspace before moving"), 4,
     b("新程式先低速試跑", "Run new code slowly first")),
    (HAND, b("選擇手型與接近方向", "Choose hand shape and approach"), b("手型或接近方向不適合藥瓶", "Hand shape or approach unsuited to the bottle"),
     b("手指先碰到並推倒藥瓶，或抓不穩", "Fingers hit and knock the bottle over, or grip is unstable"), 6,
     b("未依藥瓶類別設定手型", "Hand shape not set per bottle type"), 5,
     b("依藥瓶類別設定預抓取手型", "Set a pre-grasp shape per bottle type"), E, 5,
     b("先移到預抓取點再直線接近", "Move to a pre-grasp point, then approach in a straight line")),
    (HAND, b("夾持藥瓶", "Hold the bottle"), b("夾持力不足，藥瓶滑落", "Grip too weak; bottle slips"),
     b("藥瓶掉落或破損", "Bottle dropped or broken"), 8,
     b("握力設定過低、指腹打滑", "Grip force too low; finger pads slip"), 5,
     b("指腹加止滑材料；提起階段降速", "Anti-slip finger pads; slow down while lifting"),
     b("提起後以手指位置回授或影像確認是否抓到", "After lifting, confirm the grasp by finger feedback or image"), 4, E),
    (HAND, b("夾持藥瓶", "Hold the bottle"), b("夾持力過大", "Grip too strong"),
     b("夾扁或夾破藥瓶", "Bottle crushed or broken"), 8,
     b("握力上限未依藥瓶設定", "Grip limit not set per bottle"), 4,
     b("依藥瓶種類設定夾持目標與速度", "Set grip target and speed per bottle type"), E, 5,
     b("設定握力或電流上限（待確認手部介面支援項目）", "Set a grip force or current limit (hand interface support to be confirmed)")),
    (HAND, b("讀取手部狀態", "Read hand state"), b("手部狀態回授與實際不一致", "Hand feedback differs from the actual state"),
     b("誤判已夾緊，後續動作出錯", "Grip wrongly judged as closed; later steps fail"), 7,
     b("回授延遲或校準誤差", "Feedback delay or calibration error"), 4, E,
     b("讀取回授時確認時間戳", "Check timestamps when reading feedback"), 5,
     b("以影像或實測比對回授準確度", "Compare feedback accuracy with images or measurements")),
    (TASK, b("依序執行取放流程", "Run the pick-and-place sequence"), b("未確認抓取成功就進入下一步", "Moves on without confirming the grasp"),
     b("空手移動或中途掉落後仍繼續", "Continues empty-handed or after a drop"), 7,
     b("狀態缺少完成條件", "States lack completion conditions"), 4,
     b("每個狀態加完成條件與失敗分支（重試、放棄、回原點）", "Each state has a completion condition and failure branches (retry, give up, return home)"), E, 4, E),
    (ALL, b("ROS2 節點與通訊", "ROS2 nodes and messaging"), b("節點崩潰或 topic 延遲", "Node crash or topic delay"),
     b("手臂停在半路，或使用舊指令", "Arm stops midway or uses stale commands"), 8,
     b("例外未處理、QoS 設定不當", "Unhandled exceptions; wrong QoS"), 4,
     b("關鍵節點加入例外處理；設定合適的 QoS", "Exception handling in key nodes; suitable QoS"),
     b("心跳監控；log 記錄每個階段的時間", "Heartbeat monitoring; log the time of each stage"), 4, E),
    (DET, b("手眼校正", "Hand-eye calibration"), b("校正誤差過大", "Calibration error too large"),
     b("每次抓取都有固定方向偏移", "Every grasp is offset in the same direction"), 6,
     b("校正姿態數量不足", "Too few calibration poses"), 4,
     b("增加校正姿態數量", "Use more calibration poses"),
     b("校正後以已知位置點量測誤差並設定上限", "After calibration, measure error at known points against a limit"), 3, E),
    (DET, b("維持相機外參", "Keep camera extrinsics valid"), b("相機位置被碰撞而移動", "Camera knocked out of position"),
     b("校正失效，持續抓偏", "Calibration invalid; grasps keep missing"), 6,
     b("相機支架受撞擊", "Camera mount hit"), 3, E,
     b("開機時以固定標記檢查相機位置", "Check camera position against a fixed marker at start-up"), 4, E),
    (HAL, b("接收關節狀態並送出指令", "Receive joint states and send commands"),
     b("關節狀態中斷，或驅動器回報關節錯誤（過熱、過載、通訊）", "Joint states stop, or a drive reports a joint fault (heat, overload, comms)"),
     b("手臂失力或停止回應，任務中斷", "Arm goes limp or stops responding; task stops"), 8,
     b("子一、喜特端硬體或通訊異常（見測試平台項目）", "SP1/CT Green hardware or comms fault (see test-platform items)"), 4, E,
     b("關節狀態逾時偵測；讀取主控轉送的 DRV-E 錯誤碼（M-01 §8）", "Joint state timeout; read DRV-E codes relayed by the main controller (M-01 §8)"), 3,
     b("偵測到即停止輸出、中止任務並回報錯誤碼", "On detection, stop output, abort the task and report an error code")),
    (HAL, b("處理急停", "Handle E-stop"), b("急停訊號未被子三處理", "E-stop not handled by SP3"),
     b("急停後子三仍輸出指令或自行恢復", "SP3 keeps sending commands or resumes after E-stop"), 9,
     b("急停訊號中斷或處理遺漏", "E-stop signal lost or not handled"), 2,
     b("收到急停即停止所有輸出，解除前不接受新任務", "Stop all output on E-stop; accept no task until release"),
     b("急停功能測試", "E-stop function test"), 3,
     b("急停硬體迴路由子一負責", "The E-stop hardware loop is SP1's")),
    (HAND, b("接收手部狀態", "Receive hand state"), b("手部狀態中斷或無回應", "Hand state stops or hand does not respond"),
     b("手指無回應，無法夾持", "Fingers do not respond; cannot grip"), 6,
     b("喜特手部控制板通訊異常", "CT Green hand board comms fault"), 4, E,
     b("手部狀態逾時偵測（心跳）", "Hand state timeout (heartbeat)"), 3,
     b("中止任務並回報錯誤碼", "Abort the task and report an error code")),
    # ---- test platform (SP1's in the final architecture) ----
    (tp("手臂 XM540", "Arm XM540"), b("驅動手臂關節", "Drive arm joints"), b("過熱或過載保護觸發，扭力自動關閉", "Overheat or overload protection cuts torque"),
     b("手臂失力下垂，藥瓶掉落或撞擊桌面", "Arm sags; bottle drops or hits the table"), 8,
     b("關節負載接近扭矩上限、長時間出力", "Joint load near torque limit; sustained effort"), 5,
     b("計算各關節所需扭矩並保留裕度；閒置時收回低負載姿態", "Size joint torques with margin; return to a low-load pose when idle"),
     b("讀取 Present Temperature、Present Current 並設警告門檻", "Read Present Temperature and Present Current with warning thresholds"), 3, E),
    (tp("手臂 XM540", "Arm XM540"), b("驅動手臂關節", "Drive arm joints"), b("發生 Hardware Error 後停止回應", "Stops responding after a Hardware Error"),
     b("該關節無法動作，任務中斷", "Joint cannot move; task stops"), 7,
     b("過載、電壓或過熱", "Overload, voltage or overheat"), 4, E,
     b("定期讀取 Hardware Error Status", "Read Hardware Error Status periodically"), 2,
     b("偵測到錯誤時安全停止並執行 reboot 流程", "On error, stop safely and run the reboot procedure")),
    (tp("手臂通訊 U2D2／RS-485", "Arm comms U2D2 / RS-485"), b("傳送關節指令與狀態", "Carry joint commands and states"),
     b("封包遺失、逾時或回傳錯誤", "Packet loss, timeout or error replies"),
     b("指令延遲，軌跡不連續、抖動", "Delayed commands; jerky trajectories"), 5,
     b("線材干擾、latency_timer 設定", "Cable noise; latency_timer setting"), 5,
     b("改用 GroupSyncWrite／GroupSyncRead 或 BulkRead；調整 latency_timer；固定線材", "Use GroupSyncWrite/GroupSyncRead or BulkRead; tune latency_timer; secure cables"),
     b("統計通訊錯誤次數", "Count communication errors"), 4, E),
    (tp("手臂通訊 U2D2／RS-485", "Arm comms U2D2 / RS-485"), b("連接控制電腦", "Connect to the computer"),
     b("U2D2 USB 斷線或裝置名稱改變", "U2D2 USB disconnects or device name changes"),
     b("無法開啟序列埠，手臂無法控制", "Serial port cannot open; arm uncontrollable"), 6,
     b("接頭鬆脫、插拔順序改變", "Loose connector; plug order changes"), 4,
     b("以 udev rule 依序號固定裝置名稱", "Fix device names by serial number with udev rules"),
     b("斷線偵測", "Disconnect detection"), 2, b("加入重連流程", "Add a reconnect procedure")),
    (tp("手臂電源", "Arm power"), b("供電給手臂馬達", "Power the arm motors"), b("多軸同時出力時電壓下降", "Voltage drops when many joints load at once"),
     b("馬達重置或錯誤停機，手臂突然失力", "Motors reset or fault; arm suddenly goes limp"), 8,
     b("電源容量或線徑不足", "Undersized supply or wiring"), 4,
     b("依峰值電流選電源容量；加大線徑", "Size the supply for peak current; thicker wiring"),
     b("監測 Present Input Voltage", "Monitor Present Input Voltage"), 4, E),
    (tp("手臂結構", "Arm structure"), b("支撐手臂與手", "Support the arm and hand"), b("自製結構件斷裂或變形", "Custom parts break or deform"),
     b("定位誤差變大，嚴重時手臂或手掌掉落", "Positioning error grows; arm or hand may fall off"), 8,
     b("受力件強度不足", "Load-bearing parts too weak"), 3,
     b("關鍵受力件應力分析；加強筋、金屬螺紋嵌件", "Stress analysis of key parts; ribs and metal threaded inserts"),
     b("定期檢查", "Periodic inspection"), 5, E),
    (tp("手臂結構", "Arm structure"), b("傳遞關節運動", "Transmit joint motion"), b("關節背隙變大或螺絲鬆動", "Joint backlash grows or screws loosen"),
     b("末端定位誤差變大，抓偏或推倒藥瓶", "End-effector error grows; misses or knocks bottles over"), 6,
     b("振動造成螺絲鬆脫", "Vibration loosens screws"), 5,
     b("使用螺絲固定劑", "Use threadlocker"),
     b("定期做重複定位精度測試", "Periodic repeatability tests"), 4, E),
    (tp("手臂馬達設定", "Arm motor settings"), b("限制關節角度", "Limit joint angles"), b("馬達端角度限制設定錯誤或未設定", "Motor position limits wrong or unset"),
     b("手臂自我碰撞或撞擊桌面、相機支架", "Arm hits itself, the table or the camera mount"), 8,
     b("未在馬達 EEPROM 設定 Position Limit", "Position Limit not set in motor EEPROM"), 3,
     b("在馬達 EEPROM 設定 Position Limit", "Set Position Limit in motor EEPROM"),
     b("新動作先低速試跑", "Run new motions slowly first"), 4, E),
    (tp("手臂馬達設定", "Arm motor settings"), b("維持關節零位", "Keep joint zero positions"), b("關節零位偏移", "Joint zero offset"),
     b("整體座標偏移，每次都抓偏", "Whole frame offset; every grasp misses"), 6,
     b("組裝或更換馬達後未校正", "Not recalibrated after assembly or motor change"), 4,
     b("建立零位校正程序並在 horn 上做標記", "Zero calibration procedure with marks on the horns"),
     b("開機時移動到已知姿態檢查", "Move to a known pose at start-up to check"), 4, E),
    (tp("手 Linker Hand O6 通訊", "Hand comms Linker Hand O6"), b("傳送手指指令與狀態", "Carry finger commands and states"),
     b("USB-CAN 介面未啟動或 USB 斷線", "USB-CAN interface not up or USB disconnected"),
     b("手指無回應，無法夾持", "Fingers do not respond; cannot grip"), 6,
     b("開機未啟動 can0、USB 鬆脫", "can0 not brought up at boot; loose USB"), 4,
     b("以開機腳本或 systemd 自動啟動 can0", "Bring up can0 with a boot script or systemd"),
     b("定期確認手部回傳狀態（心跳）", "Check periodically that the hand reports state (heartbeat)"), 3, E),
    (tp("手 Linker Hand O6 通訊", "Hand comms Linker Hand O6"), b("傳送手指指令與狀態", "Carry finger commands and states"),
     b("CAN bus-off 或錯誤訊框增加", "CAN bus-off or rising error frames"),
     b("指令遺失，手指停在中間位置", "Commands lost; fingers stop midway"), 6,
     b("bitrate 或終端電阻設定錯誤", "Wrong bitrate or termination"), 3,
     b("確認 bitrate 與終端電阻", "Check bitrate and termination"),
     b("監控 can0 錯誤計數", "Monitor can0 error counters"), 4, E),
    (tp("手 Linker Hand O6 驅動", "Hand drive Linker Hand O6"), b("驅動手指", "Drive fingers"), b("夾持時堵轉或過電流", "Stall or overcurrent while gripping"),
     b("手指馬達過熱或損壞", "Finger motors overheat or fail"), 7,
     b("夾持目標超出藥瓶尺寸，持續出力", "Grip target beyond bottle size; sustained effort"), 4,
     b("依藥瓶設定夾持目標與速度", "Set grip target and speed per bottle"), E, 6,
     b("確認 O6 SDK 是否支援力或電流上限並設定", "Check whether the O6 SDK supports force or current limits and set them")),
    (tp("手 Linker Hand O6 機構", "Hand mechanism Linker Hand O6"), b("手指開合", "Open and close fingers"), b("連桿或傳動件磨損、損壞", "Linkage or transmission wear or damage"),
     b("手指無法完全閉合或張開", "Fingers cannot fully close or open"), 6,
     b("長期使用磨損", "Long-term wear"), 3, E,
     b("定期完整開合一次並檢查回授範圍", "Periodically run a full open-close and check the feedback range"), 4, E),
    (tp("相機 ZED X Mini", "Camera ZED X Mini"), b("提供 RGB-D 影像", "Provide RGB-D images"), b("相機斷線或驅動當掉", "Camera disconnects or driver crashes"),
     b("沒有影像，任務停止", "No images; task stops"), 6,
     b("連接線鬆脫、驅動異常", "Loose cable; driver fault"), 3,
     b("固定連接線", "Secure the cable"),
     b("watchdog 監控影像", "Watchdog on the image stream"), 3,
     b("加入重新啟動相機的流程", "Add a camera restart procedure")),
    (tp("急停", "E-stop"), b("異常時切斷馬達電源", "Cut motor power on faults"), b("沒有硬體急停，或急停失效", "No hardware E-stop, or it fails"),
     b("異常時無法及時停止，可能傷人或損壞設備", "Cannot stop in time; may injure people or damage equipment"), 10,
     b("未裝設硬體急停，或急停線路故障", "No hardware E-stop fitted, or its circuit fails"), 3,
     b("限制手臂最大速度與扭矩", "Limit maximum arm speed and torque"),
     b("急停功能測試", "E-stop function test"), 3,
     b("加裝可切斷馬達電源的硬體急停", "Fit a hardware E-stop that cuts motor power")),
    # ---- test platform: failures actually seen in Q1 (S3-06 lessons learned) ----
    (tp("模擬驗證 Isaac Sim", "Sim verification Isaac Sim"), b("驗證軌跡的力矩可行性", "Check trajectory torque feasibility"),
     b("模擬跑不到即時", "Simulation runs slower than real time"),
     b("MoveIt 軌跡超前手臂，誤判為扭矩飽和", "MoveIt trajectory runs ahead of the arm; false torque saturation"), 5,
     b("單一機器人使用 GPU 物理，且每步都渲染", "GPU physics for a single robot, rendering every step"), 3,
     b("單一機器人改用 CPU 物理；渲染限 30 Hz", "CPU physics for a single robot; rendering capped at 30 Hz"),
     b("監控模擬即時率", "Monitor the real-time factor"), 4, E),
    (tp("模擬驗證 Isaac Sim", "Sim verification Isaac Sim"), b("傳遞模擬端關節狀態", "Relay simulated joint states"),
     b("只重啟模擬端時，新狀態被當成舊封包丟棄", "After restarting only the simulator, new states are dropped as stale"),
     b("關節指令一步跳回舊姿態，扭矩頂到上限", "Joint command jumps back to an old pose; torque hits the limit"), 6,
     b("通訊序號重新起算，橋接仍沿用舊基準", "Message sequence restarts while the bridge keeps the old baseline"), 3,
     b("兩端在逾時 0.5 s 後重設序號基準", "Both ends reset the sequence baseline after a 0.5 s timeout"),
     b("狀態逾時警告", "State timeout warning"), 3, E),
    (tp("模擬驗證 Isaac Sim", "Sim verification Isaac Sim"), b("模擬關節控制", "Simulated joint control"),
     b("手臂靜止時振盪並頂到扭矩上限", "Arm oscillates at rest and hits the torque limit"),
     b("模擬結果失真，無法判斷真機可行性", "Simulation results unreliable for judging the real arm"), 5,
     b("顯式 PD 增益依最大慣量推算，最小慣量姿態下阻尼項不穩定", "Explicit PD gains sized for maximum inertia become unstable at minimum inertia"), 3,
     b("改用隱式致動器；推增益時同時檢查最小慣量", "Use an implicit actuator; check minimum inertia when sizing gains"),
     b("檢查靜止時的扭矩", "Check torque at rest"), 4, E),
]
FIRST, LAST = 6, 5 + len(rows)  # template has items 1–40 (rows 6–45); extend below when there are more
TPL_LAST = 45


def copy_style0(dst, srcc):
    dst.font, dst.fill, dst.border = copy(srcc.font), copy(srcc.fill), copy(srcc.border)
    dst.alignment, dst.number_format, dst.protection = copy(srcc.alignment), srcc.number_format, copy(srcc.protection)


if LAST > TPL_LAST:
    # move the summary block (rows 47–51) below the extra items
    summary = {}
    for r in range(47, 52):
        for c in range(1, 22):
            cell = ws.cell(r, c)
            summary[(r, c)] = (cell.value, copy(cell.font), copy(cell.fill), copy(cell.border), copy(cell.alignment), cell.number_format)
            cell.value = None
            copy_style0(cell, ws.cell(46, c))
    for r in range(TPL_LAST + 1, LAST + 1):
        ws.row_dimensions[r].height = ws.row_dimensions[TPL_LAST].height
        for c in range(1, 22):
            copy_style0(ws.cell(r, c), ws.cell(TPL_LAST, c))
        ws.cell(r, 1, float(r - 5))
        ws.cell(r, 12, f'=IF(COUNT(F{r},H{r},K{r})=3,F{r}*H{r}*K{r},"")')
        ws.cell(r, 13, f'=IF(L{r}="","",IF(OR(F{r}>=9,L{r}>=200),"高 High",IF(L{r}>=100,"中 Med","低 Low")))')
        ws.cell(r, 21, f'=IF(COUNT(R{r},S{r},T{r})=3,R{r}*S{r}*T{r},"")')
    shift = (LAST + 2) - 47
    for (r, c), (val, font, fill, border, align, fmt) in summary.items():
        if isinstance(val, str):
            val = val.replace("M6:M45", f"M6:M{LAST}").replace("L6:L45", f"L6:L{LAST}")
        cell = ws.cell(r + shift, c)
        cell.value = val
        cell.font, cell.fill, cell.border, cell.alignment, cell.number_format = font, fill, border, align, fmt
    for dv in ws.data_validations.dataValidation:
        dv.sqref = openpyxl.worksheet.cell_range.MultiCellRange(
            f"F6:F{LAST} H6:H{LAST} K6:K{LAST} R6:T{LAST}")
    rules = [rule for cf in ws.conditional_formatting for rule in cf.rules]
    ws.conditional_formatting = openpyxl.formatting.formatting.ConditionalFormattingList()
    for rule in rules:
        ws.conditional_formatting.add(f"M6:M{LAST}", rule)


def copy_style(dst, srcc):
    dst.font, dst.fill, dst.border = copy(srcc.font), copy(srcc.fill), copy(srcc.border)
    dst.alignment, dst.number_format, dst.protection = copy(srcc.alignment), srcc.number_format, copy(srcc.protection)


# example row 6 -> normal input style
for c in range(1, 22):
    copy_style(ws.cell(6, c), ws.cell(7, c))
ws["O6"] = None
ws["P6"] = None

cols = ["B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "N"]
for i, row in enumerate(rows):
    r = 6 + i
    for col, val in zip(cols, row):
        ws[f"{col}{r}"] = val


# row heights to fit wrapped text (CJK counts double)
def lines(text, width):
    n = 0
    for part in str(text).split("\n"):
        w = sum(2 if ord(ch) > 0x2E80 else 1 for ch in part)
        n += max(1, -(-w // max(1, int(width * 1.1))))
    return n


wid = {c: (ws.column_dimensions[c].width or 13) for c in ["B", "C", "D", "E", "G", "I", "J", "N"]}
for r in range(6, LAST + 1):
    need = max(lines(ws[f"{c}{r}"].value or "", wid[c]) for c in wid)
    ws.row_dimensions[r].height = max(48, need * 15.5)

for sh in wb.worksheets:
    sh.oddHeader.left.text = " 子計畫三 Subproject 3"

wb.calculation.fullCalcOnLoad = True  # Excel/LibreOffice recompute formulas when the file opens
wb.save(out)
print("rows", len(rows))
