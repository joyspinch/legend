# 赤焰远征 v3 —— 结构

    client/src/
      LgData.zan    静态表：职业、地图、怪物、装备命名、技能、宝石、首领巢穴、称号、成就、AI 名字库
      LgCore.zan    LgItem（12 部位物品与属性公式）、LgFighter（战斗单位）、LgDuel（单挑引擎，被所有挑战玩法共用）
      LgGame.zan    角色、背包、地图挂机（寻路、围攻、技能、掉落）、经验、转生、离线结算
      LgSys.zan     本地「服务器」：AI 世界、日常重置、各玩法、商店、成就与称号、广播与聊天
      LgSave.zan    存档（~/.zan-legend/save.txt，每 10 秒及退出时保存）
      LgSim.zan     数值巡检机器人
      LgArt.zan     程序化美术（英雄、9 类怪物、龙、12 部位图标与光泽、头像、导航徽记、宝石）
      LgUi.zan      暗金控件
      LgApp.zan     外壳、事件、反馈、老板键、巡演
      LgPages1-3    29 个页面
    legacy/         v1 克隆版（素材来源有问题）、v2（单条战斗带版本）源码
    shots/          lg-01..37 巡演截图
