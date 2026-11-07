$edge="${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe"
foreach($id in 'test390','test1280','source1280'){
$name=$id -replace '\d','';$width=$id -replace '\D',''
$profile=Join-Path $env:TEMP ("cncheck-"+[guid]::NewGuid())
$url=[uri]::new("$pwd\.review\$name.html").AbsoluteUri
$argsList=@('--headless=new','--use-mock-keychain','--password-store=basic','--no-first-run','--disable-background-networking','--disable-sync','--disable-gpu',("--user-data-dir="+$profile),("--window-size="+$width+",900"),'--virtual-time-budget=15000','--dump-dom',$url)
Start-Process -FilePath $edge -WindowStyle Hidden -Wait -ArgumentList $argsList -RedirectStandardOutput ".review/$id.out" -RedirectStandardError ".review/$id.err"
$s=[IO.File]::ReadAllText("$pwd\.review\$id.out")
[regex]::Match($s,'<pre id="checkresult">(.+?)</pre>').Groups[1].Value
if((Test-Path -LiteralPath $profile) -and ((Resolve-Path -LiteralPath $profile).Path -eq $profile) -and (Split-Path $profile -Parent) -eq [IO.Path]::GetFullPath($env:TEMP).TrimEnd('\') -and (Split-Path $profile -Leaf) -match '^cncheck-[0-9a-f-]{36}$'){Remove-Item -LiteralPath $profile -Recurse -Force}
}
