# 开盖设备重绘案例

这是一台带上翻防护盖、工作腔和四个可见罐位的设备。照片未确认具体型号和传动结构。

| 原照 | 已审阅的 PowerPoint 导出图 |
| --- | --- |
| ![原照](original.png) | ![PowerPoint 导出图](approved-powerpoint.png) |

## 分析记录

| 项目 | 取舍 |
| --- | --- |
| 视角和轮廓 | 左前上方斜视，能看到左侧外壳、倾斜工作腔和转盘前缘。在 800 × 800 原照上，设备轮廓约为 x=140–655、y=33–770，宽高比约 0.70。保留原投影。 |
| 锚点 | 保留翻盖弧线、左低右高的双铰链位置、圆形底座在照片中的椭圆投影，以及前后罐组的遮挡。 |
| 色彩 | 浅冷灰蓝表现外壳和工作腔，低对比分面表现转盘，淡黄色用于罐盖。该色板是插图用色。 |
| 保真度 | 采用可辨认级。保留四个可见罐位及其夹具、双铰链、转盘与各区域散热槽。简化紧固件、金属反光和散热槽形态。背后的传动、型号及参数没有补画。 |
| 分组 | 翻盖、机座、转盘和四套罐及夹具为七个顶级设备组。每套罐与夹具还可在组内分别展开编辑。 |

## 复跑

从仓库根目录运行。依赖与项目相同，首次使用可执行 `pip install -r requirements.txt`。

```bash
python scripts/render_equipment_redraw.py examples/equipment-redraw/open-lid/scene.json --out-dir build/open-lid
```

命令生成 `scene.pptx` 和 `scene.png`。PNG 用同一份几何数据直接绘制，无需 LibreOffice 或 PowerPoint。上表右图是已审阅版从 PowerPoint 实际导出的效果，可用作视觉基准。两种渲染在抗锯齿和笔画边缘上可能略有差异。

[场景数据](scene.json)的坐标以画布左上角为原点，单位是像素。数组按从后到前绘制。带 `children` 的节点是组，叶子节点是椭圆或以 `M/L/C/Z` 描述的单轮廓自由形。每个曲线段使用两个控制点和一个终点。PPT 中的椭圆和贝塞尔路径均保留为原生对象。

验证命令：

```bash
python -m unittest discover -s tests -p test_equipment_redraw.py
```
