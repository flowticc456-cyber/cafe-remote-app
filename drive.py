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
go(); tap('예시 화면 둘러보기'); sh('settings','put','system','font_scale','1.3'); time.sleep(5); shot('big_home'); up(); shot('big_home2'); tap('부동산'); shot('big_server'); up(); shot('big_server2'); tap('설정') or (down(),tap('설정')); shot('big_menu')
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
    field('이름','boss'); field('비밀번호','password1'); key(4); tap('로그인'); time.sleep(8); shot('m_home'); up(); shot('m_home2'); tap('내 정보'); up(); tap('홈 화면에 위젯 놓기'); time.sleep(3); tap('Add to home screen'); time.sleep(8)
    key(3,3); shot('widget2'); sh('cmd','uimode','night','yes'); go(); time.sleep(65); key(3,3); shot('widget_dark'); sh('cmd','uimode','night','no'); print('서버가 받은 명령:'); [print('  ',json.dumps(x,ensure_ascii=False)) for x in got]
    sh('am','force-stop','kr.cafewrite.remote')
x=subprocess.run(['adb','logcat','-d','-b','crash'],capture_output=True,text=True).stdout
print('앱 오류:',x[:3000] if 'cafewrite' in x else '없음')
# 30
