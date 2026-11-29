#!/usr/bin/env python3
"""把数据表数组改成运行时 Tr 查找，并生成 LgTrData.zan（供 lang.py extract 扫描的字面量注册表）。
用法：python3 tools/tr_tables.py client/src            —— 只重新生成 LgTrData.zan
      python3 tools/tr_tables.py client/src --rewrite  —— 首次：把源码里的 数组[下标] 改写为 LgData.T(...)
"""
import re, sys, os, glob

# (文件, 数组名, 键前缀, 访问写法列表)
TABLES = [
    ('LgData.zan', 'Cls', 'cls', ['LgData.Cls']),
    ('LgData.zan', 'ClsStat', 'clsstat', ['LgData.ClsStat']),
    ('LgData.zan', 'ClsDesc', 'clsdesc', ['LgData.ClsDesc']),
    ('LgData.zan', 'Map', 'map', ['LgData.Map']),
    ('LgData.zan', 'MapDesc', 'mapdesc', ['LgData.MapDesc']),
    ('LgData.zan', 'Mon', 'mon', ['LgData.Mon']),
    ('LgData.zan', 'Slot', 'slot', ['LgData.Slot']),
    ('LgData.zan', 'Tier', 'tier', ['LgData.Tier']),
    ('LgData.zan', 'WeaponNoun', 'weapon', ['LgData.WeaponNoun']),
    ('LgData.zan', 'SlotNoun', 'slotnoun', ['LgData.SlotNoun']),
    ('LgData.zan', 'ArmorNounCls', 'armor', ['LgData.ArmorNounCls']),
    ('LgData.zan', 'Rar', 'rar', ['LgData.Rar']),
    ('LgData.zan', 'Skill', 'skill', ['LgData.Skill']),
    ('LgData.zan', 'SkillDesc', 'skilldesc', ['LgData.SkillDesc']),
    ('LgData.zan', 'Gem', 'gem', ['LgData.Gem']),
    ('LgData.zan', 'GemStat', 'gemstat', ['LgData.GemStat']),
    ('LgData.zan', 'Lair', 'lair', ['LgData.Lair']),
    ('LgData.zan', 'Title', 'title', ['LgData.Title']),
    ('LgData.zan', 'TitleCond', 'titlecond', ['LgData.TitleCond']),
    ('LgData.zan', 'Ach', 'ach', ['LgData.Ach']),
    ('LgData.zan', 'NameA', 'namea', ['LgData.NameA']),
    ('LgData.zan', 'NameB', 'nameb', ['LgData.NameB']),
    ('LgData.zan', 'Guild', 'guild', ['LgData.Guild']),
    ('LgSys.zan', 'Talk', 'talk', ['this.Talk', 'g.Talk']),
    ('LgSys.zan', 'EscName', 'cart', ['this.EscName', 'g.EscName']),
    ('LgSys.zan', 'GSkill', 'gskill', ['this.GSkill', 'g.GSkill']),
    ('LgSys.zan', 'GSkillDesc', 'gskilldesc', ['this.GSkillDesc', 'g.GSkillDesc']),
    ('LgSys.zan', 'DailyName', 'daily', ['this.DailyName', 'g.DailyName']),
    ('LgSys.zan', 'ShopName', 'shop', ['this.ShopName', 'g.ShopName']),
    ('LgApp.zan', 'NavTop', 'nav', ['NavTop']),
    ('LgApp.zan', 'NavTop2', 'nav2', ['NavTop2']),
    ('LgApp.zan', 'NavBot', 'navb', ['NavBot']),
    ('LgPages3.zan', 'QT', 'guide', ['QT']),
]

def arrays(src):
    out = []
    for fn, name, pre, _ in TABLES:
        text = open(os.path.join(src, fn), encoding='utf-8').read()
        m = re.search(r'string\[\]\s+' + name + r'\s*=\s*new string\[\]\s*\{(.*?)\};', text, re.S)
        if not m:
            raise SystemExit('array not found: ' + name)
        items = re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(1))
        out.append((pre, items))
    return out

def gen(src):
    lines = ['// 由 tools/tr_tables.py 生成：数据表字面量注册（只供 lang.py extract 扫描，运行时不调用）。', 'using Kit;', '',
             'public class LgTrData {', '    public static void Keys() {']
    for pre, items in arrays(src):
        for i, s in enumerate(items):
            if s == '':
                continue
            lines.append(f'        Tr.T("{pre}.{i}", "{s}");')
    lines += ['    }', '}', '']
    open(os.path.join(src, 'LgTrData.zan'), 'w', encoding='utf-8').write('\n'.join(lines))
    print('LgTrData.zan written')

def rewrite(src):
    for path in glob.glob(os.path.join(src, '*.zan')):
        if path.endswith('LgTrData.zan') or path.endswith('LangData.zan'):
            continue
        s = open(path, encoding='utf-8').read()
        orig = s
        for fn, name, pre, accs in TABLES:
            for acc in accs:
                pat = re.compile(r'(?<![\w.])' + re.escape(acc) + r'\[')
                while True:
                    m = pat.search(s)
                    if not m:
                        break
                    # 匹配括号
                    i = m.end(); depth = 1
                    while depth:
                        if s[i] == '[': depth += 1
                        elif s[i] == ']': depth -= 1
                        i += 1
                    expr = s[m.end():i - 1]
                    s = s[:m.start()] + f'LgData.T("{pre}", {acc}, {expr})' + s[i:]
        if s != orig:
            open(path, 'w', encoding='utf-8').write(s)
            print('rewrote', os.path.basename(path))

if __name__ == '__main__':
    src = sys.argv[1]
    if '--rewrite' in sys.argv:
        rewrite(src)
    gen(src)
