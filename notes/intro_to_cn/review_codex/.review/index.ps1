$ErrorActionPreference='Stop'
$engine=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]::TryCreateFromLanguage([Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime]::new('en-US'))
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$methods=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1}
function Get-AsyncResult($op,$type){
$m=($methods | Where-Object {$_.ToString() -match 'AsTask\[TResult\]\(Windows.Foundation.IAsyncOperation\x601'} | Select-Object -First 1)
$m.MakeGenericMethod($type).Invoke($null,@($op)).GetAwaiter().GetResult()
}
foreach($f in Get-ChildItem materials -Filter "*.pdf"){
$file=Get-AsyncResult ([Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]::GetFileFromPathAsync($f.FullName)) ([Windows.Storage.StorageFile])
$d=Get-AsyncResult ([Windows.Data.Pdf.PdfDocument,Windows.Data.Pdf,ContentType=WindowsRuntime]::LoadFromFileAsync($file)) ([Windows.Data.Pdf.PdfDocument])
"$($f.Name) $($d.PageCount)"
for($i=0;$i -lt [Math]::Min(999,[int]$d.PageCount);$i++){
$p=$d.GetPage($i)
$s=[Windows.Storage.Streams.InMemoryRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime]::new()
$o=[Windows.Data.Pdf.PdfPageRenderOptions,Windows.Data.Pdf,ContentType=WindowsRuntime]::new()
$o.DestinationWidth=510
($methods | Where-Object {$_.ToString() -match "AsTask\(Windows.Foundation.IAsyncAction\)"}).Invoke($null,@($p.RenderToStreamAsync($s,$o))).Wait()
$s.Seek(0)
$base="$pwd\原頁\$($f.BaseName)-$($i+1)"
$stream=[IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($s)
$img=[Drawing.Image]::FromStream($stream)
$img.Save("$base.jpg",[Drawing.Imaging.ImageFormat]::Jpeg)
$img.Dispose()
$s.Seek(0)
$dec=Get-AsyncResult ([Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
$bmp=Get-AsyncResult ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap,Windows.Graphics.Imaging,ContentType=WindowsRuntime])
$res=Get-AsyncResult ($engine.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult,Windows.Foundation,ContentType=WindowsRuntime])
[IO.File]::WriteAllText("$base.txt",$res.Text)
$bmp.Dispose();$s.Dispose();$p.Dispose()
}}
