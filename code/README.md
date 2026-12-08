# code/ — 測試平台程式（參考用）

這裡的程式是子三目前**測試功能**用的，部分借自其他專案，**正式系統不會長這樣**。
build.py 不會用到這裡；它只供查測試平台的事實（型號、關節名稱、控制頻率等）。
寫進文件前一律確認屬於規劃架構（見 CLAUDE.md §1、§6）。

| 資料夾 | 來源 | 內容 |
|---|---|---|
| `nstc/` | `~/nstc`（GitHub tkuiclabwhite/nstc；以機器人 .11 為準，2026-12-08 快照） | 測試平台的 ROS2 系統（2026-11-12 從 ros2_adult 獨立，見下） |
| `arm_ws/` | Orin `~/arm_ws` 的舊副本 | 程式已併入 `nstc/src/armpackage`；留著是因為手臂說明（README：刻度換算、量測座標）還沒搬 |
| `isaac_arm7/` | `~/isaac_projects/arm7` | Isaac Lab 端腳本（URDF 轉 USD、物理驗證） |

已排除 build／install／log／.git／__pycache__。舊的 `ros2_adult/` 快照已刪（nstc 取代它；ros2_adult 是大人型系統，跟本計畫無關）。

## nstc 的結構（2026-11-12 系統拆分後）

| 位置 | 內容 | 對應 S3-01 模組 |
|---|---|---|
| `src/sp3_task_manager` | 子三任務管理：Action `/manip/pick_place`、`/manip/status`（1 Hz）、`/estop`；`adapters.py` 包住所有測試平台介面 | 任務管理 |
| `src/med_detect`、`src/bottle_localization` | YOLO 藥瓶分類（b1～b4）、3D 定位 `/bottle_detections_3d`（base_link，m） | 藥瓶辨識 |
| `src/head_tf` | 由頭部 pan／tilt 馬達刻度算相機外參（進行中） | 藥瓶辨識（相機外參） |
| `src/armpackage` | 測試平台雙七軸手臂 URDF、MoveIt 設定、網頁／實機橋接、順應控制實驗 `compliance.py` | 運動規劃、順應控制 |
| `src/handpackage` | Linker Hand O6 手勢、壓力回饋 `/hand/cmd`、`/hand/status` | 手部抓取 |
| `src/motionpackage`、`src/imageprocess` | 非 MoveIt 的手臂動作、影像處理網頁 | （測試工具） |
| `src/drivers/` | motor_control（Dynamixel，手臂 14 顆＋頭部）、linkerhand-ros2-sdk、zed-ros2-wrapper；正式硬體到位後替換 | 硬體抽象層（測試平台） |
| `src/drivers/ros2_task_plan_demo` | 主控 demo（`interfaces/action/ExecuteTaskPlan`），用來模擬總主控送任務 | （總主控，模擬） |
| `src/nstc_msgs` | 由 tku_msgs 挑出改名的訊息 | — |
| `config/`、`launch/nstc.launch.py`、`web/` | 參數、系統 launch、網頁 | — |
| `COMMANDS.md` | 所有啟動指令 | — |

**測試平台與文件（S3-05）的差異**——這些是測試程式的暫時做法，**文件照 S3-05 寫，不跟著改**：

| 項目 | S3-05（規劃） | 測試平台 |
|---|---|---|
| `/manip/pick_place` 型別 | `sp3_interfaces/action/PickPlace` | 主控 demo 的 `interfaces/action/ExecuteTaskPlan`（keys／values 字串陣列；keys 照 PickPlace goal） |
| error_code | `MAN-E-nnn` 字串 | uint8 1～8＝MAN-E-001～008，完整碼寫在 message |
| `/manip/status` | `sp3_interfaces/msg/ManipStatus` | `std_msgs/String`（JSON），1 Hz。欄位對應：last_error→error_code、speed→arm_speed、tilt→wrist_tilt_deg、untilt→place_untilt_deg；stage_name、dry_run 只在測試平台 |
| `/estop` | 型別待定（待解決 #4） | `std_msgs/Bool` |
| 手臂／手部指令 | 經主控 `/manip/joint_command`、`/hand/left|right` | 直接呼叫 MoveIt 橋接與 handpackage |
| timeout_s | 0–300，預設 30（KR ≤30 s） | 一樣；12-08 全實機成功平均 51.7 s，測試都送 150 |
| 藥瓶類別 | 4 類 | 12-08 起 b3 暫不使用（b1、b2、b4） |
| 其他 `/manip/*` | 沒有 | 子三自己的網頁用：`/manip/test_cmd`、`/manip/test_result`、`/manip/pose`、`/manip/speed`、`/manip/target`、`/manip/tilt`、`/manip/untilt`（不是給總主控的介面） |

相同的部分：Action 名稱、goal 欄位、arm 0／1／2、stage 0～6 七個階段、MAN-E-001～008 意義、IDLE／BUSY／ERROR／ESTOP、預設逾時 30 s。

**2026-12-08 Q2 測試**：步驟、結果已複製到 `docs/test-q2-steps-20261208.md`、`docs/test-q2-results-20261208.md`，摘要在 `docs/okr-sp3-quarterly.md`。
新增的測試平台功能：任務紀錄 `~/sp3_task_logs/tasks_YYYYMMDD.csv`／.jsonl；`retries.grasp: 2`；`grasp.arm_offset_cm` 位置校正；
重試看不到藥瓶 → 抬起回 ready 再看；夾持壓力零點防呆；「到門檻後鬆」（`hand.grip_relax`，預設 0）；task_id 改當天流水號。
Q2 新發現的失效（FMEA 要補）：抓空後重試被手臂擋住看不到藥瓶；壓力零點拿到舊讀數；軟瓶 b2 夾太緊（壓感延遲）；遠處物體誤認成藥瓶（−40, 31 附近）。

**2026-11-17～12-07 測試平台的主要進展**（細節在 `nstc/CLAUDE.md`；**文件不寫，只供季報 Q2、FMEA 參考**）：
- 手臂：stand／ready 兩種姿勢（11-19 開會決定），ready 用錄好的路線兩手同走；避障場景（桌子、後方小桌、其他藥瓶）；
  可及範圍實測表；下垂補償 0.14×(前−14.5)；手腕往下 40° 夾取、放下回正 20°。
- 視覺：頭部馬達刻度動態外參（head_tf），藥罐位置誤差中位數約 2～5 mm（固定外參時 10～19 cm）；.11 實測待做。
- 手：壓力回饋夾取（每指門檻、壓力零點）。
- 任務管理：11-19 實機手臂取放 b1～b4 4/4 成功（視覺、手用模擬）；SP3Task 網頁暫代總主控。
- Q2 實際失效（季報要寫、FMEA 要補）：MoveIt 規劃路線不做碰撞檢查 → 拇指撞桌；場景沒同步進 MoveIt；下垂補償過頭；
  控制器 spawner 啟動競爭；馬達過載保護洩力；driver 指令佇列延遲 ~270 ms（12-07 改 depth 1）。

## 換成新版本

整個資料夾直接替換即可：
```bash
rm -rf code/nstc && rsync -a --exclude build --exclude install --exclude log --exclude .git --exclude __pycache__ ~/nstc/ code/nstc/
```
換完若測試平台事實有變（硬體型號、版本、上表的差異），請 Claude 比對並更新 CLAUDE.md §6 與相關文件。

**本資料夾除了這份 README 都不進 git**（工具包是公開 repo；linkerhand-ros2-sdk 的 `setting.yaml` 含 sudo 密碼）。clone 工具包後要查測試平台事實，照上面的方式自己複製進來。密碼不要寫進任何文件。
