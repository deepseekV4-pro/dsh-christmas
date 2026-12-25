# 🎄 dsh-christmas

DeepSeek Harness Web GUI 的圣诞装饰插件：满屏雪花、顶部彩灯、给小鲸鱼戴圣诞帽、右下角 🎅 按钮点一下弹圣诞祝福。

## 功能
- 42 片雪花飘落（含 ❄ 字符）
- 顶部 36 颗彩灯闪烁
- 圣诞帽跟随鲸鱼桌宠（拖动鲸鱼帽子跟着走）
- 🎅 按钮：单击随机祝福；连点两下隐藏/显示雪景
- 支持 `prefers-reduced-motion`

## 安装
```sh
# 在 DSH 插件管理里安装 @local/dsh-christmas（指向本目录）
# 或：
dsh plugin --profile web add .
```
装好后刷新页面即可看到效果；需要先启用 `dsh-whale-pet` 鲸鱼桌宠，圣诞帽才会出现在鲸鱼头上。

## 文件
- `client.js` — 客户端插件（雪花/彩灯/帽子/按钮）
- `index.js` — Host 侧空壳
- `cordis.patch.yml` — 插入行
- `chrismas.png` / `make_poster.py` — 圣诞海报与生成脚本
