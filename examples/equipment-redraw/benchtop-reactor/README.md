# 台式反应器重绘

| 参考照 | PowerPoint 导出 |
| --- | --- |
| ![台式反应器原照](original.jpg) | ![可编辑重绘导出](preview.png) |

照片来源为 CC1984USA 的 [LabBioreactor.jpg](https://commons.wikimedia.org/wiki/File:LabBioreactor.jpg)，
许可为 [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。仓库收录 Commons 的
500 × 667 缩放图，重绘按该图的像素坐标布局。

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
python scripts/inspect_equipment_photo.py compare examples/equipment-redraw/benchtop-reactor/original.jpg build/benchtop-reactor/scene.png --source-mask examples/equipment-redraw/benchtop-reactor/reference-mask.png --threshold 16 --out-dir build/benchtop-reactor
```

生成可编辑 PPT、PNG、场景 JSON、配色、比例网格、并排对照和轮廓叠加。
[区域标注](regions.json)和[参考蒙版](reference-mask.png)均按原照手标，便于复跑审阅。
蒙版包含选定设备的主要外轮廓和软管，数值重合度适用于这份蒙版。
