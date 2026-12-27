# Wubi Dictionary（五笔词组补充表）

简体中文 | [繁體中文](README.zh-TW.md) | [English](README.en.md)

一个有人维护的五笔词组表——维护它的是拼音社区。

五笔用户越来越少，几乎没有人像维护拼音词库那样持续维护五笔词库，新词只能靠自己一个个攢。本项目换个思路：**借用白霜拼音（[gaboolic/rime-frost](https://github.com/gaboolic/rime-frost)）持续更新的词条与词频，按 86 五笔词组取码规则自动生成五笔词组表**，每三天由 GitHub Actions 自动同步上游、重新生成、发布新版。

## 内容

`wubi86_frost.dict.yaml`：约 30,000 条 2–4 字高频词组，均为常见五笔码表（rime-wubi86 + 极点五笔合并版）尚未收录的词。

生成规则：

- 词条与词频取自白霜拼音 `cn_dicts/base` + `cn_dicts/ext`，按词频取前 30,000 条；
- 过滤拼音整句切分用的搭配碎片（如「的时候」「是不是」）；
- 编码按 86 五笔词组取码规则生成：二字词取每字前两码，三字词取前两字首码加末字前两码，四字词取前三字首码加末字首码；
- 权重经压缩，整体低于原有词组，不会抢原有词的首选位置；你实际打过几次后，Rime 的用户词典学习会自动把常用词提上来。

## 安装

适用于小狼毫（Weasel）、同文（Trime）等 Rime 前端，前提是你的五笔方案词库名为 `wubi86`：

1. 下载 `wubi86_frost.dict.yaml`（仓库根目录，或 Releases 里的 zip），放进 Rime 用户目录；
2. 在 `wubi86.dict.yaml` 的表头（`---` 与 `...` 之间）加入：

   ```yaml
   import_tables:
     - wubi86_frost
   ```

3. 重新部署。

回滚：删除 `wubi86_frost.dict.yaml` 并去掉主表的 `import_tables`，重新部署即可；学习记录（userdb）不受影响。

试打几个新词验证：`watc` 人工智能、`ukxg` 产品经理、`qtmy` 银行账户、`gygc` 开放平台、`caju` 通勤时间。约一半新词与原有条目重码且权重较低，可能不在第一候选，这是刻意设计。

## 懒人更新（Windows）

`tools/update-wubi-dict.ps1` 可在开机登录时静默检查并更新词库：比对 GitHub 上词库文件版本，有更新才下载、验证、备份旧版、替换并调用 `WeaselDeployer.exe /deploy` 静默重新部署；无更新或出错只写一行日志（Rime 目录 `wubi-dict-updater.log`）后退出。把脚本放任意目录，用任务计划程序建一个登录触发、隐藏窗口运行的任务即可。

## 懒人更新（Android）

手机端可以用作者维护的 [Trime fork 版](https://github.com/TheHMBB/trime/releases)：内置「自动更新词库」，开启后按间隔经签名清单（`manifest.json`，强制签名验证）自动更新内置词库——五笔补充表与白霜拼音词库（`pinyin/`）一起，只更新已启用方案用到的，不用手动拷文件；也可以另外添加任意 https 的 `.dict.yaml` 地址更新其他词库。该功能默认关闭，代码开源可审计，正式版已发布，v3.3.14-bai2 为 Latest 正式版，即为默认下载版。fork 版还加了图片剪贴板、截图暂存提示等贴近主流输入法习惯的功能。

注意：fork 版与官方 Trime 签名不同，不能覆盖安装。安装前请先备份 Rime 用户目录，卸载官方版后再装 fork 版。

## 更新机制

GitHub Actions 每三天自动运行一次（也可手动触发）：拉取白霜拼音最新词库 → 重新生成 → 与上一版对比 → 有变化才提交并发布 Release，说明中列出新增/移除词数与新词举例。当前版本对应的上游提交记录在 `.upstream-commit`。每次更新同时生成签名清单 `manifest.json`（含各词库文件的哈希与版本）及签名 `manifest.json.sig`，供 Trime fork 的词库自动更新验签使用。

## 仓库结构

- `wubi86_frost.dict.yaml` — 生成的五笔词组补充表
- `pinyin/` — 白霜拼音词库（随签名清单分发）
- `manifest.json` / `manifest.json.sig` — 签名清单与签名，词库自动更新的验签依据
- `scripts/build_wubi_frost.py` — 转换脚本（过滤规则、规模、权重映射都在这里）
- `data/char_codes.tsv` — 86 五笔单字主码表（70,981 字）
- `data/existing_words.txt` — 现有五笔词库已收录词条，生成时排除
- `.github/workflows/update.yml` — 每三天自动更新流水线

## 授权与致谢

本项目以 GPL-3.0 发布。词条与词频源自白霜拼音 [gaboolic/rime-frost](https://github.com/gaboolic/rime-frost)（GPL-3.0，其本身源自雾凇拼音 [iDvel/rime-ice](https://github.com/iDvel/rime-ice)）；单字编码源自 rime-wubi86 与极点五笔（[KyleBing/rime-wubi86-jidian](https://github.com/KyleBing/rime-wubi86-jidian)，MIT）合并的码表。

发现编码错误、想要更大规模或不同过滤规则，欢迎提 issue。
