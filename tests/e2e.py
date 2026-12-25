"""画面の操作試験。 python3 tests/e2e.py [URL] [画像の保存先]  （要 playwright。URLを省くと手元のファイルを配信して試す）"""
import sys,os,json,threading,http.server,functools,shutil
from playwright.sync_api import sync_playwright
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));URL=sys.argv[1] if len(sys.argv)>1 and sys.argv[1]!='-' else None;OUT=sys.argv[2] if len(sys.argv)>2 else None
if not URL:
    H=functools.partial(type('Q',(http.server.SimpleHTTPRequestHandler,),{'log_message':lambda *a:None}),directory=R);sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=sv.serve_forever,daemon=True).start();URL=f'http://127.0.0.1:{sv.server_port}/index.html'
ok=0
def chk(c,m):
    global ok
    assert c,m
    ok+=1
def run(b,w,h,name):
    cx=b.new_context(viewport=dict(width=w,height=h),device_scale_factor=2,has_touch=True,is_mobile=w<700,locale='ja-JP');errs=[]
    try:cx.grant_permissions(['clipboard-read','clipboard-write'])
    except Exception:pass
    p=cx.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    p.goto(URL);p.wait_for_selector('#main h2');shot=lambda n:OUT and p.screenshot(path=f'{OUT}/{name}-{n}.png')
    tab=lambda n:p.locator('#tabs button').nth(n-1).inner_text();T=lambda s:p.get_by_role('button',name=s,exact=True)
    def fit(at):
        o=p.evaluate("()=>{const W=innerWidth,r=[];if(document.documentElement.scrollWidth>W)r.push('横はみ出し '+document.documentElement.scrollWidth);const root=document.querySelector('dialog[open]')||document;for(const e of root.querySelectorAll('button,input,summary')){const b=e.getBoundingClientRect();if(!b.width)continue;if(b.right>W+1||b.left<-1)r.push('はみ出し '+e.textContent.slice(0,20));if(b.height<43.5)r.push('低い '+b.height+' '+e.textContent.slice(0,20));if(b.width<39.5)r.push('狭い '+b.width+' '+e.textContent.slice(0,20))}for(const e of root.querySelectorAll('*')){if(e.childElementCount===0&&e.textContent.trim()&&e.getBoundingClientRect().width&&parseFloat(getComputedStyle(e).fontSize)<12)r.push('小さい字 '+e.textContent.slice(0,20))}return r}");chk(not o,f'{name} {at}: {o[:5]}')
    fit('STEP1');shot('1');chk(p.locator('#tabs button').nth(1).is_disabled(),'職業が決まる前は進めない')
    # おまかせ：引き直しても別の職業、進むとSTEP2
    T('おまかせで職業を選ぶ').click();a=p.locator('#picked .nm').inner_text();shot('1b');T('引き直す').click();chk(p.locator('#picked .nm').inner_text()!=a,'引き直しで変わる');a=p.locator('#picked .nm').inner_text();T('この職業で進む').click();chk(a in tab(1),'おまかせの職業で進む');p.go_back();p.wait_for_selector('#picked')
    # 検索から医師
    p.fill('#q','いしゃ');p.wait_for_selector('#hits .c');chk('医師' in p.locator('#hits .chips').inner_text(),'よみで検索');fit('検索中');shot('1c');p.locator('#hits').get_by_role('button',name='医師',exact=True).click()
    chk('どんな世界の医師' in p.locator('#main h2').first.inner_text(),'STEP2');fit('STEP2');shot('2')
    g=p.locator('button[data-a=genre]',has_text='ファンタジー').first;n=int(g.locator('.n').inner_text());g.click();chk(f'{n}件' in tab(3),'件数が一致');fit('STEP3');shot('3')
    sw=p.get_by_role('switch');chk(sw.get_attribute('aria-checked')=='false','ならではは初期OFF');sw.click();m=int(p.locator('.cnt').inner_text()[:-1]);chk(0<m<n,'ならではで減る');chk('この世界にも置ける' not in p.locator('#main').inner_text(),'置ける職業が消える');p.get_by_role('switch').click();chk(p.locator('.cnt').inner_text()==f'{n}件','戻る')
    # ガチャ：3件、条件を保って引き直し
    T('ガチャを引く').click();d=p.locator('#drawn .nm').all_inner_texts();chk(len(d)==3 and len(set(d))==3,'3件・重複なし');fit('結果');shot('4');T('同じ条件で引き直す').click();e=p.locator('#drawn .nm').all_inner_texts();chk(not set(d)&set(e),'直前の結果を外す');chk('医師' in tab(1) and 'ファンタジー' in tab(2),'条件を保つ')
    p.locator('.num button').nth(2).click();T('同じ条件で引き直す').click();chk(p.locator('#drawn .nm').count()==5,'5件')
    T('職業名をコピー').click();p.wait_for_selector('#toast.on')
    if b.browser_type.name=='chromium':chk(p.evaluate('navigator.clipboard.readText()').split('\n')==p.locator('#drawn .nm').all_inner_texts(),'名前のコピー')
    # 詳しい条件：名称確認済み
    p.locator('#adv summary').click();fit('詳しい条件');p.locator('#adv').scroll_into_view_if_needed();shot('5');p.locator('button[data-a=chk][data-v=ok]').click();r=p.locator('.list .row').all_inner_texts();chk(r and all('名称確認済み' in x for x in r),'確認済みだけ');chk(p.locator('#adv').get_attribute('open') is not None,'条件欄は開いたまま');p.locator('button[data-a=chk][data-v=""]').click()
    # 件数が足りないとき
    p.locator('button[data-a=chk][data-v=ok]').click();k=int(p.locator('.cnt').inner_text()[:-1])
    if k<5:T('ガチャを引く').click();chk(p.locator('#drawn .nm').count()==k and f'{k}件なので、全部' in p.locator('#drawn').inner_text(),'不足の表示')
    p.locator('button[data-a=chk][data-v=""]').click()
    # 詳細・関連・戻る・お気に入り
    p.locator('.list .row').first.click();p.wait_for_selector('dialog[open]');fit('詳細');shot('6');n1=p.locator('dialog .big').inner_text();T('お気に入りに登録').click();chk(p.locator('dialog button[data-a=fav]').inner_text()=='お気に入りから外す','登録')
    rel=p.locator('dialog button[data-a=open]')
    if rel.count():rel.first.click();chk(p.locator('dialog .big').inner_text()!=n1,'関連職業へ');p.go_back();p.wait_for_timeout(150);chk(p.locator('dialog .big').inner_text()==n1,'戻ると前の職業')
    T('閉じる').click();p.wait_for_selector('dialog[open]',state='detached') if False else p.wait_for_timeout(150);chk(not p.locator('dialog[open]').count(),'閉じる');p.reload();p.wait_for_selector('.list');chk('医師' in tab(1) and 'ファンタジー' in tab(2),'再読み込みで条件が残る')
    p.locator('#favbtn').click();chk(n1 in p.locator('dialog .list').inner_text(),'お気に入りが残る');fit('お気に入り');shot('7');p.locator('dialog button[data-a=copyF]').click();p.wait_for_selector('#toast.on',timeout=3000);chk('コピー' in p.locator('#toast').inner_text(),'詳細を閉じたあとのコピー');p.locator('dialog .mark').first.click();p.keyboard.press('Escape');p.wait_for_timeout(150);p.locator('#favbtn').click();chk('まだ登録がありません' in p.locator('dialog').inner_text(),'解除');T('閉じる').click();p.wait_for_timeout(150)
    # 全職業の検索
    p.locator('header button[data-a=search]').click();p.fill('#sq','宇宙 医');p.wait_for_timeout(100);chk('宇宙船船医' in p.locator('#sr').inner_text(),'横断検索');fit('横断検索');shot('8');p.locator('#sr .row').first.click();p.go_back();p.wait_for_timeout(150);chk(p.input_value('#sq')=='宇宙 医','検索に戻る');T('閉じる').click();p.wait_for_timeout(150)
    p.locator('button[data-a=about]').click();fit('見かた');shot('9');g=p.locator('dialog').inner_text();chk('v1.0.0' in g and '検証版' not in g,'正式版の表記');chk('利用条件' in g and 'ご注意' in g and '日本標準職業分類' in g,'利用条件・注意・出典');chk(p.locator('dialog a[href*="LICENSE.md"]').count()==2,'条件へのリンク');T('閉じる').click();p.wait_for_timeout(150)
    p.locator('header button[data-a=search]').click();p.fill('#sq','海事代理士');p.wait_for_timeout(100);p.locator('#sr .row').first.click();p.wait_for_timeout(150);g=p.locator('dialog').inner_text();chk('説明の参考' in g and '国土交通省' in g and '原典未確認' in g,'説明の参考と未確認の表示');fit('参考つきの詳細');shot('10');p.go_back();p.fill('#sq','村医者');p.wait_for_timeout(100);p.locator('#sr .row').first.click();p.wait_for_timeout(150);chk('説明を付けていません' in p.locator('dialog').inner_text(),'説明なしの表示');shot('11');p.go_back();T('閉じる').click();p.wait_for_timeout(150)
    # 全職業から、最後に条件クリア
    T('条件をすべてクリア').click();chk('えらぶ' in tab(1),'クリア');T('職業を決めずに、世界から選ぶ').click();p.locator('button[data-a=genre]',has_text='和風ファンタジー').first.click();p.locator('button[data-a=more]').click();chk(p.locator('.list .row').count()==120,'続きを見る');fit('全職業')
    p.locator('#tabs button').first.click();p.locator('details.fold summary').first.click();chk(p.locator('details[open] .c').count()>5,'分類から');fit('分類')
    base=URL.split('#')[0];q=cx.new_page();q.goto(base+'#doctor-wafuf-3');q.wait_for_selector('.list');t=q.locator('#tabs').inner_text();chk('医師' in t and '和風ファンタジー' in t,'URLから開く');q.close()
    chk(not errs,f'エラー {errs[:3]}');cx.close()
with sync_playwright() as pw:
    ex=shutil.which('google-chrome');b=pw.chromium.launch(executable_path=ex) if ex else pw.chromium.launch()
    for w,h,n in((390,844,'iphone'),(320,568,'small'),(820,1180,'tablet')):run(b,w,h,n);print(n,'合格')
    b.close()
    try:
        b=pw.webkit.launch();run(b,390,844,'webkit');print('webkit 合格');b.close()
    except Exception as e:print('webkit は未実施:',str(e).split('\n')[0][:120] if 'Executable' in str(e) or 'launch' in str(e) else e)
print(ok,'項目合格')
