"""Build an original factual checkpoint table from linked organizer PDFs only."""
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote, quote
from urllib.request import Request, urlopen
import argparse, hashlib, json, re, subprocess, tempfile

HOME = "https://www.hakone-ekiden.jp/"
TEAMS = {
    "青学大":"青山学院大学", "國學院大":"國學院大學", "順大":"順天堂大学",
    "早大":"早稲田大学", "中大":"中央大学", "駒大":"駒澤大学", "城西大":"城西大学",
    "創価大":"創価大学", "帝京大":"帝京大学", "日大":"日本大学", "東洋大":"東洋大学",
    "中央学大":"中央学院大学", "東海大":"東海大学", "専大":"専修大学",
    "東農大":"東京農業大学", "山梨学大":"山梨学院大学", "大東大":"大東文化大学",
    "神奈川大":"神奈川大学", "日体大":"日本体育大学", "法大":"法政大学",
}
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.pdfs={}
    def handle_starttag(self, tag, attrs):
        if tag != 'a': return
        link=dict(attrs).get('href','')
        u=urlparse(urljoin(HOME,link))
        m=re.fullmatch(r'/recordPdf/2026/(10|[1-9])区区間記録\.PDF',unquote(u.path))
        if u.scheme=='https' and u.netloc=='www.hakone-ekiden.jp' and m:
            self.pdfs[int(m[1])] = HOME.rstrip('/')+quote(unquote(u.path),safe='/')

def fetch(url, max_size):
    with urlopen(Request(url,headers={'User-Agent':'BanTai-Hakone-2027-checkpoint/1.0'}),timeout=15) as r:
        if urlparse(r.geturl()).netloc != "www.hakone-ekiden.jp":
            raise ValueError("unexpected redirect")
        data=r.read(max_size+1)
        if len(data)>max_size: raise ValueError("source too large")
        return data

def secs(s):
    h,m,ss=map(int,s.split(':'))
    if m>59 or ss>59 or h>24: raise ValueError('invalid time')
    return h*3600+m*60+ss

def parse(text,leg):
    # The organizer PDF has three ranked columns; take only the rightmost
    # cumulative total, never the section-time column or road passage order.
    if not re.search(r'第\s*'+str(leg)+r'\s*区',text): raise ValueError('wrong leg')
    start=re.search(r'総\s*合\s*記\s*録\s*\n',text)
    if not start: raise ValueError('missing total header')
    rows=[]; ref=None
    for line in text[start.end():].splitlines():
        if '＜注意＞' in line or '新記録' in line: break
        compact=re.sub(r'\s+','',line)
        found=list(re.finditer(r'([①-⑳])([^①-⑳0-9]+)(\d{1,2}:\d{2}:\d{2})',compact))
        if len(found)==3:
            m=found[-1]; name=m[2].lstrip('*')
            if name not in TEAMS: raise ValueError('unknown team: '+name)
            rows.append({'rank':ord(m[1])-ord('①')+1,'team':TEAMS[name],'seconds':secs(m[3])})
        # Separate open entry, not ranked with the university teams.
        refs=re.findall(r'関東学生連合(\d{1,2}:\d{2}:\d{2})[（(]参[）)]',compact)
        if len(refs)==3: ref={'team':'関東学生連合','seconds':secs(refs[-1])}
    if len(rows)!=20 or sorted(r['rank'] for r in rows)!=list(range(1,21)) or set(r['team'] for r in rows)!=set(TEAMS.values()):
        raise ValueError('incomplete or unexpected total ranking; keep the last valid snapshot')
    rows.sort(key=lambda r:r['rank'])
    if any(a['seconds']>b['seconds'] for a,b in zip(rows,rows[1:])) or not ref:
        raise ValueError('invalid cumulative time or missing reference team')
    return rows,ref

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',required=True,type=Path)
    ap.add_argument('--previous',type=Path)
    ap.add_argument('--html',type=Path)
    ap.add_argument('--pdf',type=Path)
    a=ap.parse_args()
    links=Links(); links.feed(a.html.read_text() if a.html else fetch(HOME,3_000_000).decode('utf-8'))
    if not links.pdfs: raise ValueError('no linked race PDF yet')
    leg=max(links.pdfs); url=links.pdfs[leg]
    data=a.pdf.read_bytes() if a.pdf else fetch(url,5_000_000)
    if not data.startswith(b'%PDF'): raise ValueError('not a PDF')
    digest=hashlib.sha256(data).hexdigest()
    previous=json.loads(a.previous.read_text()) if a.previous and a.previous.exists() and a.previous.stat().st_size else None
    if previous and (previous['leg']>leg or previous['sourceHash']==digest):
        a.out.write_text(json.dumps(previous,ensure_ascii=False,indent=2)+'\n')
        return
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'result.pdf'; p.write_bytes(data)
        text=subprocess.check_output(['pdftotext','-layout',str(p),'-'],text=True,timeout=15)
    rows,ref=parse(text,leg)
    if previous and previous['leg']==leg and previous['rows']==rows and previous['reference']==ref:
        a.out.write_text(json.dumps(previous,ensure_ascii=False,indent=2)+'\n')
        return
    result=dict(edition=103,leg=leg,source=url,sourceHash=digest,checkedAt=datetime.now(timezone.utc).isoformat(timespec='seconds'),rows=rows,reference=ref)
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__': main()
