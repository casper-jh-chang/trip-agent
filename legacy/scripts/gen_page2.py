"""Stage 2 (maptoposter version): assemble the paged page from rendered map layers + itinerary data."""
import json, pickle, shutil, sys, os
from pyproj import Transformer
S, OUTDIR = sys.argv[1], sys.argv[2]
M = json.load(open(f"{S}/mtpout/meta.json")); PJ = pickle.load(open(f"{S}/mtpout/proj.pkl", "rb"))
tf = Transformer.from_crs(4326, 32650, always_xy=True)
def W(lon, lat):
    x, y = tf.transform(lon, lat)
    return [round((x - PJ["X0"]) / (PJ["X1"] - PJ["X0"]) * PJ["WPX"], 1), round((PJ["Y1"] - y) / (PJ["Y1"] - PJ["Y0"]) * PJ["HPX"], 1)]
def pin(n, t, lon, lat, side="r"): return {"n": n, "t": t, "p": W(lon, lat), "s": side}
DAYS = [
 dict(day=1, date="12/25 周五", en="NANPUTUO · SHAPOWEI", area="南普陀 · 沙坡尾", stay="亚朵见野 · 沙坡尾",
  pins=[pin(1,"亚朵见野",118.0848,24.4418,"l"), pin(2,"南普陀寺",118.0915,24.4433), pin(3,"厦门大学",118.0905,24.4393),
        pin(4,"沙坡尾 · 涠霖甜品",118.0832,24.4398,"l"), pin(5,"演武大桥观景平台",118.0874,24.4349), pin(6,"家味小炒",118.0880,24.4380,"l"),
        pin(7,"無用酒屋",118.0893,24.4418)],
  sched=[["中午","高崎落地，到亚朵见野寄存行李",1],["14:00","南普陀寺（按预约时段）",2],["15:00","厦门大学（摇中才去）",3],
         ["16:00","猫街 → 沙坡尾水边，涠霖甜品",4],["17:00","演武大桥占位，约 17:40 日落",5],["18:30","家味小炒",6],["20:00","無用酒屋，喝完走回酒店",7]],
  move=["高崎机场打车到酒店约 20–40 分钟（估算）","当天全程步行：南普陀、厦大、沙坡尾都挨着","12/24 先打电话问無用酒屋的座位和低消"]),
 dict(day=2, date="12/26 周六", en="EAST COAST", area="东海岸环岛路", stay="亚朵见野 · 沙坡尾",
  pins=[pin(1,"梅海花台入口",118.1200,24.4525,"l"), pin(2,"望湖塔 · 上李水库",118.1235,24.4495), pin(3,"万石沧海",118.1285,24.4415), pin(4,"盼归塔",118.1319,24.4263),
        pin(5,"五兰沙茶面",118.1205,24.4300,"l"), pin(6,"黄厝",118.1527,24.4488), pin(7,"椰风寨 · off work",118.1636,24.4505)],
  sched=[["9:00","打车到林海线梅海花台入口",1],["9:30","望湖塔 → 万石沧海 → 盼归塔，约 5.2 公里",2],["12:15","五兰沙茶面",5],
         ["13:30","骑单人自行车：曾厝垵 → 黄厝 → 椰风寨",6],["17:00","椰风寨看晚霞",7],["17:45","off work 海边晚饭，之后打车回酒店",7]],
  move=["去程打车约 20 分钟（估算）；地铁没有东坪山站","电动车不能上彩色绿道，骑单人自行车","回程从椰风寨打车约 20 分钟（估算）"]),
 dict(day=3, date="12/27 周日", en="OLD TOWN", area="老城 · 筼筜湖", stay="换到费尔蒙",
  pins=[pin(1,"劳松扁食 · 浮屿面线糊",118.0682,24.4634,"l"), pin(2,"八市 · 阿杰五香",118.0697,24.4610,"l"), pin(3,"中山公园",118.0852,24.4586),
        pin(4,"花妹粉档",118.0860,24.4632), pin(5,"华新路 · 32HOW",118.0827,24.4618,"l"), pin(6,"幸福路",118.0800,24.4635,"l"),
        pin(7,"海湾公园",118.0714,24.4761), pin(8,"退化公园",118.0811,24.4666,"l"), pin(9,"UZI BAR",118.0838,24.4672)],
  sched=[["7:15","亚朵见野退房，行李送到费尔蒙",None],["8:20","劳松扁食 + 浮屿面线糊",1],["9:10","八市，阿杰五香",2],["10:10","大同路 → 中山公园",3],
         ["12:00","花妹粉档",4],["13:00","午休",None],["15:00","华新路 · 32HOW",5],["15:50","幸福路 → 斗西路",6],
         ["16:35","海湾公园日落",7],["18:15","退化公园圣诞市集",8],["19:30","UZI BAR 一杯（可选）",9],["20:30","打车到费尔蒙入住",None]],
  move=["早上先送行李到费尔蒙约 30 分钟，再到八市约 25 分钟（估算）","老城内步行；海湾公园往返打车约 10–15 分钟","晚上回费尔蒙约 20–25 分钟（估算）"]),
 dict(day=4, date="12/28 周一", en="GULANGYU", area="鼓浪屿", stay="费尔蒙",
  pins=[pin(1,"邮轮中心厦鼓码头",118.0705,24.4790), pin(2,"内厝澳码头",118.0537,24.4491,"l"), pin(3,"笔山路 · 月光岩",118.0605,24.4485),
        pin(4,"阿木叔私房菜",118.0560,24.4465,"l"), pin(5,"港仔后",118.0620,24.4419,"l"), pin(6,"1/2 半分咖啡",118.0698,24.4419),
        pin(7,"三丘田码头",118.0647,24.4528), pin(8,"中山路巷子",118.0747,24.4566)],
  sched=[["7:15","从费尔蒙出发",None],["7:45","邮轮中心厦鼓码头检票",1],["8:30","到内厝澳",2],["9:00","笔山路 + 月光岩",3],["11:30","阿木叔私房菜",4],
         ["12:45","港后路 → 港仔后",5],["14:00","1/2 半分咖啡，看海歇脚",6],["17:30","三丘田坐夜船回轮渡码头",7],["18:30","中山路巷子：莲欢海蛎煎、1980 烧肉粽",8],["20:00","打车回费尔蒙",None]],
  move=["费尔蒙到邮轮中心打车约 25 分钟（估算）","船票：「屿见厦门」12/14 09:00 开售","17:40 后的回程到轮渡码头，下船就是中山路"]),
 dict(day=5, date="12/29 周二", en="WUYUAN BAY", area="五缘湾", stay="离店",
  pins=[pin(1,"费尔蒙（示意）",118.1805,24.5180), pin(2,"五缘湾湿地公园",118.1760,24.5215,"l"), pin(3,"凤凰里",118.1660,24.5290,"l"), pin(4,"高崎机场",118.1280,24.5440)],
  sched=[["7:30","费尔蒙室内泳池游一会儿，早饭",1],["8:45","退房，行李寄存在酒店，打车去五缘湾湿地公园",2],
         ["10:45","凤凰里：LA Cafe 坐坐，woos 带面包",3],["12:00","回费尔蒙取行李，去高崎机场",4]],
  move=["费尔蒙到五缘湾约 10 分钟、到高崎约 15 分钟（估算）","风大就缩短湿地公园的环线","按航班时间倒推，留够去机场的时间"]),
]
for d in DAYS:
    d["frame"] = M["frames"][str(d["day"])]; d["crop"] = M["crops"][str(d["day"])]
LABELS = [["集美 JIMEI",118.065,24.585],["海沧 HAICANG",118.012,24.500],["翔安 XIANG'AN",118.240,24.565],["金门 KINMEN",118.262,24.440],
          ["鼓浪屿",118.063,24.436],["厦门西海域",118.030,24.425],["台湾海峡 TAIWAN STRAIT",118.235,24.478]]
ISLAND = W(118.040, 24.570) + W(118.212, 24.418)
data = {"W": M["W"], "H": M["H"], "pxPerM": round(PJ["WPX"] / (PJ["X1"] - PJ["X0"]), 5), "days": DAYS, "labels": [{"t": t, "p": W(lo, la)} for t, lo, la in LABELS],
        "island": [ISLAND[0], ISLAND[1], round(ISLAND[2] - ISLAND[0], 1), round(ISLAND[3] - ISLAND[1], 1)], "airport": W(118.282, 24.585)}

# ---- stage 3: illustrations + credits ----
HL = {1: [("nanputuo","南普陀寺","绿琉璃瓦、红墙和放生池；免费，需实名预约",2), ("xmu","厦门大学","嘉庚风格的群贤楼和芙蓉湖；需提前摇号",3), ("shapowei","沙坡尾避风坞","老渔港避风坞，背后是双子塔",4), ("yanwu","演武大桥观景平台","贴着海面的观景平台，看日落",5)],
      2: [("wanshi","林海线 · 万石沧海","“大面筋”螺旋塔，一侧上李水库一侧海",3), ("huangcuo","黄厝海滩","环岛路边的沙滩和礁石",6)],
      3: [("bashi","八市","老菜市场，早上逛吃",2), ("zhongshan","中山公园","白色三拱南门，本地人散步的公园",3), ("huaxin","华新路老别墅","红砖老别墅区，32HOW 就在这里",5), ("haiwan","海湾公园","草坡上看海沧大桥方向的日落",7)],
      4: [("bishan","笔山路老建筑","拱廊老洋楼，坡道多",3), ("yueguang","月光岩","笔山公园里的花岗岩巨石，人少",3), ("gangzaihou","港仔后","南侧沙滩，背后是日光岩",5)],
      5: [("wuyuan","五缘湾湿地公园","湖岸栈道和芦苇，离费尔蒙 10 分钟",2)]}
INFO = json.load(open(f"{S}/pininfo.json"))
for d in DAYS:
    for p in d["pins"]:
        p["i"] = INFO[f"{d['day']}-{p['n']}"]
CARDS = json.load(open(f"{S}/spotcards.json", encoding="utf-8"))
for d in DAYS:
    d["hl"] = [{"k": k, "t": t, "c": c, "pin": p, "card": CARDS[k]} for k, t, c, p in HL[d["day"]]]
CM = json.load(open(f"{S}/commons.json"))
PICK = {"nanputuo":1,"shapowei":0,"yanwu":2,"wanshi":0,"huangcuo":0,"guanyinshan":2,"zhongshan":3,"haiwan":1,"bishan":2,"yueguang":0,"gangzaihou":0,"wuyuan":2,"xmu":0}
import re as _re
NAMES = {k: t for v in HL.values() for k, t, c, p in v}
credits = []
for k, t in NAMES.items():
    if k in PICK and CM.get(k):
        f = CM[k][PICK[k]]; art = _re.sub(r"<[^>]*>?", "", f.get("artist") or "").strip() or "未署名"
        credits.append({"t": t, "file": f["title"].replace("File:", ""), "url": f["page"], "lic": f["license"], "by": art[:60]})
    else:
        credits.append({"t": t, "file": None})
data["credits"] = credits
os.makedirs(f"{OUTDIR}/art", exist_ok=True)
for k in NAMES: shutil.copy(f"{S}/artpng/{k}.webp", f"{OUTDIR}/art/{k}.webp")   # ChatGPT-generated models

os.makedirs(f"{OUTDIR}/map", exist_ok=True)
for f in ["overview.webp"] + [f"day{i}.webp" for i in range(1, 6)]:
    shutil.copy(f"{S}/mtpout/{f}", f"{OUTDIR}/map/{f}")
html = open(f"{S}/page2.tpl.html").read().replace("%%DATA%%", json.dumps(data, ensure_ascii=False))
open(f"{OUTDIR}/index.html", "w").write(html)
print("ok", len(html))
