# Wubi Dictionary（五筆詞組補充表）

[简体中文](README.md) | 繁體中文 | [English](README.en.md)

一個有人維護的五筆詞組表——維護它的是拼音社群。

五筆使用者越來越少，幾乎沒有人像維護拼音詞庫那樣持續維護五筆詞庫，新詞只能靠自己一個個攢。本專案換個思路：**借用白霜拼音（[gaboolic/rime-frost](https://github.com/gaboolic/rime-frost)）持續更新的詞條與詞頻，按 86 五筆詞組取碼規則自動生成五筆詞組表**，每三天由 GitHub Actions 自動同步上游、重新生成、發布新版。

## 內容

`wubi86_frost.dict.yaml`：約 30,000 條 2–4 字高頻詞組，均為常見五筆碼表（rime-wubi86 + 極點五筆合併版）尚未收錄的詞。

生成規則：

- 詞條與詞頻取自白霜拼音 `cn_dicts/base` + `cn_dicts/ext`，按詞頻取前 30,000 條；
- 過濾拼音整句切分用的搭配碎片（如「的時候」「是不是」）；
- 編碼按 86 五筆詞組取碼規則生成：二字詞取每字前兩碼，三字詞取前兩字首碼加末字前兩碼，四字詞取前三字首碼加末字首碼；
- 權重經壓縮，整體低於原有詞組，不會搶原有詞的首選位置；你實際打過幾次後，Rime 的使用者詞典學習會自動把常用詞提上來。

## 安裝

適用於小狼毫（Weasel）、同文（Trime）等 Rime 前端，前提是你的五筆方案詞庫名為 `wubi86`：

1. 下載 `wubi86_frost.dict.yaml`（倉庫根目錄，或 Releases 裡的 zip），放進 Rime 使用者目錄；
2. 在 `wubi86.dict.yaml` 的表頭（`---` 與 `...` 之間）加入：

   ```yaml
   import_tables:
     - wubi86_frost
   ```

3. 重新部署。

回滾：刪除 `wubi86_frost.dict.yaml` 並去掉主表的 `import_tables`，重新部署即可；學習記錄（userdb）不受影響。

試打幾個新詞驗證：`watc` 人工智能、`ukxg` 產品經理、`qtmy` 銀行帳戶、`gygc` 開放平台、`caju` 通勤時間。約一半新詞與原有條目重碼且權重較低，可能不在第一候選，這是刻意設計。

## 懶人更新（Windows）

`tools/update-wubi-dict.ps1` 可在開機登錄時靜默檢查並更新詞庫：比對 GitHub 上詞庫文件版本，有更新才下載、驗證、備份舊版、替換並調用 `WeaselDeployer.exe /deploy` 靜默重新部署；無更新或出錯只寫一行日誌（Rime 目錄 `wubi-dict-updater.log`）後退出。把腳本放任意目錄，用任務計劃程序建一個登錄觸發、隱藏窗口運行的任務即可。

## 懶人更新（Android）

手機端可以用作者維護的 [Trime fork 版](https://github.com/TheHMBB/trime/releases)：內置「自動更新詞庫」，開啟後按間隔經簽名清單（`manifest.json`，強制簽名驗證）自動更新內置詞庫——五筆補充表與白霜拼音詞庫（`pinyin/`）一起，只更新已啟用方案用到的，不用手動拷文件；也可以另外添加任意 https 的 `.dict.yaml` 地址更新其他詞庫。該功能預設關閉，代碼開源可審計，正式版已發布，v3.3.14-bai2 為 Latest 正式版，即為預設下載版。fork 版還加了圖片剪貼板、截圖暫存提示等貼近主流輸入法習慣的功能。

注意：fork 版與官方 Trime 簽名不同，不能覆蓋安裝。安裝前請先備份 Rime 使用者目錄，卸載官方版後再裝 fork 版。

## 更新機制

GitHub Actions 每三天自動運行一次（也可手動觸發）：拉取白霜拼音最新詞庫 → 重新生成 → 與上一版對比 → 有變化才提交並發布 Release，說明中列出新增/移除詞數與新詞舉例。當前版本對應的上游提交記錄在 `.upstream-commit`。每次更新同時生成簽名清單 `manifest.json`（含各詞庫文件的哈希與版本）及簽名 `manifest.json.sig`，供 Trime fork 的詞庫自動更新驗簽使用。

## 倉庫結構

- `wubi86_frost.dict.yaml` — 生成的五筆詞組補充表
- `pinyin/` — 白霜拼音詞庫（隨簽名清單分發）
- `manifest.json` / `manifest.json.sig` — 簽名清單與簽名，詞庫自動更新的驗簽依據
- `scripts/build_wubi_frost.py` — 轉換腳本（過濾規則、規模、權重映射都在這裡）
- `data/char_codes.tsv` — 86 五筆單字主碼表（70,981 字）
- `data/existing_words.txt` — 現有五筆詞庫已收錄詞條，生成時排除
- `.github/workflows/update.yml` — 每三天自動更新流水線

## 授權與致謝

本專案以 GPL-3.0 發布。詞條與詞頻源自白霜拼音 [gaboolic/rime-frost](https://github.com/gaboolic/rime-frost)（GPL-3.0，其本身源自霧凇拼音 [iDvel/rime-ice](https://github.com/iDvel/rime-ice)）；單字編碼源自 rime-wubi86 與極點五筆（[KyleBing/rime-wubi86-jidian](https://github.com/KyleBing/rime-wubi86-jidian)，MIT）合併的碼表。

發現編碼錯誤、想要更大規模或不同過濾規則，歡迎提 issue。
