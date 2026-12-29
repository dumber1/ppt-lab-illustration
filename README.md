# ppt-lab-illustration

用 PowerPoint 原生形状画实验室仪器伪 3D 示意图的 AI Skill：粉末堆、预混桶、V 型混料机、冷压机、马弗炉、试样等部件都是参数化函数，拼出来的流程图是**逐个形状可编辑**的 `.pptx`，不是一张贴死的图片。

> An AI skill that draws laboratory instrument pseudo-3D illustrations (process flows, apparatus schematics) as native editable PowerPoint files, built from python-pptx shapes with gradient fills.

## 效果示例

[圆润版马弗炉](examples/equipment-redraw/muffle-furnace/README.md)是 [equipment-redraw](modules/equipment-redraw.md) 的默认示例，提供原照、PowerPoint 导出预览和逐部件可编辑的 PPT。[开盖设备案例](examples/equipment-redraw/open-lid/README.md)与马弗炉均可从各自的形状数据复跑生成 PPT 和 PNG，无需 LibreOffice。第三个案例是[带圆柱罐体和管线的台式反应器](examples/equipment-redraw/benchtop-reactor/README.md)，包含[取色、比例网格和轮廓对照](references/photo-analysis.md)。

![圆润版马弗炉预览](examples/equipment-redraw/muffle-furnace/preview.png)

[Cu–石墨制备流程](examples/cu-graphite.md)提供可复现的 PNG 预览。球磨罐和 SPS 模具均有[原生可编辑部件](references/drawing-references.md#native-powerpoint-assets)。

## 它是怎么工作的

- `SKILL.md` 是给 AI 助手读的入口说明：什么时候用、输入输出、工作流程（拆解仪器 → 选部件 → 拼装 → 渲染预览 → 看图自检 → 交付 PPTX + PNG）。
- `scripts/components.py` 是部件库：每个仪器一个函数 `component(slide, x, y, w, h, ...)`，坐标单位英寸。
- `scripts/style.py` 是配色、字体和渐变/阴影/虚线的 DrawingML 工具函数（python-pptx 没有渐变 API，这里手写 XML 实现）。
- 伪 3D 靠三招：圆柱体横向渐变（左浅右深）、顶面浅色椭圆高光、仪器脚下的地面投影。

## 快速开始

```bash
pip install -r requirements.txt
python examples/example_process_flow.py   # 生成 examples/process_flow.pptx 和 PNG 预览
python tests/test_components.py           # 冒烟测试
```

旧版流程图的幻灯片渲染需要 LibreOffice（`soffice`）。照片重绘可直接从形状数据生成 PNG 预览和可编辑 PPT，无需 LibreOffice。

在 AI 助手中把本文件夹作为 Skill 导入，然后直接描述需求即可，例如：

> 请根据我上传的设备照片重绘一张圆润风格的伪 3D 插图。保留拍摄视角、可见部件和连接关系，先提供原照与重绘对比，确认后生成可逐部件编辑的 PPT。

> 请按我提供的实验步骤绘制 Cu–石墨块体制备流程。依次展示称粉、混粉、球磨、SPS 烧结和块体试样，只标注我已确认的工艺参数。

## 目录结构

```
ppt-lab-illustration/
├── SKILL.md                  # AI 入口说明
├── skill.yaml                # Skill 元数据
├── scripts/
│   ├── components.py         # 参数化仪器部件库
│   ├── style.py              # 配色 / 字体 / 渐变阴影工具
│   └── render_preview.py     # PPTX -> PNG 预览（LibreOffice）
├── examples/
│   └── example_process_flow.py
├── references/
│   ├── style-guide.md        # 风格规范与 QA 清单
│   └── component-catalog.md  # 部件目录与规划
└── tests/
    └── test_components.py
```

## 已有部件

粉末堆（Cu/Sn/Si/C/Al/Fe 配色）、圆片试样、预混桶、V 型混料机、冷压机、马弗炉、流程箭头、虚线分组框、文字标注。规划中的部件见 `references/component-catalog.md`。

## License

MIT，见 [LICENSE](LICENSE)。
