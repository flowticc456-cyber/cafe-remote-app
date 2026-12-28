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
subprocess.run(['adb','uninstall','kr.cafewrite.remote']); subprocess.run(['adb','install','test.apk'])
def key(k,t=1): sh('input','keyevent',str(k)); time.sleep(t)
def back(): key(4)
sh('am','start','-n','kr.cafewrite.remote/.MainActivity'); time.sleep(6)
sh('pm','grant','kr.cafewrite.remote','android.permission.POST_NOTIFICATIONS')
import base64
b=lambda t: base64.b64encode(t.encode()).decode()
def feed(u,*rows):
    r=';'.join(a+'@'+b(m) for a,m in rows)
    subprocess.run(['adb','shell',f"am broadcast -n kr.cafewrite.remote/.TestRx --es u {u} --es r '{r}'"],capture_output=True); time.sleep(3)
def notes():
    x=sh('dumpsys','notification','--noredact'); x=x[:x.find('mArchive')] if 'mArchive' in x else x
    out=[]
    for part in x.split('NotificationRecord(')[1:]:
        if 'pkg=kr.cafewrite.remote' in part[:200]:
            t=re.search(r'android.title=String \((.*?)\)\n',part); y=re.search(r'android.text=String \((.*?)\)\n',part)
            k=(t and t[1],y and y[1])
            if k not in out: out.append(k)
    return out
A=('2026-12-28_18:50','순위 바뀜: 부평 전세 3위, 부평 매매 없음'); P=('2026-12-28_18:51','부평 전세 고를 때 볼 것'); Q=('2026-12-28_18:55','순위 높은 카페 고르는 법')
B=('2026-12-28_19:50','순위: 부평 전세 2위'); C=('2026-12-28_19:50','순위 바뀜: 굴포천역 전세 1위'); D=('2026-12-28_20:50','순위 바뀜: 부평 전세 5위')
feed('u1',A,P); print('1 처음 (0개여야 함)',notes())
feed('u1',A,P,Q,B); print('2 새 줄 (1개)',notes())
feed('u1',A,P,Q,B); print('3 같은 줄 다시 (그대로 1개)',notes())
feed('u1',A,P,B,C); print('4 같은 분에 하나 더 (2개)',notes())
feed('u2'); feed('u2',D); print('5 다른 서버, 처음엔 순위 없음 (3개)',notes())
key(3); sh('cmd','statusbar','expand-notifications'); time.sleep(3); shot('notes')
tap('네이버 순위가 바뀌었어요'); time.sleep(4); print('6 누른 뒤 화면',re.findall(r'(?:mCurrentFocus|ResumedActivity).*',sh('dumpsys','activity','activities'))[:1], len(notes()),'개 남음'); shot('opened')
sh('am','start','-n','kr.cafewrite.remote/.MainActivity'); time.sleep(3)
tap('예시 화면 둘러보기'); time.sleep(2); tap('1호기'); tap('기록'); shot('log')
sh('cmd','uimode','night','yes'); time.sleep(4); shot('log_dark'); sh('cmd','uimode','night','no')
sh('settings','put','system','font_scale','1.3'); time.sleep(4); shot('log_big')
x=subprocess.run(['adb','logcat','-d','-b','crash'],capture_output=True,text=True).stdout
print('앱 오류:',x[:3000] if 'cafewrite' in x else '없음')
print(sh('logcat','-d','-s','TESTRX')[-500:])
# 19
