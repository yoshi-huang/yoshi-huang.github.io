from pathlib import Path
base=Path(__file__).parent
for name in ('layout','ink','link','network','tcp','app'):
    src=base/(name+'.py')
    exec(compile(src.read_text('utf8'),str(src),'exec'))
gap=5
footH=140
left1().draw(M,bottom=H-M-footH-gap)
right1().draw(M+C+G,bottom=H-M-footH-gap)
foot(M,H-M-footH,W-2*M,footH)
cv.showPage()
page(left2(),right2())
cv.save()
print('Min',min(mins))
finish()
