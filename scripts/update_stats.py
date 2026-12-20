"""يحدّث أرقام المتابعين والإعجابات في الصفحة الرئيسية من حساب تيك توك @iswtech.
يشتغل من GitHub Actions (update-stats.yml). إذا ما قدر يقرأ الأرقام، ما يغيّر شي."""
import re, sys, urllib.request

URL = 'https://www.tiktok.com/@iswtech'
PAGE = 'public/index.html'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'

def fetch():
    req = urllib.request.Request(URL, headers={'User-Agent': UA, 'Accept-Language': 'en-US,en;q=0.9'})
    return urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')

def thousands(n):
    k = n // 1000
    return f'+{k} ألف' if k else f'+{n}'

def main():
    try:
        html = fetch()
    except Exception as e:
        print('fetch failed:', e); return 0
    f = re.search(r'"followerCount":(\d+)', html)
    h = re.search(r'"heartCount":(\d+)', html) or re.search(r'"heart":(\d+)', html)
    if not f or not h:
        print('stats not found in page'); return 0
    followers, likes = int(f.group(1)), int(h.group(1))
    if followers < 1000 or likes < 1000:
        print('stats look wrong:', followers, likes); return 0
    page = open(PAGE, encoding='utf-8').read()
    new = re.sub(r'(<strong data-stat="followers">)[^<]*(</strong>)', lambda m: m.group(1) + thousands(followers) + m.group(2), page)
    new = re.sub(r'(<strong data-stat="likes">)[^<]*(</strong>)', lambda m: m.group(1) + thousands(likes) + m.group(2), new)
    print('followers', followers, 'likes', likes)
    if new != page:
        open(PAGE, 'w', encoding='utf-8').write(new)
        print('updated')
    return 0

if __name__ == '__main__':
    sys.exit(main())
