# 马弗炉重绘示例

[原照](original.png) · [已审阅的 PPT 导出图](preview.png) · [可编辑 PowerPoint](muffle-furnace.pptx)

| 原照 | 圆润版重绘 |
| --- | --- |
| ![马弗炉原照](original.png) | ![PowerPoint 导出预览](preview.png) |

## 从照片到形状

| 项目 | 取舍 |
| --- | --- |
| 视角与轮廓 | 600 × 600 原图中，设备包围框约为 x=93–559、y=91–532，宽高比约 1.06。沿用斜视角、右侧开门方向和原有层叠关系。 |
| 保留 | 炉体、顶部槽孔、炉膛与内壁槽纹、开门与耐火块、控制面板、三只可见脚轮。 |
| 简化 | 保温层和板边用低对比分面表现。开关、脚轮和锁扣用圆角和椭圆表现。铭牌、小字和反光纹理省略。 |
| 屏幕与参数 | 延续已审阅插图中的 `8888` 段码示意和简化曲线。两者均为可编辑图形或文字，不代表实际读数。 |
| 分组 | 外壳、炉膛、炉门、控制面板和三个脚轮各自成组。地面投影单独编辑。 |

[形状数据](scene.json)保存已审阅 PPT 的轮廓路径、分面色、文字和层叠顺序。
可先查看 `Housing and vents` 的外壳曲线，再查看 `Controller and switches` 如何把
窗框、读数、曲线和面板按钮拆成独立对象。[开盖设备案例](../open-lid/README.md)
使用同一格式描述弧形盖、转盘及圆柱形罐组。

## 复跑

首次使用请先安装项目依赖 `pip install -r requirements.txt`。然后从仓库根目录运行：

```bash
python examples/equipment-redraw/muffle-furnace/build.py
```

输出 `build/muffle-furnace/scene.pptx` 和 `build/muffle-furnace/scene.png`。
PPT 和 PNG 都从同一份形状数据生成。PNG 不需要 Office，预览字体与 PowerPoint 可能略有差异。
