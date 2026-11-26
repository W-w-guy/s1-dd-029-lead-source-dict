# -*- coding: utf-8 -*-
"""3000 验收自检：字典 8 来源 × 5 要素，xlsx 与 md 双格式一致性。"""
import re, sys, pathlib
from openpyxl import load_workbook
D = pathlib.Path(__file__).parent
md = (D/"3000_线索来源字典.md").read_text(encoding="utf-8")
fd = (D/"3000_归因字段说明.md").read_text(encoding="utf-8")
wb = load_workbook(D/"3000_线索来源字典.xlsx")
ok, bad = [], []
def chk(n,c,d=""):
    (ok if c else bad).append(n+((" · "+d) if d else ""))

SRC = ['官网申请','小程序','活动报名','会员转介绍','渠道合作方','地推','电话咨询','其他']
# md：8 个来源齐全
rows = re.findall(r"^\| `(LEAD-[A-Z]+)` \| ([^|]+?) \|", md, re.M)
chk("来源数 = 8", len(rows) == 8, "实际 %d" % len(rows))
chk("8 个来源名称齐全", all(any(n.strip()==s for _,n in rows) for s in SRC),
    "缺 " + ",".join(s for s in SRC if not any(n.strip()==s for _,n in rows)))
# 每个来源 5 要素：编码/名称/归因字段/分配规则/是否奖励
full = re.findall(r"^\| `(LEAD-[A-Z]+)` \| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \| ([^|]+?) \|", md, re.M)
chk("每来源 5 要素齐全", len(full) == 8, "实际 %d" % len(full))
empty = [f[0] for f in full if not all(x.strip() for x in f[1:])]
chk("5 要素无空值", not empty, ",".join(empty) if empty else "8/8")
# 是否参与转介绍奖励：二值明确
rw = [f[4].strip() for f in full]
chk("奖励列均为明确二值", all(x.startswith("是") or x.startswith("否") for x in rw), str(sorted(set(rw))))
# 归因字段示例要素覆盖（活动编号/转介绍人/渠道方编号/UTM）
chk("含 UTM 类字段", "utm_source" in md)
chk("含活动编号字段", "activity_id" in md)
chk("含转介绍人字段", "referrer_member_id" in md)
chk("含渠道方编号字段", "partner_id" in md)
# 首次报备归属原则
chk("含首次报备归属原则", "首次报备归属原则" in md and "先报备者得" in md)
chk("归属原则条目 ≥5", len(re.findall(r"^\d\. \*\*", md, re.M)) >= 5, "实际 %d" % len(re.findall(r"^\d\. \*\*", md, re.M)))
# 字段说明文档
f8 = re.findall(r"^## ([^　]+)　`(LEAD-[A-Z]+)`", fd, re.M)
chk("字段说明覆盖 8 来源", len(f8) == 8, "实际 %d" % len(f8))
fdef = re.findall(r"^\| `([a-z_]+)` \|", fd, re.M)
chk("字段定义 ≥30 个", len(fdef) >= 30, "实际 %d" % len(fdef))
chk("无明文联系方式字段", not re.search(r"`(phone|mobile|id_card|openid)`", fd), "仅存 _hash")
# xlsx 与 md 一致性
ws = wb["线索来源字典"]
xr = [[c.value for c in r] for r in ws.iter_rows(min_row=2) if r[0].value]
chk("xlsx 行数 = 8", len(xr) == 8, "实际 %d" % len(xr))
chk("xlsx 与 md 编码集一致", sorted(r[0] for r in xr) == sorted(c for c,_ in rows))
ws2 = wb["归因字段明细"]
x2 = [[c.value for c in r] for r in ws2.iter_rows(min_row=2) if r[0].value]
chk("xlsx 字段明细与 md 字段数一致", len(x2) == len(fdef), "xlsx %d / md %d" % (len(x2), len(fdef)))
chk("xlsx 含归属原则页", "首次报备归属原则" in wb.sheetnames, str(wb.sheetnames))
chk("xlsx 字段必填列均为 是/否", all(r[4] in ("是","否") for r in x2))

# 两种交付物均须 xlsx + md 双格式
from openpyxl import load_workbook as _lw
fd_x = D/"3000_归因字段说明.xlsx"
chk("归因字段说明有 xlsx 版", fd_x.exists())
if fd_x.exists():
    _wb = _lw(fd_x)
    chk("字段说明 xlsx 三页齐全", set(_wb.sheetnames) == {"字段总则","逐来源字段定义","易混淆字段对照"}, str(_wb.sheetnames))
    _x = [[c.value for c in r] for r in _wb["逐来源字段定义"].iter_rows(min_row=2) if r[0].value]
    chk("字段说明 xlsx 与 md 字段数一致", len(_x) == len(fdef), "xlsx %d / md %d" % (len(_x), len(fdef)))
    chk("字段说明 xlsx 与 md 必填判定一致",
        sum(1 for r in _x if r[4]=="是") == sum(1 for line in fd.splitlines() if line.startswith("| `") and "| 是 |" in line),
        "xlsx %d" % sum(1 for r in _x if r[4]=="是"))

# AC2 后半：首次报备归属原则 + 1 个虚构冲突案例的判定
chk("含虚构冲突案例", "冲突归属判定案例" in md and "虚构" in md)
CASES = re.findall(r"^\| (\d) \| (11-0\d [\d:]+) \| ([^|]+?) \| `(LEAD-[A-Z]+)` \| ([^|]+?) \| ([^|]+?) \|", md, re.M)
chk("案例含 3 次冲突报备", len(CASES) == 3, "实际 %d" % len(CASES))
chk("案例覆盖 3 个不同来源", len({c[3] for c in CASES}) == 3, str(sorted({c[3] for c in CASES})))
chk("案例逐条给出系统判定", all(c[5].strip() for c in CASES))
chk("案例结论明确归属", "归属会员经理 A" in md)
chk("案例引用原则 1/2/4/5/6", all(("原则 %d" % i) in md for i in (1,2,4,5,6)),
    "缺 " + ",".join(str(i) for i in (1,2,4,5,6) if ("原则 %d" % i) not in md))
chk("案例含反例（会改判情形）", "会改判的三种情形" in md and md.count("反例") >= 1)
chk("xlsx 含冲突案例页", "冲突案例判定" in wb.sheetnames, str(wb.sheetnames))
if "冲突案例判定" in wb.sheetnames:
    ws3 = wb["冲突案例判定"]
    x3 = [[c.value for c in r] for r in ws3.iter_rows(min_row=2) if r[0].value]
    xcase = [r for r in x3 if str(r[0]) in ("1","2","3")]
    chk("xlsx 案例 3 条与 md 一致", len(xcase) == 3, "实际 %d" % len(xcase))
    chk("xlsx 与 md 案例来源集一致",
        sorted(r[3] for r in xcase) == sorted(c[3] for c in CASES))

print("通过 %d 项 / 失败 %d 项" % (len(ok), len(bad)))
for x in ok:  print("  [OK]  " + x)
for x in bad: print("  [FAIL] " + x)
sys.exit(1 if bad else 0)
