# 台式反应器重绘

| 参考照 | 85 mm 单栏导出图 |
| --- | --- |
| ![台式反应器原照](original.jpg) | ![可编辑重绘导出](preview.png) |

照片来源为 CC1984USA 的 [LabBioreactor.jpg](https://commons.wikimedia.org/wiki/File:LabBioreactor.jpg)，
许可为 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。仓库收录 Commons 的
500 × 667 缩放图，设备沿用该图的像素坐标，右侧增加了标注空间。

| 项目 | 取舍 |
| --- | --- |
| 范围 | 设备约占 x=64–470、y=154–583，宽高比约 0.95。保留左侧罐体、红色外套、竖直驱动、右侧控制模块、台面托盘和主要可见软管。 |
| 管线 | 复现照片中可见的走向、相对位置和前后遮挡。没有给管路标注功能、流向或遮住的连接。 |
| 配色 | 取色工具以控制器侧面、上层面板和红套作为采样区。插图将阴影处提亮，保持相邻面低对比。 |
| 省略 | 架上的瓶子、背景显示器、远端线缆、品牌标识和小字。 |
| 结构 | 罐体和驱动使用共用圆柱原语；软管使用可编辑的贝塞尔线；外壳、托盘及夹持结构按照片自定义轮廓。 |

从仓库根目录运行：

```bash
python examples/equipment-redraw/benchtop-reactor/build.py
python scripts/sample_equipment_palette.py examples/equipment-redraw/benchtop-reactor/original.jpg --regions examples/equipment-redraw/benchtop-reactor/regions.json --out build/benchtop-reactor/palette.json
python scripts/inspect_equipment_photo.py measure examples/equipment-redraw/benchtop-reactor/original.jpg --regions examples/equipment-redraw/benchtop-reactor/regions.json --out-dir build/benchtop-reactor
python scripts/inspect_equipment_photo.py compare examples/equipment-redraw/benchtop-reactor/original.jpg build/benchtop-reactor/subject.png --source-mask examples/equipment-redraw/benchtop-reactor/reference-mask.png --threshold 16 --out-dir build/benchtop-reactor
```

生成可编辑 PPT、PNG、场景 JSON、配色、比例网格、并排对照和轮廓叠加。
[区域标注](regions.json)和[参考蒙版](reference-mask.png)均按原照手标，便于复跑审阅。
蒙版包含选定设备的主要外轮廓和软管。`subject.png` 仅供设备轮廓对照，沿用原照画布且省去标注；交付图为含完整信息层的 `scene.pptx` 和 `scene.png`。

## 去 AI 味自检

| 命中项 | 整改 |
| --- | --- |
| 似是而非的屏幕和规整接口 | 将上层模块正面的示意屏改为照片中可见的外接件，按照片的位置和尺度调整侧面接口。以共用引线标注侧接口组，省略无法确认的功能。 |
| 线宽与配色层级不足 | 用外轮廓、内部接缝和引线三个层次区分形体和注释。红色保留给照片中可见的外套与红色管路，未用红色表示未经确认的功能。 |
| 信息层缺失 | 增加驱动外壳、软管、控制器、侧接口、罐体和托盘的英文引线，管线保留照片中的弯曲、遮挡和可追踪的走向。 |

- [x] 信息层完整性。英文图题和部件引线均为可编辑对象，85 mm 单栏 PowerPoint 导出图中已核对可读性与端点。
- [x] 装饰元素清零。清除了无依据的装饰细节，场景中无辅助线、网格或参考线。
