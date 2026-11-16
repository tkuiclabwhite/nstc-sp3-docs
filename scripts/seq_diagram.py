"""Pick-and-place sequence diagram: one spec -> editable .drawio + PNG preview."""
import sys
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

out_drawio, out_png = sys.argv[1], sys.argv[2]

LANES = ["總主控", "任務管理", "藥瓶辨識\n運動規劃", "手部抓取\n順應控制\n硬體抽象層"]
DX, DY, X0, Y0 = 330, 46, 120, 150   # px

# (from, to, label, solid?)  None = blank row
rows = [
    (0, 1, "1  /manip/pick_place  goal", True),
    (1, 0, "2  accepted", False),
    None,
    (1, 0, "3  feedback  stage 0 辨識", False),
    (1, 2, "4  辨識請求", True),
    (2, 1, "5  藥瓶位置、種類", False),
    (1, 0, "6  feedback  stage 1 規劃", False),
    (1, 2, "7  規劃請求", True),
    (2, 3, "8  手臂軌跡", True),
    (1, 0, "9  feedback  stage 2 接近", False),
    (3, 0, "10  /manip/joint_command（持續）", True),
    (0, 3, "11  /joint_states（持續）", False),
    (1, 0, "12  feedback  stage 3 抓取", False),
    (1, 3, "13  抓取指令（手勢、握力）", True),
    (3, 0, "14  /hand/left、/hand/right", True),
    (0, 3, "15  /hand/left/state、/hand/right/state", False),
    (3, 1, "16  抓穩結果", False),
    (1, 0, "17  feedback  stage 4 驗證", False),
    None,
    (1, 0, "18  feedback  stage 5 放置、6 退回", False),
    (1, 0, "19  result  success、duration_s", False),
    None,
    None,
    (1, 3, "停止輸出", True),
    (1, 0, "result  失敗  MAN-E-001", False),
    None,
    None,
    (0, 3, "/estop", True),
    (3, 1, "急停通知（停止所有輸出）", False),
    (1, 0, "/manip/status  ESTOP、MAN-E-008", False),
]
# frames: (first row, last row, title)
frames = [
    (2, 17, "loop  [ 驗證失敗，重試 <（ ）次 ]  回到 3 重新辨識"),
    (23, 24, "alt  [ 逾時：超過 timeout_s（30 s）]"),
    (27, 29, "alt  [ 急停 ]"),
]
notes = "實線：請求／指令　虛線：回應／狀態／feedback　/manip/status 心跳持續發布，圖中省略"

lane_x = [X0 + i * DX for i in range(len(LANES))]
row_y = lambda i: Y0 + i * DY
y_end = row_y(len(rows)) + 20

# ---------------- draw.io ----------------
cells, nid = [], [2]


def new_id():
    nid[0] += 1
    return f"c{nid[0]}"


def vertex(x, y, w, h, label, style):
    cells.append(f'<mxCell id="{new_id()}" value="{escape(label).replace(chr(10), "&lt;br&gt;")}" style="{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')


def edge(x1, y1, x2, y2, label, style):
    cells.append(f'<mxCell id="{new_id()}" value="{escape(label)}" style="{style}" edge="1" parent="1">'
                 f'<mxGeometry relative="1" as="geometry"><mxPoint x="{x1}" y="{y1}" as="sourcePoint"/>'
                 f'<mxPoint x="{x2}" y="{y2}" as="targetPoint"/></mxGeometry></mxCell>')


for x, name in zip(lane_x, LANES):
    vertex(x - 80, 40, 160, 70, name, "rounded=0;whiteSpace=wrap;html=1;fontSize=15;fontStyle=1;")
    edge(x, 110, x, y_end, "", "endArrow=none;dashed=1;html=1;")
for f0, f1, title in frames:
    vertex(X0 - 100, row_y(f0) - 34, lane_x[-1] - X0 + 200, row_y(f1) - row_y(f0) + 52, title,
           "rounded=0;whiteSpace=wrap;html=1;fillColor=none;dashed=1;align=left;verticalAlign=top;spacingLeft=8;fontSize=13;fontStyle=1;")
for i, r in enumerate(rows):
    if r is None:
        continue
    a, b, label, solid = r
    y = row_y(i)
    style = "html=1;endArrow=block;endFill=1;fontSize=13;verticalAlign=bottom;" + ("" if solid else "dashed=1;endArrow=open;endFill=0;")
    edge(lane_x[a], y, lane_x[b], y, label, style)
vertex(X0 - 100, y_end + 10, lane_x[-1] - X0 + 200, 30, notes, "text;html=1;align=left;fontSize=12;")

xml = ('<mxfile><diagram name="SP3 取放時序"><mxGraphModel dx="1200" dy="900" grid="1" gridSize="10" page="0">'
       '<root><mxCell id="0"/><mxCell id="1" parent="0"/>' + "".join(cells) + "</root></mxGraphModel></diagram></mxfile>")
open(out_drawio, "w", encoding="utf8").write(xml)

# ---------------- PNG preview ----------------
import glob

# first CJK font found on this machine (Ubuntu: fonts-noto-cjk)
FONT = next(iter(sorted(glob.glob("/usr/share/fonts/**/NotoSansCJK-Regular.tt*", recursive=True)
                       + glob.glob("/usr/share/fonts/**/*CJK*.tt*", recursive=True))), None)
if FONT is None:
    sys.exit("找不到中文字型，請先安裝：sudo apt install fonts-noto-cjk")
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
W_px, H_px = lane_x[-1] + 220, y_end + 60
fig = plt.figure(figsize=(W_px / 100, H_px / 100), dpi=100)
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W_px)
ax.set_ylim(H_px, 0)
ax.axis("off")
for x, name in zip(lane_x, LANES):
    ax.add_patch(plt.Rectangle((x - 80, 40), 160, 70, fill=False, lw=1.5))
    ax.text(x, 75, name, ha="center", va="center", fontsize=12, weight="bold")
    ax.plot([x, x], [110, y_end], ls=(0, (4, 4)), color="gray", lw=1)
for f0, f1, title in frames:
    ax.add_patch(plt.Rectangle((X0 - 100, row_y(f0) - 34), lane_x[-1] - X0 + 200, row_y(f1) - row_y(f0) + 52,
                               fill=False, ls="--", lw=1.2, color="#1f4e79"))
    ax.text(X0 - 92, row_y(f0) - 30, title, ha="left", va="top", fontsize=10, weight="bold", color="#1f4e79")
for i, r in enumerate(rows):
    if r is None:
        continue
    a, b, label, solid = r
    y = row_y(i)
    ax.annotate("", xy=(lane_x[b], y), xytext=(lane_x[a], y),
                arrowprops=dict(arrowstyle="-|>" if solid else "->", ls="-" if solid else "--", lw=1.3, color="black"))
    ax.text((lane_x[a] + lane_x[b]) / 2, y - 4, label, ha="center", va="bottom", fontsize=10)
ax.text(X0 - 100, y_end + 30, notes, fontsize=10, color="dimgray")
fig.savefig(out_png, facecolor="white")
print("ok", len(rows), "rows")
