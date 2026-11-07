from pathlib import Path
import tempfile,subprocess,re,os
Path('.review/frame.html').write_text('<script>onmessage=e=>{if(typeof e.data=="string"){let p=document.createElement("pre");p.id="checkresult";p.textContent=e.data;document.body.append(p)}}</script><iframe width=390 height=844 src=test.html></iframe>')
for name,w in [('frame',790),('test',1280),('source',1280)]:
 with tempfile.TemporaryDirectory(prefix='cncheck-',ignore_cleanup_errors=True) as d:
  args=[os.environ['ProgramFiles']+r'\Google\Chrome\Application\chrome.exe','--headless=new','--use-mock-keychain','--password-store=basic','--disable-background-networking','--disable-sync','--disable-gpu','--no-first-run','--user-data-dir='+d,'--window-size='+str(w)+',900','--virtual-time-budget=18000','--dump-dom',Path('.review/'+name+'.html').resolve().as_uri()]
  r=subprocess.run(args,capture_output=True,creationflags=subprocess.CREATE_NO_WINDOW,timeout=35)
  s=r.stdout.decode('utf8','replace')
  print(len(s),re.findall('<pre id="checkresult">(.+?)</pre>',s) or (r.stderr[:200],s[-100:]))


