# 桌面磁力猫 Magnet Cat

一只会吸附鼠标的透明桌面宠物，Python + tkinter 实现。无边框、透明背景、不拦截鼠标点击。

## 效果

- **主动抓才吸附**：鼠标朝它移动并进入 180px 范围，猫才吸到光标上；平时自由散步，不追光标、不打扰工作
- **狂甩甩飞**：吸附后快速甩动鼠标，猫会沿甩动方向飞出，带摩擦减速与边界反弹
- **透明穿透**：窗口使用 `WS_EX_TRANSPARENT + WS_EX_LAYERED`，宠物区域内的点击/拖拽直接落到下方窗口，不阻塞任何操作
- **吸附半透明**：吸附时自动降到 70% 不透明度，减少视觉遮挡

## 运行

环境要求：Windows + Python 3（安装时勾选 **Add Python to PATH**）+ Pillow

```bash
pip install pillow
```

双击 `run_pet_v2.bat` 即可启动。

## 快捷键

| 快捷键 | 功能 |
|---|---|
| `Ctrl+M` | 开启 / 关闭吸附模式 |
| `Ctrl+Q` | 退出宠物 |

## 参数调优

在 `desktop_pet_v2.py` 顶部常量区调整：

| 常量 | 默认值 | 说明 |
|---|---|---|
| `STICK_RANGE` | 180 | 吸附触发范围（px） |
| `STICK_MOUSE_SPEED` | 250 | 鼠标移动速度阈值，低于此值不触发吸附 |
| `APPROACH_COS` | 0.5 | 鼠标运动方向与"指向猫"的夹角余弦阈值（0.5 ≈ 60°） |
| `APPROACH_TICKS` | 2 | 需连续满足的帧数，防止划过失误吸 |
| `ATTACH_ALPHA` | 0.7 | 吸附时不透明度 |
| `SHAKE_SPEED` | 1200 | 甩飞触发速度 |
| `FLY_SPEED` | 45 | 甩飞初速度 |
| `FLY_FRICTION` | 0.98 | 飞行摩擦衰减 |
| `BOUNCE_LOSS` | 0.85 | 撞边界速度损失 |

## 文件说明

```
desktop_pet_v2.py   主程序
http_imgload.gif    猫猫动画素材
run_pet_v2.bat      启动脚本
README.md           说明文档
```

## 说明

素材仅用于个人娱乐，请勿商用。程序通过轮询 `GetAsyncKeyState` 实现全局快捷键，不与其它软件冲突。
