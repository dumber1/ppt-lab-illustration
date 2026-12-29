# Cu–graphite preparation preview

Weigh powders → mix powders → ball mill → SPS sinter → bulk material.

![Cu–graphite preparation preview](cu-graphite-preview.png)

On Windows with PowerShell 7, run from the repository root:

```powershell
pwsh -File examples/render_cu_graphite.ps1 -OutputPath ./cu-graphite-preview.png
```

The script draws the preview with System.Drawing from the
[scene](cu-graphite.scene.json) and packaged asset previews. It uses Microsoft
YaHei for Chinese labels. It needs neither the desktop source deck nor a
running PowerPoint instance. The PNG previews serve layout review; the
[asset guide](../references/drawing-references.md#native-powerpoint-assets)
links the original editable pieces for the approved native build.

This example reproduces the approved five-stage layout. The end block is
schematic, and no unconfirmed process conditions are shown. The source
ball-mill preview includes a cyan feedstock color; the example renderer maps
that color to graphite. This command generates a PNG preview only.
