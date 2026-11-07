$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
$source=Get-Content -Encoding UTF8 -Raw '底稿.html'
$data=[regex]::Match($source,'(?s)id="source">(.*?)</script>').Groups[1].Value | ConvertFrom-Json
$font=[Drawing.Font]::new('Arial',10)
foreach($k in 1..15){
  $pages=@($data.pages | Where-Object {$_.m -eq "m$k"})
  $cols=6
  $width=248
  $height=140
  $b=[Drawing.Bitmap]::new(($width*$cols),([int][Math]::Ceiling($pages.Count/$cols)*($height+17)))
  $g=[Drawing.Graphics]::FromImage($b)
  $g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $g.Clear([Drawing.Color]::FromArgb(20,42,61))
  foreach($page in $pages){
   $img=[Drawing.Image]::FromFile((Resolve-Path -LiteralPath $page.img).Path)
   $i=$page.p-1
   $x=($i%$cols)*$width
   $y=[int][Math]::Floor($i/$cols)*($height+17)
   $g.DrawImage($img,$x,$y,($width-2),$height)
   $g.DrawString("$($page.p)",$font,[Drawing.Brushes]::White,$x,($y+$height))
   $img.Dispose()
  }
  $b.Save("$pwd\.review\labs\pages$k.png",[Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose();$b.Dispose()
}
$font.Dispose()
