# -*- coding: utf-8 -*-
"""지자체 블로그 최신글 모음 생성기
실행하면 아래 BLOGS 의 블로그마다 최신 글 제목 10개를 새로 받아 지자체블로그.html 을 만들고 브라우저로 엽니다.
블로그 추가/삭제: BLOGS 의 줄을 고치세요 ("이름 | 주소" 또는 주소만, 앞에 # 를 붙이면 제외).
"""
import json, os, re, sys, webbrowser, datetime as dt
KST = dt.timezone(dt.timedelta(hours=9))
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

HERE = os.path.dirname(os.path.abspath(__file__))
POSTS_PER_BLOG = 10

BLOGS = """
https://blog.naver.com/incheontogi
https://blog.naver.com/prologue/PrologueList.nhn?blogId=discoverincheon&skinType=&skinId=&from=menu&userSelectMenu=true
https://blog.naver.com/bucheon-city
https://blog.naver.com/prologue/PrologueList.naver?blogId=gmcityhall&skinType=&skinId=&from=menu&userSelectMenu=true
https://blog.naver.com/siheungblog
https://blog.naver.com/yangcheon2016
https://blog.naver.com/yfac2019
https://blog.naver.com/digital9ro
https://blog.naver.com/iloveydp
https://blog.naver.com/gangseokkachi
https://blog.naver.com/PostList.naver?blogId=festival_seoul&from=postList&categoryNo=1&parentCategoryNo=1
"""


def parse_line(line):
    name = ""
    line = line.strip()
    if "|" in line and not line.startswith("http"):
        name, line = [x.strip() for x in line.split("|", 1)]
    m = re.search(r"blogId=([\w-]+)", line) or re.search(r"blog\.naver\.com/([\w-]+)", line)
    if m:
        bid = m.group(1)
        return name, "https://blog.naver.com/" + bid, "https://rss.blog.naver.com/%s.xml" % bid
    if "tistory.com" in line:
        base = line.rstrip("/")
        return name, base, base + "/rss"
    if line.startswith("http"):
        return name, line, line
    return None


def read_blog(name, home, rss):
    try:
        req = urllib.request.Request(rss, headers={"User-Agent": "Mozilla/5.0"})
        ch = ET.fromstring(urllib.request.urlopen(req, timeout=30).read()).find("channel")
        title = (ch.findtext("title") or "").strip()
        items = []
        for it in ch.findall("item")[:POSTS_PER_BLOG]:
            try:
                d = parsedate_to_datetime(it.findtext("pubDate")).strftime("%Y-%m-%d")
            except Exception:
                d = ""
            items.append({"t": (it.findtext("title") or "").strip(), "l": (it.findtext("link") or "").strip(), "d": d})
        return {"name": name or title or home, "url": home, "items": items, "err": "" if items else "글이 없거나 RSS가 비어 있음"}
    except Exception as e:
        return {"name": name or home, "url": home, "items": [], "err": "수집 실패: %s" % e}


def main():
    blogs = []
    for raw in BLOGS.strip().splitlines():
        raw = raw.strip()
        if not raw or raw.startswith("#"):
            continue
        p = parse_line(raw)
        if not p:
            print("해석 못함:", raw)
            continue
        b = read_blog(*p)
        print("%s %s (%d건) %s" % ("OK  " if not b["err"] else "실패", b["name"], len(b["items"]), b["err"]))
        blogs.append(b)
    js = json.dumps(blogs, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = TPL.replace("__DATA__", js).replace("__UPDATED__", dt.datetime.now(KST).strftime("%Y-%m-%d %H:%M"))
    out = os.path.join(HERE, "index.html" if "--web" in sys.argv else "지자체블로그.html")  # --web: 웹(깃허브)용 파일명
    open(out, "w", encoding="utf-8").write(html)
    print("생성 완료:", out)
    if "--quiet" not in sys.argv:  # 자동 실행(--quiet)일 때는 브라우저를 열지 않음
        webbrowser.open("file:///" + out.replace("\\", "/"))


TPL = '<!DOCTYPE html>\n<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">\n<title>지자체 블로그 최신글</title>\n<style>\n:root{--bg:#f4f7f6;--ink:#14343b;--sub:#5d7378;--line:#d5e0de;--card:#fff;--acc:#2f5fa7;--new:#d9534f}\n@media(prefers-color-scheme:dark){:root{--bg:#0f1b1e;--ink:#e3eeee;--sub:#92a8ab;--line:#26393d;--card:#162529;--acc:#7ba6e6;--new:#ff8a85}}\n*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 "Malgun Gothic","Apple SD Gothic Neo",sans-serif;padding:20px 16px 60px}\n.wrap{max-width:1200px;margin:0 auto}h1{font-size:24px;margin:0 0 4px}.meta{color:var(--sub);font-size:13px;margin-bottom:14px}\ninput{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:8px;padding:6px 10px;font:inherit;width:260px;max-width:100%;margin-bottom:14px}\ninput:focus-visible,a:focus-visible{outline:2px solid var(--acc);outline-offset:2px}\n.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:12px}\n.c{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px}\n.c h2{margin:0 0 8px;font-size:17px}.c h2 a{color:inherit;text-decoration:none}.c h2 a:hover{text-decoration:underline}\nul{list-style:none;margin:0;padding:0}li{display:flex;gap:8px;padding:5px 0;border-top:1px solid var(--line)}\nli a{color:var(--ink);text-decoration:none;flex:1}li a:hover{color:var(--acc);text-decoration:underline}\n.d{color:var(--sub);font-size:12.5px;white-space:nowrap}.nw{color:var(--new);font-size:11px;font-weight:700;margin-right:4px}\n.err{color:var(--new);font-size:13px}\n</style></head><body><div class="wrap">\n<h1>지자체 블로그 최신글</h1>\n<div class="meta">블로그별 최근 게시글 제목 · 데이터 갱신 __UPDATED__ · 3일 이내 글은 NEW</div>\n<input id="q" type="search" placeholder="제목 검색" aria-label="제목 검색">\n<div class="grid" id="g"></div></div>\n<script>\nconst D=__DATA__;\nconst esc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;"}[c]));\nconst lim=new Date();lim.setDate(lim.getDate()-3);const LIM=lim.toISOString().slice(0,10);\nfunction r(){const q=document.getElementById("q").value.trim();\ndocument.getElementById("g").innerHTML=D.map(b=>{const its=b.items.filter(i=>!q||i.t.includes(q));\nif(q&&!its.length)return"";\nreturn`<section class="c"><h2><a target="_blank" rel="noopener" href="${esc(b.url)}">${esc(b.name)}</a></h2>${b.err?`<div class="err">${esc(b.err)}</div>`:""}<ul>${its.map(i=>`<li><a target="_blank" rel="noopener" href="${esc(i.l)}">${i.d>=LIM?\'<span class="nw">NEW</span>\':""}${esc(i.t)}</a><span class="d">${esc(i.d.slice(5).replace("-","."))}</span></li>`).join("")}</ul></section>`}).join("")}\ndocument.getElementById("q").addEventListener("input",r);r();\n</script></body></html>\n'

if __name__ == "__main__":
    main()
