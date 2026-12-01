"""Search Wikimedia Commons for reference photos of each spot; record title, author, license, URL, thumb."""
import json, sys, time, urllib.parse, urllib.request
OUT = sys.argv[1]
UA = {"User-Agent": "travel-illustration-reference/1.0 (personal trip page)"}
SPOTS = {
 "nanputuo": ["Nanputuo Temple", "南普陀寺"], "shapowei": ["Shapowei Xiamen", "沙坡尾"], "yanwu": ["Yanwu Bridge Xiamen", "演武大桥"],
 "wanshi": ["Shanhai Health Trail Xiamen", "万石沧海", "山海健康步道"], "huangcuo": ["Huandao Road Xiamen", "Xiamen beach"],
 "guanyinshan": ["Guanyinshan beach Xiamen", "观音山 厦门"], "bashi": ["Xiamen Eighth Market", "第八市场 厦门"], "zhongshan": ["Zhongshan Park Xiamen"],
 "huaxin": ["Huaxin Road Xiamen villa", "华侨新村 厦门"], "haiwan": ["Haiwan Park Xiamen", "Haicang Bridge"],
 "bishan": ["Gulangyu villa", "Gulangyu architecture"], "yueguang": ["Gulangyu Riguangyan", "Gulangyu rock"], "gangzaihou": ["Gangzaihou beach Gulangyu", "Gulangyu beach"],
 "wuyuan": ["Wuyuan Bay Wetland Park", "Wuyuan Bay Xiamen"], "xmu": ["Xiamen University Qunxian", "Xiamen University campus"],
}
def api(params):
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({**params, "format": "json"})
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
import os
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
for k, qs in SPOTS.items():
    if res.get(k): continue
    time.sleep(4)
    found = []
    for q in qs:
        try:
            r = api({"action": "query", "generator": "search", "gsrsearch": f"filetype:bitmap {q}", "gsrnamespace": 6, "gsrlimit": 4,
                     "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 640})
        except Exception as e:
            print(k, q, "ERR", e); continue
        for p in (r.get("query", {}).get("pages", {}) or {}).values():
            ii = p.get("imageinfo", [{}])[0]; md = ii.get("extmetadata", {})
            g = lambda n: (md.get(n, {}) or {}).get("value", "")
            found.append({"title": p["title"], "page": ii.get("descriptionurl"), "thumb": ii.get("thumburl"),
                          "license": g("LicenseShortName"), "artist": g("Artist")[:120], "date": g("DateTimeOriginal")[:20]})
        time.sleep(3)
        if len(found) >= 3: break
    res[k] = found[:4]
    print(k, [(f["title"][5:60], f["license"]) for f in res[k]], flush=True)
json.dump(res, open(OUT, "w"), ensure_ascii=False, indent=1)
