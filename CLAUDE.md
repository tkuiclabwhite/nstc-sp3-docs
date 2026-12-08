# 子計畫三（操作）交付文件工具包 — AI 工作規範

本檔給 Claude 讀。子三六位成員都用 AI 改文件，**所有人、所有 AI 都照本檔做，文件口徑才會一致**。
人看的快速說明在 `README.md`；每一次決策的來龍去脈在 `docs/decisions.md`；還沒定的事在 `docs/open-issues.md`。

計畫：NSTC 115-2218-E-032-001 醫院具身機器人計畫（第一年 115/08/01–116/06/30）。
子三＝**操作 Manipulation**：雙七軸手臂＋四指手 ×2 的藥瓶取放。計畫負責人：楊舒凱。

---

## 1. 最高原則（衝突時由上往下優先）

1. **有疑慮先問使用者，不要自己發明。** 規格、數值、歸屬、名稱沒有依據時填「（ ）」並問。
2. **以總計畫為準。** 依據優先序：`specs/` 的 MP_M-01／M-02／M-05 ＞ `templates/` 總計畫範本 ＞
   `references/` 總計畫簡報 ＞ `sources/` 子三成員原稿 ＞ `code/` 測試程式。
   發現衝突時照總計畫改，**並回頭修正所有寫錯的文件**，再記進 `docs/decisions.md`。
3. **照「規劃架構」寫，不照測試程式寫。** `code/` 是從別的專案借來測試功能的，正式系統不會長這樣。
   - 文件裡**不得**出現 ros2_adult、HuroCup、測試程式的套件名稱、plugin 名稱或內部 topic（mock_components、
     topic_based_ros2_control、handpackage、med_detect、bottle_localization、armpackage、motor_control、nstc_msgs、
     主控 demo 的 ExecuteTaskPlan、/arm_move、/hand/cmd 等；完整清單在 check.py 的 BANNED）。
   - 測試程式現在是 **nstc**（2026-11-12 從 ros2_adult 獨立），快照在 `code/nstc/`，結構與對應模組見 `code/README.md`。
   - **例外：測試平台硬體可以寫**，但一定要標「測試平台／過渡期，正式硬體確定後移植」（見 §6）。
4. **不屬於子三製作範圍的不寫成子三的工作。** 界線見 §1.5（逐頁出自總計畫簡報）。只寫子三怎麼「用」與「應對」它們；
   子三在**測試平台**上自己做的同類工作（手臂設計、Real-to-Sim 等）可以寫，但一律標「測試平台」，不得寫成子三的計畫產出。

## 1.5 計畫界線（簡報 `references/第一年度專案進度確認_系統架構與整合辦法_V2.pptx` 逐頁）

**子三範圍（第 4 層「操作與執行」，p.10）**：藥瓶辨識、雙臂取放、**雙臂運動規劃**（p.29 講者備註：第一年要加上）、
順應控制、重試；提供 `/manip/pick_place`（p.19）；取放 KR ≥85%、≤30 s（p.8、p.29）。
**子三共同主責**：L3 感測器→主控（與子二，p.15）；**感測與語音套件硬體 LiDAR、RGB-D、麥克風、喇叭（與子二，G4 2/26，p.31）**。
**子三協作**：任務狀態機規格 v1（總計畫主責，G1 11/27，p.26）；設計審查包（子一主責，G1，p.26）；模組測試報告（取放 KR，G3、G5，p.27）。

**不是子三的（不得寫成子三工作）**
| 項目 | 屬誰 | 出處 |
|---|---|---|
| 雙七軸手臂（設計、製作、關節模組、IK 到位與背隙驗收） | 子一＋喜特 | p.10、p.30、p.31 |
| 四指靈巧手（設計、製作；≥6 自由度、指尖力 ≥10 N、握持 ≥1 kg，OKR C1-1） | p.10 列子一層；p.30 列「子二＋喜特」（簡報自相矛盾，文件寫「子一、喜特」並列為待確認） | p.3、p.10、p.30 |
| 四指手控制板（CAN FD） | 喜特（已定案） | p.31、p.36 |
| 驅動器、馬達、減速機、功率測試 | 子一＋喜特 | p.10 |
| 中央控制器、AMR 底盤、軀幹、電池、急停硬體迴路、整機組裝 | 子一 | p.10、p.30、p.35 |
| 主控 Jetson AGX Thor、觸控螢幕、控制台、任務狀態機、資料庫、語音、數據收集 | 總計畫 | p.9、p.10、p.31 |
| Isaac Sim 醫院場景、URDF→USD、**Real-to-Sim**、孿生校正 | 子四 | p.10、p.29 |
| 導航、語意圖資、**到站點放置**（驗收任務第 4 步） | 子二 | p.7、p.10 |
| HMI | 待決策（p.36 稱決策 6，p.16、p.29 稱決策 7；OKR A1-2 列子三） | p.16、p.36 |

**機器人中控（2026-11-16 新增，待 PMO 確認）**：喜特的 CT_M-06 把「子三｜機器人中控」列為送關節／手部 RPDO、SYNC 的一方，ROS 層（關節狀態與命令、手部、驅動器健康、DRV-E 事件、頭部）由子三填。使用者決定子三**照填，但寫在子三自己的 SP3_M-06**，**喜特的 CT_M-06 檔案一律不改**（`references/` 裡的原檔只供對照）。這與上表「中央控制器屬子一」、§3「L4 屬子一＋喜特」不同；**S3-01～S3-05 尚未依此改寫**，PMO 確認後再一起改（open-issues）。

**介面提供方（p.19，PM 草案）**：`/manip/pick_place` 子三；`/hand/left`、`/hand/right`、`/joint_states`、`/tf` **子一**；
`/diagnostics`、`/estop` 各模組（子三維持 `/manip/status`，使用者決定）。

**子三時程表（`references/NSTC_專案計畫_初步規劃_子計畫三.pdf`）裡不在子三範圍的項目**：#1 七軸手臂設計、#7–#10 手臂與靈巧手機構／3D 列印／送廠／裝配（子一、喜特）；
#2、#11、#16、#25 Real-to-Sim、#27 醫院場景（子四）。子三做這些只為建測試平台，寫入文件時標「測試平台」或不寫。
5. **Code rule 遵循確認先全部當「符合」**，不檢查程式；等交程式時再改（使用者決定）。
6. **範本不加減章節、不改欄位**，只填內容；範本自身的錯（見 §8.4）保留不改，另向 PMO 反映。

## 2. 交付文件與負責人

| 編號 | 文件 | 範本 | 負責人（修訂者） | 產生腳本 |
|---|---|---|---|---|
| S3-01 | 系統架構說明書 SystemArch | TPL-S01 docx | 楊舒凱 | scripts/fill_s01.py |
| S3-02 | Code rule 規範與遵循確認 CodeRule | TPL-S02 docx | 黃軍凱 | scripts/fill_s02.py |
| S3-03 | 自我檢查表 SelfCheck | M-04 xlsx | 鄭名陽 | scripts/fill_s03.py |
| S3-04 | 失效分析表 FMEA | M-03 xlsx | 郭承霖 | scripts/fill_s04.py |
| S3-05 | 介面設計文件（L2）Interface-L2 | TPL-S05 docx | 楊舒凱 | scripts/fill_s05.py |
| S3-06 | Q1 季報 QReport-Q1 | TPL-S06 docx | 蔡承恩 | scripts/fill_s06.py |
| SP3_M-06 | 資料檔案表 DataFileTable | M-06 xlsx | 楊舒凱 | scripts/fill_m06.py |

**待解決事項集中寫在 S3-01 第 12 章**（其他範本沒有該章節，只註「見 S3-01 待解決事項 N」）。

## 3. 計畫架構事實（出自 M-02 §6、§8、M-01 §8、簡報）

**通訊層級（M-02 §6）**

| 層 | 連接 | 協定 | 主責 |
|---|---|---|---|
| L1 | 控制台 ↔ 主控 | Wi-Fi TCP/IP（bridge） | 總計畫 |
| L2 | 主控 ↔ 導航／操作 | ROS2 Topic／Action | 總計畫 |
| L3 | 感測器 → 主控 | Ethernet／USB | **子二、子三** |
| L4 | 主控 ↔ 驅動器 | CAN FD（CANopen FD／CiA 402） | 子一＋喜特 |
| L5 | 實機 ↔ 孿生 | ROS2 bridge | 子四 |
| L6 | HMI ↔ 控制台 | HTTP／WebSocket | （決策 6） |

- **子計畫間不互傳，全部經總主控。** 子三對外：任務、指令、結果走 **L2**；RGB-D 走 **L3**（與子二共同主責）。
- **CAN 驅動器依 CANopen FD／CiA 402＋EDS**（不是 MIT＋DBC）。手臂預設 **CSP**，**順應控制用 CST**，
  手臂 SYNC 500 Hz、手部 200 Hz、底盤 100 Hz。RPDO1：控制字 0x6040、目標位置 0x607A、速度前饋 0x60B1、
  扭矩前饋 0x60B2；TPDO1：狀態字 0x6041、位置 0x6064、速度 0x606C、扭矩 0x6077、錯誤碼 0x603F。
- 手臂關節節點屬**子一＋喜特**；手部控制板（每手一節點 0x10／0x20）屬**喜特**。
- 錯誤碼（M-01 §8）：`模組-等級-三位序號`，等級 I／W／E／F。**子三模組代碼 MAN**；驅動器 EMCY 由主控轉成 DRV-E-xxx。
- Topic 命名（M-02 §7）：小寫底線，`/模組/功能`（**絕對名稱**，子三用 `/manip/*`）；單位依 REP-103（SI）。
- 時間同步 ≤ 10 ms（M-01 §9）；2 小時資料回收率 ≥ 95%。
- **正式 URDF 由子四製作**（目前用的是測試平台 URDF）。注意：簡報 p.23 寫子一 CAD→URDF、子四 URDF→USD，
  使用者確認**維持子四製作**（使用者有較新資訊），這是唯一一處不照簡報的例外。
- **五層分工（簡報 p.10）**：1 主控與任務治理（總）／2 硬體與關節（子一）／3 導航與決策（子二）／
  **4 操作與執行（子三）**／5 數位孿生驗證（子四）。喜特綠能負責馬達、減速機、驅動器。
- **機器人主控 NVIDIA Jetson AGX Thor**（簡報 p.4），子三程式最終跑在 Thor；測試期間跑在 Jetson AGX Orin。
- 閘門（簡報 p.34）：G0 11/13 介面與整機規格｜G1 11/27 設計審查、狀態機｜G2 12/31 底盤、語意導航｜
  G3 1/29 四指手、模擬 E2E｜G4 2/26 整機、急停｜G5 3/26 實機 E2E｜G6 4/23 正式驗收｜期中報告 4/30。
  季別：Q1 8–10 月、Q2 11–1 月、Q3 2–4 月、Q4 5–6 月。
- 健康狀態維持 `/manip/status`（不改用簡報 p.19 草案的 /diagnostics，使用者決定）。
- 完整簡報：`references/第一年度專案進度確認_系統架構與整合辦法_V2.pptx`；子三時程：`references/NSTC_專案計畫_初步規劃_子計畫三.pdf`。
- OKR／驗收：取放成功率 ≥ 85%（連續 20 次）、單次 ≤ 30 秒；G3 模擬 E2E、G5 實機 E2E。

## 4. 子三六模組（S3-01 為準，名稱一字不改）

| 模組 | English | 輸入 | 輸出 | 職責 |
|---|---|---|---|---|
| 任務管理 | Task manager | 主控取放任務；各模組結果 | 辨識請求；結果與狀態回主控 | 串接流程、逾時、重試、中止及錯誤碼 |
| 藥瓶辨識 | Bottle detection | RGB-D；底盤位姿 TF；辨識請求 | 位置到規劃；種類及尺寸到抓取 | 目標辨識與深度三維定位 |
| 運動規劃（雙臂） | Motion planning (dual-arm) | 藥瓶位置；關節狀態 | 軌跡到順應控制；經主控到子四 | 選臂、IK、接近及放置路徑規劃 |
| 手部抓取 | Hand grasping | 種類與尺寸；手部狀態 | 手勢及握力；抓穩結果 | 選手勢並依感測確認抓取 |
| 順應控制 | Compliance control | 軌跡；手勢及握力；關節狀態 | 帶剛性設定的關節指令 | 調整剛性以處理接觸 |
| 硬體抽象層 | Hardware abstraction layer (HAL) | 關節指令；狀態及急停 | 手臂與手部指令到主控 | 真機、子四孿生、模擬切換；急停停止輸出 |

- 正式規劃使用 **MoveIt 2、ros2_control**（ros2_control＝順應控制的 controller＋硬體抽象層的 hardware interface）。
- 硬體抽象層以 launch 參數切換三種執行端：**實機**（經主控→子一、喜特）／**子四孿生**（經主控→Isaac Sim）／**模擬**（子三內部純運動學）。
- 健康狀態：IDLE／BUSY／ERROR／ESTOP，由任務管理回報。
- 已知不一致（使用者決定暫不處理）：S3-05 總覽圖 IF-SP3-007 從「手部抓取」送出，S3-01 模組表寫硬體抽象層輸出手部指令。

## 5. 對外介面（編號全文件一致，**不新增編號**；新功能歸入既有編號）

| 編號 | 名稱 | 層 | 方向／對象 | Topic／型別 |
|---|---|---|---|---|
| IF-SP3-001 | 取放任務、結果與狀態 | L2 | 主控 ⇄ 子三（子三提供） | Action `/manip/pick_place`（sp3_interfaces/action/PickPlace）＋ `/manip/status`（sp3_interfaces/msg/ManipStatus） |
| IF-SP3-002 | RGB-D 影像 | **L3** | 感測器 → 主控（子二、子三共同） | **待與子二另訂 L3 介面文件** |
| IF-SP3-003 | 關節狀態、急停 | L2 | 主控 → 子三（來源子一、喜特） | `/joint_states`（sensor_msgs/JointState）、`/estop`（型別待定） |
| IF-SP3-004 | 手部狀態 | L2 | 主控 → 子三（來源喜特） | `/hand/left/state`、`/hand/right/state`（建議 JointState） |
| IF-SP3-005 | 底盤位姿 TF | L2 | 主控 → 子三（提供方子一；map→base_link 定位來自子二） | `/tf`、`/tf_static` |
| IF-SP3-006 | 手臂關節指令 | L2 | 子三 → 主控（去向子一、喜特） | `/manip/joint_command`（JointState：position→0x607A、velocity→0x60B1、effort→0x60B2）＋ Service `/manip/set_control_mode`（8 CSP／10 CST → 0x6060） |
| IF-SP3-007 | 手部指令 | L2 | 子三 → 主控（介面提供方子一，簡報 p.19；去向喜特手部控制板） | `/hand/left`、`/hand/right`（型別待定） |
| IF-SP3-008 | 模型、軌跡 | L2 | 子三 → 主控（去向子四） | `/manip/planned_trajectory`（trajectory_msgs/JointTrajectory）；「模型」內容待定 |

- 介面套件名 `sp3_interfaces`（依「子計畫_模組」命名）。上列子三自訂的名稱是草案，使用者未反對，沿用。
- PickPlace 欄位：goal{task_id（T-YYYYMMDD-NNNN）, bottle_class, arm 0 AUTO／1 LEFT／2 RIGHT, place_target, timeout_s 0–300 預設 30}；
  feedback{stage 0 辨識／1 規劃／2 接近／3 抓取／4 驗證／5 放置／6 退回, retry_count}；
  result{success, error_code（MAN-x-nnn）, message, duration_s}；
  status{header.stamp, state, error_code, task_id, stage, feedback, last_message, arm_speed, wrist_tilt_deg, place_untilt_deg}（12-08 依測試程式補後 6 個）。

**錯誤碼草案（S3-05 第 9 章）**：MAN-E-001 任務逾時｜002 資料超出範圍｜003 找不到藥瓶｜004 抓取失敗｜
005 關節狀態中斷｜006 手部狀態中斷｜007 驅動器錯誤（收到 DRV-E-xxx）｜008 急停。

## 6. 測試平台（可寫，必須標「測試平台」）

Dynamixel XM540-W270-R ×14（手臂）、Linker Hand O6 ×2（**五指**；計畫是四指手）、ZED X Mini（2mm P，GMSL2 不是 USB）、
Jetson AGX Orin；Ubuntu 22.04、ROS2 Humble、Python 3.10；套件 zed-ros2-wrapper、linkerhand-ros2-sdk、dynamixel_sdk、ultralytics（YOLO）。
- S3-01 第 10 章「現階段測試平台」段、S3-02 第 5 章（版本標「測試平台」，ROS2 寫「Humble（測試平台；正式版依決策 1）」）、
  S3-03 第 29／38 項、S3-04 第 26–40 項。
- 測試平台另有頭部馬達 3 顆（Dynamixel ID 28 pan、29 tilt、30 roll，跟手臂同一個 driver）帶 ZED；文件目前沒寫頭部（正式頭部屬子一＋喜特，
  SP3_M-06 第 19–20 項是照喜特 CT_M-06 填的 ROS 層）。
- **測試程式（nstc）已照 S3-05 實作任務管理**：`/manip/pick_place` 名稱、goal 欄位、arm 0／1／2、stage 0～6、
  MAN-E-001～008、IDLE／BUSY／ERROR／ESTOP、逾時 30 s 都跟 S3-05 一致。不一致的只有測試程式的暫時做法
  （Action 型別用主控 demo 的 ExecuteTaskPlan、/manip/status 用 JSON 字串、/estop 用 Bool），**文件照 S3-05 寫，不跟著改**
  （使用者 2026-11-13：ExecuteTaskPlan「只是 demo」）。對照表在 `code/README.md`。
- 2026-12-08 依測試程式改 S3-05（使用者：「查到新版不同的就改」）：timeout_s 範圍 0–300、預設維持 30（KR）；
  ManipStatus 補 stage、feedback、last_message、arm_speed、wrist_tilt_deg、place_untilt_deg；S3-01 逾時改寫成「超過 timeout_s（預設 30 秒）」；
  M-06 /manip/status 單筆估計 250 → 500 bytes。子三網頁用的 7 個 `/manip/*` 是內部測試工具，**不寫進文件**。
- 改 S3-05 的介面（名稱、欄位、階段、錯誤碼）時，要提醒使用者 nstc 的 sp3_task_manager 也要跟著改，反之亦然。

## 7. 各文件的特定決定

**S3-01**：第 6 章貼 `assets/S3-01_系統架構圖.png`（使用者畫的，**使用者說圖先不改**）。第 9 章錯誤碼寫 MAN；
心跳依 M-02 §9（未定）。第 12 章待解決事項 1–7（內容見 `docs/open-issues.md`）。
**S3-02**：第 6 章共同規則保留範本原文（CANopen／EDS）；第 7 章補充規則來自原稿與人形組簡報 `sources/coderule.pdf`，
但**刪除 DBC／MIT、刪除「Topic 用相對名稱」、刪除 driver raw count（屬子一）**；範圍＝六模組＋子三介面套件；
第 9 章 6 項全「符合」、證據（ ）；第 10 章「無」。
**S3-03**：範本第 1–20 項為總計畫共同項目（A–D 欄不改，只把 S# 換成 S3）；子三項目從第 21 項起，共 44 項；
原稿狀態對應：已完成→符合、不適用→不適用、部分完成／未完成／待規格定案→不符合，並在證據欄開頭註明原狀態；
F-02 條碼為延伸項目**不列入**；F-03 6D 位姿**列入**（在子三時程 #20 內）；說明欄**不寫日期**；檢查日期 2026/11/02，閘門（ ）；
「負責人」欄＝負責完成該項改善的人。
**S3-04**：43 項＝第 1–25 項子三六模組（含 3 項子三應對子一／喜特失效：關節狀態中斷或錯誤、急停、手部狀態中斷）＋
第 26–40 項「測試平台｜…」硬體（正式屬子一與喜特）＋第 41–43 項「測試平台｜模擬驗證 Isaac Sim」（Q1 實際失效，與 S3-06 失效分享對應）；
範本只有 40 列，腳本會自動往下加列並搬移統計區、擴大公式／驗證／條件格式範圍；**S、O、D 為草擬值**（修訂紀錄已註明），依「評分基準」工作表；
補救措施拆成預防／偵測／建議三欄；高風險項都要有建議措施；刪除 OCR／條碼確認（延伸項）。
**S3-05**：**只做 L2**（IF-SP3-001、003～008）；L3 等跟子二討論；第 5 章貼 `assets/S3-05_介面總覽圖.png`、
第 8 章貼 `assets/S3-05_時序圖.png`（可用 `assets/S3-05_時序圖草稿.drawio` 修改）；頻率未定者填（ ）並註明驅動器端頻率。

**M-06 資料檔案表（2026-11-16，修訂者 楊舒凱）**：
- 共 20 項。第 1–10 項子三模組資料（取放任務、/manip/status、MAN 事件、取放紀錄、RGB、深度、辨識結果、規劃軌跡、模型、參數）；
  第 11–20 項中控（CAN↔ROS）資料，對應喜特 CT_M-06 的 ROS-001～010，備註寫對應的 CAN 列；傳輸方式、頻率、保存期限沿用喜特的建議值。
- **不改喜特的 CT_M-06**（使用者 2026-11-16 指正）。MP 範本沒有「數量」欄，兩手合計的單筆大小直接乘 2。
- 頻率、單筆大小依 ROS 訊息型別**估算**，備註標「估計」（使用者決定；這是唯一不填「（ ）」的例外）。topic 沿用 S3-05；S3-05 沒有的標「（提議）」：`/manip/bottle_detections`、`/manip/drive_health`、`/head/joint_states`、`/head/joint_command`、`logs/…csv`、`config/…yaml`、`models/…onnx`。
- RGB／深度（IF-SP3-002，L3）與子二共同，若子二的 M-06 已列就刪子三這兩列。
- 計算假設（每日 8 h、上傳 50 Mbps、上限 50%）是總計畫統一設定，不改。檔案日期 20261116（build.py 的 DOC_DATES）。

**S3-06 季報（Q1＝2026/08/01–10/31，修訂者 蔡承恩）**：
- 進度依子三時程表（`references/NSTC_專案計畫_初步規劃_子計畫三.pdf`）與使用者回報：完成 #1 手臂設計、#2 手臂 Real-to-Sim、
  #3 手臂位置控制、#6 購買 Linker Hand O6、#11/#12 靈巧手 Real-to-Sim 與位置控制（Linker Hand 測試完成）、#15 藥瓶位置辨識；
  #4 手臂順應控制 20%；#20 姿態估測、#21 靈巧手抓取模擬 40%；#16–#18 FIRA 手臂（測試平台）、#19 藥瓶模型未完成；
  #7、#8、#10 手臂與靈巧手機構**本來就不屬子三**（§1.5），季報不列；#25–#28 尚未規劃。
  手臂設計、Real-to-Sim、位置控制寫成「子三自建測試平台」的成果，並註明正式硬體屬子一／喜特、Real-to-Sim 屬子四。
- OKR 只用已知 A1-1～A1-3（簡報 p.8）；取放 KR 標「落後」（Q1 預定的 FIRA 取放 #18 未做）。經費整章（ ）。
- 失效分享 3 項（2026/10/29 測試平台模擬）＝S3-04 第 41–43 項，「已更新 FMEA」填是。
- 閘門列 G0、G1、G3、G4（感測與語音套件）。
- 問題與風險 7 項：依賴正式四指手交期（子一、喜特，G3）、FIRA／模型未完成、順應控制 CST 未定、11/13 介面凍結、HMI 主責（決策 6）、測試平台與正式硬體差異、測試手臂酬載約 336 g。
- 新一季時：複製 fill_s06.py 改成新季別，標準名稱 QReport-Q2…（M-05）。

## 8. 格式規則

1. **一律從 `templates/` 範本產生**，不手改 output。docx 用 lxml 改 XML、xlsx 用 openpyxl；不重排、不換樣式。
2. 刪除範本所有灰色斜體【填寫說明】與 Note 段；目錄保留（Word 開啟後右鍵「更新功能變數」）。
3. **中英雙語**：中文一行黑色 `000000`，英文一行灰色 `4B5563`（段落 spacing line 288，英文段 after 100）；
   表格複製範本資料列再填字。xlsx 儲存格用「中文\nEnglish」。
4. 未知一律填「（ ）」（全形括號＋一個空格），不要寫「待定」「TBD」。
5. 頁首「子計畫 □ Subproject □」／xlsx「總計畫 Main Project」→「子計畫三 Subproject 3」；文件編號 `SP3_S3-0x`；
   範本裡所有 `S#`、`□` 都換成 3。
6. 範本自身的錯不要改：目錄多一章「5 權責」、S02 內文章節跳號（無第 8 章）、「Fasl」錯字（已被覆寫掉）、
   S05 目錄有「12 會簽」但內文沒有。
7. **檔名（M-05）**：`SP3_S3-0x_<標準名稱>_<版次>_<YYYYMMDD>.<副檔名>`，不得有空格與「最新／final」。
8. **版次一律 v0.1，送審修訂後才往上加**（使用者決定）。修訂紀錄目前只有一列初稿。

## 9. 修改流程（每次都照做）

1. 讀本檔＋`docs/decisions.md`＋`docs/open-issues.md`；必要時讀 `specs/`、`references/`、`sources/`。
2. **改內容＝改 `scripts/fill_s0x.py` 裡的文字**（不要直接改 output 的 docx／xlsx）。
   一份文件改了口徑，**要搜尋其他四份腳本是否也要改**（例如模組名、介面、歸屬單位、URDF、錯誤碼）。
3. 換圖：把新圖用同檔名放進 `assets/`（build 會自動縮圖並貼入）。
4. 產生：`.venv/bin/python scripts/build.py`（或 `--only S3-0x`）。
5. 檢查：`.venv/bin/python scripts/check.py --pdf`，必須「全部通過」；再開 `output/pdf/` 目視。
   新增禁用字或必填名稱時改 check.py 開頭的清單。
6. 在 `docs/decisions.md` 新增一筆（日期、文件、決定、理由、誰決定）；`docs/open-issues.md` 有解決的就移到已解決。
7. 要定版時：改 `scripts/build.py` 的 VERSION／DATE，**並同步改各 fill_s0x.py 內的版次字樣與修訂紀錄列**，
   再 `build.py --archive` 存到 `versions/<版次>_<日期>/`。**不得覆蓋 versions/ 既有版本**（除非使用者明說）。

## 10. 腳本對照（要改哪裡）

- `fill_s01.py`：第 1–12 章文字依章節在 `insert_after(heading("N …"), bi(...))`；介面表 `fill_table(next_table(heading("8 對外介面")), …)`；
  待解決事項在最後的 `fill_table(… "12 待解決事項" …)`。
- `fill_s02.py`：開發環境 `vals`、補充規則 `fill_table(… "7 本子計畫補充規則" …)`、遵循確認、不符合事項。
- `fill_s03.py`：`common`（第 1–20 項結果與證據）、`own`（第 21 項起）。
- `fill_s04.py`：`rows`（40 項，欄位順序：模組, 功能, 失效模式, 影響, S, 原因, O, 預防, 偵測, D, 建議）。
- `fill_s05.py`：介面清單、`defs`（7.1–7.7 欄位表）、第 9 章錯誤碼、第 10 章測試；`IMAGES` 決定貼圖。
- `seq_diagram.py`：用程式產生時序圖草稿（`.drawio`＋`.png`）。
- `fill_m06.py`：`rows`（欄位順序：資料編號, 名稱, 來源模組, 類型, 格式, Topic／路徑, 單位與座標系, Hz, bytes, 傳輸方式, 傳輸頻率, 保存, 個資, 備註）；類型、格式、傳輸方式等要跟範本下拉選單的字串完全一樣。
- 共用寫法：`bi(中, 英)` 產生雙語段落；`set_cell(tc, (中, 英))`；`NA = "（ ）"`。

## 11. 其他

- `code/` 只是參考（查測試平台事實用），build 不會用到；`code/nstc` 可整包替換成新版本（見 `code/README.md`）。
  寫進文件前要確認屬於規劃架構，不能把測試程式的名稱寫進去。
- 工具包放在**公開** GitHub repo（tkuiclabwhite，2026-11-16 使用者決定）。`code/` 不進 git（`code/nstc` 的 linkerhand-ros2-sdk `setting.yaml` 有明文密碼）；**不要把任何密碼、token 寫進文件或本工具包的其他檔案**，commit 前確認沒有。
- 回覆使用者用繁體中文。
