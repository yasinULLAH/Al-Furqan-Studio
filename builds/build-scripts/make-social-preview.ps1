# Builds the 1280x640 GitHub social preview / Open Graph image.
# Reproducible: run from the repo root with
#   powershell -ExecutionPolicy Bypass -File builds/build-scripts/make-social-preview.ps1
Add-Type -AssemblyName System.Drawing

$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
if (-not (Test-Path (Join-Path $root 'index.html'))) {
    $root = (Get-Location).Path
}

$outDir = Join-Path $root 'docs/media'
New-Item -ItemType Directory -Force $outDir | Out-Null
$outFile = Join-Path $outDir 'social-preview.png'
$iconPath = Join-Path $root 'icon-512.png'

$width = 1280
$height = 640
$bmp = New-Object System.Drawing.Bitmap($width, $height)
$g = [System.Drawing.Graphics]::FromImage($bmp)
$g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
$g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality

# ---------------------------------------------------------------- background
$rect = New-Object System.Drawing.Rectangle(0, 0, $width, $height)
$bg = New-Object System.Drawing.Drawing2D.LinearGradientBrush(
    $rect,
    [System.Drawing.Color]::FromArgb(255, 5, 28, 24),
    [System.Drawing.Color]::FromArgb(255, 17, 84, 75),
    [System.Drawing.Drawing2D.LinearGradientMode]::ForwardDiagonal)
$g.FillRectangle($bg, $rect)

# soft radial glow behind the icon
$glowPath = New-Object System.Drawing.Drawing2D.GraphicsPath
$glowPath.AddEllipse(10, 90, 520, 520)
$glow = New-Object System.Drawing.Drawing2D.PathGradientBrush($glowPath)
$glow.CenterColor = [System.Drawing.Color]::FromArgb(72, 34, 197, 176)
$glow.SurroundColors = @([System.Drawing.Color]::FromArgb(0, 34, 197, 176))
$g.FillPath($glow, $glowPath)

# subtle geometric gold arches on the right edge
$pen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(28, 232, 201, 135), 2)
for ($i = 0; $i -lt 5; $i++) {
    [double]$archWidth = 200 + ($i * 96)
    [double]$centerX = 1290
    [double]$top = 210 + ($i * 30)
    [double]$archHeight = $archWidth * 1.25
    $archRect = [System.Drawing.RectangleF]::new(
        [float]($centerX - ($archWidth / 2.0)),
        [float]$top,
        [float]$archWidth,
        [float]$archHeight)
    $g.DrawArc($pen, $archRect, 180, 180)
    $leftX = [float]($centerX - ($archWidth / 2.0))
    $rightX = [float]($centerX + ($archWidth / 2.0))
    $legTop = [float]($top + ($archHeight / 2.0))
    $g.DrawLine($pen, $leftX, $legTop, $leftX, [float]$height)
    $g.DrawLine($pen, $rightX, $legTop, $rightX, [float]$height)
}
$pen.Dispose()

# thin accent lines bottom-left
$lineBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(50, 232, 201, 135))
$g.FillRectangle($lineBrush, 0, $height - 6, 260, 2)
$g.FillRectangle($lineBrush, 0, $height - 14, 160, 2)
$lineBrush.Dispose()

# --------------------------------------------------------------------- icon
if (Test-Path $iconPath) {
    $icon = [System.Drawing.Image]::FromFile($iconPath)
    $iconSize = 264
    $iconX = 92
    $iconY = ($height - $iconSize) / 2

    # rounded clip
    $radius = 56
    $clip = New-Object System.Drawing.Drawing2D.GraphicsPath
    $clip.AddArc($iconX, $iconY, $radius * 2, $radius * 2, 180, 90)
    $clip.AddArc($iconX + $iconSize - $radius * 2, $iconY, $radius * 2, $radius * 2, 270, 90)
    $clip.AddArc($iconX + $iconSize - $radius * 2, $iconY + $iconSize - $radius * 2, $radius * 2, $radius * 2, 0, 90)
    $clip.AddArc($iconX, $iconY + $iconSize - $radius * 2, $radius * 2, $radius * 2, 90, 90)
    $clip.CloseFigure()

    # soft offset shadow
    $shadow = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(70, 0, 0, 0))
    $shadowState = $g.Save()
    $g.TranslateTransform(0, 10)
    $g.FillPath($shadow, $clip)
    $g.Restore($shadowState)
    $shadow.Dispose()

    $state = $g.Save()
    $g.SetClip($clip)
    $g.DrawImage($icon, $iconX, $iconY, $iconSize, $iconSize)
    $g.Restore($state)

    # subtle gold rim around the icon
    $rimPen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(150, 232, 201, 135), 2.5)
    $g.DrawPath($rimPen, $clip)
    $rimPen.Dispose()
    $clip.Dispose()
    $icon.Dispose()
}

# --------------------------------------------------------------------- text
$textX = 424
$overlineFont = New-Object System.Drawing.Font('Segoe UI', 15, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
$titleFont = New-Object System.Drawing.Font('Segoe UI', 58, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
$tagFont = New-Object System.Drawing.Font('Segoe UI', 25, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$featureFont = New-Object System.Drawing.Font('Segoe UI', 19, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$chipFont = New-Object System.Drawing.Font('Segoe UI', 15, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
$footFont = New-Object System.Drawing.Font('Segoe UI', 17, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$arabicFont = New-Object System.Drawing.Font('Segoe UI', 26, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)

$white = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 245, 250, 248))
$muted = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 176, 216, 206))
$gold = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 232, 201, 135))
$foot = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 118, 174, 163))
$arabicBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(120, 232, 201, 135))

# small overline label
$overline = 'AL-FURQAN STUDIO  ·  OFFLINE-FIRST  ·  v1.0.40'
$g.DrawString($overline, $overlineFont, $gold, $textX + 2, 108)

$g.DrawString('Nur Al-Quran Studio', $titleFont, $white, $textX, 138)
$g.FillRectangle($gold, $textX + 4, 220, 104, 5)
$g.DrawString('Offline-first Quran study suite', $tagFont, $gold, $textX + 2, 246)
$g.DrawString('604-Page Tajweed Mushaf  |  30 Tafsirs  |  25 Translations', $featureFont, $muted, $textX + 2, 296)
$g.DrawString('40-Language Word-by-Word  |  Hifz SRS  |  81 Duas  |  Digital Tasbih', $featureFont, $muted, $textX + 2, 326)
$g.DrawString('Personal Tafsir  ·  Root Analyzer  ·  Khatam Planner  ·  Games  ·  P2P Sync', $featureFont, $muted, $textX + 2, 356)

# chips
$chips = @('100% OFFLINE', 'ANDROID APK', 'WINDOWS EXE', 'PWA', 'NO ACCOUNT')
$chipX = $textX + 2
$chipY = 412
foreach ($label in $chips) {
    $size = $g.MeasureString($label, $chipFont)
    $chipWidth = [int]$size.Width + 30
    $chipHeight = 36
    $chipRect = New-Object System.Drawing.Drawing2D.GraphicsPath
    $r = 18
    $chipRect.AddArc($chipX, $chipY, $r * 2, $chipHeight, 90, 180)
    $chipRect.AddArc($chipX + $chipWidth - $r * 2, $chipY, $r * 2, $chipHeight, 270, 180)
    $chipRect.CloseFigure()
    $chipFill = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(40, 127, 227, 213))
    $chipBorder = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(125, 47, 143, 130), 1.4)
    $g.FillPath($chipFill, $chipRect)
    $g.DrawPath($chipBorder, $chipRect)
    $g.DrawString($label, $chipFont, $muted, $chipX + 15, $chipY + 9)
    $chipFill.Dispose()
    $chipBorder.Dispose()
    $chipRect.Dispose()
    $chipX += $chipWidth + 10
}

$g.DrawString('yasinullah.github.io/Al-Furqan-Studio  ·  MIT License', $footFont, $foot, $textX + 2, 494)

# subtle Arabic ayah (bottom-right)
$arabicFormat = New-Object System.Drawing.StringFormat
$arabicFormat.Alignment = [System.Drawing.StringAlignment]::Far
$arabicFormat.FormatFlags = [System.Drawing.StringFormatFlags]::DirectionRightToLeft
$arabicRect = [System.Drawing.RectangleF]::new([float]($width - 500), [float]552, [float]470, [float]52)
$g.DrawString('وَرَتِّلِ الْقُرْآنَ تَرْتِيلًا', $arabicFont, $arabicBrush, $arabicRect, $arabicFormat)

$overlineFont.Dispose(); $titleFont.Dispose(); $tagFont.Dispose(); $featureFont.Dispose(); $chipFont.Dispose(); $footFont.Dispose(); $arabicFont.Dispose()
$white.Dispose(); $muted.Dispose(); $gold.Dispose(); $foot.Dispose(); $arabicBrush.Dispose()
$arabicFormat.Dispose()
$glow.Dispose(); $glowPath.Dispose(); $bg.Dispose()
$g.Dispose()

$bmp.Save($outFile, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()

Write-Output "Wrote $outFile"
