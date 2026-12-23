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
$glow.CenterColor = [System.Drawing.Color]::FromArgb(70, 34, 197, 176)
$glow.SurroundColors = @([System.Drawing.Color]::FromArgb(0, 34, 197, 176))
$g.FillPath($glow, $glowPath)

# geometric gold arches on the right edge (subtle, decorative)
$pen = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(30, 232, 201, 135), 2)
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
    $iconSize = 260
    $iconX = 96
    $iconY = ($height - $iconSize) / 2

    # rounded clip
    $radius = 56
    $clip = New-Object System.Drawing.Drawing2D.GraphicsPath
    $clip.AddArc($iconX, $iconY, $radius * 2, $radius * 2, 180, 90)
    $clip.AddArc($iconX + $iconSize - $radius * 2, $iconY, $radius * 2, $radius * 2, 270, 90)
    $clip.AddArc($iconX + $iconSize - $radius * 2, $iconY + $iconSize - $radius * 2, $radius * 2, $radius * 2, 0, 90)
    $clip.AddArc($iconX, $iconY + $iconSize - $radius * 2, $radius * 2, $radius * 2, 90, 90)
    $clip.CloseFigure()

    # soft shadow
    $shadow = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(60, 0, 0, 0))
    $g.FillPath($shadow, $clip)
    $shadow.Dispose()

    $state = $g.Save()
    $g.SetClip($clip)
    $g.DrawImage($icon, $iconX, $iconY, $iconSize, $iconSize)
    $g.Restore($state)
    $clip.Dispose()
    $icon.Dispose()
}

# --------------------------------------------------------------------- text
$textX = 428
$titleFont = New-Object System.Drawing.Font('Segoe UI', 56, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
$tagFont = New-Object System.Drawing.Font('Segoe UI', 26, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$featureFont = New-Object System.Drawing.Font('Segoe UI', 21, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$chipFont = New-Object System.Drawing.Font('Segoe UI', 16, [System.Drawing.FontStyle]::Bold, [System.Drawing.GraphicsUnit]::Pixel)
$footFont = New-Object System.Drawing.Font('Segoe UI', 17, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)

$white = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 245, 250, 248))
$muted = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 168, 208, 198))
$gold = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 232, 201, 135))
$foot = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 110, 167, 156))

$g.DrawString('Nur Al-Quran Studio', $titleFont, $white, $textX, 152)
$g.FillRectangle($gold, $textX + 4, 232, 96, 5)
$g.DrawString('Offline-first Quran study suite', $tagFont, $gold, $textX + 2, 258)
$g.DrawString('604-page Tajweed Mushaf  |  30 Tafsirs  |  25 Translations', $featureFont, $muted, $textX + 2, 308)
$g.DrawString('Hifz SRS  |  Personal Tafsir  |  Games  |  Peer-to-peer sync', $featureFont, $muted, $textX + 2, 342)

# chips
$chips = @('100% OFFLINE', 'ANDROID APK', 'WINDOWS EXE', 'NO ACCOUNT')
$chipX = $textX + 2
$chipY = 404
foreach ($label in $chips) {
    $size = $g.MeasureString($label, $chipFont)
    $chipWidth = [int]$size.Width + 34
    $chipHeight = 38
    $chipRect = New-Object System.Drawing.Drawing2D.GraphicsPath
    $r = 19
    $chipRect.AddArc($chipX, $chipY, $r * 2, $chipHeight, 90, 180)
    $chipRect.AddArc($chipX + $chipWidth - $r * 2, $chipY, $r * 2, $chipHeight, 270, 180)
    $chipRect.CloseFigure()
    $chipFill = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(38, 127, 227, 213))
    $chipBorder = New-Object System.Drawing.Pen([System.Drawing.Color]::FromArgb(120, 47, 143, 130), 1.4)
    $g.FillPath($chipFill, $chipRect)
    $g.DrawPath($chipBorder, $chipRect)
    $g.DrawString($label, $chipFont, $muted, $chipX + 17, $chipY + 10)
    $chipFill.Dispose()
    $chipBorder.Dispose()
    $chipRect.Dispose()
    $chipX += $chipWidth + 12
}

$g.DrawString('yasinullah.github.io/Al-Furqan-Studio', $footFont, $foot, $textX + 2, 496)

$titleFont.Dispose(); $tagFont.Dispose(); $featureFont.Dispose(); $chipFont.Dispose(); $footFont.Dispose()
$white.Dispose(); $muted.Dispose(); $gold.Dispose(); $foot.Dispose()
$glow.Dispose(); $glowPath.Dispose(); $bg.Dispose()
$g.Dispose()

$bmp.Save($outFile, [System.Drawing.Imaging.ImageFormat]::Png)
$bmp.Dispose()

Write-Output "Wrote $outFile"
