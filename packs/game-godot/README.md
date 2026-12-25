# 汴京鳌山 · 场景美术取件单

适合在节庆街巷搭一排檐灯，或让场景中的提水架跟随关卡事件运转。四件灯具可以脱离提水架使用。所有物件都是项目创作模型。源码采用 MIT 许可，模型与资产采用 CC BY 4.0 许可（见仓库根目录 LICENSE 与 RIGHTS.md）。

## 先用一件灯

将 `aoshan/` 中任一灯具 GLB 拖入支持 glTF 2.0 的编辑器。Y 轴向上，1 单位按 1 米使用。悬灯上沿与本地 Y = 0 对齐，座灯底面与 Y = 0 对齐。以悬灯 A 为例，想要垂落约 0.85 米，可将三个轴统一缩至 0.25 倍。可单独替换 Silk 灯绢与 Fittings 构件材质，若只改单个实例，先将材质设为实例独有。

| 文件 | 用途 | 模型原高 | 三角面 |
|---|---|---:|---:|
| Lantern_A.glb | 檐下悬挂 | 3.391 米 | 545 |
| Lantern_B.glb | 檐下悬挂 | 3.871 米 | 524 |
| Lantern_C.glb | 檐下悬挂 | 3.391 米 | 647 |
| Lantern_Stand.glb | 放在台面或地面 | 2.706 米 | 588 |

## 接入一套机关

用 Godot 4.8 导入本目录的 `project.godot` 并运行主场景，可查看循环陈列。接到已有工程时，只复制 `aoshan/` 至其 `res://aoshan/`，保留文件名与路径。根目录中的演示相机、灯光和测试代码可留在原处。

```gdscript
extends Node3D

func _ready() -> void:
    var hoist = preload("res://aoshan/hoist.tscn").instantiate()
    add_child(hoist)
    hoist.pour_started.connect(func(): print("桶沿开始出水"))
    hoist.water_arrived.connect(func(): print("水抵达木柜"))
    hoist.cycle_finished.connect(func(): print("可再次启动"))
    hoist.trigger()
```

- `trigger()` 从头运行一次。连续调用会重启。
- `seek(6.55)` 直接看翻桶，暂停且不触发信号。`resume()` 从这里继续，`reset()` 回到起点并停止。
- 导入模型的动画名为 `Hoist-and-tip_16s`。倾转约自 5.854 秒开始。三个信号分别在第 6.186 秒、第 7.317 秒、第 16 秒。前两个时点取自本作水效函数，供项目自行接入音效和粒子。它们与史书记载的时长无关。
- 由剧情时钟驱动时，先 `trigger()`，再 `set_process(false)`，按正向时间增量调用 `step_seconds(delta)`。再次 `resume()` 会恢复组件自身计时。

## 预算与边界

提水架朝向模型局部 −Z。按起始帧，宽约 8.34 米、进深 8.30 米、高 26.69 米。独立坐标系与整山白模不同。28 个网格节点，22 个材质，去重后 45,559 个三角面，按节点计算 54,527 个。GLB 有 10 条动画通道，其中吊绳旋转恒定。Godot 本次默认导入保留 9 条变化轨道。水位有动画，水柱、溅水、碰撞、导航、分级细节和项目专用灯光需由接入方制作。模型有基础材质，适合中远景试装，近景需重新验材质与性能。

在本目录可执行 `godot --headless --path . --import`，再执行 `godot --headless --path . --script res://test.gd`。通过时末行含 `RESULT PASS`。测试覆盖导入、两份实例、位移、转角、静默定位、跳帧、回调复位、灯具轴心和材质槽。通过仅说明本机 Godot 4.8 的无窗口测试结果，其他引擎与目标机性能未测。

## 出处

孟元老[《东京梦华录》卷六〈元宵〉](https://zh.wikisource.org/zh-hant/東京夢華錄/卷六)提到用辘轳绞水、木柜贮水、逐时放水。桶耳翻转、导槽、灯体形制与材质皆有今人设计。详见随包史料对照表 S02、S07、I01 和 `asset-index.json` 的尺寸与哈希。
