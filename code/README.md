# code/ — 測試平台程式（參考用）

這裡的程式是子三目前**測試功能**用的，部分借自其他專案，**正式系統不會長這樣**。
build.py 不會用到這裡；它只供查測試平台的事實（型號、關節名稱、控制頻率等）。
寫進文件前一律確認屬於規劃架構（見 CLAUDE.md §1、§6）。

| 資料夾 | 來源 | 內容 |
|---|---|---|
| `ros2_adult/` | `~/ros2_adult`（GitHub tkuiclabwhite/ros2_adult） | 測試平台的 ROS2 系統：ZED、Linker Hand、Dynamixel 驅動、影像處理 |
| `arm_ws/` | Orin `~/arm_ws` 的副本（本機 `~/arm_isaac_ws`） | 雙七軸手臂 URDF、MoveIt 設定、`arm7_isaac`（接 Isaac Sim） |
| `isaac_arm7/` | `~/isaac_projects/arm7` | Isaac Lab 端腳本（URDF 轉 USD、物理驗證） |

已排除 build／install／log／.git／__pycache__。

**本資料夾除了這份 README 都不進 git**（工具包是公開 repo，`code/ros2_adult` 有明文密碼）。clone 工具包後要查測試平台事實，照下面的方式自己複製進來；現在的測試平台程式在 nstc（GitHub tkuiclabwhite/nstc），ros2_adult、arm_ws 已併入 nstc。

## 換成新版本

整個資料夾直接替換即可，例如：
```bash
rm -rf code/ros2_adult && rsync -a --exclude build --exclude install --exclude log --exclude .git ~/ros2_adult/ code/ros2_adult/
```
換完若測試平台事實有變（硬體型號、版本），請 Claude 比對並更新 CLAUDE.md §6 與相關文件。

`ros2_adult/hotspot.sh` 內有明文密碼——不要寫進任何文件。
