param($pattern='L14*',[int]$count=4)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$methods=[System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1}
function Get-AsyncResult($op,$type){
$m=($methods | Where-Object {$_.ToString() -match 'AsTask\[TResult\]\(Windows.Foundation.IAsyncOperation\x601'} | Select-Object -First 1)
$m.MakeGenericMethod($type).Invoke($null,@($op)).GetAwaiter().GetResult()
}
foreach($f in Get-ChildItem materials -Filter $pattern){
$file=Get-AsyncResult ([Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]::GetFileFromPathAsync($f.FullName)) ([Windows.Storage.StorageFile])
$d=Get-AsyncResult ([Windows.Data.Pdf.PdfDocument,Windows.Data.Pdf,ContentType=WindowsRuntime]::LoadFromFileAsync($file)) ([Windows.Data.Pdf.PdfDocument])
"$($f.Name) $($d.PageCount)"
for($i=0;$i -lt [Math]::Min($count,[int]$d.PageCount);$i++){
$p=$d.GetPage($i)
$s=[Windows.Storage.Streams.InMemoryRandomAccessStream,Windows.Storage.Streams,ContentType=WindowsRuntime]::new()
$o=[Windows.Data.Pdf.PdfPageRenderOptions,Windows.Data.Pdf,ContentType=WindowsRuntime]::new()
$o.DestinationWidth=1650
($methods | Where-Object {$_.ToString() -match "AsTask\(Windows.Foundation.IAsyncAction\)"}).Invoke($null,@($p.RenderToStreamAsync($s,$o))).Wait()
$s.Seek(0)
$out=[IO.File]::Create("$pwd\.review\$($f.BaseName)-$($i+1).png")
[IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($s).CopyTo($out)
$out.Close();$s.Dispose();$p.Dispose()
}
}
