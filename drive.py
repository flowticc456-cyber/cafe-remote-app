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
    for _ in range(3):
        w=[b for a,b in nodes() if a=='Wait']
        if not w: break
        sh('input','tap',str((w[0][0]+w[0][2])//2),str((w[0][1]+w[0][3])//2)); time.sleep(3)
    hit=[b for a,b in nodes() if a==t]
    if not hit: print('못 찾음:',t,[a for a,_ in nodes() if a][:40]); return False
    b=hit[-1 if last else 0]; sh('input','tap',str((b[0]+b[2])//2),str((b[1]+b[3])//2)); time.sleep(1.5); return True
def up(): sh('input','swipe','500','1700','500','500','400'); time.sleep(1.2)
time.sleep(25); sh('settings','put','global','hide_error_dialogs','1')
if any(a=='Wait' for a,_ in nodes()): tap('Wait')
subprocess.run(['adb','uninstall','kr.cafewrite.remote']); subprocess.run(['adb','install','old.apk'])
ver=lambda:(re.findall(r'versionName=(\S+)',sh('dumpsys','package','kr.cafewrite.remote')) or ['?'])[0]
print('처음 버전',ver()); sh('appops','set','kr.cafewrite.remote','REQUEST_INSTALL_PACKAGES','allow')
sh('am','start','-n','kr.cafewrite.remote/.MainActivity'); time.sleep(14)
tap('업데이트') or tap('UPDATE'); time.sleep(8); tap('Update') if any(x=='Update' for x,_ in nodes()) else 0; time.sleep(12); print('업데이트 뒤 버전',ver())
def key(k,t=1): sh('input','keyevent',str(k)); time.sleep(t)
def back(): key(4)
sh('am','start','-n','kr.cafewrite.remote/.MainActivity'); time.sleep(6)
tap('예시 화면 둘러보기'); time.sleep(2); shot('home')
tap('1호기'); shot('server'); tap('멈추기'); shot('halt'); back(); shot('halt_cancel'); tap('멈추기'); tap('일시정지 (나중에 멈춘 자리부터)'); time.sleep(13); shot('held'); tap('기록'); shot('log'); up(); shot('log2'); tap('현황'); tap('이어서 시작'); time.sleep(2); shot('run'); back()
tap('2호기'); shot('server2'); tap('기록'); shot('log_bad'); back(); tap('내 정보'); shot('me'); tap('모든 서버 일시정지'); shot('me_ask'); back(); tap('서버')
sh('cmd','uimode','night','yes'); time.sleep(4); shot('dark_home'); tap('1호기'); shot('dark_server'); tap('기록'); shot('dark_log'); back()
sh('cmd','uimode','night','no'); sh('settings','put','system','font_scale','1.3'); time.sleep(4); shot('big_home'); tap('1호기'); shot('big_server')
x=subprocess.run(['adb','logcat','-d','-b','crash'],capture_output=True,text=True).stdout
print('앱 오류:',x[:3000] if 'cafewrite' in x else '없음')
# 17b
