param([string]$spec)
Add-Type -AssemblyName System.Drawing
$files=Get-ChildItem materials/*.pdf | Sort-Object @{Expression={if($_.Name -match '^L(\d+)'){[int]$Matches[1]}else{15}}},Name
$rows=$spec.Split(' ')
$b=[Drawing.Bitmap]::new(1320,([int][math]::Ceiling($rows.Count/3)*268))
$g=[Drawing.Graphics]::FromImage($b)
$j=0
foreach($r in $rows){
$i,$p=$r.Split('.')
if($i -eq 10){$i=11}elseif($i -eq 11){$i=10};$a=[Drawing.Image]::FromFile("$pwd\原頁\$($files[([int]$i-1)].BaseName)-$p.jpg")
$x=$j%3*440;$y=[math]::Floor($j/3)*268
$g.DrawImage($a,[int]$x,[int]$y,440,248)
$g.DrawString($r,[Drawing.Font]::new('Arial',11),[Drawing.Brushes]::White,$x,($y+248))
$a.Dispose();$j++
}
$b.Save("$pwd\.review\check.jpg",[Drawing.Imaging.ImageFormat]::Jpeg);$g.Dispose();$b.Dispose()
