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
e=[b for a,b in nodes() if a.startswith('cafe.naver.com/sample3')]
if e: sh('input','tap',str(e[0][0]+100),str(e[0][1]+10)); time.sleep(1)
tap('모두 고르기'); shot('join_pick'); tap('아이디 4개로 가입하기'); shot('join_ask'); tap('가입'); time.sleep(8); shot('join_run'); time.sleep(28); up(); shot('join_done'); tap('이 카페를 카페 목록에 넣기'); time.sleep(1); tap('이 카페를 카페 목록에 넣기') if any(a=='이 카페를 카페 목록에 넣기' for a,_ in nodes()) else 0; shot('join_add'); tap('저장'); time.sleep(2)
tap('회원') or tap('회원, 기다리는 회원 1명'); shot('people'); tap('예시 회원 2'); shot('person'); back()
tap('내 정보'); shot('me'); up(); shot('me2'); tap('홈 화면에 위젯 놓기'); time.sleep(3); shot('pin'); tap('Add to home screen') or tap('Add automatically') or tap('ADD TO HOME SCREEN'); time.sleep(3); key(3,3); shot('widget'); go()
tap('내 정보'); down(); tap('어둡게'); time.sleep(4); shot('dark_me0'); tap('홈'); up(); tap('부동산'); shot('dark_estate'); up(); shot('dark_estate2'); back(); tap('카페 가입'); shot('dark_join'); tap('기록'); shot('dark_log'); tap('내 정보'); shot('dark_me'); tap('폰과 같이'); time.sleep(3)
sh('settings','put','system','font_scale','1.3'); time.sleep(5); shot('big_home'); tap('1호기'); shot('big_server'); back(); tap('카페 가입'); shot('big_join')
sh('settings','put','system','font_scale','1.0')
# ── 가짜 서버로 실제 통신 경로 시험 (시험용 앱이 있을 때만) ──
import os,json,threading,datetime
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
if os.path.exists('mock.apk'):
    got=[]; st={'A':'write','B':'rest'}; find={'A':None,'B':None}; t0={}
    day=lambda d=0:(datetime.datetime.now(datetime.timezone.utc)-datetime.timedelta(days=d)).strftime('%Y-%m-%d')
    conf={'name':'1호기','gap':[5,7],'kinds':[{'k':'쿠팡','why':'키워드 2개','on':True},{'k':'일상글','why':'','on':True}],'rows':[{'id':'a%d%d'%(a,c),'acc':'mock0%d'%a,'cafe':'카페 %d'%c,'on':True,'login':a!=2} for a in (1,2) for c in (1,2)],'hide':True,'cafes':'https://cafe.naver.com/one 여행','words':'수분크림','hotels':'','homes':[]}
    def state(k):
        f=find[k]
        if f and f['mode']=='join' and f['busy']:
            n=int((time.time()-t0[k])/4); ids=list(f['res'])
            for i,x in enumerate(ids): f['res'][x]='가입됨' if i<n and i==0 else '실패: 로그인 안 됨' if i<n else '가입하는 중' if i==n else '기다리는 중'
            if n>=len(ids): f['busy']=False; f['msg']='끝났어요'
        return {'v':'1.9.43','name':'1호기' if k=='A' else '2호기','state':st[k],'at':int(time.time()*1000),'until':int(time.time())+1500,'acc':'mock01','cafe':'카페 1','pc':'PC','ip':'1.2.3.4','find':f,
          'accs':[{'id':'mock01','today':7,'login':True,'cells':'dn'},{'id':'mock02','today':3,'login':k!='A','cells':'pp'}],'sum':{'all':{'쿠팡':40,'일상글':900},'day':{'쿠팡':3,'일상글':7}},
          'recent':[{'at':day(1)+' 10:00','a':'mock01','c':'카페 1','k':'쿠팡','m':'어제 글'},{'at':day()+' 00:01','a':'mock01','c':'카페 2','k':'','m':'카페 안내: 글쓰기 등급이 모자람','bad':True}]}
    class H(BaseHTTPRequestHandler):
        protocol_version='HTTP/1.1'
        def log_message(self,*a): pass
        def out(self,o,c=200):
            b=json.dumps(o).encode(); self.send_response(c); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            p=self.path.split('?')[0]
            self.out(True if p.startswith('/admins/') else {'A':True,'B':True} if p=='/s.json' else {'z':{'name':'새 회원','at':int(time.time()*1000)}} if p=='/m.json' else {} if p=='/g.json' else state(p[3]) if p.endswith('/state.json') else {**conf,'name':'1호기' if p[3]=='A' else '2호기'} if p.endswith('/conf.json') else None)
        def do_POST(self):
            self.rfile.read(int(self.headers['Content-Length'])); self.out({'localId':'boss','refreshToken':'r','idToken':'t','id_token':'t'})
        def do_PUT(self):
            o=json.loads(self.rfile.read(int(self.headers['Content-Length']))); k=self.path[3]; d=o.get('data') or {}; got.append((k,o['do'],d))
            if o['do'] in ('hold','stop'): st[k]=o['do']
            if o['do']=='go': st[k]='write'
            if o['do']=='cafe_find': find[k]={'rq':d['rq'],'mode':'find','q':d['q'],'busy':False,'msg':'','list':[{'n':'부평 사람들','u':'https://cafe.naver.com/bp'},{'n':'부평 부동산 이야기','u':'https://cafe.naver.com/bphome'}],'at':int(time.time())}
            if o['do']=='cafe_join': t0[k]=time.time(); find[k]={'rq':d['rq'],'mode':'join','cafe':d['cafe'],'name':d['name'],'busy':True,'msg':'','res':{i:'기다리는 중' for i in d['ids']},'list':[],'at':int(time.time())}
            self.out(o)
    threading.Thread(target=ThreadingHTTPServer(('0.0.0.0',8000),H).serve_forever,daemon=True).start()
    sh('am','force-stop','kr.cafewrite.remote'); subprocess.run(['adb','uninstall','kr.cafewrite.remote']); subprocess.run(['adb','install','mock.apk']); sh('pm','grant','kr.cafewrite.remote','android.permission.POST_NOTIFICATIONS'); go()
    def field(t,w):
        e=[b for a,b in nodes() if a==t]
        if e: sh('input','tap',str(e[0][0]+200),str((e[0][1]+e[0][3])//2)); time.sleep(1); typ(w)
        else: print('칸 없음',t)
    field('이름','boss'); field('비밀번호','password1'); key(4); tap('로그인'); time.sleep(8); shot('m_home'); up(); shot('m_home2'); tap('2호기 일시정지'); time.sleep(5); tap('2호기 이어서 시작'); time.sleep(5); down()
    tap('1호기 오늘 못 올린 글 1개'); shot('m_bad'); back(); tap('카페 가입'); field('카페 이름이나 주소','bupyeong'); tap('찾기'); time.sleep(7); tap('부평 부동산 이야기'); tap('모두 고르기'); tap('아이디 2개로 가입하기'); shot('m_ask'); tap('가입'); time.sleep(3)
    key(3); go(); tap('홈'); tap('카페 가입'); shot('m_back'); time.sleep(12); up(); shot('m_done'); tap('이 카페를 카페 목록에 넣기'); time.sleep(4); tap('이 카페를 카페 목록에 넣기') if any(a=='이 카페를 카페 목록에 넣기' for a,_ in nodes()) else 0; shot('m_add'); tap('저장'); time.sleep(3)
    tap('홈') ; down(); tap('1호기'); shot('m_server'); up(); up(); shot('m_server2'); tap('정지'); shot('m_stop'); tap('정지',True); time.sleep(6); shot('m_stopped'); back()
    key(3,3); shot('widget2'); print('서버가 받은 명령:'); [print('  ',json.dumps(x,ensure_ascii=False)) for x in got]
    sh('am','force-stop','kr.cafewrite.remote')
x=subprocess.run(['adb','logcat','-d','-b','crash'],capture_output=True,text=True).stdout
print('앱 오류:',x[:3000] if 'cafewrite' in x else '없음')
# 30
