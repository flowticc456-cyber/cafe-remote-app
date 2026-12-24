import subprocess,re,time,sys
def sh(*a): return subprocess.run(['adb','shell',*a],capture_output=True,text=True).stdout
n=[0]
def shot(name):
    n[0]+=1; open(f'shots/{n[0]:02d}_{name}.png','wb').write(subprocess.run(['adb','exec-out','screencap','-p'],capture_output=True).stdout)
def nodes():
    for _ in range(4):
        sh('uiautomator','dump','/sdcard/u.xml'); x=sh('cat','/sdcard/u.xml')
        if '<node' in x: break
        time.sleep(1)
    return [(m[1] or m[2],[int(v) for v in re.findall(r'\d+',m[3])]) for m in re.finditer(r'<node[^>]*?text="([^"]*)"[^>]*?content-desc="([^"]*)"[^>]*?bounds="([^"]*)"',x)]
def tap(t,last=False):
    hit=[b for a,b in nodes() if a==t]
    if not hit: print('못 찾음:',t,[a for a,_ in nodes() if a][:40]); return False
    b=hit[-1 if last else 0]; sh('input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2)); time.sleep(1.5); return True
def up(): sh('input','swipe','500','1700','500','500','400'); time.sleep(1.2)
sh('am','start','-n','kr.cafewrite.remote/.MainActivity'); time.sleep(5); shot('login')
tap('로그인'); shot('login_empty')
f=[b for a,b in nodes() if a.startswith('이름 (')]
if f: sh('input','tap',str((f[0][0]+f[0][2])//2),str((f[0][1]+f[0][3])//2)); time.sleep(1); sh('input','text','nobody'); sh('input','keyevent','66'); sh('input','text','wrongpass99'); sh('input','keyevent','111'); time.sleep(1); tap('로그인'); time.sleep(6); shot('login_wrong')
tap('예시 화면 둘러보기'); time.sleep(3); shot('main'); tap('일시정지'); shot('waiting'); time.sleep(9); shot('held'); up(); shot('main2'); up(); shot('log')
for _ in range(3): sh('input','swipe','500','500','500','1700','300'); time.sleep(.6)
tap('서버 설정'); time.sleep(2); shot('set1')
for i in range(5): up(); shot(f'set{i+2}')
tap('매물 추가'); time.sleep(1); shot('home'); sh('input','keyevent','4'); time.sleep(1); sh('input','keyevent','4'); time.sleep(1); shot('back')
sh('cmd','uimode','night','yes'); time.sleep(3); shot('dark')
print('앱 오류:',subprocess.run(['adb','logcat','-d','-b','crash'],capture_output=True,text=True).stdout[-3000:] or '없음')
