#!/usr/bin/env python3
"""把数据表数组改成运行时 Tr 查找，并生成 LgTrData.zan（供 lang.py extract 扫描的字面量注册表）。
用法：python3 tools/tr_tables.py client/src            —— 只重新生成 LgTrData.zan
      python3 tools/tr_tables.py client/src --rewrite  —— 首次：把源码里的 数组[下标] 改写为 LgData.T(...)
"""
import re, sys, os, glob

# (文件名, 数组名, 键前缀, 访问写法列表) — 按文件名在 client/src 下递归查找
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
    ('LgData.zan', 'SkillRuneA', 'skruna', ['LgData.SkillRuneA']),
    ('LgData.zan', 'SkillRuneB', 'skrunb', ['LgData.SkillRuneB']),
    ('LgData.zan', 'ItemTalent', 'talent', ['LgData.ItemTalent']),
    ('LgData.zan', 'RuneName', 'rune', ['LgData.RuneName']),
    ('LgData.zan', 'DragonForm', 'dform', ['LgData.DragonForm']),
    ('LgData.zan', 'DragonAttrName', 'dattr', ['LgData.DragonAttrName']),
    ('LgData.zan', 'WuxingName', 'wx', ['LgData.WuxingName']),
    ('LgData.zan', 'WuxingStat', 'wxstat', ['LgData.WuxingStat']),
    ('LgData.zan', 'NobleName', 'noble', ['LgData.NobleName']),
    ('LgData.zan', 'AtlasName', 'atlas', ['LgData.AtlasName']),
    ('LgData.zan', 'RankTitle', 'rtitle', ['LgData.RankTitle']),
    ('LgData.zan', 'Realm', 'realm', ['LgData.Realm']),
    ('LgData.zan', 'Gem', 'gem', ['LgData.Gem']),
    ('LgData.zan', 'GemStat', 'gemstat', ['LgData.GemStat']),
    ('LgData.zan', 'GemMut', 'gemmut', ['LgData.GemMut']),
    ('LgData.zan', 'BookName', 'book', ['LgData.BookName']),
    ('LgData.zan', 'BookDesc', 'bookdesc', ['LgData.BookDesc']),
    ('LgData.zan', 'RecycleMode', 'recmode', ['LgData.RecycleMode']),
    ('LgData.zan', 'Lair', 'lair', ['LgData.Lair']),
    ('LgData.zan', 'Title', 'title', ['LgData.Title']),
    ('LgData.zan', 'TitleCond', 'titlecond', ['LgData.TitleCond']),
    ('LgData.zan', 'Ach', 'ach', ['LgData.Ach']),
    ('LgData.zan', 'NameA', 'namea', ['LgData.NameA']),
    ('LgData.zan', 'NameB', 'nameb', ['LgData.NameB']),
    ('LgData.zan', 'Guild', 'guild', ['LgData.Guild']),
    ('LgData.zan', 'BankName', 'bank', ['LgData.BankName']),
    ('LgSys.zan', 'Talk', 'talk', ['this.Talk', 'g.Talk']),
    ('LgSys.zan', 'EscName', 'cart', ['this.EscName', 'g.EscName']),
    ('LgSys.zan', 'GSkill', 'gskill', ['this.GSkill', 'g.GSkill']),
    ('LgSys.zan', 'GSkillDesc', 'gskilldesc', ['this.GSkillDesc', 'g.GSkillDesc']),
    ('LgSys.zan', 'DailyName', 'daily', ['this.DailyName', 'g.DailyName']),
    ('LgSys.zan', 'ShopName', 'shop', ['this.ShopName', 'g.ShopName']),
    ('LgApp.zan', 'NavTop', 'nav', ['NavTop']),
    ('LgApp.zan', 'NavTop2', 'nav2', ['NavTop2']),
    ('LgApp.zan', 'NavBot', 'navb', ['NavBot']),
    ('LgPageUtility.zan', 'QT', 'guide', ['QT']),
]

def find_file(src, fn):
    hits = glob.glob(os.path.join(src, '**', fn), recursive=True)
    if not hits:
        raise SystemExit('file not found: ' + fn)
    return hits[0]

def arrays(src):
    out = []
    for fn, name, pre, _ in TABLES:
        text = open(find_file(src, fn), encoding='utf-8').read()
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
    for path in glob.glob(os.path.join(src, '**', '*.zan'), recursive=True):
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
