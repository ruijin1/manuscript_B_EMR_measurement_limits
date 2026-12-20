# -*- coding: utf-8 -*-
"""
MIMIC-III：核实 ICD-9 母亲糖尿病相关编码的记录数
表位于 schema = mimiciii，需限定前缀。
"""
import psycopg2

DB = dict(host="localhost", port=5432, user="postgres", password="1234", dbname="mimiciii")
con = psycopg2.connect(**DB); con.autocommit = True
cur = con.cursor()

def q(sql, args=None):
    if args is None:
        cur.execute(sql)
    else:
        cur.execute(sql, args)
    return cur.fetchall()

S = 'mimiciii.'

print('=' * 100)
print('【0】MIMIC-III 规模')
print('=' * 100)
for label, sql in [
    ('ICU stays', 'SELECT COUNT(*) FROM %sicustays' % S),
    ('ICU 患者（distinct subject_id）', 'SELECT COUNT(DISTINCT subject_id) FROM %sicustays' % S),
    ('住院次数（admissions）', 'SELECT COUNT(*) FROM %sadmissions' % S),
    ('诊断记录总数（diagnoses_icd）', 'SELECT COUNT(*) FROM %sdiagnoses_icd' % S),
    ('NICU 患者（first_careunit 含 NICU）', "SELECT COUNT(DISTINCT subject_id) FROM %sicustays WHERE first_careunit ILIKE '%%NICU%%'" % S),
    ("admission_type='NEWBORN'", "SELECT COUNT(DISTINCT subject_id) FROM %sadmissions WHERE admission_type = 'NEWBORN'" % S),
]:
    try:
        print('  %-34s %s' % (label, q(sql)[0][0]))
    except Exception as e:
        print('  %-34s [失败] %s' % (label, str(e)[:60]))

print()
print('=' * 100)
print('【1】新生儿编码 775.x（含 775.0 = infants of diabetic mother）')
print('=' * 100)
rows = q("""
    SELECT d.icd9_code, COALESCE(t.long_title,'') AS title,
           COUNT(DISTINCT d.subject_id) AS subj, COUNT(*) AS n
    FROM %sdiagnoses_icd d
    LEFT JOIN %sd_icd_diagnoses t ON t.icd9_code = d.icd9_code
    WHERE d.icd9_code LIKE '775%%'
    GROUP BY 1,2 ORDER BY 3 DESC
""" % (S, S))
if rows:
    print('  %-9s %-54s %8s %7s' % ('icd9', 'long_title', 'subject', 'n'))
    print('  ' + '-' * 82)
    for c, t, s, n in rows:
        print('  %-9s %-54s %8d %7d' % (c, t[:52], s, n))
else:
    print('  无 775.x 编码')

print()
print('=' * 100)
print('【2】母体糖尿病 / 糖耐量异常（648.x）')
print('=' * 100)
rows = q("""
    SELECT d.icd9_code, COALESCE(t.long_title,'') AS title,
           COUNT(DISTINCT d.subject_id) AS subj, COUNT(*) AS n
    FROM %sdiagnoses_icd d
    LEFT JOIN %sd_icd_diagnoses t ON t.icd9_code = d.icd9_code
    WHERE d.icd9_code LIKE '648%%'
    GROUP BY 1,2 ORDER BY 3 DESC
""" % (S, S))
if rows:
    print('  %-9s %-54s %8s %7s' % ('icd9', 'long_title', 'subject', 'n'))
    print('  ' + '-' * 82)
    for c, t, s, n in rows:
        print('  %-9s %-54s %8d %7d' % (c, t[:52], s, n))
else:
    print('  无 648.x 编码')

print()
print('=' * 100)
print('【3】妊娠/分娩相关编码（630–679 及 V22–V28）—— 判断库内是否存在母体记录')
print('=' * 100)
rows = q("""
    SELECT LEFT(d.icd9_code,3) AS c, COALESCE(MAX(t.long_title),'') AS title,
           COUNT(DISTINCT d.subject_id) AS subj
    FROM %sdiagnoses_icd d
    LEFT JOIN %sd_icd_diagnoses t ON t.icd9_code = d.icd9_code
    WHERE d.icd9_code ~ '^6[3-7][0-9]' OR d.icd9_code LIKE 'V2%%'
    GROUP BY 1 ORDER BY 3 DESC LIMIT 22
""" % (S, S))
for c, t, s in rows:
    print('  %-6s %-56s %6d' % (c, t[:54], s))

print()
print('=' * 100)
print('【4】目标编码的精确计数与交集（核心答案）')
print('=' * 100)
targets = [('7750',  '775.0 母亲糖尿病的新生儿'),
           ('7751',  '775.1 新生儿糖尿病'),
           ('6480',  '648.0x 母体糖尿病合并妊娠'),
           ('6488',  '648.8x 母体糖耐量异常（含 GDM）'),
           ('250',   '250.xx 糖尿病（本体记录）')]
res = {}
for code, label in targets:
    r = q("SELECT COUNT(DISTINCT subject_id), COUNT(*) FROM %sdiagnoses_icd WHERE icd9_code LIKE %%s" % S, (code + '%',))
    res[code] = r[0]
    print('  %-38s 患者=%-6d 记录=%d' % (label, r[0][0], r[0][1]))

print()
print('  --- 与 NICU 子集的交集 ---')
for code, label in targets:
    r = q("""SELECT COUNT(DISTINCT d.subject_id)
             FROM %sdiagnoses_icd d
             JOIN %sicustays i ON i.subject_id = d.subject_id
             WHERE d.icd9_code LIKE %%s AND i.first_careunit ILIKE '%%NICU%%'""" % (S, S), (code + '%',))
    print('  %-38s NICU 内患者=%d' % (label, r[0][0]))

print()
print('  --- 775.0 与 648.x 的重叠（同一患儿既被记为 IDM 又有母体糖尿病编码）---')
r = q("""
    SELECT COUNT(DISTINCT a.subject_id) FROM
      (SELECT subject_id FROM %sdiagnoses_icd WHERE icd9_code LIKE '7750%%') a
      JOIN (SELECT subject_id FROM %sdiagnoses_icd WHERE icd9_code LIKE '648%%') b
      ON a.subject_id = b.subject_id
""" % (S, S))
print('  重叠患者数 =', r[0][0])

con.close()
