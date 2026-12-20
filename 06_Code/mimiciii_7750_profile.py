# -*- coding: utf-8 -*-
"""MIMIC-III：775.0（IDM）队列的人群特征——胎龄/出生体重/低血糖，判断能否与 CHNN 极早产儿队列对接"""
import psycopg2
DB = dict(host="localhost", port=5432, user="postgres", password="1234", dbname="mimiciii")
con = psycopg2.connect(**DB); con.autocommit = True
cur = con.cursor()
S = 'mimiciii.'

def q(sql):
    cur.execute(sql); return cur.fetchall()

print('=' * 100)
print('【A】775.0 队列定位')
print('=' * 100)
print('  775.0 患者数:', q("SELECT COUNT(DISTINCT subject_id) FROM %sdiagnoses_icd WHERE icd9_code='7750'" % S)[0][0])
print('  其中在 NICU 的:', q("""SELECT COUNT(DISTINCT d.subject_id) FROM %sdiagnoses_icd d
      JOIN %sicustays i ON i.subject_id=d.subject_id
      WHERE d.icd9_code='7750' AND i.first_careunit ILIKE '%%NICU%%'""" % (S, S))[0][0])
print('  有 ICU 记录的总数:', q("""SELECT COUNT(DISTINCT d.subject_id) FROM %sdiagnoses_icd d
      JOIN %sicustays i ON i.subject_id=d.subject_id WHERE d.icd9_code='7750'""" % (S, S))[0][0])
print('  NICU 病房分布:',
      dict(q("""SELECT i.first_careunit, COUNT(DISTINCT i.subject_id) FROM %sdiagnoses_icd d
                JOIN %sicustays i ON i.subject_id=d.subject_id
                WHERE d.icd9_code='7750' GROUP BY 1 ORDER BY 2 DESC LIMIT 6""" % (S, S))))
print('  性别分布:',
      dict(q("""SELECT p.gender, COUNT(DISTINCT p.subject_id) FROM %sdiagnoses_icd d
                JOIN %spatients p ON p.subject_id=d.subject_id
                WHERE d.icd9_code='7750' GROUP BY 1""" % (S, S))))

print()
print('=' * 100)
print('【B】775.0 队列的胎龄 / 出生体重编码（765.x = 早产与低出生体重）')
print('=' * 100)
rows = q("""
  SELECT d2.icd9_code, COALESCE(t.long_title,'') AS title, COUNT(DISTINCT d2.subject_id) AS n
  FROM (SELECT DISTINCT subject_id FROM %sdiagnoses_icd WHERE icd9_code='7750') a
  JOIN %sdiagnoses_icd d2 ON d2.subject_id = a.subject_id
  LEFT JOIN %sd_icd_diagnoses t ON t.icd9_code = d2.icd9_code
  WHERE d2.icd9_code ~ '^765' OR d2.icd9_code ~ '^768' OR d2.icd9_code ~ '^769'
  GROUP BY 1,2 ORDER BY 3 DESC
""" % (S, S, S))
if rows:
    print('  %-9s %-56s %5s' % ('icd9', 'long_title', 'n'))
    print('  ' + '-' * 74)
    for c, t, n in rows:
        print('  %-9s %-56s %5d' % (c, t[:54], n))
else:
    print('  无早产/低出生体重相关编码')

print()
print('  --- 是否被标记为早产（任一 765.x）---')
print('  有 765.x 的 775.0 患者:',
      q("""SELECT COUNT(DISTINCT a.subject_id) FROM
           (SELECT DISTINCT subject_id FROM %sdiagnoses_icd WHERE icd9_code='7750') a
           JOIN %sdiagnoses_icd d ON d.subject_id=a.subject_id
           WHERE d.icd9_code LIKE '765%%'""" % (S, S))[0][0])
print('  有 765.1x（其他早产）的:',
      q("""SELECT COUNT(DISTINCT a.subject_id) FROM
           (SELECT DISTINCT subject_id FROM %sdiagnoses_icd WHERE icd9_code='7750') a
           JOIN %sdiagnoses_icd d ON d.subject_id=a.subject_id
           WHERE d.icd9_code LIKE '7651%%'""" % (S, S))[0][0])
print('  有 765.0x（极低出生体重儿）的:',
      q("""SELECT COUNT(DISTINCT a.subject_id) FROM
           (SELECT DISTINCT subject_id FROM %sdiagnoses_icd WHERE icd9_code='7750') a
           JOIN %sdiagnoses_icd d ON d.subject_id=a.subject_id
           WHERE d.icd9_code LIKE '7650%%'""" % (S, S))[0][0])

print()
print('=' * 100)
print('【C】出生体重：chartevents 中可用性')
print('=' * 100)
rows = q("SELECT itemid, label, COALESCE(unitname,'') FROM %sd_items WHERE label ILIKE '%%birth weight%%' ORDER BY itemid" % S)
for i, l, u in rows:
    print('  itemid=%-6s %-34s unit=%s' % (i, l, u))
for iid, in [(None,)]:
    pass
for iid in [int(r[0]) for r in rows]:
    try:
        n = q("""SELECT COUNT(DISTINCT c.subject_id) FROM %schartevents c
                 JOIN (SELECT DISTINCT subject_id FROM %sdiagnoses_icd WHERE icd9_code='7750') a
                 ON a.subject_id=c.subject_id WHERE c.itemid=%d AND c.valuenum IS NOT NULL""" % (S, S, iid))[0][0]
        print('     → 在 775.0 队列中有数值记录的患者数 = %d' % n)
    except Exception as e:
        print('     → 查询失败:', str(e)[:60])

print()
print('=' * 100)
print('【D】775.0 队列的常见合并诊断（Top 15）—— 看真实临床谱')
print('=' * 100)
rows = q("""
  SELECT d.icd9_code, COALESCE(t.long_title,'') l, COUNT(DISTINCT d.subject_id) n
  FROM (SELECT DISTINCT subject_id FROM %sdiagnoses_icd WHERE icd9_code='7750') a
  JOIN %sdiagnoses_icd d ON d.subject_id=a.subject_id
  LEFT JOIN %sd_icd_diagnoses t ON t.icd9_code=d.icd9_code
  WHERE d.icd9_code <> '7750'
  GROUP BY 1,2 ORDER BY 3 DESC LIMIT 15
""" % (S, S, S))
for c, l, n in rows:
    print('  %-9s %-58s %4d' % (c, l[:56], n))

print()
print('=' * 100)
print('【E】对照：整个 MIMIC-III 中 NICU 婴儿的规模（用于估算对照组）')
print('=' * 100)
print('  NICU 患者:', q("SELECT COUNT(DISTINCT subject_id) FROM %sicustays WHERE first_careunit ILIKE '%%NICU%%'" % S)[0][0])
print('  其中被编码为 775.0 的:', q("""SELECT COUNT(DISTINCT i.subject_id) FROM %sicustays i
      JOIN %sdiagnoses_icd d ON d.subject_id=i.subject_id
      WHERE i.first_careunit ILIKE '%%NICU%%' AND d.icd9_code='7750'""" % (S, S))[0][0])
con.close()
