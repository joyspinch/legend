# 专有名词统一译名

每种语言的完整对照表在 `lang/glossary/<code>.md`，覆盖：职业与主属性、10 张地图、10 个地图首领、8 个巢穴首领、世界首领、城池、6 个 AI 行会、货币、稀有度、10 个材质品阶、12 个技能、4 种宝石、各系统名与游戏名。

| 中文 | en | ja | ko | ru | de | th |
|---|---|---|---|---|---|---|
| 赤焰远征 | Crimson Expedition | 紅蓮の遠征 | 진홍의 원정 | Багровый поход | Purpurfeldzug | ยาตราเพลิงชาด |
| 武者 / 术士 / 符师 | Blademaster / Arcanist / Talismancer | 剣豪 / 魔導士 / 符術士 | 검객 / 마도사 / 부적술사 | Воитель / Арканист / Обережник | Klingenmeister / Arkanist / Talismanist | จอมดาบ / จอมเวท / จอมยันต์ |
| 烽火城 | Beaconfire Keep | 狼煙城 | 봉화성 | Огнедозор | Feuerwacht | ป้อมไฟสัญญาณ |

新增文字时：在代码里写 `Tr.T("模块.含义", "中文")`，数据表数组由 `tools/tr_tables.py` 自动登记为 `前缀.下标`；然后 `python3 ../tools/lang.py extract client/src`，再补全 15 个语言包，`check` 必须全 0。
