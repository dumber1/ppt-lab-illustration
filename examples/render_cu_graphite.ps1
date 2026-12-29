param([string]$OutputPath = (Join-Path $PSScriptRoot 'cu-graphite-preview.png'))

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$scene = Get-Content -Raw -Encoding UTF8 (Join-Path $PSScriptRoot 'cu-graphite.scene.json') | ConvertFrom-Json
$repo = Split-Path -Parent $PSScriptRoot
$image = [Drawing.Bitmap]::new(1800, 610)
$g = [Drawing.Graphics]::FromImage($image)
$g.Clear([Drawing.Color]::White)
$g.SmoothingMode = 'AntiAlias'
$g.InterpolationMode = 'HighQualityBicubic'
$g.TextRenderingHint = 'AntiAliasGridFit'

function Color($hex) { [Drawing.ColorTranslator]::FromHtml($hex) }
$ink = [Drawing.SolidBrush]::new((Color '#222A30'))
$muted = [Drawing.SolidBrush]::new((Color '#57636B'))
$copper = [Drawing.SolidBrush]::new((Color '#C17A42'))
$dark = [Drawing.SolidBrush]::new((Color '#35383B'))
$tray = [Drawing.SolidBrush]::new((Color '#E5EAEE'))
$rim = [Drawing.SolidBrush]::new((Color '#A7B2BA'))
$font = [Drawing.Font]::new('Microsoft YaHei', 25, 'Bold', 'Pixel')
$small = [Drawing.Font]::new('Microsoft YaHei', 19, 'Regular', 'Pixel')
$heading = [Drawing.Font]::new('Microsoft YaHei', 32, 'Bold', 'Pixel')
$format = [Drawing.StringFormat]::new()
$format.Alignment = 'Center'
$arrow = [Drawing.Pen]::new((Color '#727E87'), 3)
$cap = [Drawing.Drawing2D.AdjustableArrowCap]::new(4, 5)
$arrow.CustomEndCap = $cap
$edge = [Drawing.Pen]::new((Color '#41474D'), 2)

function Label($text, $x, $y, $face, $brush) {
    $g.DrawString($text, $face, $brush, [Drawing.PointF]::new($x, $y), $format)
}

function Polygon($brush, [int[]]$coordinates) {
    $points = for ($i = 0; $i -lt $coordinates.Count; $i += 2) {
        [Drawing.Point]::new($coordinates[$i], $coordinates[$i + 1])
    }
    $g.FillPolygon($brush, [Drawing.Point[]]$points)
}

function Heap($x, $brush, $label) {
    $g.DrawPolygon($edge, [Drawing.Point[]]@(
        [Drawing.Point]::new($x-47,355), [Drawing.Point]::new($x-25,307),
        [Drawing.Point]::new($x+57,307), [Drawing.Point]::new($x+35,355)
    ))
    $g.FillEllipse($brush, $x-31, 321, 65, 18)
    Polygon $brush @(($x-31),329,$x,293,($x+34),329)
    Label $label $x 365 $small $ink
}

function Asset($name, $center) {
    $path = Join-Path $repo "assets/references/$name.png"
    $bitmap = [Drawing.Bitmap]::FromFile($path)
    try {
        if ($name -eq 'ball-mill-cutaway') {
            # The source uses cyan for another feedstock. Map it to graphite for this example.
            for ($y = [int]($bitmap.Height * 0.56); $y -lt [int]($bitmap.Height * 0.87); $y++) {
                for ($x = [int]($bitmap.Width * 0.26); $x -lt [int]($bitmap.Width * 0.74); $x++) {
                    $pixel = $bitmap.GetPixel($x, $y)
                    if (($pixel.G - $pixel.R) -gt 38 -and ($pixel.B - $pixel.R) -gt 38) {
                        $bitmap.SetPixel($x, $y, [Drawing.Color]::FromArgb(50, 52, 54))
                    }
                }
            }
        }
        # Asset previews use a 540 x 600 frame with 25 pt vertical margins.
        $width = [int]($bitmap.Width * 0.59)
        $height = [int]($bitmap.Height * 0.59)
        $g.DrawImage($bitmap, [Drawing.Rectangle]::new(($center-$width/2), 95, $width, $height))
    } finally {
        $bitmap.Dispose()
    }
}

try {
    Label $scene.title 900 40 $heading $ink
    $centers = @(174, 516, 832, 1210, 1640)
    for ($i = 0; $i -lt $scene.stages.Count; $i++) {
        $stage = $scene.stages[$i]
        $x = $centers[$i]
        switch ($stage.kind) {
            'weigh' {
                Heap 104 $copper 'Cu 粉'
                Heap 241 $dark '石墨粉'
            }
            'mix' {
                $g.FillEllipse($rim, 418, 301, 197, 99)
                $g.FillEllipse($tray, 418, 291, 197, 92)
                for ($particle = 0; $particle -lt 67; $particle++) {
                    $angle = $particle * 2.39996323
                    $radius = [Math]::Sqrt(($particle + 1) / 68)
                    $px = 516 + [Math]::Cos($angle) * 77 * $radius
                    $py = 337 + [Math]::Sin($angle) * 28 * $radius
                    $fill = if ($particle % 3 -eq 0) { $dark } else { $copper }
                    $g.FillEllipse($fill, [single]$px, [single]$py, 8, 6)
                }
            }
            'asset' { Asset $stage.asset $x }
            'block' {
                $top = [Drawing.SolidBrush]::new((Color '#D3925A'))
                $side = [Drawing.SolidBrush]::new((Color '#874824'))
                try {
                    $g.FillRectangle($copper, 1561, 313, 139, 72)
                    Polygon $side @(1700,313,1732,288,1732,360,1700,385)
                    Polygon $top @(1561,313,1593,288,1732,288,1700,313)
                } finally {
                    $top.Dispose()
                    $side.Dispose()
                }
            }
        }
        Label $stage.title $x 475 $font $ink
        Label $stage.caption $x 517 $small $muted
    }
    foreach ($x in @(324, 670, 986, 1408)) {
        $g.DrawLine($arrow, $x, 305, ($x + 61), 305)
    }
    $image.Save($ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputPath), [Drawing.Imaging.ImageFormat]::Png)
} finally {
    foreach ($resource in @($ink,$muted,$copper,$dark,$tray,$rim,$font,$small,$heading,$format,$arrow,$cap,$edge,$g,$image)) {
        $resource.Dispose()
    }
}
