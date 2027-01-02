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
sh('am','force-stop','kr.cafewrite.remote'); subprocess.run(['adb','install','-r','cafe_remote.apk']); print('볼 버전',ver())
def key(k,t=1): sh('input','keyevent',str(k)); time.sleep(t)
def back(): key(4)
def down(): sh('input','swipe','500','700','500','1900','300'); time.sleep(1)
def typ(t): sh('input','text',t); time.sleep(1.2)
def go(): sh('am','start','-n','kr.cafewrite.remote/.MainActivity'); time.sleep(5)
go(); shot('login'); tap('예시 화면 둘러보기'); time.sleep(2); shot('home'); up(); shot('home2'); down()
tap('1호기 일시정지'); shot('home_pause'); tap('모두 일시정지'); shot('ask_all'); back()
tap('1호기'); shot('server'); up(); shot('server2'); up(); shot('server3'); down(); down(); down()
tap('기록'); shot('srv_log'); tap('설정'); shot('srv_menu'); up(); shot('srv_menu2'); down()
tap('아이디와 카페'); shot('rows'); tap('sample01'); shot('rows_open'); back(); tap('쉬는 시간'); shot('gap'); tap('10~20분'); shot('gap2'); back()
tap('카페 목록'); shot('cafes'); key(4); tap('쿠팡 키워드'); e=[b for a,b in nodes() if '클렌징폼' in a]
if e: sh('input','tap',str(e[0][2]-80),str(e[0][3]-80)); time.sleep(1); key(123); key(66); typ('test'); shot('typing'); key(4); back(); shot('dirty'); tap('나가기') or tap('취소')
tap('쓸 글'); shot('kinds'); back(); tap('부동산 매물'); shot('homes'); back(); back(); time.sleep(1)
tap('기록'); shot('log'); tap('못 올린 글'); shot('log_bad'); tap('전체'); e=[b for a,b in nodes() if a.startswith('제목, 아이디')]
if e: sh('input','tap',str(e[0][0]+300),str(e[0][1]+50)); time.sleep(1); typ('sample02'); key(4); shot('log_find')
x=[b for a,b in nodes() if 'sample02' in a and ',' in a]
if x: sh('input','tap','600',str(x[0][1])); time.sleep(1); shot('log_more'); back()
tap('카페 가입'); shot('join'); e=[b for a,b in nodes() if a=='카페 이름이나 주소']
if e: sh('input','tap',str(e[0][0]+200),str(e[0][1]+50)); time.sleep(1); typ('travel'); tap('찾기'); time.sleep(7); shot('join_list')
e=[b for a,b in nodes() if a.startswith('cafe.naver.com/sample1')]
if e: sh('input','tap',str(e[0][0]+100),str(e[0][1]+10)); time.sleep(1)
tap('모두 고르기'); shot('join_pick'); tap('아이디 4개로 가입하기'); shot('join_ask'); tap('가입'); time.sleep(8); shot('join_run'); time.sleep(28); up(); shot('join_done'); tap('이 카페를 카페 목록에 넣기'); time.sleep(1); tap('이 카페를 카페 목록에 넣기') if any(a=='이 카페를 카페 목록에 넣기' for a,_ in nodes()) else 0; shot('join_add'); tap('저장'); time.sleep(2)
tap('회원') or tap('회원, 기다리는 회원 1명'); shot('people'); tap('예시 회원 2'); shot('person'); back()
tap('내 정보'); shot('me'); up(); shot('me2'); tap('홈 화면에 위젯 놓기'); time.sleep(3); shot('pin'); tap('Add to home screen') or tap('Add automatically') or tap('ADD TO HOME SCREEN'); time.sleep(3); key(3,3); shot('widget'); go()
tap('내 정보'); down(); tap('어둡게'); time.sleep(4); shot('dark_home'); tap('부동산'); shot('dark_estate'); up(); shot('dark_estate2'); back(); tap('카페 가입'); shot('dark_join'); tap('기록'); shot('dark_log'); tap('내 정보'); shot('dark_me'); tap('폰과 같이'); time.sleep(3)
sh('settings','put','system','font_scale','1.3'); time.sleep(5); shot('big_home'); tap('1호기'); shot('big_server'); back(); tap('카페 가입'); shot('big_join')
x=subprocess.run(['adb','logcat','-d','-b','crash'],capture_output=True,text=True).stdout
print('앱 오류:',x[:3000] if 'cafewrite' in x else '없음')
# 30
