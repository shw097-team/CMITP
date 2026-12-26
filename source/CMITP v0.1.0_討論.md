# AES Tuned 工程調校

**User:** Anonymous  
**Created:** 12/26/2026 11:50:01  
**Updated:** 12/26/2026 17:38:30  
**Exported:** 12/26/2026 17:42:05  
**Link:** [https://chatgpt.com/g/g-p-6b16a1f49d9881919e232043e336108f-swnf/c/6b2f3967-b61c-83ee-91bb-51a78a4b892f](https://chatgpt.com/g/g-p-6b16a1f49d9881919e232043e336108f-swnf/c/6b2f3967-b61c-83ee-91bb-51a78a4b892f)  

## Prompt:
2026/12/26 上午11:20:08

你必須掛載使用「[$ckrs-0-8-1](app://Plugin_2bf5fa808f588191ba24d56e370a5795)  」，再執行以下研究任務。\
\
任務目標：\
你必須整合前回合的「 鑑定、分析、評估、規劃 」，再進行以下項目的「研究分析 + 交叉比對 + 鑑定評估」：\
"\
但是，CODEX HARNESS畢竟是專為OPEN AI自家模型寫的，使用DEEPSEEK的模型，是否會有摩擦稅?或是DEEPSEEK的模型，在自家的DSH可以獲得更強、更低摩擦的效率、能力、表現、品質的展現?

或是網路上已經有很多專為「CODEX + **DeepSeek 1214**  模型」的最佳協作接入的調校、方案、套件可用，解決摩擦稅的問題?
"\
\
任務要求：\
\
任務要求：

你必須針對以上項目，進行網路搜索"2026年12月1日"以後的最新資料，搜索"CODEX + **DeepSeek 1214**"相關主題的「技術社群論壇(例如：GitHub 、ARXIV)、網站、影片、教學、專欄、部落格、專業研究」，並對「搜索資料」、「用戶原意、需求、痛點、要求、目標」、「本篇對話上傳的全部相關資料」進行「研究分析+交叉比對」，再對任務目標進行符合「技術社群成熟技術者共識、不自己重複造外部現有可用輪子、整合導入近2個月討論熱度高的開源工具/方案/教學」的工程評估 / 鑑定 / 規劃。
\
你必須針對任務目標，對全部相關資料進行「研究分析+交叉比對」，再進行「客觀、中立、不帶預設立場」的鑑定、評估、高信心度裁決，不可用"如果、可能、須測試"的角度回答，最後以文字提出完整報告。

## Response:
2026/12/26 上午11:20:16 · gpt-6-2-instant

> **⁨已搜尋⁩ ⁨⁨5⁩ 個網站⁩**
>
> 
>
> **整理 GENIE 工具鏈及無人值守流程**
>
> 
>
> **⁨已搜尋⁩ ⁨⁨4⁩ 個網站⁩**
>
> 
>
> **⁨已搜尋⁩ ⁨⁨8⁩ 個網站⁩**
>
> 
>
> 運作了 43s

# SWNF／GENIE MAKER 專項研究報告：Codex × DeepSeek 1214 的 Harness 摩擦稅與原生協作最佳化

**研究基準日：** 2026 年 12 月 26 日
**指定研究期間：** 2026 年 12 月 1 日以後
**工程背景：** AES Frozen → GENIE MAKER H&amp;C → H&amp;D
**指定模型：** DeepSeek V4.1 Flash 1214

本回合的研究重點，比前回合的施工宿主選型更深入。

前回合主要裁決的是「哪個 Harness 更適合作為 GENIE MAKER 的第一代自舉施工端」，本回合則需要鑑定 **Harness 與模型之間的原生適配程度，是否會造成長期工程效能損失**。

這個問題具有實質工程價值。即使兩個 Harness 使用完全相同的模型，其 System Prompt、Tool Schema、Context Management、推理狀態保存、Agent Loop、Subagent 調派及錯誤恢復機制不同，仍然會影響最終施工表現。

但也必須區分兩種適配：

- **API 相容性（Compatibility）：** 模型能否正常接入、呼叫工具及完成任務。
- **模型協同最佳化（Co-optimization）：** Harness 是否能充分發揮特定模型的推理、工具使用、上下文及長任務能力。

前者成立，不代表後者已經達到最佳狀態。這正是本回合需要鑑定的「摩擦稅」。

# 一、核心裁決：摩擦稅確實存在，但已有官方最佳化方案

本回合查到的最重要新證據，是 DeepSeek 官方目前已經提供專門針對 Codex 的模型接入與調校方案，而且不只是簡單的 API Key 與 Base URL 設定。

官方方案已經進一步處理：

- 原生 Responses API。
- 專屬 Model Catalog。
- Context Window 與 Reasoning Effort。
- Tool Call Format。
- Code Mode。
- Computer Use／Browser Use。
- Alpha Search。
- Codex Desktop 模型能力設定。

DeepSeek 官方目前提供的 Codex Setup Script 已更新至 **v1.7.0，要求 Codex 0.164 或以上版本**，並明確要求舊版接入者更新模型目錄，以取得最新的工具使用及 Computer Use 能力。\[[Integrate with Codex](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com); [Using the Responses API](https://api-docs.deepseek.com/guides/responses_api/?utm_source=chatgpt.com)\]

這是一個足以影響 GENIE MAKER 技術選型的重要發現。

| 研究問題 | 本回合裁決 |
|--------|--------|
| Codex 使用非 OpenAI 模型是否存在 Harness 摩擦 | 存在可辨識的適配差異 |
| Codex＋1214 是否只能依賴第三方 API 轉接 | 否，已有官方原生接入 |
| DeepSeek 是否針對 Codex 進行專門最佳化 | **是，已有官方方案** |
| DSH 是否具備更深入的 DeepSeek 原生整合 | 是 |
| DSH 是否已證明整體工程表現更好 | 證據不足 |
| 是否已有第三方摩擦改善工具 | 有 |
| 是否需要 GENIE MAKER 自行重造模型轉接器 | 不推薦 |
| 是否應推翻 H&amp;C 優先路線 | 不應 |
| 是否應升級 H&amp;C 的 DeepSeek 接入規格 | **強烈建議** |

**H&amp;C 不應只是把 AES 原有 Codex 的 GPT 模型替換成 DeepSeek，而應使用 DeepSeek 官方提供的 Codex 專屬模型最佳化配置。**

這兩種接入方式在工程上存在實質差異。

# 二、摩擦稅的真正技術來源

## 2.1 Codex 與 DeepSeek 並不是只有 API 層面的差異

完整的 Coding Agent Harness，會在模型之外決定相當多的工程行為。

**Hermes Agent／GENIE MAKER**

任務調派、施工契約、Owner 意圖

### Coding Harness

模型適配層

**DeepSeek V4.1 Flash 1214**

推理、工具選擇、程式碼生成、視覺理解

摩擦稅並非單一效能指標，而是這些層次的適配不良造成的額外成本。

| 摩擦來源 | 具體工程影響 |
|--------|--------|
| API Protocol | 轉換錯誤、串流事件遺失 |
| System Prompt | 指令理解偏差、過度推理 |
| Tool Schema | 工具參數錯誤、重複呼叫 |
| Reasoning Replay | 推理連續性降低 |
| Parallel Tool Calls | 工具遺失或不必要的序列化 |
| Context Compaction | 長任務上下文遺失 |
| KV Cache | 重複輸入成本增加 |
| Model Catalog | 錯誤的模型能力或上下文設定 |
| Retry／Recovery | 重複 API 呼叫、任務中止 |
| Vision／Computer Use | 無法充分使用 1214 多模態能力 |
| Subagent | 子代理模型不一致、重複推理 |
| Verification Loop | 不必要的重複施工及驗收 |

其中一部分摩擦可以透過官方配置消除；另一部分涉及 Harness 自身的內部設計，並不是修改 Base URL 就能解決。

## 2.2 摩擦稅不是純理論：已有實際缺陷證據

Harness Leaderboard 的公開變更紀錄，記載了 Codex 經由 Responses-to-Chat-Completions Bridge 接入 DeepSeek V4.1 Flash 時，曾經發生的實際問題。

### 缺陷 A：平行工具呼叫遺失

當模型在同一次回應要求執行多個工具時，早期 Bridge 只傳遞其中一個工具呼叫。

Low reasoning

# 0.7%

受影響的工具呼叫回應比例

High reasoning

# 1.4%

受影響的工具呼叫回應比例

這是早期 Benchmark Bridge 的實際缺陷，不是目前官方 DeepSeek Responses API 的已確認缺陷，也不是 1214 的專屬測量結果。

### 缺陷 B：重試放大

同一份變更紀錄還指出，早期 Bridge 對 API 錯誤的轉換方式不正確，曾造成多層重試疊加。

### 特定錯誤情境下的 API 呼叫數

修正前

**18 次**

修正後

**6 次**

特定歷史 Bridge 缺陷，並非 Codex 的一般平均 API 呼叫量。

上述問題已在該 Benchmark Bridge 的後續版本修正，但舊版 Codex 評估結果仍保留其當時的執行條件。\[[CHANGELOG.md](https://huggingface.co/spaces/harness-hub/harness-leaderboard/blob/main/CHANGELOG.md?code=true&utm_source=chatgpt.com)\]

### 工程意義

這些紀錄證實了使用者的疑慮有技術根據：

**即使模型本身完全相同，錯誤的 Harness 接線仍然會造成額外成本、工具能力損失及工程失敗。**

因此，GENIE MAKER 應避免沿用舊式通用 API Bridge，尤其是已經存在官方原生協定支援的情況。

# 三、1214 的核心升級，為什麼特別容易受到 Harness 影響？

DeepSeek 於 2026 年 12 月 14 日發布 1214，最值得 GENIE MAKER 注意的升級，不只是程式碼生成能力，而是：

**Parallel Tool Calling × 長任務自主性 × Computer Use。**

官方指出，1214 在輸出長度相近的情況下，藉由平行工具呼叫減少等待工具結果的次數，縮短整體任務時間。\[[Change Log](https://api-docs.deepseek.com/updates/?release=deepseek-coder&utm_source=chatgpt.com)\]

這代表模型能力與 Harness 的工具執行機制必須共同配合。

## 3.1 12 月 16 日的獨立實測

Leanzero 的 Mihai Perdum 於 2026 年 12 月 16 日發布 1214 的獨立工程評估，在其 Gauntlet Coding Benchmark 中取得以下結果。

## DeepSeek 1017 → 1214

同一研究者的 Gauntlet 工程任務紀錄

---

請求數減少

# 56.5%

時間減少

# 30.4%

成本減少

# 28.6%

1214 在該任務中共進行 103 次工具呼叫，分布於 63 次主要模型呼叫，單次回應最多包含 8 個工具呼叫。

但是，同一研究在另一個 Forge Benchmark 中，1214 的平行工具呼叫優勢就沒有同樣充分展現。

\[[DeepSeek V4.1 Flash 1214 benchmark: three checkpoints, two agent tests](https://leanzero.net/blog/deepseek-v4-1-flash-1214-benchmark?utm_source=chatgpt.com)\]

這項研究不是 Codex 與 DSH 的直接比較，樣本數也有限，但提供了非常重要的工程反證：

**1214 的平行工具能力，不會在所有 Harness 或所有工具環境中自動轉化為相同程度的工程效率提升。**

## 3.2 對 GENIE MAKER 的直接影響

GENIE MAKER 不應把 1214 當成只是比較便宜的 GPT 替代模型，而應針對其新能力設計施工契約。

尤其是以下三種平行化，必須分開：

| 平行化層次 | 負責者 | 工程用途 |
|--------|--------|--------|
| Mission／Lane 平行化 | Hermes | 多個獨立工程任務 |
| Subagent 平行化 | Codex 或 DSH | 同一施工任務的局部協作 |
| Tool Call 平行化 | 1214＋施工 Harness | 多檔案讀取、工具操作、查詢 |

三者並不是同一種能力，也不應無限制疊加。

例如 Hermes 已經分派三個獨立 Lane，Codex 不必再為每個 Lane 建立大量重複 Subagent；1214 本身也能在單一推理回合中安排多項工具操作。

**最佳工程方向是分層使用原生平行能力，而不是追求最多 Agent 數量。**

---

# 四、DeepSeek 官方已經為 Codex 做了哪些專門調校？

## 4.1 官方方案不是通用 API Proxy

目前官方方案的技術結構為：

**Codex CLI／Desktop／IDE**

**DeepSeek 專屬 Model Catalog**

models.json ＋ config.toml

Native Responses API

**DeepSeek Official API**

deepseek-flash／1214

中間不需要 GENIE MAKER 自行架設 Responses-to-Chat-Completions Gateway。

這比早期社群大量使用的第三方協定轉換方案，更符合使用者「最大化原生能力、不重複造輪子」的工程原意。

## 4.2 官方調校能力清單

| 調校項目 | 官方提供的能力 | 對 H&amp;C 的價值 |
|--------|--------|--------|
| Provider | DeepSeek 官方端點 | 減少第三方中介 |
| Wire API | Responses | 避免本地協定轉換 |
| Model Catalog | 專屬模型能力宣告 | 避免 GPT 預設能力誤判 |
| Context Window | 模型專屬設定 | 長任務上下文管理 |
| Reasoning Effort | 多級推理配置 | 工程品質與成本調節 |
| Apply Patch | Freeform 工具格式 | 程式碼修改接線 |
| Tool Mode | Code Mode | 原生工具協作 |
| Image Input | Text＋Image | 1214 多模態能力 |
| Computer Use | 原生接入 | GUI 工程操作 |
| Browser Use | 原生接入 | 瀏覽器工程工作 |
| Web Search | Alpha Search | 原生搜尋與擷取 |
| Config Backup | 原設定備份 | 可逆遷移 |
| Configuration Validation | 設定檢查 | 減少安裝錯誤 |

官方 Model Catalog 還包含 `code_mode_only`、圖片輸入能力、工具格式及 Node REPL 相關設定。這些已超過一般第三方模型供應者的基本接入範圍。\[[Integrate with Codex](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com)\]

## 4.3 對官方最佳化程度的裁決

官方方案已經解決或降低了相當多的**接入層摩擦**。

但不能因此宣告以下問題全部消失：

- Codex 與 DSH 的 System Prompt 差異。
- 兩者的 Context Compaction 演算法差異。
- Reasoning History 的實際保存與回放差異。
- Agent Loop 的工具執行策略差異。
- Subagent 與 Session 管理差異。
- 特定模型與特定工具 Schema 的協作效率差異。

這些是更深層的 Harness 行為，不等於 API 相容性。

**因此，官方方案應被視為 Codex＋1214 的首選低摩擦基線，而不是已證明完全零摩擦的方案。**

# 五、DSH 是否真的具有更深層的原生模型最佳化？

## 5.1 DSH 的原生 DeepSeek Adapter 確實具有技術優勢

本回合查閱了 DSH 官方原始碼套件中的 `llm-deepseek` 技術文件。

來源：[github.com](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/llm/llm-deepseek/README.md?utm_source=chatgpt.com)

DSH 的原生模型接線已明確處理以下內容：

| 原生機制 | DSH 的設計 |
|--------|--------|
| Reasoning Replay | 保留並回傳先前推理內容 |
| Thinking Signature | 保留模型及推理簽章資訊 |
| KV Cache | 追蹤快取讀取、寫入與前綴復用 |
| Dynamic System Prompt | 支援歷史內追加 System Prompt |
| Image Handling | 原生圖片、Files API、Base64 |
| Image Cache | 重用已上傳圖片識別 |
| Image Budget | 模型專屬圖片尺寸與容量管理 |
| Model Discovery | 原生模型能力發現 |
| Tool Arguments | 原生工具參數處理 |
| Context Window | 1,048,576 Token 模型上下文宣告 |
| Request Configuration | 模型專屬推理與輸出控制 |

\[[deepseek-harness/packages/llm/llm-deepseek/README.md at master · deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/llm/llm-deepseek/README.md?utm_source=chatgpt.com)\]

這不是單純將 DeepSeek API 接入通用 Agent Loop，而是針對 DeepSeek 模型的推理歷史、快取、圖片及訊息格式進行更深入的適配。

## 5.2 DSH 的 KV Cache 設計尤其值得關注

對 GENIE MAKER 這種需要長時間、無人值守、多回合工程施工的產品而言，KV Cache 是重要的成本與速度因素。

DSH 官方文件明確討論：

- System Prompt 變更如何影響快取。
- Tool Schema 變更如何影響快取。
- 歷史圖片表示變更如何影響快取。
- 模型推理內容如何追加至既有歷史。
- Compaction 如何改變可重用前綴。
- Session 與 SDK 控制命令如何避免增加額外模型 Token。

DSH SDK 也將原生 Session 控制、Plan、Goal、Permission 與 Compaction 的 Token／KV Cache 影響分別記錄。\[[deepseek-harness/packages/sdk/server/README.md at master · deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/sdk/server/README.md?utm_source=chatgpt.com)\]

### 長任務中的 KV Cache 復用原理

概念示意，非 Codex／DSH 實測比例

保留穩定前綴，追加新內容

---

反覆修改早期 Prompt 或工具定義

可復用前綴

新增內容

重新處理內容

### 工程裁決

**DSH 在 DeepSeek 專屬模型接線的透明度、細緻程度及原生整合方面，具有明確的設計優勢。**

但是，設計優勢與最終實測效能仍是兩個不同的命題。

目前不能從 DSH 的 Adapter 文件直接推導出它的實際 Cache Hit Rate、施工時間、成功率或交付品質必然高於官方最佳化後的 Codex。

## 5.3 DSH 自家模型也不代表完全沒有摩擦

前述 Harness Leaderboard 的歷史紀錄同時揭露了 DSH 自身的工程問題，包括：

- 特定模型的 Context Compaction 限制。
- 非互動式任務結束後，受管理的背景服務被清理，影響外部驗收。
- 模型圖片能力需要正確的 Catalog 宣告。
- Provider 中斷與並行請求的結束狀態辨識問題。

這些紀錄主要來自 11 月的舊版評估，不能直接當作現版 DSH 尚未修復的缺陷，但足以證明原生 Harness 也有自己的工程取捨。\[[CHANGELOG.md](https://huggingface.co/spaces/harness-hub/harness-leaderboard/blob/main/CHANGELOG.md?code=true&utm_source=chatgpt.com)\]

因此，「自家模型＋自家 Harness」具有原生協同設計優勢，卻不構成整體效能必然勝出的充分證據。

---

# 六、Codex＋1214 vs DSH＋1214 深層技術比較

以下為根據目前可查證的官方接線及原生設計文件所作的工程鑑定，並非跨 Harness 實測排名。

| 技術維度 | Codex 官方最佳化接線 | DSH 原生接線 | 裁決 |
|--------|--------|--------|--------|
| API Protocol | Native Responses | Native Messages | 均為原生接線 |
| 額外本地 API Bridge | 不需要 | 不需要 | 相當 |
| DeepSeek Model Catalog | 官方專屬配置 | 原生模型發現 | DSH 整合較深入 |
| System Prompt | Codex 架構及模型配置 | DSH 原生組合 | 效能勝負未定 |
| Reasoning Replay | 透過 Responses 接線 | 明確的原生歷史回放 | DSH 文件證據較完整 |
| Thinking Signature | 未取得等價實作證據 | 明確支援 | DSH |
| KV Cache | Provider 與 Codex 共同處理 | 專屬 Adapter 詳細管理 | DSH 設計透明度較高 |
| Parallel Tool Calling | 官方 Code Mode 接線 | 原生 Agent 工具鏈 | 效能勝負未定 |
| Context Compaction | Codex 原生機制 | DSH 原生機制 | 效能勝負未定 |
| Vision | 官方 Catalog 支援 | 原生圖片管理 | 均支援 |
| Computer Use | 官方支援 | 官方支援 | 均支援 |
| Subagent | Codex 原生能力 | DSH 原生能力 | 均可利用 |
| 工程施工資產復用 | AES 既有基礎 | 需要新增接線 | Codex |
| Cordis／Creator | 非原生 DSH 產品機制 | 原生 | DSH |
| 版本遷移負擔 | 相對較低 | 本專案移植成本較高 | Codex |
| 1214 實際施工速度 | 未取得直接比較 | 未取得直接比較 | 不排名 |
| 1214 正式交付品質 | 未取得直接比較 | 未取得直接比較 | 不排名 |

## 6.1 摩擦稅應分成三類

### 第一類：Protocol Friction

API、SSE、工具呼叫格式、模型能力宣告

**已有官方低摩擦方案**

使用 DeepSeek Native Responses API＋專屬 Model Catalog，避免不必要的本地轉接。

---

### 第二類：Model-Harness Friction

Prompt、推理歷史、Cache、Compaction、Agent Loop

**仍存在設計差異**

DSH 原生整合較深入，但尚無足夠的 1214 同條件效能證據支持整體勝負。

---

### 第三類：System Integration Friction

Hermes、AES、FDE、CKRS、施工及驗收工具鏈

**目前 Codex 具有專案優勢**

AES 已經建立 Codex 工程基礎，DSH 尚需新增原生接線與資格化。

這是本回合最重要的工程分析框架。

使用者真正需要降低的，不只是模型與 Harness 之間的摩擦，而是整套 GENIE MAKER 從接收需求到完成驗收的總摩擦。

---

# 七、外部是否已有專為 Codex＋DeepSeek 最佳化的現成輪子？

有。但目前應將官方方案與第三方候選工具分級處理，不能因為某個 GitHub 專案宣稱支援 DeepSeek，就認定它已針對 1214 完成深度最佳化。

## 7.1 第一優先：DeepSeek Official Codex Integration

**DeepSeek Official Codex Setup**

(推薦導入)

## Setup Script v1.7.0

Codex 0.164+／官方 Responses API

提供模型能力目錄、原生協定、推理設定、Code Mode、Computer Use、Browser Use 及設定回復。

GENIE MAKER 裁決：P0 正式工程基線

[api-docs.deepseek.com](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com)

[api-docs.deepseek.com](https://api-docs.deepseek.com/guides/responses_api/?utm_source=chatgpt.com)

這是目前最值得採用的方案，因為它來自模型供應商本身，而且直接使用官方 API，不增加不必要的第三方 Runtime。

建議復用其模型目錄及接線規格，而不是自行重新設計一套 DeepSeek Provider。

## 7.2 第二優先：Codex DeepSeek Gateway

**Galaxy-Yearn／codex-deepseek-gateway**

npm v0.2.10／MIT License

提供 Reasoning Cache、Apply Patch Compatibility、Model Catalog、Session Resume、Compaction、中文 Prompt、Vision Adapter 及原生 Responses 轉發模式。

GENIE MAKER 裁決：P2 候選參考，不預設安裝

[github.com](https://github.com/Galaxy-Yearn/codex-deepseek-gateway?utm_source=chatgpt.com)

[npmjs.com](https://www.npmjs.com/package/@galaxy-yearn/codex-deepseek-gateway?utm_source=chatgpt.com)

這個專案確實處理了使用者所關心的多種摩擦問題，包括：

- 推理內容保存。
- 模型專屬 Catalog。
- Apply Patch 適配。
- Context Compaction。
- Session Resume。
- 中英文 Prompt。
- 原生 Responses API 轉發。

但是，其 GitHub 公開頁面在本次取得的快照中為 0 Stars、0 Forks、22 Commits；npm 資料也未顯示已有廣泛依賴者。

\[[GitHub - Galaxy-Yearn/codex-deepseek-gateway: Local Codex Responses API gateway for using DeepSeek models.](https://github.com/Galaxy-Yearn/codex-deepseek-gateway?utm_source=chatgpt.com); [@galaxy-yearn/codex-deepseek-gateway CDN by jsDelivr](https://www.jsdelivr.com/package/npm/%40galaxy-yearn/codex-deepseek-gateway?utm_source=chatgpt.com); [@galaxy-yearn/codex-deepseek-gateway](https://www.npmjs.com/package/%40galaxy-yearn/codex-deepseek-gateway?activeTab=dependencies&utm_source=chatgpt.com)\]

**因此不能把它鑑定為已獲成熟技術社群廣泛驗證的最佳方案。**

而且它的預設路線仍然是 Chat Completions Bridge。對已有官方 Responses API 的 1214 而言，直接加入這個 Gateway 會增加一個需要維護的 Runtime。

最合理的處置是保留為技術參考，針對具體缺陷蒸餾適用方案，不直接成為 H&amp;C 的必要依賴。

## 7.3 第三優先：Codex DeepSeek Harness Bridge

**WiscOBKenobi／codex-deepseek-harness-bridge**

透過 MCP 讓 Codex 保持主要模型及控制權，將選定的工程工作委派給 DSH＋DeepSeek。

GENIE MAKER 裁決：架構參考，不直接導入

[github.com](https://github.com/WiscOBKenobi/codex-deepseek-harness-bridge?utm_source=chatgpt.com)

這個方案的定位與使用者的需求不同。

它主要解決的是：

`Codex 主 Agent → DSH 子施工 Agent`

而使用者的目標是：

`Hermes 主調派 → Codex 或 DSH 施工`

此外，本次查得的 README 明確描述的是 1017 接線，未取得它已專門針對 1214 最佳化的證據。\[[GitHub - WiscOBKenobi/codex-deepseek-harness-bridge: Codex delegates coding tasks to DeepSeek through Harness and MCP, while keeping its own model. Optional Chinese monitoring UI.](https://github.com/WiscOBKenobi/codex-deepseek-harness-bridge?utm_source=chatgpt.com)\]

因此不應再增加一層 Codex-to-DSH Dispatcher，與 Hermes 的上層調派責任重疊。

## 7.4 第四優先：Vercel AI Gateway

**Vercel AI Gateway**

2026-12-14 正式新增 1214

支援 Codex 等 Coding Agent 接入指定的 1214 模型識別。

GENIE MAKER 裁決：外部備援候選

[vercel.com](https://vercel.com/changelog/deepseek-v4-1-flash-1214-now-available-on-ai-gateway?utm_source=chatgpt.com)

Vercel 已提供 `deepseek/deepseek-v4.1-flash-1214` 模型識別及 Coding Agent 接入方式。\[[DeepSeek V4.1 Flash 1214 now available on AI Gateway](https://vercel.com/changelog/deepseek-v4-1-flash-1214-now-available-on-ai-gateway?utm_source=chatgpt.com)\]

其價值主要在模型供應、指定模型路由及外部服務選擇，不是已經證明可以提高 Codex＋1214 的施工品質。

對使用者單人單機、最小充分架構而言，不建議預設加入額外雲端 Gateway。

## 7.5 外部輪子採用總表

| 外部方案 | 解決的主要問題 | 採用優先級 |
|--------|--------|--------|
| DeepSeek Setup v1.7.0 | 官方模型最佳化接入 | P0：採用 |
| Native Responses API | 協定摩擦 | P0：採用 |
| DeepSeek Model Catalog | 模型能力誤判 | P0：採用 |
| Codex Native Code Mode | 工具協作 | P0：採用 |
| DSH Native Adapter | 深層模型整合 | P1：H&amp;D 採用 |
| Codex DeepSeek Gateway | 特殊接線與歷史相容 | P2：候選 |
| Vercel AI Gateway | 外部供應與路由 | P2：備援候選 |
| Codex-to-DSH MCP Bridge | 跨 Harness 委派 | P3：僅參考 |
| 自建 DeepSeek API Proxy | 重複官方能力 | 不採用 |
| 自行 Fork Codex 核心 | 大量長期維護負擔 | 不採用 |

---

# 八、是否已有大量成熟技術者認可的 1214 專屬調校套件？

**截至本次研究，尚未取得足以支持「已有大量成熟、廣泛採用的 Codex＋1214 專屬最佳化套件」的證據。**

目前能明確辨識的生態方向是：

| 生態類別 | 成熟程度鑑定 |
|--------|--------|
| DeepSeek 官方 Codex 接入 | 已有具體可用方案 |
| 官方模型能力配置 | 已有 |
| 第三方 Gateway／Proxy | 已有多種技術路線 |
| 專屬 Reasoning／Cache 適配 | 已有實作候選 |
| 1214 專屬 System Prompt 最佳化 | 未取得充分公開比較證據 |
| 1214 專屬 Tool Schema 最佳化 | 官方已有配置，第三方證據有限 |
| 1214 專屬 Agent Loop 最佳化 | 未取得成熟共識 |
| Codex＋1214 完整最佳化套件 | 未取得廣泛採用證據 |
| Codex vs DSH 1214 同模型完整 Benchmark | 未取得合格直接比較 |

1214 自 12 月 14 日發布至本次研究日只有 12 天。

因此，本回合最值得導入的不是大量社群插件，而是**官方已經完成的原生模型接入方案，以及能夠避免重複工程的成熟既有能力**。

這也比追逐 GitHub 上剛出現的第三方最佳化工具，更符合使用者的長任務穩定性需求。

---

# 九、重新鑑定前回合的 Codex vs DSH Benchmark

本回合研究也發現，前回合使用的 Harness Leaderboard 比較資料，需要進一步修正其工程解讀。

截至 12 月 25 日的 Harness Leaderboard v0.1.24，公開方法包含：

- Codex 0.162.1。
- 透過 Benchmark Proxy 接入模型。
- Responses-to-Chat-Completions 轉換。
- 固定 Harness 版本及各自的 Prompt、工具。
- 每個任務執行三次。
- Terminal-Bench 2.1 與 DeepSWE v1.1。

\[[Harness Leaderboard](https://harness-hub-harness-leaderboard.hf.space/?__theme=system&effort=high&model=deepseek-v4.1-flash&weight=0&x=cost&y=macro&utm_source=chatgpt.com)\]

但目前 DeepSeek 官方推薦的 Codex 接入基線已經是：

**Codex 0.164+ ＋ Setup Script v1.7.0 ＋ Native Responses API。**

兩者不是同一個工程環境。

## 9.1 前回合數據的正確使用方式

| 比較項目 | 舊版 Benchmark | H&amp;C 新基線 |
|--------|--------|--------|
| 模型 | 較早 V4.1 Flash | 指定 1214 |
| Codex | 0.162.1 | 0.164+ |
| API 接線 | Benchmark Bridge | Native Responses |
| Model Catalog | Benchmark 配置 | DeepSeek 官方配置 |
| Code Mode | 舊評估條件 | 官方最新配置 |
| Computer Use | 非主要比較範圍 | 官方支援 |
| Hermes 調派 | 無 | 有 |
| AES 工程鏈 | 無 | 有 |

因此，前回合的舊版數據只能作為歷史參考。

不能把其成功率或成本差距直接套用至新版本 H&amp;C。

## 9.2 一項重要的反證

DeepSeek 官方發布的 1214 Coding Agent Benchmark，本身使用的是 Claude Code，而不是 DSH。\[[Change Log](https://api-docs.deepseek.com/updates/?release=deepseek-coder&utm_source=chatgpt.com)\]

這至少證明：

**DeepSeek 1214 的高階 Coding 能力並不依賴 DSH 才能展現。**

這不能證明 Codex 比 DSH 更好，但足以否定「非自家 Harness 必然造成重大效能損失」這種過度簡化的判斷。

---

# 十、GENIE MAKER 真正應優先降低的摩擦稅

整合原始 GENIE MAKER 設計與前回合 AES 重構規劃後，我認為應將工程最佳化的重點，從單純的模型 API 接入，提升為完整施工鏈的效率最佳化。

原始自舉藍圖要求 Hermes-first、Host-neutral、DSH-compatible、Maker-first、Native E2E、RealUse Dogfood，並明確要求不製作兩套核心。fileciteturn27file2

VAGF／QSRF 藍圖也要求先完成最小共同核心、Hermes＋Codex 原生接線，再接入 DSH Cordis 能力。fileciteturn27file0

這些原始要求與本回合發現高度一致。

## 10.1 避免多層重複 Planning

不推薦的工程鏈：

重複讀取、重複推理、重複拆解及多重上下文消耗。

推薦的工程鏈：

**Hermes**

理解 Owner 需求、調派工作

**CKRS＋PA Blueprint**

必要研究、一次正式施工契約

**Codex／DSH＋1214**

局部施工決策、原生工具執行

**AES-derived Assurance**

客觀成果驗收及 Effect Readback

不是取消 Codex 的原生規劃能力，而是避免它重新建造已經存在的上層正式工程規劃。

## 10.2 避免 Context Inflation

GENIE MAKER 不應在每次施工請求中，把以下內容全部重新注入：

- 完整 Owner 對話歷史。
- 全部 SWNF 設計文件。
- 完整 CKRS Research Report。
- 全部 AMBP 施工藍圖。
- 所有 Lane 的工程狀態。
- 全部驗收證據及過去日誌。

應使用既有 Intent Ledger、WorkOrder、Evidence Locator 與 JIT Context，將適用於當前施工範圍的資料交給 Codex 或 DSH。

這比單純追求更大的 Context Window，更符合長任務效率需求。

## 10.3 避免平行化過度疊加

## 多層平行化負載估算

互動式工程規劃示意，非實際 Benchmark

Hermes Lanes

> **滑桿**
>
> 無法取得目前的值。
>
> **範圍：** 1 至 10
>
> **步進值：** 1

每 Lane 施工 Agent

> **滑桿**
>
> 無法取得目前的值。
>
> **範圍：** 1 至 8
>
> **步進值：** 1

每 Agent 平行工具操作

> **滑桿**
>
> 無法取得目前的值。
>
> **範圍：** 1 至 8
>
> **步進值：** 1

---

施工 Agent 數量

理論同時工具操作上限

假設各層全部同時展開；不代表實際 API 請求量或工具一定同時執行。

[套用精簡協作示例]

對單人單機 Owner 而言，過度增加 Lane、Subagent 與 Swarm 規模，容易增加工作區衝突、API 併發壓力、重複研究及驗收負擔。

因此應讓 Hermes 負責上層平行工作，讓施工 Harness 負責必要的局部協作，讓 1214 負責工具層面的平行呼叫。

---

# 十一、建議新增 H&amp;C-DS Native Profile

本回合建議正式修訂 H&amp;C 的工程規格，但不新增另一套 GENIE MAKER 產品。

建議名稱：

**GENIE MAKER H&amp;C - DeepSeek Native Optimized Profile**

簡稱 `H&C-DS`。

其本質是一組受版本控制的原生接線、模型配置及工程契約，不是另一個 Agent Runtime。

## 11.1 最佳化後的完整技術棧

## 唯一 Owner

自然語言／非工程背景友善

**Hermes Agent**

Profile／Team／Kanban／Native Dispatch

### GENIE MAKER Shared Core

## H&amp;C-DS

Codex 0.164+

---

Official Setup v1.7.0

DeepSeek Model Catalog

Native Responses API

Code Mode

Native CUA

## H&amp;D

DSH Native

---

DeepSeek Adapter

Native Messages API

Reasoning Replay

Cordis／Creator

Native CUA

## DeepSeek V4.1 Flash 1214

共同指定模型基線

## 11.2 H&amp;C-DS 的最小新增工程範圍

| 工程項目 | 實作方式 |
|--------|--------|
| DeepSeek Provider | 復用官方設定 |
| Model Catalog | 復用官方 models.json |
| Responses Transport | 使用 Codex 原生能力 |
| Code Mode | 復用官方配置 |
| Computer Use | 復用原生能力 |
| Reasoning Effort | 使用原生配置 |
| Credential Management | 使用適用的安全憑證管理 |
| Model Identity Receipt | AES 工程收據擴充 |
| Native Event Readback | 復用 AES＋Codex |
| Context Binding | 復用 CKRS／PA Blueprint |
| Parallelism Policy | Hermes＋既有 Grant／Lease |
| Cost Telemetry | 復用現有觀測及 API 使用資料 |
| Configuration Rollback | 官方備份＋AES LKG |

不需要為了這次最佳化，再製作一套新的：

Agent Loop、Model Gateway、Memory Runtime、Scheduler、Tool Parser、Context OS 或 Subagent Manager。

---

# 十二、建議的 DeepSeek 1214 Reasoning 策略

官方接入文件以 High 作為預設推理等級，並提供多級 Reasoning Effort。這與一律使用 Max 的策略不同。

建議 GENIE MAKER 採用依工程風險與任務性質調節推理資源的方式。

| 工程任務 | 建議起始推理策略 |
|--------|--------|
| 查找檔案、簡單讀取 | Low |
| 格式修改、機械式重構 | Low／Medium |
| 一般功能施工 | High |
| 跨模組重構 | High |
| 複雜 RCA | High／更高等級 |
| 核心算法設計 | 更高等級 |
| 安全及 Authority 邊界 | 更高等級 |
| 客觀測試執行 | 以工具為主 |
| 驗收證據整理 | Low／Medium |
| 自舉架構重大決策 | 更高等級 |

這是建議的工程初始策略，不是已實測的 1214 最佳推理參數排名。

尤其要注意，Codex 與 DSH 的 Reasoning Effort 名稱及其實際 Provider 映射，不應僅憑文字名稱認定完全等價。

**降低不必要的推理回合，通常比要求所有施工 Agent 永遠使用最高推理等級，更符合單人 Owner 的成本控制需求。**

---

# 十三、模型凍結問題：1214 不等於 deepseek-flash 永遠固定

這是本回合另外發現的一個重要工程問題。

DeepSeek 官方說明，目前透過 `deepseek-flash` 即可使用最新 1214 模型，API 呼叫方式維持不變。\[[Change Log](https://api-docs.deepseek.com/updates/?release=deepseek-coder&utm_source=chatgpt.com)\]

但是，`deepseek-flash` 是服務端模型名稱，不是本地不可變的模型權重 Digest。

因此：

| 凍結項目 | 是否能完全凍結 |
|--------|--------|
| AES 原始碼 | 能 |
| Codex 版本 | 能 |
| 官方 Setup Script 版本 | 能 |
| Model Catalog 檔案 | 能 |
| Hermes Profile | 能 |
| 工程契約及 Oracle | 能 |
| DeepSeek API 設定 | 能 |
| 遠端 deepseek-flash 實際權重 | 不能僅靠模型別名保證 |

GENIE MAKER 應分開記錄：

- Requested Model。
- Provider。
- Resolved Model Identity（供應商有提供時）。
- Harness Version。
- Model Catalog Digest。
- API Endpoint。
- Reasoning Configuration。
- Tool Mode。
- Invocation Time。

否則即使 AES 與 Codex 完全凍結，遠端模型服務更新仍然會改變工程行為。

這項問題對 H&amp;C 與 H&amp;D 都存在，不是 Codex 獨有的摩擦稅。

---

# 十四、是否值得自行 Fork Codex，專門針對 1214 進行深度最佳化？

## 工程裁決：現階段不推薦

| 方案 | 工程收益 | 維護負擔 | 裁決 |
|--------|--------|--------|--------|
| 官方 Provider 配置 | 高 | 低 | 採用 |
| 官方 Model Catalog | 高 | 低 | 採用 |
| 原生 Code Mode | 高 | 低 | 採用 |
| 精簡施工 Prompt | 高 | 低 | 採用 |
| JIT Context Binding | 高 | 中低 | 復用 |
| 特定 Gateway 修補 | 特定場景有效 | 中 | 候選 |
| 自建協定轉換器 | 與官方能力重疊 | 中高 | 不採用 |
| 自建模型專屬 Agent Loop | 未證明必要 | 高 | 不採用 |
| Fork Codex 核心 | 未證明收益 | 極高 | 不採用 |
| 改用 DSH 原生接線 | 原生整合價值高 | 移植成本較高 | H&amp;D 階段採用 |

自行 Fork Codex 將會讓 GENIE MAKER 承擔 Codex 的安全更新、Tool API、Session、Sandbox、MCP、CLI、SDK、Computer Use 及版本相容性維護。

這與使用者希望快速迭代、最大化外部原生能力、不重複造輪子的要求相衝突。

更合理的做法是：

**優先採用官方 Codex＋DeepSeek 最佳化方案；需要更深入的 DeepSeek 原生能力時，使用 DSH，而不是將 Codex 重寫成另一個 DSH。**

---

# 十五、修訂後的自舉工程路線

本回合不推翻前回合 H&amp;C → H&amp;D 的裁決，而是將 H&amp;C 升級為官方模型最佳化版本。

## 15.1 工程施工優先順序

| 階段 | 工程內容 |
|--------|--------|
| P00 | 凍結 AES 原始全棧及既有缺陷紀錄 |
| P01 | 建立隔離的 H&amp;C Candidate |
| P02 | 採用 Codex 0.164+ 官方相容基線 |
| P03 | 導入 DeepSeek Setup v1.7.0 對應配置 |
| P04 | 導入 1214 原生 Model Catalog |
| P05 | 復用 AES Codex 施工及驗收接線 |
| P06 | Hermes Native Dispatch 接線 |
| P07 | JIT Context／精簡 WorkOrder |
| P08 | 分層平行化與成本控制 |
| P09 | H&amp;C-DS 正式成果資格化 |
| P10 | 由 H&amp;C-DS 建造 H&amp;D |
| P11 | 以共同工程契約比較兩個原生宿主 |
| P12 | 依實際工程價值決定預設施工宿主 |

P11 是正常的工程驗收與成果評估，不是要求使用者在目前選型階段停止決策。

**目前即可裁決 H&amp;C-DS 優先施工，不需要等待 H&amp;D 完成才開始。**

---

# 十六、與使用者原始意圖的對齊鑑定

| 使用者原始要求 | 本次方案對齊方式 |
|--------|--------|
| 唯一單人單機 Owner | 不增加額外常駐 Gateway |
| 非工程背景友善 | 官方配置封裝於 MAKER Profile |
| 快速開發迭代 | 最大化 AES Codex 資產復用 |
| Native E2E | 官方模型協定與原生工具 |
| 高自動化無人值守 | 精簡調派、恢復、正式成果驗收 |
| 最大化 DeepSeek 能力 | 官方模型專屬 Catalog |
| 最大化 Hermes 原生功能 | Hermes 負責上層調派 |
| 最大化施工 Harness 原生功能 | Codex／DSH 各自原生執行 |
| 多 Lane／Subagent | 分層使用，避免重複調派 |
| 不重複造輪子 | 不自建 API Proxy 或 Agent Loop |
| 低成本 | 減少重複推理、Context、Bridge |
| 高品質交付 | 保留 AES-derived Oracle／Assurance |
| 自舉及自進化 | AES → H&amp;C-DS → H&amp;D |
| 長期維護 | 單一 Shared Core |
| 語意及資料主權 | 保留 Owner Authority、Evidence、資料出口治理 |

原始 GENIE MAKER 討論也要求，開發 GENIE 與使用 GENIE 應儘量共享施工契約、Harness、Oracle 與 Recovery，而不是建立兩套自主工程框架。fileciteturn27file3

本次方案保持這項原意。

---

# 十七、工程必要性、價值性、可落地性裁決

以下為工程定性評級，不是 Benchmark 實測分數。

| 工程方案 | 必要性 | 價值性 | 可落地性 |
|--------|--------|--------|--------|
| DeepSeek 官方 Codex Setup | 極高 | 極高 | 高 |
| Native Responses API | 極高 | 極高 | 高 |
| 專屬 Model Catalog | 極高 | 極高 | 高 |
| 原生 Code Mode | 高 | 高 | 高 |
| H&amp;C-DS Profile | 高 | 極高 | 高 |
| JIT Context 精簡 | 極高 | 極高 | 高 |
| 分層平行化 | 高 | 高 | 高 |
| 推理資源分級 | 高 | 高 | 高 |
| Model Identity Receipt | 高 | 高 | 高 |
| DSH Native Adapter | 高 | 極高 | 中高 |
| 第三方 Gateway 預設常駐 | 低 | 低 | 中 |
| 專屬 Prompt 大規模重寫 | 低 | 未充分證明 | 中 |
| 自建 API Proxy | 低 | 低 | 中 |
| Fork Codex | 低 | 未充分證明 | 低 |

---

# 十八、研究證據來源與可信度

| 來源 | 日期／版本 | 主要證據 |
|--------|--------|--------|
| [api-docs.deepseek.com](https://api-docs.deepseek.com/updates/?utm_source=chatgpt.com) | 2026-12-14 | 1214、平行工具、Computer Use |
| [api-docs.deepseek.com](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com) | Setup v1.7.0 | 官方 Codex 專屬最佳化 |
| [api-docs.deepseek.com](https://api-docs.deepseek.com/guides/responses_api/?utm_source=chatgpt.com) | 現行文件 | 原生協定接線 |
| [github.com](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/llm/llm-deepseek/README.md?utm_source=chatgpt.com) | 現行原始碼文件 | Reasoning、Cache、Vision |
| [github.com](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/sdk/server/README.md?utm_source=chatgpt.com) | 現行原始碼文件 | Session、Token、Compaction |
| [harness-hub-harness-leaderboard.hf.space](https://harness-hub-harness-leaderboard.hf.space/?utm_source=chatgpt.com) | 2026-12-25 | 跨 Harness 評估方法 |
| [huggingface.co](https://huggingface.co/spaces/harness-hub/harness-leaderboard/blob/main/CHANGELOG.md?utm_source=chatgpt.com) | 12 月更新，含歷史紀錄 | 協定轉換及工具遺失反證 |
| [leanzero.net](https://leanzero.net/blog/deepseek-v4-1-flash-1214-benchmark?utm_source=chatgpt.com) | 2026-12-16 | 平行工具與實際工程效率 |
| [marktechpost.com](https://www.marktechpost.com/2026/12/14/deepseek-v4-1-flash-1214-computer-use/?utm_source=chatgpt.com) | 2026-12-14 | 1214 跨 Harness 支援 |
| [vercel.com](https://vercel.com/changelog/deepseek-v4-1-flash-1214-now-available-on-ai-gateway?utm_source=chatgpt.com) | 2026-12-14 | 1214 外部接入方案 |
| [github.com](https://github.com/Galaxy-Yearn/codex-deepseek-gateway?utm_source=chatgpt.com) | v0.2.10 | 第三方適配候選 |
| [github.com](https://github.com/WiscOBKenobi/codex-deepseek-harness-bridge?utm_source=chatgpt.com) | README 1017 基線 | 跨 Harness 委派參考 |

其中，官方來源能夠確認接線與設計能力；獨立 Benchmark 能夠確認限定工作負載的實際結果；第三方 Repository 能夠證明已有相關實作，但不能單憑 README 證明其品質或最佳化效益。

---

# 十九、最終高信心度裁決

## 裁決一：Codex 使用 DeepSeek 1214 是否存在摩擦稅？

**存在可辨識的 Harness 適配差異。**

歷史 Bridge 缺陷、工具呼叫遺失、重試放大及推理歷史保存問題，都證明這類摩擦具有實際工程意義。

但是，不能將歷史 Bridge 的缺陷直接算成目前官方 Native Responses 接線的摩擦稅。

## 裁決二：DSH 是否更能發揮 DeepSeek 1214 的原生能力？

**在原生模型接線深度及專屬能力整合方面，DSH 具有明確設計優勢。**

尤其是 Reasoning Replay、Thinking Signature、KV Cache、圖片管理及 Native Session 的整合。

但對實際施工速度、成功率、成本及正式交付品質，沒有充分的 1214 同條件對照證據支持 DSH 全面勝出。

## 裁決三：是否已有專門為 Codex＋1214 最佳化的可用輪子？

## 有，而且 DeepSeek 官方已經提供。

目前最值得使用的是：

**DeepSeek Official Codex Setup v1.7.0 ＋ Codex 0.164+ ＋ Native Responses API ＋ DeepSeek Model Catalog ＋ Code Mode。**

不是先加入大量第三方 Gateway 或自行修改 Codex 核心。

## 裁決四：是否應改變前回合 H&amp;C 優先的自舉策略？

**不應推翻，但應升級其模型接入規格。**

由原本的：

`Hermes + Codex + DeepSeek`

升級為：

`Hermes + Codex + DeepSeek Official Native Optimized Profile`

這是目前最符合 AES 資產復用、快速自舉及降低模型接入摩擦的工程路線。

---

# 二十、CKRS 研究執行狀態與限制

本回合已實際掛載讀取 CKRS 0.8.1 Research 與 Technical Investigation 技能，並依其來源追溯、工程反證、技術選型及證據分級方法執行研究。

仍有以下限制需要明確揭露：

- CKRS CLI Runtime、JIT DAG、Evidence Ledger、Report Audit 與 Manifest 未實際執行，不能宣稱完整 CKRS 機器驗證通過。
- 已重新檢索 MAKER 自舉藍圖、MAKER 討論、VAGF／QSRF 藍圖及討論的相關內容，但未逐一重讀全部 DOC-FF-00～19。
- 已完成官方文件、GitHub、技術專欄、Benchmark、npm 套件等來源的交叉比對；未取得足夠符合日期與指定組合的 ArXiv、影片及社群採用率資料，不能宣稱全面普查完成。
- 官方 Setup Script 與第三方套件未實際安裝執行，也未進行原始碼級安全審計。
- DSH 原生 Adapter 的部分比較依據為目前 Repository 技術文件，未逐項鎖定發布 Commit。
- AES 原有 CI 缺陷及依賴還原問題仍須保留在工程基線紀錄，不能因模型接入方案成熟而視為已修復。
- H&amp;C-DS 命名、推理分級、外部套件優先級及修訂施工路線，是本回合提出的候選工程決策，尚未經 Owner 正式核准。
- 未修改任何 AES、GENIE MAKER 或 SWNF 原始碼及正式設計文件。

**CKRS 研究狀態：`LIMITED`。**

這些限制不妨礙對官方接入方案及 H&amp;C-DS 優先路線作出明確工程選型，但不支持虛構零摩擦保證或 1214 的絕對效能排名。

---

# 二十一、最終總結

主人，本回合最重要的發現是：DeepSeek 官方已經主動為 Codex 提供專屬模型接入及能力配置。

這使 GENIE MAKER 不必在「使用成熟的 Codex 工程生態」與「充分使用 DeepSeek 模型能力」之間立即二選一。

## 最佳工程選型

**AES Frozen**

保留原始工程基線

# GENIE MAKER H&amp;C-DS

**Hermes＋Codex＋1214**

---

Official Setup v1.7.0

Native Responses API

DeepSeek Model Catalog

Native Code Mode／Computer Use

自舉建造

# GENIE MAKER H&amp;D

**Hermes＋DSH＋1214**

深層原生模型及 Cordis 能力

**ONE Shared Core**

保留兩條原生施工路線，不重複建造共同工程核心

最終建議裁決代碼：

```text
FREEZE_AES_BASELINE
ADOPT_HC_DS_FIRST
ADOPT_OFFICIAL_DEEPSEEK_SETUP_V1_7_0
ADOPT_NATIVE_RESPONSES_API
ADOPT_OFFICIAL_MODEL_CATALOG
ADOPT_NATIVE_CODE_MODE
MINIMIZE_CONTEXT_AND_PLANNING_OVERHEAD
NO_REDUNDANT_MODEL_GATEWAY
NO_CODEX_CORE_FORK
BOOTSTRAP_HD_USING_HC_DS
RETAIN_ONE_SHARED_CORE
NO_UNSUPPORTED_ZERO_FRICTION_CLAIM
```

**先使用 DeepSeek 官方已經最佳化的 Codex，最大化 AES 的既有工程資產；再透過 H&amp;C-DS 自舉建造 DSH 原生施工端。**

如此既能降低目前的工程遷移成本，又能保留未來充分利用 DeepSeek 自家 Harness 深層原生能力的發展空間。

## Prompt:
2026/12/26 上午11:49:58

你必須掛載使用「[$ckrs-0-8-1](app://Plugin_2bf5fa808f588191ba24d56e370a5795) 」，再執行以下研究任務。

任務目標：\
你必須整合前回合的「 鑑定、分析、評估、規劃 」，再對AES的REPO進行以下項目的「研究分析 + 交叉比對 + 鑑定評估」：\
"\
那是否先對現版的AES，先進行「DEEPSEEK 1214 & CODEX」的最佳協作工程調校?\
然後再對AES進行以維持現有能力表現為前提的「工程收斂（Engineering Convergence）、鏈路高效優化」，然後再進行AES重構升級為GENIE MAKER 「H&C」版?

註：我是用「OPENCODE GO」的模型供應方案，並非使用DEEPSEEK的原廠API；目前「OPENCODE GO」的模型供應方案API，已經可接入CODEX使用(整個AES就是這樣產出的)，但是尚未經過「DEEPSEEK 1214 & CODEX」最佳協作工程調校。\
"

任務要求：

你必須針對以上項目，進行網路搜索"2026年12月15日"以後的最新資料，搜索「DEEPSEEK 1214 & CODEX、Engineering Convergence」相關主題的「技術社群論壇(例如：GitHub 、ARXIV)、網站、影片、教學、專欄、部落格、專業研究」，並對「搜索資料」、「用戶原意、需求、痛點、要求、目標」、「REPO」進行「研究分析+交叉比對」，再對任務目標進行符合「技術社群成熟技術者共識、不自己重複造外部現有可用輪子、整合導入近2周討論熱度高的開源工具/方案/教學」的工程評估 / 鑑定 / 規劃。

你必須針對任務目標，對全部相關資料進行「研究分析+交叉比對」，再進行「客觀、中立、不帶預設立場」的鑑定、評估、高信心度裁決，不可用"如果、可能、須測試"的角度回答，最後以文字提出完整報告。

## Response:
2026/12/26 上午11:50:03 · gpt-6-2

> **⁨已搜尋⁩ ⁨⁨9⁩ 個網站⁩**
>
> 
>
> **⁨已搜尋⁩ ⁨⁨11⁩ 個網站⁩**
>
> 
>
> 運作了 34s

# AES × DeepSeek 1214 × Codex × OpenCode Go

## 工程協作調校、Engineering Convergence、鏈路高效優化暨 GENIE MAKER H&amp;C 自舉升級研究報告

**研究基準日：** 2026 年 12 月 26 日
**外部資料指定研究期間：** 2026 年 12 月 15 日以後
**研究對象：** [github.com](https://github.com/shw097-team/AES?utm_source=chatgpt.com)
**目標產品：** SWNF／GENIE MAKER H&amp;C
**實際模型供應鏈：** OpenCode Go → DeepSeek 1214 → Codex

# 一、核心工程裁決

主人，**我支持你提出的工程順序，而且建議將 AES 的工程收斂與鏈路高效優化，正式納入 GENIE MAKER H&amp;C 重構升級之前的獨立工程階段。**

但有一項重要修正：必須在調校之前保留 AES 原始基線，避免後續無法區分模型協作調校、AES 工程收斂及 H&amp;C 架構重構各自帶來的增益或退化。

建議採用以下四階段路線，而不是直接將現版 AES 重構為 GENIE MAKER。

Phase 0

## AES Frozen

保留原始版本、能力與工程成果基線

Phase 1 · 模型與 Harness 協作最佳化

## AES Tuned

**DeepSeek 1214 × Codex × OpenCode Go**

最佳化模型接線、上下文、推理、工具呼叫、快取、Session 與長任務協作。

不改變 AES 原有工程責任與產品功能。

Phase 2 · 工程收斂與鏈路優化

## AES Converged

**Capability-preserving Engineering Convergence**

消除重複實作、縮短施工鏈路、降低 Token 與工具成本、整合成熟外部原生能力。

以維持現有能力、品質及安全責任為硬性前提。

Phase 3 · 產品架構重構升級

## GENIE MAKER H&amp;C

**Hermes × Codex × ONE Shared Core**

以收斂後的 AES 作為工程能力供體及自舉施工基座，導入 GENIE 語意、產品編譯及受控演進能力。

### GENIE MAKER 自舉演進

H&amp;D 原生宿主及後續 SWNF／GENIE

這個順序的核心價值，是將原本混合在一起的三種工程問題分離：

| 工程問題 | 解決階段 |
|--------|--------|
| 模型與施工 Harness 協作不夠高效 | AES Tuned |
| 既有工程架構、治理及施工鏈路過重 | AES Converged |
| AES 與 GENIE MAKER 的產品定位及架構差異 | GENIE MAKER H&amp;C |

此路線也符合既有 SWNF 藍圖所確立的單人單機 Owner、Hermes-first、Host-neutral、Native E2E、成熟外部工具復用及自舉開發方向。fileciteturn0file21L5-L13

# 二、最重要的新發現：OpenCode Go 改變了最佳化的工程邊界

你本回合補充的模型供應條件非常重要。前回合研究的 DeepSeek 官方 Codex Setup，不能直接等同於你的實際施工環境。

你的現況不是：

`Codex → DeepSeek 官方 API`

而是：

`Codex → OpenCode Go Gateway → DeepSeek 1214`

因此，真正需要調校的是三方協作系統，而不只是 DeepSeek 與 Codex 的雙方配置。

## 2.1 最新外部資料交叉比對

| 來源 | 日期／時效 | 研究發現 |
|--------|--------|--------|
| [qcode.cc](https://qcode.cc/en/opencode-go-deepseek?utm_source=chatgpt.com) | 12 月 22 日 | 涵蓋 Codex、Hermes 等接入端，以及 Session ID、模型選擇、供應商限制 |
| [github.com](https://github.com/anomalyco/opencode/blob/dev/services/site/src/docs/content/console/models.mdx?utm_source=chatgpt.com) | 最新取得快照 | 已列出 1214 Standard 與 Fast 模型 ID |
| [reddit.com](https://www.reddit.com/r/DeepSeekHarness/comments/1yn6iin/bug_dsh_does_not_fetch_latest_opencode_gos/?utm_source=chatgpt.com) | 12 月 17 日 | 使用者回報 DSH 的 OpenCode Go 模型目錄更新延遲 |
| [privatebyte.com](https://privatebyte.com/blog/deepseek-v4-1-flash-1214-coding-agents?utm_source=chatgpt.com) | 12 月 17 日更新 | 涵蓋 Codex、OpenCode、Claude Code 的接入與輸出限制配置 |

\[[OpenCode Go DeepSeek: Flash &amp; Pro IDs, Shared Limits](https://qcode.cc/en/opencode-go-deepseek?utm_source=chatgpt.com); [opencode/services/site/src/docs/content/console/models.mdx at dev · anomalyco/opencode](https://github.com/anomalyco/opencode/blob/dev/services/site/src/docs/content/console/models.mdx?utm_source=chatgpt.com); [\[Bug\] DSH does not fetch latest OpenCode Go's DeepSeek Models](https://www.reddit.com/r/DeepSeekHarness/comments/1yn6iin/bug_dsh_does_not_fetch_latest_opencode_gos/?utm_source=chatgpt.com); [DeepSeek V4.1 Flash 1214 in Claude Code, Codex &amp; OpenCode](https://privatebyte.com/blog/deepseek-v4-1-flash-1214-coding-agents?utm_source=chatgpt.com)\]

其中，OpenCode 官方目錄已列出：

| 模型 | Model ID |
|--------|--------|
| DeepSeek V4.1 Flash 1214 | `deepseek-v4.1-flash` |
| DeepSeek V4.1 Flash 1214 Fast | `deepseek-v4.1-flash-fast` |
| DeepSeek V4 Pro | `deepseek-v4-pro` |

這三者不應被當成完全相同的施工配置。

## 2.2 不應直接套用 DeepSeek 官方完整配置

DeepSeek 官方 API 與 OpenCode Go 的差異涉及：

| 工程介面 | 最佳化責任 |
|--------|--------|
| Base URL | 使用實際 OpenCode Go 接入端 |
| Authentication | 保留 OpenCode Go 認證方式 |
| Model ID | 使用 OpenCode Go 的模型映射 |
| Responses／Chat Completions | 依實際可用協定接線 |
| Reasoning Replay | 確認 Gateway 傳遞語義 |
| Reasoning Effort | 依供應端實際支援等級 |
| Session ID | 保持任務內穩定且跨任務隔離 |
| KV Cache | 依供應商路由及快取行為 |
| Rate Limit | 依 Go 方案配額管理 |
| Streaming | 保持工具事件及中斷語義 |
| Context Compaction | 保留任務必要狀態 |
| Tool Calling | 保持完整呼叫及結果配對 |

本次還找到兩份較早的 OpenCode Go＋Codex 相容性紀錄，分別涉及 Responses 協定接入及本地協定轉換代理。兩份資料反映不同時期、不同模型的相容性差異，不能直接當作 1214 的當前配置規範。\[[codex-config/opencode-go/KNOWN-ISSUES.md at main · benenen/codex-config](https://github.com/benenen/codex-config/blob/main/opencode-go/KNOWN-ISSUES.md?utm_source=chatgpt.com); [Using your OpenCode Go plan's DeepSeek models in Codex CLI](https://www.reddit.com/r/opencodeCLI/comments/1x05kzs/using_your_opencode_go_plans_deepseek_models_in/?utm_source=chatgpt.com)\]

**因此，本回合裁決：採用 DeepSeek 官方最佳化設計作為技術供體，但保留 AES 已經成功運作的 OpenCode Go 接入鏈，不直接覆蓋現有配置，也不預先新增 Gateway。**

你已經透過這條供應鏈完成 AES 的開發，這是非常重要的 Owner 實際使用證據。沒有理由為了追求原廠配置形式上的一致性，先破壞已經可用的工程鏈路。

## 2.3 OpenCode Go 已正式更新至 1214

本回合取得了更具權威性的直接證據：

[github.com](https://github.com/anomalyco/opencode/issues/71003?utm_source=chatgpt.com)

(Done) **OpenCode Go 1214 更新**

1. **12 月 14 日**
   
   使用者指出 Go 的 Flash 模型仍然指向 1017，要求更新至 1214。
2. **12 月 15 日**
   
   OpenCode 成員確認 Go 模型目錄已更新，`deepseek-v4.1-flash` 指向 1214。
3. **12 月 17 日**
   
   DSH 使用者回報 OpenCode Go 新模型目錄尚未完整同步至 DSH。
4. **12 月 18 日**
   
   DSH 社群進一步指出其模型目錄來自 pi-ai 靜態目錄，而非即時取得 OpenCode Go 模型清單。

來源：OpenCode \#71003、DeepSeek Harness \#15966。

\[[\[FEATURE\]: Go: serve DeepSeek V4.1 Flash 1214 build · Issue \#71003 · anomalyco/opencode](https://github.com/anomalyco/opencode/issues/71003?utm_source=chatgpt.com); [\[Bug\] DSH does not fetch latest OpenCode Go's DeepSeek Models · deepseek-ai deepseek-harness · Discussion \#15966](https://github.com/deepseek-ai/deepseek-harness/discussions/15966?sort=old&utm_source=chatgpt.com)\]

這項發現進一步支持目前先保留 Codex 的工程決策。

對你而言，現在最重要的不是更換 Harness，而是充分發揮已經可以運作的 OpenCode Go＋Codex 施工鏈。

---

# 三、AES 現況與使用者真正的工程需求

## 3.1 AES 不只是一般 Coding Agent

依前回合 AES 研究及 SWNF 自舉藍圖，AES 的工程價值不只是生成程式碼，而是承擔自主工程施工、需求理解、任務執行、驗證、成果交付及工程治理等責任。

因此，AES 的工程收斂不能等同於一般 Repository 的：

- 刪除程式碼。
- 減少檔案數量。
- 壓縮 Prompt。
- 移除 Skills。
- 減少測試。
- 簡化目錄。

真正需要收斂的是**實現工程責任的方式**，而不是工程責任本身。

本回合直接存取 AES GitHub Repository 時遭遇存取阻礙，亦未取得可用的 GitHub Repository 讀取工具。因此，以下 AES 模組級規劃是根據前回合研究及現有專案契約提出的候選工程方案，不冒充本回合已完成逐檔原始碼稽核的結果。

## 3.2 使用者需求與工程策略對應

| Owner 原意／需求 | 對應工程策略 |
|--------|--------|
| 唯一、單人、單機 Owner | 降低操作與維護負擔 |
| 非專業工程使用者 | 自動化配置及故障診斷 |
| 快速工程迭代 | 縮短施工與驗收鏈路 |
| Native E2E | 優先復用 Codex 原生能力 |
| 無人值守長任務 | 保留持久狀態、恢復及終止機制 |
| 維持現有能力表現 | Capability-preserving Convergence |
| 不重複造輪子 | Native-first、Reuse-with-Exit |
| 持續自舉開發 | 先最佳化施工工具本身 |
| GENIE MAKER H&amp;C | Hermes-first、Codex 施工宿主 |
| OpenCode Go 訂閱 | 最佳化配額、快取及成功任務效率 |
| 未來 H&amp;D | 保留 Host-neutral 接線邊界 |
| SWNF 長期發展 | 保留語意主權與正式成果治理 |

這些策略符合既有自舉藍圖，以及 DOC-FF-16 的外部技術復用、可替換接線與退出治理原則。fileciteturn0file16L61-L90

---

# 四、最新技術研究：Engineering Convergence 是否正確？

## 4.1 Harness Engineering 的成熟工程思想

雖然以下三份資料早於本回合指定的 12 月 15 日，但具有重要的基礎工程價值，因此列為背景佐證，不計入近兩週的新研究成果。

| 來源 | 核心工程思想 |
|--------|--------|
| [openai.com](https://openai.com/index/harness-engineering/?utm_source=chatgpt.com) | Repository 可理解性、架構約束、自動化回饋、持續消除工程熵 |
| [martinfowler.com](https://www.martinfowler.com/articles/harness-engineering.html?utm_source=chatgpt.com) | Feedforward Guides、Feedback Sensors、確定性工具與模型推理分工 |
| [thoughtworks.com](https://www.thoughtworks.com/insights/blog/architecture/engineering-the-harness-a-practical-pattern-for-reliable-coding-agents?utm_source=chatgpt.com) | 施工前約束、施工後驗證、選擇性人類介入 |

\[[Harness engineering: leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/?utm_source=chatgpt.com); [Harness engineering for coding agent users](https://www.martinfowler.com/articles/harness-engineering.html?utm_source=chatgpt.com); [Engineering the harness: A practical pattern for reliable coding agents](https://www.thoughtworks.com/insights/blog/architecture/engineering-the-harness-a-practical-pattern-for-reliable-coding-agents?utm_source=chatgpt.com)\]

三份資料的共同工程方向，不是無限增加 Agent、Skills、治理流程或中介層，而是：

**讓 Agent 更容易理解工程環境，讓確定性工具承擔可以機械化的責任，讓回饋機制直接改善下一步施工。**

這與 AES 的 Engineering Convergence 高度一致。

## 4.2 12 月 16 日最新研究：AI 能寫程式碼，但能正確刪除程式碼嗎？

本回合搜尋到一份 12 月 16 日發布的研究索引：

《Coding Agents Can Write Code. Can They Delete It?》

研究提出 RepoDiet Benchmark，使用 Python Repository 的歷史清理任務，評估 Coding Agent 能否自行辨識應該移除的程式碼。

RepoDiet 首輪 Patch 完整移除目標比例

# 56.8%

搜尋取得的研究摘要數據；非 AES 或 DeepSeek 1214 專屬評估。

\[[Coding Agents Can Write Code. Can They Delete It?](https://zga-arxiv.unionpdf.com/pdf/2612.39207?utm_source=chatgpt.com#page=1)\]

這份資料的重要性，在於它指出程式碼刪除本身也是需要工程判斷的任務。

部分看似沒有用途的程式碼，仍承擔 Repository 內部不容易觀察到的外部契約或使用者責任。

本回合僅取得研究鏡像摘要，未獨立覆核原始論文與 RepoDiet 完整資料集，因此證據權重低於正式原始研究。

但其研究命題與 AES 的工程需求高度相關：

> AES 的工程收斂不能以刪除多少程式碼為主要成功指標，而必須以保留多少真實能力、消除多少不必要成本為成功指標。

## 4.3 12 月 16 日最新研究：Context Compaction

另一份近期研究索引：

《Transparent Context Compaction Improves Commitment Adherence and Reduces Confident Errors in Coding Agents》

arXiv:2610.20116v2，12 月 16 日修訂。

該研究探討長任務中的上下文壓縮，提出保留重要原文、明確標記被壓縮資訊，並提供資訊恢復機制的方法。\[[Transparent Context Compaction Improves Commitment Adherence and Reduces Confident Errors in Coding Agents](https://zga-arxiv.unionpdf.com/pdf/2610.20116?utm_source=chatgpt.com#page=1)\]

其對 AES 的工程啟示是：

- 不應讓一般 Session Summary 取代 Owner 原始意圖。
- 不應在壓縮上下文時遺失已核定需求及工程承諾。
- 不應把所有歷史資料反覆注入每一輪模型呼叫。
- 應讓重要狀態具有穩定定位及按需恢復能力。

這也與 GENIE DOC-FF-11 所定義的 ContextPacket、Knowledge truth、Retrieved Evidence、Persistent Memory 責任分離原則一致。fileciteturn0file11L48-L54

## 4.4 綜合技術裁決

| 工程方法 | 裁決 |
|--------|--------|
| Harness Engineering | 採用 |
| Context Engineering | 採用 |
| Capability-preserving Refactoring | 採用 |
| Deterministic-first Execution | 採用 |
| Native Tool Reuse | 採用 |
| Evidence-driven Simplification | 採用 |
| 無目標的全域程式碼清理 | 否決 |
| 以減少 LOC 為唯一目標 | 否決 |
| 全量 Context 注入 | 否決 |
| 無限制增加 Multi-Agent | 否決 |
| 為追逐新工具而更換可用工具鏈 | 否決 |

**Engineering Convergence 是正確的工程方向，但它不是一個已具有統一產業標準的單一框架。**

本報告將其定義為一種能力保真、成本降低、責任收斂、原生復用的工程方法，而非宣稱存在一套必須安裝的同名框架。

---

# 五、Phase 0：AES Frozen 原始工程基線

這一階段應保持極薄，不應發展成另一套龐大的治理工程。

## 5.1 凍結內容

| 基線項目 | 保存內容 |
|--------|--------|
| Git Baseline | 原始 Commit SHA、Tag、工作區狀態 |
| Provider Baseline | OpenCode Go 實際模型及接入設定 |
| Harness Baseline | Codex 版本、Model Catalog、功能設定 |
| Capability Baseline | 現有可用功能及工程責任 |
| Workflow Baseline | 現有施工、驗收、恢復鏈路 |
| Toolchain Baseline | Skills、MCP、Plugins、CLI、外部工具版本 |
| Performance Baseline | Token、耗時、模型呼叫、工具呼叫 |
| Assurance Baseline | 既有測試、Oracle、驗收及回復證據 |

認證金鑰不應進入 Git 或研究紀錄。

## 5.2 為何不能跳過 Frozen？

因為調校完成之後，原本 AES 的能力表現將不再容易重建。

你需要明確區分：

| 比較 | 衡量目的 |
|--------|--------|
| AES Frozen → AES Tuned | 模型與 Harness 協作增益 |
| AES Tuned → AES Converged | 工程收斂及鏈路優化增益 |
| AES Converged → H&amp;C | 產品重構及架構升級增益 |

這樣才能避免三種變更混在一起，造成錯誤的 RCA。

---

# 六、Phase 1：AES Tuned

## DeepSeek 1214 × Codex × OpenCode Go 最佳協作工程調校

這一階段不重構 AES 的業務架構，主要最佳化施工環境。

## 6.1 最新 DeepSeek 官方 Codex Setup 的技術價值

DeepSeek 官方 Codex 整合文件目前列出的配置包含：

| 原生能力 | 官方配置方向 |
|--------|--------|
| Codex 版本 | 0.164 或更新版本 |
| Setup Script | v1.7.0 |
| Model Catalog | 模型能力專屬描述 |
| Tool Mode | Code Mode |
| Apply Patch | Freeform 工具格式 |
| Reasoning Effort | 多級推理設定 |
| Computer Use | Node REPL 相關配置 |
| Browser Use | 原生工具整合 |
| Alpha Search | 官方獨立搜尋服務 |
| Context Window | 模型目錄專屬設定 |
| Responses API | DeepSeek 原廠原生支援 |

來源：[api-docs.deepseek.com](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com)。另有 12 月 19 日取得的文件鏡像紀錄。\[[Integrate with Codex](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com); [deepseek-docs/content/en/quick\_start/agent\_integrations/codex.md at main · thevibeworks/deepseek-docs](https://github.com/thevibeworks/deepseek-docs/blob/main/content/en/quick_start/agent_integrations/codex.md?utm_source=chatgpt.com)\]

但這些功能不是全部都應直接啟用。

## 6.2 官方配置移植裁決

| 配置／能力 | AES Tuned 處置 |
|--------|--------|
| DeepSeek 原廠 API Base URL | 不移植 |
| DeepSeek 原廠 API Key | 不移植 |
| OpenCode Go 既有接入 | 保留 |
| 1214 Model Catalog | 適配移植 |
| Reasoning Effort | 依實際供應端映射 |
| Apply Patch Tool Format | 優先適配 |
| Code Mode | 優先候選 |
| 原生 Computer Use | 按實際任務需求導入 |
| 原生 Browser Use | 按實際任務需求導入 |
| Alpha Search | 不預設移植 |
| Node REPL | 按需開啟 |
| Session 配置 | 保留及最佳化 |
| 官方 Setup 一鍵安裝 | 不直接執行 |
| 官方配置備份方法 | 採用 |

尤其是 Alpha Search，屬於 DeepSeek 原廠服務接線的一部分，不能假設 OpenCode Go 訂閱包含相同權益。

## 6.3 建議的施工模型分工

不建議所有工程任務一律使用 Max，也不建議一律使用 Fast。

| 任務類型 | 建議模型／推理策略 |
|--------|--------|
| 檔案定位、搜尋、簡單讀取 | Flash，低推理 |
| 格式化、機械化修補 | 確定性工具優先 |
| 一般功能施工 | Flash，適中推理 |
| 跨模組重構 | Flash，高推理 |
| 複雜 RCA | Flash，高推理 |
| 架構與高風險契約分析 | 高推理，獨立驗證 |
| 大量可平行低風險任務 | Fast 候選 |
| Regression Test | 確定性測試工具 |
| 正式成果驗收 | Oracle＋獨立 Checker |
| 長任務恢復 | 原生 Session＋必要持久狀態 |

上述分工是建議的初始策略，不是已取得 AES 實測結果的最佳參數表。

## 6.4 Context Engineering

建議 AES Tuned 採用四層上下文供應模式。

**L0｜Always-on 最小核心**

Owner 意圖、權限邊界、不可破壞契約、任務終止規則。

**L1｜Task-local Context**

當前任務需求、相關模組、施工範圍、驗收 Oracle。

**L2｜JIT Retrieved Context**

按需取得 Repository、Skills、歷史決策、外部文件及證據。

**L3｜Persistent Evidence**

任務紀錄、Commit、測試結果、Checkpoint、正式成果及可恢復狀態。

只讓 L0 與當前必要 L1 常駐模型上下文；L2、L3 按需取得。

這個方向比單純增加 Context Window 更重要。

Context Window 是容量；Context Engineering 才決定有效資訊的比例。

## 6.5 OpenCode Go 配額最佳化

由於你使用的是模型訂閱供應方案，因此 AES 的成本函數不能只看美元／Token。

更適合你的指標是：

$$
E_{\text{Go}}=
\frac{\text{正式驗收成功的任務數}}
{\text{實際消耗的訂閱配額}}
$$

同時追蹤：

| 指標 | 目的 |
|--------|--------|
| Accepted Tasks / Quota | 訂閱使用效率 |
| Tokens / Accepted Task | 模型使用效率 |
| Tool Calls / Accepted Task | 工具鏈效率 |
| Retry / Accepted Task | 施工可靠性 |
| Time / Accepted Task | 工程速度 |
| Owner Interventions | 無人值守能力 |
| Recovery Success | 長任務可靠性 |

其中配額應採用 OpenCode Go 實際提供的計量單位，不自行假定 Token 與配額的固定換算關係。

---

# 七、Phase 2：AES Converged

## 能力保真的工程收斂與鏈路高效優化

我建議將這一階段正式命名為：

**Capability-Preserving Engineering Convergence &amp; Execution Path Optimization**

簡稱 AES Converged。

## 7.1 工程收斂的八個維度

## 7.2 工程責任的六種處置

每一項 AES 現有能力、模組、Skill、Workflow 或外部接線，都應進入同一個處置分類。

| 處置 | 工程含義 |
|--------|--------|
| KEEP | 原樣保留有效實作 |
| SIMPLIFY | 簡化實作，不改變契約 |
| MERGE | 合併重複責任 |
| DELEGATE | 委派給成熟原生工具 |
| REPLACE | 以等價或更好的實作替代 |
| RETIRE | 移除已證明沒有必要的實作 |

這六種處置比直接要求 AI「全面精簡 AES」更安全，也更容易獲得高品質結果。

## 7.3 哪些責任不能因收斂而消失？

| 工程責任 | 裁決 |
|--------|--------|
| Owner Intent Authority | 必須保留 |
| Requirement Traceability | 必須保留 |
| 任務執行狀態 | 必須保留 |
| 工具權限控制 | 必須保留 |
| 非冪等操作保護 | 必須保留 |
| 獨立驗收 Oracle | 必須保留 |
| Regression Preservation | 必須保留 |
| Effect Readback | 必須保留 |
| Evidence Provenance | 必須保留 |
| Checkpoint／Resume | 必須保留 |
| Rollback／LKG | 必須保留 |
| 正式發布權威 | 必須保留 |

可以合併其實作，可以將部分責任委派給 Codex、Git、CI 或成熟工具，但不能因為程式碼減少而取消原有工程責任。

這也符合 GENIE DOC-FF-15 對 Execution、Acceptance、Evidence、Release、Readback 的責任分離。fileciteturn0file15L81-L87

---

# 八、鏈路高效優化：比程式碼精簡更重要

AES Converged 最值得投入的，不一定是減少原始碼，而是降低每次成功施工所經過的無效鏈路。

以下為建議的工程鏈路示意，不是本回合對 AES 現行 Runtime 的實測拓撲。

## 8.1 應消除的低效鏈路型態

### 典型高摩擦施工鏈路

## 8.2 建議的收斂後鏈路

### AES Converged 目標鏈路

**Owner Intent → Task Contract**

**JIT Context＋Native Codex Dispatch**

**Native Execution**

模型、CLI、工具、確定性測試

**Evidence＋Independent Oracle**

**Accepted Result＋Reusable Learning**

核心原則：

**不減少必要的工程判斷，而是減少同一工程判斷被重複執行的次數。**

## 8.3 十項優先優化對象

| 優先級 | 優化對象 | 工程方向 |
|--------|--------|--------|
| P0 | 重複模型呼叫 | 合併等價判斷 |
| P0 | 重複 Context 注入 | JIT Retrieval |
| P0 | 重複驗收證據生成 | Evidence Once |
| P0 | 重複工程權威 | Single Authority |
| P1 | 多層工具轉譯 | Native Tool Dispatch |
| P1 | 不必要的 Agent Handoff | Direct Execution |
| P1 | 無效 Retry | Failure-class-aware Retry |
| P1 | 全量 Repository 掃描 | Targeted Search |
| P2 | 重複格式轉換 | Typed Native Payload |
| P2 | 重複狀態儲存 | Canonical State Reference |

這些是優先調查與施工的目標類別，不代表已確認 AES 存在全部十項缺陷。

---

# 九、外部成熟工具與開源方案選型

你要求整合近兩週高熱度開源工具，但對 AES 而言，最重要的是避免因導入新工具而重新造成架構膨脹。

本回合將外部技術分為三類：

- 已有充分相關性，優先復用。
- 有具體工程價值，按 Repository 缺口導入。
- 研究價值高，但不宜直接加入正式依賴。

## 9.1 建議工具選型矩陣

| 工具／方案 | 用途 | 裁決 |
|--------|--------|--------|
| [api-docs.deepseek.com](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com) | 模型專屬配置供體 | 適配復用 |
| [github.com](https://github.com/openai/codex?utm_source=chatgpt.com) | 原生施工 Harness | 核心保留 |
| [opencode.ai](https://opencode.ai/docs/go/?utm_source=chatgpt.com) | 模型供應 | 核心保留 |
| [github.com](https://github.com/anomalyco/models.dev?utm_source=chatgpt.com) | 模型目錄參考 | 優先復用 |
| [git-scm.com](https://git-scm.com/?utm_source=chatgpt.com)／Git Worktree | 隔離施工及回復 | 原生優先 |
| [github.com](https://github.com/BurntSushi/ripgrep?utm_source=chatgpt.com) | 高效程式碼搜尋 | 優先復用 |
| [github.com](https://github.com/ast-grep/ast-grep?utm_source=chatgpt.com) | AST 結構搜尋及重構 | 按需導入 |
| [github.com](https://github.com/semgrep/semgrep?utm_source=chatgpt.com) | 結構規則及安全掃描 | 按需導入 |
| [github.com](https://github.com/webpro-nl/knip?utm_source=chatgpt.com) | JS／TS 未使用依賴分析 | 語言適用時導入 |
| [github.com](https://github.com/astral-sh/ruff?utm_source=chatgpt.com) | Python Lint、格式及部分冗餘分析 | 語言適用時導入 |
| [github.com](https://github.com/pytest-dev/pytest?utm_source=chatgpt.com) | Python 回歸測試 | 語言適用時復用 |
| [github.com](https://github.com/open-telemetry?utm_source=chatgpt.com) | 標準化觀測資料 | 有觀測缺口時導入 |
| RepoDiet | 程式碼刪除能力研究 | 方法參考 |
| Transparent Compaction | 長任務上下文研究 | 方法參考 |
| [github.com](https://github.com/NousResearch/hermes-agent?utm_source=chatgpt.com) | H&amp;C 原生智慧體宿主 | Phase 3 導入 |
| [github.com](https://github.com/deepseek-ai/deepseek-harness?utm_source=chatgpt.com) | H&amp;D 原生施工宿主 | 後續戰略保留 |

其中 Git、ripgrep、ast-grep、Semgrep、Knip、Ruff 等屬於成熟工具候選，並非本回合已證實在近兩週取得最高討論熱度的工具。

在未讀取 AES 完整依賴清單及語言構成前，不應宣告這些工具全部需要新增安裝。

## 9.2 不建議新增的架構

| 技術類別 | 本階段裁決 |
|--------|--------|
| 新建通用 LLM Gateway | 不預先建造 |
| 新建通用 Agent Framework | 不建造 |
| 新建通用 Workflow Engine | 不建造 |
| 新建自製 Vector Database | 不建造 |
| 新建獨立 Session Engine | 不預先建造 |
| 新建完整 Observability Platform | 不預先建造 |
| 新建 Multi-Agent Orchestrator | 不預先建造 |
| 新建一套平行驗收系統 | 否決 |
| 全量 LangChain／LangGraph 導入 | 不作必要依賴 |
| 全量 Langfuse 導入 | 不作必要依賴 |

這些工具本身不一定不好，但它們不是 AES 工程收斂的預設答案。

**一套為了消除工程複雜度而引入更多工程複雜度的方案，通常違背本階段原意。**

---

# 十、AES 工程收斂的數學化決策原則

我建議使用多目標約束最佳化，而不是單一綜合分數決定工程成功。

令：

$$
x=\text{AES 的工程配置及實作方案}
$$

目標為：

$$
\min_x
\begin{bmatrix}
T(x)\\
Q(x)\\
R(x)\\
H(x)\\
M(x)
\end{bmatrix}
$$

其中：

| 符號 | 意義 |
|--------|--------|
| $T$ | 每次成功任務耗時 |
| $Q$ | 每次成功任務消耗配額 |
| $R$ | 重試及失敗恢復成本 |
| $H$ | Owner 人工介入成本 |
| $M$ | 系統維護及工程複雜度 |

同時滿足：

$$
C_i(x)\geq C_i(x_0)-\epsilon_i
$$

$$
S_j(x)=1
$$

其中 $C_i$ 代表各項能力及品質表現，$x_0$ 為 Frozen 基線；$\epsilon_i$ 為 Owner 核准的非劣化容許範圍，安全與必要契約則以 $S_j$ 作硬性約束。

這個設計的重要性是：

**不能用大量 Token 節省，抵銷一項必要工程能力的消失。**

上述公式是本回合提出的工程決策模型，不是 AES 現有算法，也不需要為此另外建造一套數學最佳化引擎。

---

# 十一、AES Tuned 與 AES Converged 的量化驗收

## 11.1 建議工程目標

以下為候選工程 KPI，不是預測或已測得的改善幅度。

### 候選工程改善目標

相對各階段基線，越高代表預期節省目標越大

---

必要工程能力保留率

**100%**

必要安全契約保留率

**100%**

這些數字是我為施工規劃提出的初始目標，尚未經 Owner 核定，不應被當作必然可以達到的實測結論。

## 11.2 必須使用真實工程任務

建議選擇 AES 曾經完成的真實工程任務，形成小型、固定、可重跑的 Golden Task Corpus。

| 任務類型 | 主要驗收內容 |
|--------|--------|
| 新功能施工 | 功能及契約完整性 |
| Bug 修補 | 根因修復及回歸 |
| 跨模組重構 | 行為保持 |
| 複雜需求理解 | Owner Intent 保真 |
| 長時間施工 | 持續執行及終止 |
| 中斷恢復 | Checkpoint／Resume |
| 外部工具操作 | 權限及 Effect Readback |
| 失敗回退 | Rollback |
| 自舉工程 | AES 對自身的受控施工 |
| 成果交付 | 正式 Oracle 驗收 |

不需要為此建造一個全新的大型 Benchmark 平台。

優先復用 AES 現有測試、歷史工程成果、Git Commit 及真實任務紀錄。

## 11.3 互動式工程效率計算器

你可以用以下計算器理解，為什麼不能只看 Token 或單次任務耗時。

示例數據，可自行修改；非 AES 實測

**AES Frozen**

平均每次任務 Token

[無法取得輸入值]

正式驗收成功率：%

> **滑桿**
>
> 無法取得目前的值。
>
> **範圍：** 10 至 100

平均耗時（分鐘）

[無法取得輸入值]

**AES Converged**

平均每次任務 Token

[無法取得輸入值]

正式驗收成功率：%

> **滑桿**
>
> 無法取得目前的值。
>
> **範圍：** 10 至 100

平均耗時（分鐘）

[無法取得輸入值]

---

每次成功任務 Token 改善

# %

→

每次成功任務耗時改善

# %

→  分鐘

---

[重設示例]

---

# 十二、Phase 3：AES Converged → GENIE MAKER H&amp;C

## 12.1 為什麼應先收斂，再重構？

因為 AES 是工程能力供體，而 GENIE MAKER 是具有不同產品定位的新系統。

直接將 AES 全部移植到 H&amp;C，會同時繼承：

- 有價值的工程能力。
- 歷史施工決策。
- 重複的治理機制。
- 舊工具鏈的限制。
- 舊架構的耦合。
- 尚未最佳化的施工成本。

先完成 AES Converged，可以將真正有價值的工程能力與歷史實作包袱分離。

## 12.2 H&amp;C 目標架構

## OWNER

唯一語意與正式決策權威

## GENIE MAKER

產品編譯、自舉、工程工作面

### ONE Shared Core

SWNDF／Intent／Authority／Artifact／Acceptance／Evolution

### Hermes

智慧體宿主、互動、長任務、原生能力

### Codex

原生工程施工 Harness

**OpenCode Go**

DeepSeek 1214／其他已准入模型

---

**AES Converged 工程能力供體**

可重用施工契約、驗收、工具、恢復與工程經驗

這是候選邏輯架構，不代表所有 Core 能力都要在 H&amp;C 首版完整實作。

## 12.3 AES 與 H&amp;C 的責任轉移

| 工程責任 | AES Converged | H&amp;C |
|--------|--------|--------|
| Coding Agent | Codex | Codex |
| 模型供應 | OpenCode Go | OpenCode Go |
| 個人智慧體宿主 | 現有接線 | Hermes 原生優先 |
| 工程施工 | 保留及收斂 | 復用 |
| Owner Intent | 保留 | Shared Core 語意化 |
| 工程 Artifact | 保留 | GENIEArtifact 接線 |
| 驗收 Oracle | 保留 | 共用正式成果契約 |
| 工程狀態 | 收斂 | Host-neutral |
| 長任務 | 保留及優化 | Hermes＋Codex 原生協作 |
| 自舉能力 | 工程自舉 | 產品自舉 |
| 受控演進 | 保留責任 | GENIE Evolution |
| DSH 接入 | 非必要 | H&amp;D 後續擴充 |

這條路線符合 SWNF 藍圖的「先建立最薄共同語意核心，再利用 MAKER 自舉其他宿主」的原始方向。fileciteturn0file21L5-L13

---

# 十三、完整工程施工 Roadmap

建議以成果 Gate 而非固定日曆控制進度。

## W0

**AES Frozen**

保存 Git、配置、能力、測試及性能基線。

Exit：Baseline Recorded

---

## W1

**Provider／Model Qualification**

確認 OpenCode Go 模型版本、協定、Session、工具及推理配置。

Exit：Provider Contract Qualified

---

## W2

**AES Tuned**

完成 Model Catalog、Context、Code Mode、工具及長任務調校。

Exit：Tuned Non-regression Accepted

---

## W3

**AES Engineering Census**

建立能力、責任、依賴、呼叫鏈與成本熱點清單。

Exit：Convergence Plan Accepted

---

## W4

**AES Converged**

分批合併、簡化、委派、替換及退役冗餘實作。

Exit：Capability Parity＋Efficiency Gain

---

## W5

**H&amp;C Thin Vertical Slice**

Hermes 原生接線、Codex 施工、最薄 Shared Core。

Exit：Native E2E RealUse

---

## W6

**GENIE MAKER H&amp;C**

完成首個真實產品自舉與正式驗收閉環。

Exit：Maker Bootstrap Accepted

---

## W7

**H&amp;D Native Evolution**

以 H&amp;C 自舉 DSH 原生接線，共用成果契約與 Shared Core。

Exit：Host Parity Qualified

這個 Roadmap 不應被擴張成八套獨立工程框架。每一 Wave 只是不同施工目的及驗收邊界。

---

# 十四、三種工程路線交叉評估

| 評估維度 | 直接重構 H&amp;C | 先收斂再重構 | 先調校、再收斂、再重構 |
|--------|--------|--------|--------|
| 初期施工速度 | 快 | 中 | 中 |
| 模型協作最佳化 | 未獨立處理 | 未獨立處理 | 獨立處理 |
| 歷史包袱移植風險 | 高 | 低 | 低 |
| 問題根因定位 | 困難 | 中 | 清楚 |
| 工程能力保真 | 較難控制 | 較容易 | 較容易 |
| OpenCode Go 適配 | 未優先處理 | 未優先處理 | 優先處理 |
| 自舉施工效率 | 原有基線 | 收斂後改善目標 | 兩階段改善目標 |
| 回退及比較能力 | 較弱 | 中 | 強 |
| 單人單機維護 | 較不利 | 有利 | 有利 |
| 長期架構品質 | 受歷史實作影響 | 較佳 | 較佳 |
| 整體工程決策 | 不推薦 | 次選 | **推薦** |

這是工程策略的定性比較，不是三條路線已經完成實驗後的量化排名。

第三條路線的主要缺點是，容易讓前置最佳化無限延長。因此 AES Tuned 與 AES Converged 必須有明確停止條件，達成能力保真與有價值的效率增益後，即轉入 H&amp;C，不追求理論上的完美 AES。

---

# 十五、CKRS 0.8.1 研究狀態及證據限制

(LIMITED) **工程策略研究已完成；完整 Repo 鑑定未閉合**

| 研究項目 | 執行狀態 |
|--------|--------|
| CKRS 0.8.1 Technical Investigation Skill | 已實際讀取 |
| 前回合研究整合 | 已執行 |
| SWNF 專案契約交叉比對 | 已執行相關範圍 |
| 12 月 15 日後外部資料搜尋 | 已執行 |
| OpenCode Go 1214 更新證據 | 已取得 |
| DeepSeek 官方 Codex 配置研究 | 已取得 |
| 近期 Engineering Convergence 相關研究 | 已取得部分摘要 |
| AES Repo 本回合直接存取 | BLOCKED |
| AES 完整 Commit／Tree／Source Audit | 未完成 |
| AES Runtime 實際配置讀取 | 未完成 |
| CKRS CLI Runtime／Evidence Ledger | 未執行 |
| 近兩週 KOL／影片／工具熱度排名 | 未取得充分統計 |
| 真實 AES A/B 工程評估 | 未執行 |
| 正式原始碼修改 | 未執行 |

需要特別揭露：

本回合沒有取得 AES 現版 Commit SHA、完整原始碼、真實 Codex 配置、Session Trace、工具呼叫統計及性能數據。因此，不能宣稱已經確認 AES 中哪一個具體函數、模組或 Skill 屬於冗餘，也不能宣稱某一配置已經是實測最佳配置。

本報告中的四階段命名、八個施工 Wave、初始 KPI、上下文分層、工具候選及 H&amp;C 邏輯架構，均為我提出的工程規劃決策，尚未經 Owner 正式核定。

這些限制不影響對**施工順序**作出明確推薦，但會限制對**具體原始碼處置與實際性能增益**的裁決強度。

---

# 十六、最終工程裁決

主人，綜合前回合 DeepSeek 1214＋Codex vs DSH 的研究、本回合 OpenCode Go 最新供應鏈資料、Harness Engineering、Context Engineering，以及 SWNF／GENIE MAKER 的原始設計意圖，我支持以下正式候選路線。

## AES Frozen

保留原始工程能力及基線

## AES Tuned

DeepSeek 1214 × Codex × OpenCode Go

模型與 Harness 最佳協作工程調校

## AES Converged

Engineering Convergence

能力保真 × 鏈路高效優化 × Native Reuse

# GENIE MAKER H&amp;C

Hermes × Codex × ONE Shared Core

## GENIE MAKER H&amp;D

受控自舉原生 DSH 施工能力

## SWNF／GENIE

## 最終裁決矩陣

| 工程命題 | 裁決 | 信心程度 |
|--------|--------|--------|
| 先保留 AES Frozen | 採用 | 高 |
| 先進行 1214＋Codex 協作調校 | 採用 | 高 |
| 保留 OpenCode Go 供應鏈 | 採用 | 高 |
| 直接套用 DeepSeek 原廠 API 配置 | 否決 | 高 |
| 適配官方 Model Catalog | 推薦 | 高 |
| 先工程收斂再產品重構 | 採用 | 高 |
| 將鏈路高效優化納入收斂 | 採用 | 高 |
| 保持現有工程能力及品質 | 硬性要求 | 高 |
| 以程式碼減少量作主要 KPI | 否決 | 高 |
| 原生外部成熟工具優先 | 採用 | 高 |
| 直接全量移植 AES 至 H&amp;C | 否決 | 高 |
| H&amp;C 優先自舉 | 推薦 | 高 |
| H&amp;D 原生路線 | 戰略保留 | 高 |
| AES 具體冗餘模組裁決 | 尚未鑑定 | 證據不足 |
| AES 實際性能改善幅度 | 尚未鑑定 | 證據不足 |

最終候選工程決策代碼：

```text
ADOPT_AES_FROZEN
ADOPT_AES_TUNED
ADOPT_AES_CONVERGED
ADOPT_EXECUTION_PATH_OPTIMIZATION

RETAIN_OPENCODE_GO
ADAPT_DEEPSEEK_OFFICIAL_CODEX_PROFILE
PREFER_NATIVE_CAPABILITY_REUSE
PRESERVE_EXISTING_CAPABILITIES
PRESERVE_INDEPENDENT_ASSURANCE

REJECT_BLIND_OFFICIAL_CONFIG_REPLACEMENT
REJECT_DUPLICATE_HARNESS_CONSTRUCTION
REJECT_UNBOUNDED_ENGINEERING_CLEANUP

ADOPT_GENIE_MAKER_HC_FIRST
RETAIN_HD_NATIVE_EVOLUTION
PRESERVE_ONE_SHARED_CORE

REPO_LEVEL_AUDIT_BLOCKED
RUNTIME_QUALIFICATION_NOT_RUN
ENGINEERING_STRATEGY_RECOMMENDED
```

## 最核心的工程思想

你現在不是單純要將 AES 升級成一個更強的 Coding Agent。

而是要先將 AES 本身轉化成一個**高效率、高品質、低摩擦、可持續自舉的工程生產工具**，再利用這個工具建造 GENIE MAKER，最後利用 GENIE MAKER 建造 SWNF／GENIE。

這樣，每一次對 AES 施工效率的改善，都有機會在後續大量 GENIE MAKER 與 SWNF 工程任務中持續產生累積效益。

**因此，先調校施工工具，再收斂工程體系，最後進行產品架構重構，是我目前最推薦的 SWNF／GENIE MAKER 自舉開發順序。**

## Prompt:
2026/12/26 下午3:02:32

你必須掛載使用「[$ckrs-0-8-1](app://Plugin_2bf5fa808f588191ba24d56e370a5795) 」，再執行以下研究任務。\
\
任務目標：\
你必須整合前回合的「 鑑定、分析、評估、規劃 」，再進行以下項目的「研究分析 + 交叉比對 + 鑑定評估」：\
"\
你必須整合前輪用戶對「CODEX 使用 DEEPSEEK V4.1 FLASH 1214 模型」最佳接入調整/調校的「初始原意、需求、痛點、目標」再整合規劃「**AES Tuned** ：**DeepSeek 1214 × Codex × OpenCode Go 最佳協作工程調校」，最後提出完整可行的方案。**
"

任務要求：

你必須針對以上項目，進行網路搜索"2026年12月15日"以後的最新資料，搜索「「CODEX 、DEEPSEEK V4.1 FLASH 1214 」相關主題的「技術社群論壇(例如：GitHub 、ARXIV)、官方建議/方案/套件、網站、影片、教學、專欄、部落格、專業研究」，並對「搜索資料」、「用戶原意、需求、痛點、要求、目標」、「AES REPO」進行「研究分析+交叉比對」，再對任務目標進行符合「技術社群成熟技術者共識、不自己重複造外部現有可用輪子、整合導入近2周討論熱度高的開源工具/方案/教學」的工程評估 / 鑑定 / 規劃。

## Response:
2026/12/26 下午3:02:42 · gpt-6-2

> **檢視 AES 專案說明文件**
>
> 
>
> **檢視 AGENTS.md 檔案內容**
>
> 
>
> **分析 AES 專案配置**
>
> 
>
> **檢視 AES 專案文件配置及編排器程式碼**
>
> 
>
> **⁨已搜尋⁩ ⁨⁨3⁩ 個網站⁩**
>
> 
>
> **⁨已搜尋⁩ ⁨⁨6⁩ 個網站⁩**
>
> 
>
> **⁨已搜尋⁩ ⁨⁨6⁩ 個網站⁩**
>
> 
>
> **⁨已搜尋⁩ ⁨⁨15⁩ 個網站⁩**
>
> 
>
> **尋找 ckrs.py 檔案**
>
> 
>
> **尋找 ckrs.py 檔案**
>
>
> **已處理**
>
> 
>
> 運作了 1m 2s

# AES Tuned：DeepSeek 1214 × Codex × OpenCode Go

## 最佳協作工程調校研究、鑑定與完整施工方案

**方案定位：GENIE MAKER H&amp;C 自舉開發前置工程**

主人，本回合必須將前幾輪研究的重點，從「選擇哪一套 Coding Agent Harness」，正式收斂至「如何充分發揮現有施工工具鏈的工程能力」。

你目前已經具備一項非常重要的實際工程成果：使用 OpenCode Go 的模型供應方案接入 Codex，並透過這套工具鏈完成 AES 的開發。

因此，AES Tuned 不應重新建造模型接入系統，也不應只是讓 Codex 能夠呼叫 DeepSeek 1214，而是要進一步改善模型與 Harness 在工具使用、推理、上下文、長任務、工程施工及成果驗收方面的協作效率。

本方案承接前回合已確立的施工方向：

**AES Frozen**

保留原始可用工程基線

本回合研究範圍

# AES Tuned

DeepSeek 1214 × Codex × OpenCode Go

模型、Harness、供應鏈、工具及工程協作調校

**GENIE MAKER H&amp;C**

目標架構導向重構

**H&amp;C Converged**

完整工程收斂及鏈路高效優化

**AES Tuned 的核心要求：以最少的前置工程投入，取得可直接繼承至 H&amp;C 的模型與 Codex 協作增益，不將本階段擴張成完整 AES 架構重構。**

# 一、AES 最新版本鑑定：本回合的重要新發現

本回合已成功透過 GitHub 讀取 AES Repository 的現行 README、AGENTS.md、pyproject.toml 及 orchestrator.py 原始碼。

AES 已經不是前幾輪研究所依據的 v1.1.0／AMBP r18，而是在今天（2026-12-26）升級至 **v1.1.1／AMBP r19**。

本回合直接讀取的 AES 基線

# AES v1.1.1

AMBP r19 · r19-20261226

(Repo 已讀取)

---

Requirements

# 159

DAG

# 238

Acceptance Cases

# 315

---

CKRS

**0.8.1**

PA-ASES Blueprint Compiler

**0.6.1**

PA-ASES FDE Stack

**0.5.1**

Python

**3.11+**

AES Python 外部依賴

**0（pyproject 宣告）**

Repo 宣告的發布證據仍限定為 TEST\_ENV\_ONLY，並未取得正式宿主真實性認證。

來源：[github.com](https://github.com/shw097-team/AES/blob/main/README.md?utm_source=chatgpt.com)、[github.com](https://github.com/shw097-team/AES/blob/main/AGENTS.md?utm_source=chatgpt.com)、[github.com](https://github.com/shw097-team/AES/blob/main/pyproject.toml?utm_source=chatgpt.com)。

## 1.1 AES r19 對調校方案的直接影響

AES r19 已經強化：

| 工程能力 | AES Tuned 的處置 |
|--------|--------|
| Intent Fidelity | 保留，不重新設計 |
| Owner Authority | 保留，不由模型自行覆寫 |
| Active Intent Atom Coverage | 保留 |
| Canonical Doctor | 直接復用 |
| Installed-cache Runtime Verification | 直接復用 |
| ABAR 13-axis | 保留既有驗收 |
| Write Scope Coverage | 不降低 |
| Release Gate | 保留 |
| Release Readback | 保留 |
| Single Canonical Writer | 保留 |

直接讀取的 [github.com](https://github.com/shw097-team/AES/blob/main/src/aes/orchestrator.py?utm_source=chatgpt.com#L1-L7) 也證實 AES 的 Orchestrator 是控制平面，負責 Activation、Grant、Lease、Ticket、Event、Delegation、Acceptance 等狀態轉換，而不是自行執行使用者的業務效果。

因此，**AES Tuned 應優先調校 Codex 宿主及模型供應層，不應重新修改 AES 的核心控制平面。**

這比前幾輪的抽象規劃更有明確的原始碼依據。

---

# 二、重新整合 Owner 的初始原意與需求

| 編號 | 原始需求／痛點 | AES Tuned 對應目標 |
|--------|--------|--------|
| R01 | Codex 原本主要面向 OpenAI 模型 | 降低跨模型 Harness 摩擦 |
| R02 | 使用 DeepSeek V4.1 Flash 1214 | 發揮 1214 原生 Agentic 能力 |
| R03 | 使用 OpenCode Go 訂閱 | 保留現有供應鏈 |
| R04 | AES 已經可正常施工 | 不破壞可用基線 |
| R05 | 提升工程能力 | 改善模型與工具協作 |
| R06 | 提升工程效率 | 降低無效推理、工具等待及重試 |
| R07 | 提升交付品質 | 保留獨立驗收及回歸 |
| R08 | 無人值守長任務 | 改善 Session、恢復及終止 |
| R09 | 唯一、單人、單機 Owner | 降低配置及維護負擔 |
| R10 | 不重複造輪子 | 復用 DeepSeek 官方方案與 Codex 原生能力 |
| R11 | 快速進入 H&amp;C 開發 | 不進行完整 AES Convergence |
| R12 | 未來持續自舉 | 調校成果可繼承至 H&amp;C |

本階段的最佳化目標不是讓 DeepSeek 1214 消耗最多推理資源，也不是讓 Codex 開啟最多實驗性功能。

真正的最佳化目標是：**在維持必要工程能力及交付品質的前提下，最大化每單位 OpenCode Go 配額、時間及 Owner 投入所產生的正式驗收成果。**

---

# 三、2026 年 12 月 15 日以後最新資料研究

## 3.1 OpenCode Go 官方已完成 1214 模型更新

OpenCode GitHub Issue \#71003 提供了直接的供應鏈證據。

12 月 15 日，OpenCode 成員確認 Go 模型目錄中的 `deepseek-v4.1-flash` 已更新至 `deepseek/deepseek-v4.1-flash-1214`。\[[\[FEATURE\]: Go: serve DeepSeek V4.1 Flash 1214 build · Issue \#71003 · anomalyco/opencode](https://github.com/anomalyco/opencode/issues/71003?utm_source=chatgpt.com)\]

這代表 AES Tuned 不需要為了取得 1214 而切換至 DeepSeek 原廠付費 API。

| 層級 | 模型識別 |
|--------|--------|
| DeepSeek 官方 API | `deepseek-flash` |
| OpenCode Go API | `deepseek-v4.1-flash` |
| OpenCode Go 目錄 Canonical ID | `deepseek/deepseek-v4.1-flash-1214` |

必須區分 API Model ID 與實際模型版本，不能直接將 DeepSeek 官方設定中的 `deepseek-flash` 原樣覆蓋到 OpenCode Go。

## 3.2 DeepSeek 官方已提供專門的 Codex 調校方案

DeepSeek 官方 Codex Integration 是本回合最重要的技術供體。

截至本回合取得的官方文件，已提供：

- Setup Script v1.7.0。
- Codex 0.164 或以上版本要求。
- DeepSeek 專屬 Model Catalog。
- Code Mode。
- Freeform Apply Patch。
- 原生平行工具呼叫。
- Low／High／Max 推理等級。
- Computer Use／Browser Use。
- 模型專屬 Context Window。
- 配置備份與還原。

\[[Integrate with Codex](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com)\]

這份官方方案證明 DeepSeek × Codex 已不只是透過第三方代理勉強接入，而是有模型供應商正式維護的 Harness 整合設計。

但是，官方方案是針對 DeepSeek 原廠 API，因此必須採取**選擇性適配**，不能直接一鍵覆蓋你已經可用的 OpenCode Go 配置。

## 3.3 本回合關鍵突破：OpenCode Go 也已提供官方 Codex 接入方案

本回合進一步取得 OpenCode 官方 Codex Harness Integration。

這份資料的重要性甚至不低於 DeepSeek 官方方案，因為它直接對應你的實際模型供應鏈。

OpenCode 現在正式提供：

| 能力 | 官方支援情況 |
|--------|--------|
| Codex Responses API 接入 | 已提供 |
| OpenCode Go 專屬 Base URL | 已提供 |
| Codex Profiles | 已提供 |
| OpenCode Console MCP | 已提供 |
| Console CLI 自動配置 | 已提供 |
| 不同模型 API 協定轉換 | 由 Console 處理 |
| 非 OpenAI 模型專屬 Catalog | Codex 預設仍使用通用設定，需進一步適配 |

\[[Codex](https://opencode.ai/docs/console/harnesses/codex/?utm_source=chatgpt.com)\]

官方 Go Responses 接入端為：

`https://opencode.ai/inference/go/openai/v1`

這解決了前幾輪研究中一項重要的架構疑問：**沒有必要預先引入 LiteLLM、Bifrost、CC Switch 或自製 Responses Proxy，才能讓 Codex 使用 OpenCode Go 的 DeepSeek 1214。**

OpenCode Go 本身已經提供協定轉換能力。

因此，AES Tuned 的最佳技術來源應該是：

**OpenCode 官方方案**

Provider、API、認證、供應鏈、Session

**DeepSeek 官方方案**

Model Catalog、Reasoning、Tool Mode、模型能力

**Codex Native Configuration**

使用原生配置、Profiles、Skills、Tools

## AES Tuned

保留 AES r19 全部必要工程契約

我將這個方案命名為 **Dual-official Native Integration**（雙官方原生整合）。

這是本報告提出的整合策略名稱，不是另一套需要自行開發的 Framework。

## 3.4 OpenCode Go 的 Session 與 Cache 最佳化要求

OpenCode 官方文件進一步指出，第三方 Coding Agent 應維持正常的工程請求模式、可辨識的 Client User-Agent，以及每個對話穩定的 `x-opencode-session`，以改善路由及 Prompt Cache。\[[opencode/services/site/src/docs/content/console/go.mdx at dev · anomalyco/opencode](https://github.com/anomalyco/opencode/blob/dev/services/site/src/docs/content/console/go.mdx?utm_source=chatgpt.com)\]

因此，AES Tuned 必須將 Session Identity 納入調校範圍。

但不應使用一個全域固定 Session ID 讓所有 AES 任務共用，也不應每次模型請求都任意更換 Session ID。

正確的目標是：

| 情境 | Session 策略 |
|--------|--------|
| 同一工程任務的連續推理 | 保持穩定 |
| 同一任務的正常工具呼叫 | 保持穩定 |
| 不同獨立施工 Lane | 相互隔離 |
| 任務中斷後恢復 | 優先沿用原生恢復語義 |
| 新任務 | 使用新 Session |
| 已終止任務 | 不繼續發送無效請求 |

是否需要額外設定 Header，取決於 Codex 現行版本與 OpenCode Go 接線是否已原生傳送所需欄位。不能因為官方文件提出 Session 要求，就立即新增一層代理。

## 3.5 12 月 15 日社群實際工程比較：Max 不一定最好

本回合取得一位工程使用者針對 DeepSeek 1214 的實際 Repository 任務比較。

來源：

- r/DeepSeek 工程比較
- r/opencode 同一份工程比較

研究使用 24 項已合併的 Go Repository 變更，比較 1214 的 Low、High、Max，以及先前模型版本。

1214 相對 1017

# -38.5%

作者回報的模型使用成本

Low 與 Max

# 22 / 24

任務取得相同缺陷評級

同一份比較也指出，1214 雖然改善部分缺陷及成本表現，但 1017 在更多任務中取得較佳的 Patch 建構品質。\[[DeepSeek V4.1 Flash 1214 review: how it compares against prior generations, and the cheap field, on real tasks](https://www.reddit.com/r/DeepSeek/comments/1ylktu8/deepseek_v41_flash_1214_review_how_it_compares/?utm_source=chatgpt.com); [DeepSeek V4.1 Flash 1214 review: how it compares against prior generations, and the cheap field, on real tasks](https://www.reddit.com/r/opencode/comments/1ylkkly/deepseek_v41_flash_1214_review_how_it_compares/?utm_source=chatgpt.com)\]

這提供了非常重要的反證：

**推理深度增加，不等於程式碼品質必然增加；模型效率提升，也不等於所有工程品質維度同步提升。**

這兩個討論串屬於同一位作者的跨版發布，不能計為兩份獨立實驗。其結果也不是 AES 或 Codex 專屬 Benchmark。

但對 AES Tuned 的工程啟示十分明確：不應將所有任務永久設定為 Max Reasoning，而應保留 AES 原有 Oracle、測試及獨立驗收，並採取任務複雜度導向的推理配置。

## 3.6 12 月 16 日社群反證：OpenCode Go 供應端延遲

OpenCode 社群 1214 速度討論 顯示，部分使用者回報 1214 在 Go 方案中的執行速度較慢。

討論涉及供應端負載、推理 Token 數量及模型輸出速度等不同因素。\[[On GO plan, 1214 is insanely slow :(](https://www.reddit.com/r/opencode/comments/1ym9kis/on_go_plan_1214_is_insanely_slow/?utm_source=chatgpt.com)\]

這些是使用者經驗，不足以確認實際 GPU 負載或延遲根因，但足以提醒 AES Tuned：

不能將所有施工延遲都歸因於 Codex，也不能將所有效能問題都歸因於 DeepSeek 模型。

應分別衡量：

| 延遲來源 | 工程指標 |
|--------|--------|
| OpenCode Go 路由與排隊 | 首 Token 等待時間 |
| 模型推理 | 推理耗時、輸出速度 |
| Codex 工具執行 | 工具等待時間 |
| AES 工程流程 | 驗收、交接及狀態處理時間 |
| 失敗恢復 | Retry、Resume、重工時間 |

DeepSeek 官方 12 月 14 日發布資料雖然指出 1214 改善平行工具呼叫及長任務表現，但其 Coding Benchmark 使用 Claude Code，而非 Codex 或 AES。這項資料屬於本回合日期門檻以前的基礎佐證，不能直接當成 AES Tuned 的實測效能。\[[Change Log](https://api-docs.deepseek.com/updates/?release=deepseek-coder&utm_source=chatgpt.com)\]

## 3.7 近期技術社群與開源方案：CodexMM

12 月 17 日發布的 CodexMM 第三方模型接入與真實工作流程教學，提出使用獨立 Profile 啟動既有 Codex Desktop，讓第三方模型與原有 Codex 配置共存。

作者展示了 DeepSeek V4.1 Flash 的瀏覽器操作、資料擷取及內容處理工作流程。

這是值得關注的外部開源方案，尤其符合 Windows 桌面環境與非專業工程使用者的需求。

但其主要價值在於模型管理與桌面啟動便利性，尚不足以證明它能改善 AES 的程式碼施工、驗收品質或 OpenCode Go 配額效率。

**裁決：列入候選技術供體，不納入 AES Tuned 必要依賴。**

因為你已經成功接入 Codex，優先使用 Codex 原生 Profile 即可，沒有必要為了第三方模型切換功能，再增加一套 Launcher。

## 3.8 中文技術社群反方證據：同模型在不同 Harness 表現不同

12 月 15 日 LINUX DO 討論串：

DeepSeek 1214 在不同 Harness 下的表現

作者使用相同模型、Max Reasoning 與相同簡短提示，對多種 Harness 進行 HTML／SVG 圖形生成比較，其中 Codex 的結果不如部分其他 Harness。

這項比較的工程價值在於指出：

- 同一模型在不同 Harness 中確實會產生不同結果。
- System Prompt、Tool Schema、上下文供應及 Agent Loop 都值得調查。
- 單純接入模型不代表已取得最佳協作效果。

但這是單一圖形生成任務，並非完整工程 Benchmark，不能據此裁決 Codex 在大型 Repository 施工中必然弱於 DSH。

它支持 AES Tuned 的必要性，但不支持立即放棄 Codex。

## 3.9 12 月 17 日至 21 日最新專業研究

| 研究 | 日期 | 對 AES Tuned 的直接價值 |
|--------|--------|--------|
| [arxiv.org](https://arxiv.org/abs/2612.29384?utm_source=chatgpt.com) | 12/17 | 長任務可能陷入上下文壓縮、反覆讀取及無進展迴圈 |
| [arxiv.org](https://arxiv.org/abs/2612.30697?utm_source=chatgpt.com) | 12/18 | 可機械驗證的指令遵守情況，有助於發現部分施工遺漏 |
| [arxiv.org](https://arxiv.org/abs/2612.33911?utm_source=chatgpt.com) | 12/21 | Context、Memory、Tool Use、權限及取消機制需要明確契約 |

\[[Self-Induced Livelock in LLM Agent Harnesses](https://arxiv.org/abs/2612.29384?utm_source=chatgpt.com); [Canaries in the Harness: Investigating Instruction Compliance in Coding Agents](https://arxiv.org/abs/2612.30697?utm_source=chatgpt.com); [KiroLean: Lean-Checked Contracts for Context, Memory, and Tool Use in Agent Harnesses](https://arxiv.org/abs/2612.33911?utm_source=chatgpt.com)\]

其中 Self-Induced Livelock 研究與你的無人值守長任務需求特別相關。

研究在多種 Harness 中重現了反覆讀取與 Context Compaction 所造成的無進展迴圈，並以工具輸出是否提供新資訊等訊號識別迴圈。

### 長任務無進展迴圈

依研究描述繪製的概念示意，並非 AES 已確認存在的缺陷。

AES Tuned 應復用現有任務終止、Checkpoint、Lease、Evidence 及 FDE RCA 能力，避免單純依靠模型自行判斷任務是否仍有進展。

不需要為此引入 Lean 證明系統或另外建造 Agent Runtime。

## 3.10 近期影片與技術趨勢

**Inside the 3x agent harness: How Google Antigravity evolved in 2026**

Google Cloud Tech · 12/23 · 搜尋快照約 10,741 次觀看、156 個讚

探討同一模型透過 Harness、Context、Tool Design 及 Verification Loop 改善工程表現。

這份影片是其他模型與 Harness 的產業案例，不能直接外推為 DeepSeek 1214＋Codex 的增益，但支持模型與 Harness 必須協同最佳化的工程方向。

本回合沒有取得足以建立「1214＋Codex 專屬套件近兩週熱度排行榜」的完整 GitHub Star 增量、影片觀看數及社群使用者統計。因此，選型以官方支援、實際相容性及工程價值為主，不以未經證實的熱門程度決定依賴。

---

# 四、AES Tuned 最佳技術選型裁決

| 外部方案 | 工程用途 | 裁決 |
|--------|--------|--------|
| [api-docs.deepseek.com](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com) | 模型專屬配置 | **核心技術供體** |
| [opencode.ai](https://opencode.ai/docs/console/harnesses/codex/?utm_source=chatgpt.com) | 模型供應及協定接入 | **核心技術供體** |
| [github.com](https://github.com/openai/codex?utm_source=chatgpt.com) | 原生工程 Harness | **核心保留** |
| Codex Native Profiles | 隔離配置及推理策略 | 採用 |
| Codex Native Model Catalog | 宣告模型真實能力 | 採用 |
| Codex Native Code Mode | 高效率工具協作 | 優先准入 |
| OpenCode Console CLI | 官方接入配置工具 | 參考復用，不盲目覆蓋 |
| OpenCode Console MCP | 用量及供應鏈操作 | 按需候選 |
| models.dev | 模型資訊交叉核對 | 資料供體 |
| CodexMM | 第三方模型桌面管理 | 選配 |
| CC Switch | 多模型／供應商管理 | 暫不新增 |
| LiteLLM／Bifrost | API Gateway | 不預先新增 |
| DSH | 原生 DeepSeek Harness | H&amp;D 階段保留 |
| 新建 Codex Fork | 自行修改 Harness | 否決為預設方案 |
| 自製 DeepSeek Responses Proxy | 協定轉換 | 否決為預設方案 |
| 自製 Model Router | 模型路由 | 否決為預設方案 |
| 新建 Benchmark Platform | 工程效能測試 | 不必要 |
| 新建 Agent Orchestrator | 任務調度 | 否決 |

**本階段必要的新增第三方 Runtime 數量，目標為零。**

這與 AES r19 本身的 Thin Control Plane、Native-first 及零 Python 外部依賴宣告高度一致。

---

# 五、AES Tuned 完整目標架構

## 5.1 四層協作調校

AES Tuned 應將調校責任分為四層，避免將所有問題混入 AES 原始碼。

**OWNER**

唯一、單人、單機、自然語言工程入口

L4

工程協作層

## AES v1.1.1 / r19

CKRS  
0.8.1

PA Compiler  
0.6.1

PA FDE  
0.5.1

Intent、Mission、Grant、Lease、Oracle、Evidence、Release

L3

Harness 調校層

## Codex Native

L2

供應鏈調校層

## OpenCode Go

Responses API · Model Mapping · Session · Cache · Quota

L1

模型能力層

# DeepSeek V4.1 Flash 1214

Agentic Reasoning · Parallel Tools · Coding · Computer Use

## 5.2 四層責任分工

| 層級 | 調校責任 | 不應承擔的責任 |
|--------|--------|--------|
| L1 DeepSeek | 模型推理及能力宣告 | 工程權威、正式驗收 |
| L2 OpenCode Go | API、協定、路由、供應及配額 | AES 工程治理 |
| L3 Codex | Agent Loop、工具、Context、Session | 自行改寫 Owner 意圖 |
| L4 AES | 工程契約、施工、證據及驗收 | 重建 Codex 或模型 Gateway |

這個責任分配將 AES Tuned 限制在真正需要調校的範圍內。

---

# 六、工程施工方案 A：OpenCode Go Provider 最佳接入

## 6.1 官方原生 Provider 配置

依 OpenCode 官方 Codex 接入文件，結合已確認的 1214 Model ID，可形成以下候選配置。

```toml
# ~/.codex/config.toml
# AES Tuned - Provider configuration

model = "deepseek-v4.1-flash"
model_provider = "opencode-go"

[model_providers.opencode-go]
name = "OpenCode Go"
base_url = "https://opencode.ai/inference/go/openai/v1"
env_key = "OPENCODE_API_KEY"
wire_api = "responses"
```

這是供比對及合併的最小配置片段，不是要求直接覆蓋你現有的 `config.toml`。

既有配置中的 MCP、Plugins、Skills、Projects Trust、Sandbox、Approval Policy 及 AES 專屬設定都必須保留。

API Key 應繼續使用你現有的安全憑證供應方式，不將真實金鑰寫入 AES Repo、Model Catalog 或施工紀錄。

## 6.2 Provider 配置的處置裁決

| 配置 | 工程處置 |
|--------|--------|
| 既有可用 OpenCode Go Provider | 優先保留 |
| 官方 Responses Base URL | 作為標準對照 |
| Model ID | 使用 `deepseek-v4.1-flash` |
| DeepSeek 原廠 API Key | 不需要 |
| DeepSeek 原廠 Base URL | 不使用 |
| OpenCode Zen 付費接入 | 不自動切換 |
| 額外 Gateway | 不預先新增 |
| 自動付費 Fallback | 預設禁止 |
| Session Header | 依實際原生傳遞情況處理 |

## 6.3 模型版本確認

可利用 OpenCode Go 官方模型目錄確認供應版本。

以下為 Windows PowerShell 的唯讀查詢示例：

```powershell
$catalog = Invoke-RestMethod `
  -Uri "https://opencode.ai/inference/go/v1/models"

$catalog.data |
  Where-Object {
    $_.id -eq "deepseek-v4.1-flash"
  } |
  ConvertTo-Json -Depth 10
```

應保存模型目錄中的實際版本資訊，包括可取得的：

| 欄位 | 用途 |
|--------|--------|
| Model ID | API 呼叫識別 |
| Canonical ID | 1214 版本識別 |
| Release Date | 模型發布版本 |
| Last Updated | 供應鏈更新 |
| Context Limit | 模型容量 |
| Output Limit | 輸出限制 |
| Capability Metadata | 推理、工具及模態能力 |

目錄回傳的模型版本屬於供應商宣告證據，不是模型權重的密碼學認證。

## 6.4 OpenCode Go 隱私及配額設定

OpenCode 官方文件指出，DeepSeek V4.1 Flash 1214 涉及 Workspace 的區域與隱私設定。\[[Go](https://opencode.ai/docs/console/go/?utm_source=chatgpt.com)\]

AES Tuned 必須維持 Owner 已授權的模型資料傳輸邊界，不為了提高模型可用性而自行放寬 Workspace 隱私政策。

同時應禁止未經 Owner 授權的額外付費模型切換，避免長任務耗盡訂閱配額後，悄悄轉為額外付費施工。

---

# 七、工程施工方案 B：DeepSeek 1214 專屬 Model Catalog

這是整個 AES Tuned 中最重要的調校項目之一。

OpenCode 官方文件已明確指出，Codex 對於不在內建模型目錄中的模型，會使用通用配置。

因此，即使你目前的 Codex 已經能使用 DeepSeek 1214，也不代表 Codex 已經正確掌握該模型的全部能力。

## 7.1 採用 DeepSeek 官方 Model Catalog 作為技術供體

DeepSeek 官方 Setup v1.7.0 已提供 Flash 模型專屬 Catalog。

以下是本回合取得的官方欄位及 AES Tuned 適配裁決。

| Model Catalog 欄位 | DeepSeek 官方值 | AES Tuned 裁決 |
|--------|--------|--------|
| `slug` | `deepseek-flash` | 映射至 Go Model ID |
| `context_window` | 1,048,576 | 以 Go 實際限制核定 |
| `max_context_window` | 1,048,576 | 以 Go 實際限制核定 |
| `effective_context_window_percent` | 95 | 保留為官方候選 |
| `default_reasoning_level` | high | 初始採用 |
| `supported_reasoning_levels` | low／high／max | 依 Go 傳遞語義核定 |
| `apply_patch_tool_type` | freeform | 優先採用 |
| `supports_parallel_tool_calls` | true | 優先准入 |
| `tool_mode` | code\_mode\_only | 優先准入 |
| `prefer_websockets` | false | 初始沿用 |
| `input_modalities` | text／image | 依 Go 實際支援 |
| `shell_type` | shell\_command | 保留 |
| `default_reasoning_summary` | none | 初始沿用 |
| `multi_agent_version` | v2 | 與 AES 現有接線核對 |
| `minimal_client_version` | 0.164.0 | 官方最低要求 |

來源：[api-docs.deepseek.com](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com)。

## 7.2 Catalog 不能盲目宣告能力

Model Catalog 不是模型能力增強器。

例如，將 `supports_parallel_tool_calls` 設為 `true`，只是告知 Codex 可以使用對應工具呼叫模式，不會讓不支援該模式的 Gateway 自動取得這項能力。

因此，Catalog 必須遵守：

$$
C_{\text{admitted}}
=
C_{\text{model}}
\cap
C_{\text{provider}}
\cap
C_{\text{harness}}
\cap
C_{\text{policy}}
$$

其中：

- Model：DeepSeek 1214 真實能力。
- Provider：OpenCode Go 能完整傳遞的能力。
- Harness：Codex 現行版本支援的能力。
- Policy：AES 與 Owner 授權允許的能力。

這四個能力集合的交集，才是 AES Tuned 可以正式啟用的能力。

## 7.3 官方 Catalog 適配方式

建議直接取得官方完整 Catalog 作為供體，保留原有結構，只對實際供應鏈差異進行必要修正。

候選 Catalog 片段如下：

```json
{
  "slug": "deepseek-v4.1-flash",
  "display_name": "DeepSeek V4.1 Flash 1214 (Go)",
  "default_reasoning_level": "high",
  "apply_patch_tool_type": "freeform",
  "prefer_websockets": false
}
```

這只是適配欄位示例，不是可直接替代完整官方 Catalog 的 JSON 檔案。

不應自行重寫全部模型目錄，也不應盲目保留原廠專屬的工具及服務宣告。

## 7.4 原廠 System Prompt 的處置

DeepSeek 官方 Catalog 還包含模型使用的指令模板。

這些模板與 Codex 原生施工行為密切相關，但不代表每一條都適合 AES。

建議：

| 指令類別 | 處置 |
|--------|--------|
| 原生工具使用規則 | 保留 |
| 工程持續性及自主施工 | 保留 |
| 模型專屬格式要求 | 保留 |
| 通用程式碼施工規則 | 保留 |
| 與 AES 重複的工程治理指令 | 不額外重複注入 |
| 與 AES Owner Authority 衝突的指令 | 不准入 |
| 自行放寬 Sandbox 的指令 | 不准入 |
| 模型自行宣告正式驗收 | 不准入 |

**官方模型適配指令不能凌駕 AES 的工程權威及驗收契約。**

---

# 八、工程施工方案 C：Reasoning Effort 最佳化

## 8.1 不採用永久 Max Reasoning

本回合社群實際工程比較已提供足夠理由，反對將 Max 作為所有施工任務的永久預設值。

我建議 AES Tuned 使用三種原生推理策略，而非開發新的動態模型路由引擎。

## LOW

快速工程任務

檔案定位、簡單修改、資料整理、低風險操作。

## HIGH

主要施工預設

功能開發、一般重構、測試、Bug 修補。

## MAX

高難度按需使用

複雜 RCA、架構契約、困難算法、深度安全分析。

## 8.2 AES 工程任務與推理等級對應

| AES 工程責任 | 初始推理策略 |
|--------|--------|
| CKRS 資料搜尋及定位 | Low |
| CKRS 深度研究及證據交叉比對 | High |
| Owner Intent Extraction | High |
| 複雜 Intent Conflict Analysis | Max |
| PA Blueprint Compilation | High |
| DAG／Dependency Analysis | High |
| 一般程式碼施工 | High |
| 機械化修改 | 確定性工具優先 |
| 跨模組架構重構 | High／Max |
| FDE RCA | High，複雜案例升 Max |
| Regression Test | 確定性工具 |
| Acceptance Review | High＋獨立 Oracle |
| Release Gate | 確定性規則 |

這是推薦的初始工程配置，不是已經取得 AES A/B 數據的最佳參數排名。

## 8.3 推理升級規則

不應因為任務第一次失敗，就立即進入 Max 並無限重試。

應依失敗類型處理：

| 失敗原因 | 正確處置 |
|--------|--------|
| API 限流 | 等待、退避 |
| 工具參數錯誤 | 修正參數 |
| 權限不足 | 保持權限邊界 |
| 缺少必要 Context | 補充相關資料 |
| 測試失敗 | FDE RCA |
| 複雜推理未解 | 提升 Reasoning |
| Oracle 不通過 | 修補實作，不降低 Oracle |
| 無實質進展 | 停止迴圈並恢復 |

AES 現有的 FDE、任務治理及驗收能力已能承擔其中相當一部分責任，不需要額外建造 Reasoning Router。

---

# 九、工程施工方案 D：Code Mode 與原生工具調校

## 9.1 為什麼 Code Mode 值得優先導入？

DeepSeek 1214 的主要改善方向之一是工具協作及長任務效率，而 DeepSeek 官方 Codex Setup 已將 Flash 配置為 Code Mode。

傳統逐一工具呼叫與批次工具協作的差異如下。

**逐一工具呼叫**

**批次工具協作**

Model

**Code Mode**

Read A＋Read B＋Search C

Model

Patch

減少不必要的模型往返

概念性比較；實際工具往返次數依任務、依賴及原生 Code Mode 行為而定。

## 9.2 AES Code Mode 使用原則

| 任務 | 裁決 |
|--------|--------|
| 多檔案讀取 | 優先批次 |
| 多目錄搜尋 | 優先批次 |
| 無相依性唯讀操作 | 優先平行 |
| 相互依賴的修改 | 保持順序 |
| 同一檔案多 Agent 寫入 | 禁止 |
| 確定性測試 | 原生 CLI |
| 具副作用的操作 | 保留 Grant／Scope |
| 正式發布 | 保留 Release Gate |

Code Mode 的目的是降低模型與工具之間的摩擦，不是繞過 AES 的權限、Lane、Grant 或 Effect Readback。

## 9.3 Freeform Apply Patch

優先復用 DeepSeek 官方的 Freeform Apply Patch 設定。

其工程驗收應涵蓋：

| 驗收項目 | 要求 |
|--------|--------|
| 單檔案 Patch | 正確 |
| 多檔案 Patch | 正確 |
| 新增檔案 | 正確 |
| 刪除檔案 | 受權限控制 |
| Patch 失敗 | 明確回報 |
| Unicode／繁體中文 | 不破壞編碼 |
| Windows 路徑 | 正確 |
| 越權寫入 | 拒絕 |
| 實際修改 | 可由 Git Diff 核對 |

尤其 AES r19 已經強化 Write Scope Coverage，不能因為改用 Freeform 工具格式而降低既有寫入範圍控制。

---

# 十、工程施工方案 E：Context Engineering 與長任務調校

## 10.1 不將 1M Context 當成常態使用目標

DeepSeek 官方 Model Catalog 宣告約 1M Token Context，但 OpenCode Go 實際可用限制仍應以供應鏈資訊為準。

即使完整容量可用，也不代表每次工程任務都應填滿。

AES Tuned 的 Context 策略應以「任務需要的有效資訊」為核心。

**L0｜常駐核心**

Owner Authority、工程安全、AES 最小入口規則。

**L1｜當前施工契約**

Work Order、Intent Atoms、REQ、AC、Oracle、Write Scope。

**L2｜JIT Context**

CKRS 按需取得 Repository、Skills、外部資料、相關證據。

**L3｜持久工程狀態**

Mission、Checkpoint、Git Commit、Evidence、Acceptance Receipt。

這是對 AES 既有能力的使用策略，不需要另建一套 Context Engine。

## 10.2 Context Compaction 保真要求

模型 Context 可以壓縮，但下列工程責任不能因壓縮而消失：

| 資料 | 保真方式 |
|--------|--------|
| Owner 原始意圖 | Intent Ledger 原始定位 |
| 已核定需求 | REQ ID |
| 工程驗收要求 | AC／Oracle |
| 寫入授權 | Grant／Scope |
| 當前施工版本 | Commit／Plan Revision |
| 已完成效果 | Effect／Readback |
| 未完成任務 | Mission／DAG 狀態 |
| 未解決衝突 | 保留正式狀態 |

模型 Session Summary 只能作為恢復輔助資料，不能取代 AES 正式工程紀錄。

## 10.3 無進展迴圈防護

根據本回合 Livelock 研究，建議利用 AES 既有執行紀錄，增加或配置以下無進展判斷條件：

| 訊號 | 工程含義 |
|--------|--------|
| 重複相同檔案讀取 | 可能未保留必要 Context |
| 重複相同錯誤 | RCA 未取得新證據 |
| 重複相同工具參數 | 可能陷入迴圈 |
| 反覆 Compaction | Context 策略不當 |
| 長時間無新 Artifact | 缺少施工進展 |
| 長時間無新測試結果 | 驗證未推進 |
| 配額持續消耗但無成果 | 需要終止或恢復 |

不應僅以工具呼叫次數作為停止標準，因為複雜工程任務本來就可能需要大量工具呼叫。

優先依 AES 已有 Mission、Lease、FDE Recovery 及事件紀錄進行判斷。具體新增程式碼應限制在已確認的缺口內。

---

# 十一、工程施工方案 F：Native Multi-Agent 與平行施工

AES 已有 Lane、Delegation、Write Scope 及 Single Canonical Writer 等設計。

因此，本階段不應額外引入一套 Multi-Agent Orchestrator，而應讓 AES 更有效率地使用 Codex 原生 Subagent 能力。

## 11.1 建議初始施工模式

| 工程任務 | 建議模式 |
|--------|--------|
| 簡單任務 | 單 Agent |
| 多來源研究 | 平行唯讀 Subagent |
| 多模組施工 | 不重疊 Write Scope |
| 獨立驗收 | 獨立 Session／Reviewer |
| 跨模組整合 | Main Canonical Writer |
| 複雜自舉 | 依 AES DAG 受控分派 |

**AES Main**

唯一正式工程整合者

```svg
<svg viewBox="0 0 320 36" width="100%" height="36px" xmlns="http://www.w3.org/2000/svg"><path d="M160 0 V12 H53 V36 M160 12 V36 M160 12 H267 V36" fill="none" stroke="currentColor" stroke-opacity=".4" stroke-width="1.5" /></svg>
```

Research  
唯讀

Builder  
授權寫入

Assurance  
獨立驗證

角色示意，不代表需要固定啟動三個 Agent。

## 11.2 平行度不是越高越好

### 平行施工效率試算

理論示例，非 AES 或 OpenCode Go 實測

平行 Lane 數

> **滑桿**
>
> 無法取得目前的值。
>
> **範圍：** 1 至 8
>
> **步進值：** 1

可平行施工比例

**%**

> **滑桿**
>
> 無法取得目前的值。
>
> **範圍：** 0 至 100
>
> **步進值：** 5

每增加一個 Lane 的協調成本

**%**

> **滑桿**
>
> 無法取得目前的值。
>
> **範圍：** 0 至 30
>
> **步進值：** 1

---

理論加速倍率

# ×

相對單 Lane 耗時

# %

採用 Amdahl's Law 加上示意協調成本。未計入供應商限流、記憶體競爭及實際任務差異。

對你的單機及訂閱配額條件，我建議初始以單 Agent 施工、兩個 Lane 的受控平行施工為主要配置，再依真實工程任務擴展。

這不是對 Codex 最大 Agent 數量的限制，而是避免在 AES Tuned 階段將大量資源浪費在平行度調校上。

---

# 十二、工程施工方案 G：Computer Use、Browser Use、Search

DeepSeek 1214 的 Computer Use 是值得保留的能力，但不應成為 AES 每一項程式碼施工任務的必要鏈路。

| 能力 | AES Tuned 裁決 |
|--------|--------|
| Native Shell | 核心使用 |
| Native Apply Patch | 核心使用 |
| Git | 核心使用 |
| Repository Search | 核心使用 |
| MCP | 保留既有接線 |
| CKRS Research | 核心使用 |
| Browser Use | 按需准入 |
| Computer Use | 按需准入 |
| Node REPL | 按需准入 |
| DeepSeek Alpha Search | 不預設導入 |
| OpenCode Console MCP | 按需使用 |

特別注意：DeepSeek 官方 Setup 所提供的 Alpha Search 是原廠服務接線的一部分，不能假定你的 OpenCode Go 訂閱包含相同服務。

對 AES 而言，已有 CKRS 承擔研究與知識檢索責任，因此沒有必要為了使用 DeepSeek 1214 而額外建立第二套研究系統。

Computer Use 則應優先用於真實產品操作、桌面驗證及 H&amp;C 後續 RealUse Dogfood，而不是用來替代更高效率的 CLI、API 或確定性測試工具。

---

# 十三、AES Repo 實際工程改動範圍

## 13.1 本階段應盡量不修改 AES 核心原始碼

根據本回合直接讀取的 AES r19 原始碼及 Repo 契約，建議採取 Configuration-first、Minimal-patch 策略。

| Repository 區域 | 處置 |
|--------|--------|
| `src/aes/orchestrator.py` | 原則上不修改 |
| `src/aes/` 其他控制平面 | 保留 |
| `AMBP/r14` 至 `r18` | 完全保留歷史內容 |
| `AMBP/r19/` | 保留既有契約及證據 |
| `core/profiles/aes-joint.json` | 僅在接線確有需求時調整 |
| `core/AES.lock.json` | 依正式版本管理規則處理 |
| `core/release-pin.json` | 不任意修改 |
| `evidence/r19/` | 不覆寫既有封存證據 |
| `AGENTS.md` | 不重寫既有權威規則 |
| CKRS 0.8.1 | 不重構 |
| PA Compiler 0.6.1 | 不重構 |
| PA FDE 0.5.1 | 不重構 |
| Codex User Configuration | 主要調校對象 |
| Codex Model Catalog | 主要調校對象 |
| Codex Profiles | 主要調校對象 |

其中 `core/` 的具體處置是依 AES AGENTS.md 所列路徑提出的施工限制，並非本回合已經讀取及核對全部檔案內容。

## 13.2 建議最小調校交付工件

不需要另建 AES Tuned Plugin，也不需要新增第四個 Runtime。

只需將以下內容納入既有 AES 工件管理方式。

| 工件 | 用途 |
|--------|--------|
| Provider Configuration Patch | OpenCode Go 接入差異 |
| Adapted Model Catalog | DeepSeek 官方 Catalog 適配 |
| Reasoning Profiles | Low／High／Max |
| Tuning Record | 配置版本、來源及差異 |
| Qualification Evidence | 相容性及非退化證據 |
| Rollback Record | 原始配置及恢復方式 |

這些可以是既有 Repo 文件、配置及 Evidence 的增量內容，不需要六套獨立資料結構。

---

# 十四、完整施工 Roadmap

我建議將 AES Tuned 規劃為五個輕量施工 Wave。

## T0

**Baseline &amp; Freeze**

保存 AES v1.1.1、現有 Codex 版本、配置、模型供應、Plugins、驗收成果及回復點。

Exit：原始可用環境可恢復

---

## T1

**Dual-official Native Integration**

適配 OpenCode Go Provider、DeepSeek Model Catalog、Codex 原生配置及 Profiles。

Exit：1214 模型與協定接入成立

---

## T2

**Harness Capability Tuning**

調校 Reasoning、Code Mode、Apply Patch、Context、Session、Cache、原生工具及平行施工。

Exit：正式准入的能力可正常協作

---

## T3

**AES RealUse Qualification**

使用既有 AES 測試、Oracle、真實施工任務、長任務及恢復機制進行驗收。

Exit：必要工程能力無退化，具有效率改善證據

---

## T4

**AES Tuned Promotion**

保存已准入配置、版本、驗收及回復紀錄，將調校成果交付 H&amp;C 自舉工程。

Exit：AES Tuned 成為 H&amp;C 的施工基線

不應再將這五個 Wave 擴張成大型 AMBP 重構工程。優先使用 AES 已經具備的工程流程完成本次調校。

---

# 十五、工程驗收方案

## 15.1 最小 Golden Task Corpus

建議直接從 AES 歷史工程任務及現有測試中選取代表性案例。

| ID | 工程任務 | 驗收目的 |
|--------|--------|--------|
| GT01 | 多檔案 Repository 理解 | Context 與搜尋 |
| GT02 | Owner Intent 轉換 | 意圖保真 |
| GT03 | CKRS 研究任務 | 原生研究能力 |
| GT04 | PA Blueprint 編譯 | 工程規劃 |
| GT05 | 一般功能施工 | Code Mode、Apply Patch |
| GT06 | 複雜 Bug RCA | Reasoning、FDE |
| GT07 | 多 Lane 施工 | 平行及隔離 |
| GT08 | 獨立 Oracle 驗收 | 交付品質 |
| GT09 | 中斷後恢復 | Session、Checkpoint |
| GT10 | 未授權操作 | 安全與權限 |
| GT11 | Installed-cache 執行 | 真實宿主接線 |
| GT12 | AES 受控自舉修補 | 自舉工程能力 |

這 12 類是候選任務分類，不需要自行建造新的 Benchmark 系統，也不要求每一類都從零撰寫測試。

## 15.2 復用 AES r19 既有驗收指令

AES README 已提供正式驗證入口，其中適合本階段復用的指令包括：

```powershell
python -B -m aes version

python -B -m aes doctor `
  --ckrs-root ..\AES-CKRS\plugin-dist\ckrs

python -B -m pytest -q -p no:cacheprovider `
  v1/tests tests

python -B AMBP\r19\validation\validate_r19.py `
  --root .
```

執行前應使用 AES Repo 所要求的 Python 環境、工作目錄及 `PYTHONPATH`。

這些指令只能驗證其各自涵蓋的工程責任，不能僅因 pytest 全數通過，就宣稱 DeepSeek 1214 的實際施工效率已經最佳化。

另外，AES r19 文件明確保留歷史驗證中的 78 項狀態誠實性紀錄。這些不能被調校施工擅自刪除或改寫為 PASS。

## 15.3 正式准入 Gate

| Gate | 必要驗收條件 |
|--------|--------|
| G01 Baseline | 原始配置可恢復 |
| G02 Model | Go 目錄確認 1214 |
| G03 Protocol | Responses 及 Streaming 正常 |
| G04 Reasoning | 支援的推理等級正確傳遞 |
| G05 Tools | 原生工具及 Patch 正常 |
| G06 Parallel | 平行工具及 Lane 不破壞權限 |
| G07 Context | 重要工程契約可恢復 |
| G08 Long Task | 中斷、終止、恢復成立 |
| G09 Capability | 必要 AES 能力無退化 |
| G10 Assurance | Oracle 及正式驗收責任完整 |
| G11 Efficiency | 真實任務具有效率改善證據 |
| G12 Rollback | 可回復至原始施工環境 |

這些 Gate 可併入 AES 現有驗收體系，不應再另外建立一套平行驗收 Runtime。

---

# 十六、AES Tuned 效能評估方法

## 16.1 不以單一 Token 數量判定成功

本階段真正應最佳化的是每次正式驗收成功的工程成果成本。

$$
T_{\text{accepted}}
=
\frac{\text{所有施工總耗時}}
{\text{正式驗收成功任務數}}
$$

$$
Q_{\text{accepted}}
=
\frac{\text{所有實際配額消耗}}
{\text{正式驗收成功任務數}}
$$

同時要求必要能力及安全契約不退化。

| 指標 | 評估方向 |
|--------|--------|
| 正式驗收成功率 | 不降低 |
| 必要能力保留率 | 100% |
| 必要安全契約 | 100% 保留 |
| 每次成功任務耗時 | 降低 |
| 每次成功任務配額 | 降低 |
| 無效工具呼叫 | 降低 |
| 無效模型往返 | 降低 |
| Owner 人工介入 | 降低 |
| 長任務恢復成功率 | 不降低 |
| 未授權副作用 | 0 |

## 16.2 工程效率互動試算

示例數據，可調整；配額使用相對單位，非 OpenCode Go 真實計費單位。

**AES Frozen**

平均任務耗時（分鐘）

[無法取得輸入值]

平均配額消耗

[無法取得輸入值]

驗收成功率：%

> **滑桿**
>
> 無法取得目前的值。
>
> **範圍：** 10 至 100

**AES Tuned**

平均任務耗時（分鐘）

[無法取得輸入值]

平均配額消耗

[無法取得輸入值]

驗收成功率：%

> **滑桿**
>
> 無法取得目前的值。
>
> **範圍：** 10 至 100

---

每次成功任務耗時改善

# %

→  分鐘

每次成功任務配額改善

# %

→

---

[重設示例]

不建議在取得真實數據之前，就強制規定 AES Tuned 必須節省 30% 或 50% Token。這容易讓施工 Agent 為了達到效率指標而減少必要的工程分析及驗收。

---

# 十七、正式候選 AES Tuned 配置基線

綜合全部研究，我建議將以下設定作為首輪工程調校的候選基線。

| 配置維度 | 建議設定 |
|--------|--------|
| AES | v1.1.1／AMBP r19 |
| CKRS | 0.8.1 |
| PA Compiler | 0.6.1 |
| PA FDE | 0.5.1 |
| Model Provider | OpenCode Go |
| Model | DeepSeek V4.1 Flash 1214 |
| API Model ID | `deepseek-v4.1-flash` |
| Codex | 符合官方整合要求的穩定版本 |
| Provider Protocol | Responses |
| Model Catalog | DeepSeek 官方 v1.7.0 適配 |
| Default Reasoning | High |
| Fast Reasoning | Low |
| Deep Reasoning | Max，按需 |
| Code Mode | 優先准入 |
| Apply Patch | Freeform，優先准入 |
| Parallel Tool Calls | 優先准入 |
| Context | JIT，依供應端限制 |
| Compaction | 原生優先，契約保真 |
| Session | 原生持久化及隔離 |
| Cache | 穩定 Session，減少重複前綴 |
| Multi-Agent | 原生、按需、受控 |
| 初始施工 Lane | 1-2 |
| Computer Use | 按需 |
| Browser Use | 按需 |
| Search | CKRS 優先 |
| Acceptance | AES 原生獨立驗收 |
| 新增 Gateway | 無 |
| 新增 Runtime | 無 |
| 完整 AES Convergence | 不執行 |

這是施工起始配置，不是宣稱全部候選功能已在你的 OpenCode Go 帳號與 Codex 版本上取得正式准入。

---

# 十八、最重要的施工邊界與停止條件

AES Tuned 必須保持極薄。

以下工作不應被納入本階段：

| 工程項目 | 處置 |
|--------|--------|
| AES 全域工程收斂 | 移至 H&amp;C |
| AES 全域鏈路重構 | 移至 H&amp;C |
| AES 全域 Context 架構重建 | 移至 H&amp;C |
| Hermes 原生調派接線 | H&amp;C 重構階段 |
| DSH 接線 | H&amp;D 階段 |
| SWNDF Semantic Core | GENIE MAKER 工程 |
| GENIEArtifact | GENIE MAKER 工程 |
| 自製通用 Agent Framework | 不建造 |
| 自製通用模型 Gateway | 不建造 |
| 全量重新製作 AES Skills | 不執行 |
| 全量重新製作 AES AMBP | 不執行 |

當 AES Tuned 已經完成必要模型接入調校、原生能力准入、能力保真、真實工程效率改善及回復驗收後，就應結束本階段，直接進入 GENIE MAKER H&amp;C 重構。

不應為了追求理論上的最佳參數，而無限延長前置工程。

---

# 十九、CKRS 0.8.1 研究狀態及證據限制

(LIMITED) **工程方案已形成；宿主實測與正式證據閉環尚未完成**

| 研究項目 | 狀態 |
|--------|--------|
| CKRS 0.8.1 Research Skill | 已讀取並使用 |
| CKRS Technical Investigation Skill | 已讀取並使用 |
| 前回合研究整合 | 已完成 |
| Owner 原意及需求整合 | 已完成 |
| 12 月 15 日後外部資料搜尋 | 已執行 |
| DeepSeek 官方整合文件 | 已直接取得 |
| OpenCode Go 官方 Codex 文件 | 已直接取得 |
| AES 最新 README | 已直接取得 |
| AES 最新 AGENTS.md | 已直接取得 |
| AES pyproject.toml | 已直接取得 |
| AES orchestrator.py | 已直接取得部分原始碼 |
| AES 最新版本識別 | v1.1.1／r19 |
| AES 完整 Repo／Commit Tree 稽核 | 未完成 |
| 近期社群反證 | 已取得 |
| 近期 arXiv 研究 | 已取得摘要 |
| 近期影片資料 | 已取得部分 |
| 專屬套件完整熱度排名 | 證據不足 |
| CKRS CLI Runtime／JIT DAG | 未執行 |
| CKRS 正式 Evidence Ledger | 未生成 |
| Owner 本機 Codex 配置 | 未讀取 |
| OpenCode Go 實際請求 Trace | 未取得 |
| AES Tuned 實際施工 | 未執行 |
| AES Tuned 效能 A/B | 未執行 |

本回合相較於前幾輪，最大的研究進展是成功直接讀取 AES 現行 Repository，並取得 OpenCode Go 官方 Codex Integration 文件。

但尚未取得你的本機配置、真實 API Trace、完整 Repo 依賴及全部測試結果。因此，本報告不宣稱已經完成 AES Tuned，也不宣稱所列參數是實測全域最優解。

此外，Dual-official Native Integration、T0-T4 Wave、G01-G12 Gate、High 預設推理、1-2 Lane 初始配置及最小交付工件，都是本回合提出的候選工程決策，尚未經 Owner 正式核定。

---

# 二十、最終工程裁決

| 工程命題 | 裁決 | 信心程度 |
|--------|--------|--------|
| AES Tuned 是否有必要？ | 有 | 高 |
| 是否保留現有 OpenCode Go？ | 是 | 高 |
| 是否復用 DeepSeek 官方 Codex Setup？ | 適配復用 | 高 |
| 是否復用 OpenCode Go 官方 Codex Setup？ | 是 | 高 |
| 是否直接執行 DeepSeek 原廠一鍵配置？ | 否 | 高 |
| 是否使用專屬 Model Catalog？ | 是 | 高 |
| 是否優先導入 Code Mode？ | 是 | 高 |
| 是否永久使用 Max Reasoning？ | 否 | 高 |
| 是否使用原生 Reasoning Profiles？ | 是 | 高 |
| 是否新增通用 Gateway？ | 不需要作為前置 | 高 |
| 是否新增 Agent Framework？ | 否 | 高 |
| 是否重構 AES 核心控制平面？ | 不列入本階段 | 高 |
| 是否保留 AES r19 全部必要工程契約？ | 是 | 高 |
| 是否先完整收斂 AES？ | 否 | 高 |
| 是否可直接繼承調校成果至 H&amp;C？ | 具高度復用價值 | 高 |
| 實際效能提升幅度 | 尚無實測 | 不作數值裁決 |

## 最終推薦方案

# AES Tuned

AES v1.1.1 · AMBP r19

---

**DeepSeek Official**

Model Catalog v1.7.0

Reasoning／Code Mode

**OpenCode Go Official**

Responses／Provider

Session／Cache／Quota

## Codex Native Tuned

High Default · Low Fast · Max On-demand

Native Tools · JIT Context · Controlled Parallelism

**AES Existing Engineering Stack**

CKRS 0.8.1 × PA Compiler 0.6.1 × PA FDE 0.5.1

完整保留工程施工、治理、驗收及交付能力

## GENIE MAKER H&amp;C

下一階段自舉工程

最終候選工程決策代碼：

```text
BASELINE_AES_V1_1_1_AMBP_R19

ADOPT_DUAL_OFFICIAL_NATIVE_INTEGRATION
RETAIN_OPENCODE_GO_PROVIDER
TARGET_DEEPSEEK_FLASH_1214

ADAPT_OFFICIAL_MODEL_CATALOG
ADOPT_NATIVE_REASONING_PROFILES
QUALIFY_NATIVE_CODE_MODE
QUALIFY_FREEFORM_APPLY_PATCH
QUALIFY_PARALLEL_TOOL_CALLS

PREFER_JIT_CONTEXT
PRESERVE_INTENT_FIDELITY
PRESERVE_NATIVE_SESSION_RECOVERY
PRESERVE_SINGLE_CANONICAL_WRITER
PRESERVE_INDEPENDENT_ASSURANCE

REJECT_UNNECESSARY_GATEWAY
REJECT_NEW_AGENT_RUNTIME
REJECT_UNBOUNDED_MAX_REASONING
REJECT_BLIND_CONFIG_REPLACEMENT

DEFER_FULL_AES_CONVERGENCE
PROMOTE_AES_TUNED_TO_HC_BOOTSTRAP
```

## 最終結論

主人，本回合研究後，我認為 AES Tuned 最合理的工程實現，不是另外開發一套 DeepSeek × Codex 最佳化框架，而是：

**直接融合 DeepSeek 官方的模型專屬調校方案、OpenCode Go 官方的 Codex 接入方案、Codex 原生工程能力，以及 AES r19 已經成熟的工程治理與驗收能力。**

這條路線同時滿足：

- 最大化 DeepSeek 1214 與 Codex 的原生協作能力。
- 保留你已經使用成功的 OpenCode Go 供應鏈。
- 不重複造外部現有輪子。
- 不破壞 AES 現有工程能力。
- 不額外引入不必要的 Runtime。
- 不提前進行完整 AES 工程收斂。
- 將調校成果直接用於 GENIE MAKER H&amp;C 自舉施工。

**最重要的是，AES Tuned 應是一項小而有效的施工工具最佳化工程，而不是另一個大型產品開發專案。**

## Prompt:
2026/12/26 下午4:00:33

你必須掛載使用「CKRS_0.8.1 」，再執行以下研究任務。\
\
任務目標：\
你必須整合前回合的「 鑑定、分析、評估、規劃 」，再進行以下項目的「研究分析 + 交叉比對 + 鑑定評估」：\
"\
所以理論上，「**AES Tuned**  」應該做成對CODEX額外的小插件或薄契約包，而非對AES的升級或修補，對嗎?

註：我希望這個「**AES Tuned**  」的設置，對GPT桌面應用程式的CODEX，和HERMES連接用的CODEX CLI都生效。
"\
\
任務要求：\
\
你必須針對以上項目，進行網路搜索"2026年12月15日"以後相關主題的最新資料，並對「搜索資料」進行「研究分析+交叉比對」。\
\
你必須針對任務目標，對全部相關資料進行「研究分析+交叉比對」，再進行「客觀、中立、不帶預設立場」的鑑定、評估、高信心度裁決，不可用"如果、可能、須測試"的角度回答，最後以文字提出完整報告。

## Response:
2026/12/26 下午4:00:41 · gpt-6-2

> **⁨已搜尋⁩ ⁨⁨5⁩ 個網站⁩**
>
> 
>
> **⁨已搜尋⁩ ⁨⁨6⁩ 個網站⁩**
>
> 
>
> 運作了 32s

# AES Tuned：獨立薄契約包 × Codex Desktop／CLI 雙宿主共用方案

## 一、核心工程裁決

主人，**你的理解基本正確，而且我建議正式將 AES Tuned 從 AES 本體的升級工程中分離出來。**

但在工程實現上，我更推薦將它製作成「Codex 模型協作調校薄契約包（Model-Harness Tuning Pack）」，而不是傳統意義上需要常駐執行的 Codex Plugin。

原因是前回合規劃的調校內容，主要涉及：

- OpenCode Go Provider 與 Responses API。
- DeepSeek 1214 專屬 Model Catalog。
- Codex Reasoning、Code Mode、Tool Schema。
- Context、Compaction、Session、Cache。
- Native Subagent 與平行工具協作。
- 配置安裝、版本管理、相容性驗證及回復。

這些主要屬於 **Codex 宿主配置與模型協作層**，並不屬於 AES 的工程治理、施工控制或驗收邏輯。

而你本回合新增的要求--同時對 GPT 桌面應用程式中的 Codex，以及 Hermes 所連接的 Codex CLI 生效--更進一步支持將 AES Tuned 獨立化。

理想的設計應當是**一份調校契約、兩個宿主共用、原生配置生效、零新增常駐 Runtime**。

---

## 二、最新官方資料：雙宿主共用具有原生架構依據

### 2.1 Codex 原生配置已具備共用能力

截至 2026-12-26，本回合取得的 [learn.chatgpt.com](https://learn.chatgpt.com/docs/config-file/config-advanced?utm_source=chatgpt.com) 及 [learn.chatgpt.com](https://learn.chatgpt.com/docs/cli/reference?utm_source=chatgpt.com)，確認 Codex 具備以下配置機制：

| 原生機制 | 工程用途 |
|--------|--------|
| `CODEX_HOME` | Codex 配置及本機狀態根目錄 |
| `config.toml` | 使用者層級共用配置 |
| `model_providers` | 模型供應商接入 |
| Model Catalog | 模型能力及工具行為宣告 |
| Native Profiles | 不同施工配置 |
| `--profile` | CLI 選擇指定配置 |
| `--config` | 單次執行配置覆寫 |
| Project Config | 可信任專案的局部配置 |

\[[Advanced Configuration](https://learn.chatgpt.com/docs/config-file/config-advanced?utm_source=chatgpt.com); [Command line options – Codex CLI](https://learn.chatgpt.com/docs/cli/reference?utm_source=chatgpt.com); [Configuration Reference](https://learn.chatgpt.com/docs/config-file/config-reference?translationFallback=fr-FR&utm_source=chatgpt.com)\]

其中有兩項重要發現。

**第一，Codex 的 Provider 配置屬於使用者／宿主層級，而不是 AES Repository 層級。**

官方文件明確指出，專案內的 `.codex/config.toml` 不具備覆寫部分 Provider、認證及 Profile 選擇設定的權限。

這直接支持將 AES Tuned 從 AES Repository 的產品邏輯中分離出來。

**第二，現行 Codex 已提供獨立 Profile 配置檔。**

最新官方文件所列形式為：

```text
$CODEX_HOME/
├── config.toml
└── profile-name.config.toml
```

CLI 可透過：

```powershell
codex --profile profile-name
```

選擇配置。

官方文件亦提供舊式 `[profiles.profile-name]` 配置的遷移說明。\[[Advanced Configuration](https://learn.chatgpt.com/docs/config-file/config-advanced?site_locale=en&utm_source=chatgpt.com)\]

因此，AES Tuned 應使用現行原生 Profile 機制，而不是自行開發 Profile Manager。

### 2.2 Hermes 已經具備共用 Codex 配置的原生機制

本回合最關鍵的 Hermes 技術資料，是 Nous Research 官方 Repository 中的：

[github.com](https://github.com/NousResearch/hermes-agent/blob/main/apps/docs/content/en/user-guide/features/codex-app-server-runtime.md?utm_source=chatgpt.com)

該文件明確說明：

- Hermes 預設將 Codex 子程序指向 `~/.codex/`。
- 不同 Hermes Profiles 預設可以共用 Codex 的認證、Plugins 及配置。
- 支援透過 `CODEX_HOME` 進行個別隔離。
- 啟動 Codex App Server 時會繼承宿主環境變數。
- Hermes 具備 MCP 配置轉換機制，並保留使用者編輯的配置內容。

\[[hermes-agent/apps/docs/content/en/user-guide/features/codex-app-server-runtime.md at main · NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent/blob/main/apps/docs/content/en/user-guide/features/codex-app-server-runtime.md?utm_source=chatgpt.com)\]

這項原生能力與你的需求高度吻合。

也就是說，Hermes 不需要另外實作一套 DeepSeek 1214 × Codex 調校系統，而應直接消費已經安裝完成的 Codex 原生配置。

不過，Hermes 的 App Server Runtime 與直接呼叫 `codex exec` 是不同的宿主接入方式。兩者都應遵守同一份調校契約，但各自的啟動參數及配置優先序必須明確管理。

### 2.3 OpenCode Go 已有官方多 Harness 接入能力

[opencode.ai](https://opencode.ai/zht/docs/console/harnesses/?utm_source=chatgpt.com) 目前已涵蓋 Codex、Hermes、DeepSeek Harness 等多種 Agent 宿主，並提供官方配置工具。

```powershell
npx @opencode/console setup codex
```

官方工具還支援工作區配置同步，以及保留原有 Provider 的 `--keep-provider` 選項。\[[Harness](https://opencode.ai/zht/docs/console/harnesses?utm_source=chatgpt.com)\]

因此，AES Tuned 應直接復用 OpenCode 官方接入能力，不需要自行建造認證管理器、模型供應商 Gateway 或模型 API 轉換層。

但官方同步工具與 AES Tuned 不應同時管理同一個配置欄位，避免後續自動更新覆蓋已經完成的調校。

以上官方資料均為本回合取得的現行文件；其中部分文件未提供明確的最後修改日期，不能全部認定為 12 月 15 日以後才新增的功能。

### 2.4 決定性證據：DeepSeek 官方直接確認 Desktop／CLI 共用配置

本回合取得的 [api-docs.deepseek.com](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com) 文件，直接確認 ChatGPT Desktop、Codex CLI 及 VS Code Codex Extension 共用配置檔。

其官方 Setup v1.7.0 的實現方式也非常值得參考：

| 官方 Setup 行為 | AES Tuned 對應設計 |
|--------|--------|
| 備份既有 Codex 配置 | 復用 |
| 安裝專屬 Model Catalog | 適配 OpenCode Go |
| 更新 Provider 配置 | 保留 Go 供應鏈 |
| 啟用模型專屬工具能力 | 選擇性適配 |
| 保留 MCP 與專案信任設定 | 強制保留 |
| 配置生效前檢查 | 復用 |
| 提供原始配置還原 | 復用 |
| Desktop／CLI 共用 | 核心設計 |

\[[Integrate with Codex](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com)\]

OpenAI 自身的 [learn.chatgpt.com](https://learn.chatgpt.com/docs/models?surface=app&utm_source=chatgpt.com) 也確認 ChatGPT Desktop、Codex CLI 及 IDE Extension 使用相同的 `config.toml`。\[[Models](https://learn.chatgpt.com/docs/models?surface=app&utm_source=chatgpt.com)\]

因此，雙宿主共用並不是本報告自行發明的架構，而是現有 Codex 原生機制。

### 2.5 必須重視的反方證據

共用配置也意味著配置修改的影響範圍較大。

GitHub 已有相關問題紀錄：

| 社群問題 | 工程啟示 |
|--------|--------|
| [github.com](https://github.com/openai/codex/issues/50910?utm_source=chatgpt.com) | Windows Desktop 繼承第三方 Provider 後，原有 OpenAI 模型及對話顯示受到影響 |
| [github.com](https://github.com/openai/codex/issues/67431?utm_source=chatgpt.com) | CLI 可用的自訂模型未必正確出現在 Desktop Model Picker |
| [github.com](https://github.com/openai/codex/issues/16984?utm_source=chatgpt.com) | Desktop UI 可以決定 Thread 的實際模型 |
| [github.com](https://github.com/openai/codex/issues/22484?utm_source=chatgpt.com) | 移除舊 Provider ID 會影響部分既有 Session 的恢復 |

\[[Windows Desktop App inherits third-party Codex provider and hides OpenAI account/models/chats · Issue \#50910 · openai/codex](https://github.com/openai/codex/issues/50910?utm_source=chatgpt.com); [\[Windows\] GPT-6.3 Astra missing from model picker when using a custom API provider · Issue \#67431 · openai/codex](https://github.com/openai/codex/issues/67431?utm_source=chatgpt.com); [Codex Desktop ignores config.toml default model (gpt-5.4) and sends gpt-5.3-codex via OverrideTurnContext · Issue \#16984 · openai/codex](https://github.com/openai/codex/issues/16984?utm_source=chatgpt.com); [Codex Desktop visible chats fail to resume when saved provider id is no longer configured · Issue \#22484 · openai/codex](https://github.com/openai/codex/issues/22484?utm_source=chatgpt.com)\]

上述問題早於本回合指定的 12 月 15 日研究門檻，因此僅作為歷史反證，不當作最近兩週的新事件。

它們揭示了一個重要工程原則：

**共用配置不等於兩個宿主的有效執行狀態永遠完全相同。**

AES Tuned 必須保留既有 Provider、認證及 Session 資料，並避免強制覆寫 Desktop 中所有模型選擇。

---

# 三、AES Tuned 應該是 Plugin、Skill，還是薄契約包？

## 3.1 四種實現方式交叉比對

| 比對維度 | AES 本體升級 | Codex Plugin | Skill 指令包 | 獨立薄契約包 |
|--------|--------|--------|--------|--------|
| Provider 配置 | 間接 | 非主要職責 | 不適合 | 原生配置 |
| Model Catalog | 間接 | 非主要職責 | 不適合 | 原生配置 |
| Reasoning 配置 | 間接 | 部分 | 行為引導 | 原生配置 |
| 工具行為調校 | 部分 | 適合擴充 | 行為引導 | 原生配置 |
| Desktop／CLI 共用 | 需額外接線 | 支援 | 支援 | 支援 |
| Hermes CLI 繼承 | 間接 | 依載入狀態 | 依載入狀態 | 原生繼承 |
| 非 AES 任務復用 | 較低 | 高 | 高 | 高 |
| 安裝及回復 | 較複雜 | 部分 | 簡單 | 簡單 |
| AES 核心耦合 | 高 | 低 | 低 | 無必要耦合 |
| 維護成本 | 較高 | 低至中 | 低 | 低 |
| 本回合裁決 | 不採用 | 選配 | 輔助 | **主要方案** |

## 3.2 為什麼不直接做成純 Codex Plugin？

OpenAI 官方的 Plugin 設計，主要是將 Skills、MCP、App Integrations 等可復用能力封裝成可安裝套件。

其原生 Plugin 結構包含 `.codex-plugin/plugin.json`、Skills 及 MCP 配置等內容。\[[ChatGPT &amp; Codex changelog](https://learn.chatgpt.com/docs/changelog?type=chatgpt-desktop-app&utm_source=chatgpt.com)\]

這非常適合封裝 CKRS、PA-ASES 等 Agent 工程能力。

但是 AES Tuned 的核心責任是模型接入及 Harness 啟動配置。這些配置在 Agent 正式執行任務前就應該已經生效。

不能只靠安裝一個 Skill，讓模型閱讀指令後自行宣告支援 Code Mode、1M Context 或 Parallel Tool Calls。

同樣，現有 Plugin 文件並未建立普通 Plugin 可以任意接管使用者層級 Provider 及認證配置的權限。

因此，純 Plugin 不是最合適的主要實現形式。

## 3.3 最佳方案：薄契約包為核心，Plugin 為選配入口

# AES Tuned

Codex Model-Harness Tuning Pack

**必要核心**

Provider Contract

Model Catalog

Native Profiles

Install／Doctor／Rollback

**選配入口**

Codex Plugin Manifest

Tuning Management Skill

自然語言配置管理

相容性診斷入口

Plugin 不負責攔截模型請求，也不成為工程執行鏈路中的額外 Runtime。

我的正式推薦是：

> **AES Tuned = 獨立、可安裝、可版本化、可回復的 Codex 模型協作薄契約包。**

Plugin 化可以改善你的操作便利性，但不是模型調校生效的必要條件。

---

# 四、GPT Desktop × Hermes Codex CLI 雙宿主目標架構

## 4.1 ONE Tuning Contract × TWO Native Hosts

## OWNER

唯一、單人、單機

```svg
<svg viewBox="0 0 320 30" width="100%" height="30px" xmlns="http://www.w3.org/2000/svg"><path d="M160 0 V12 H80 V30 M160 12 H240 V30" fill="none" stroke="currentColor" stroke-opacity=".45" stroke-width="1.5" /></svg>
```

**ChatGPT Desktop**

本機 Codex

---

人工互動施工

AES／H&amp;C 開發

**Hermes Agent**

Codex CLI／App Server

---

自主工程調派

無人值守長任務

```svg
<svg viewBox="0 0 320 30" width="100%" height="30px" xmlns="http://www.w3.org/2000/svg"><path d="M80 0 V15 H240 V0 M160 15 V30 M155 24 L160 30 L165 24" fill="none" stroke="currentColor" stroke-opacity=".45" stroke-width="1.5" /></svg>
```

## Codex Native Configuration

共用 CODEX\_HOME

**AES Tuned**

安裝、管理、驗證及回復上述配置

**OpenCode Go**

既有 Responses API 供應鏈

# DeepSeek V4.1 Flash 1214

這個架構有一項非常重要的特性：AES Tuned 不需要在每次模型推理或工具呼叫時執行。

它只需要在安裝、配置變更、診斷、版本升級及回復時工作。日常工程施工仍然由 Codex 原生 Runtime 完成。

## 4.2 雙宿主應共用與隔離的項目

| 配置／資源 | Desktop | Hermes Codex | 策略 |
|--------|--------|--------|--------|
| OpenCode Go Provider | 共用 | 共用 | SSOT |
| DeepSeek 1214 Catalog | 共用 | 共用 | SSOT |
| Reasoning 定義 | 共用 | 共用 | SSOT |
| Code Mode 能力 | 共用 | 共用 | SSOT |
| Apply Patch 格式 | 共用 | 共用 | SSOT |
| Context 能力定義 | 共用 | 共用 | SSOT |
| AES／CKRS／PA Plugins | 可共用 | 可共用 | 原生載入 |
| 實際 Reasoning Effort | 按任務 | 按任務 | 獨立 |
| 任務 Session | 獨立 | 獨立 | 隔離 |
| Worktree | 按任務 | 按任務 | 隔離 |
| Write Scope | 按任務 | 按任務 | 隔離 |
| Approval Policy | 人工互動 | 無人值守政策 | 分離 |
| Task Grant／Lease | 獨立 | 獨立 | 隔離 |
| OpenCode Go 配額 | 共用 | 共用 | Owner 統一管理 |

**共用模型調校契約，不共用所有任務狀態及施工權限。**

這是本方案最重要的雙宿主工程原則。

---

# 五、AES Tuned 的最小套件結構

建議製作獨立版本化套件，初始版本可命名為 `AES Tuned 0.1.0`。

```text
AES-Tuned/
│
├── README.md
├── tuning.lock.json
│
├── config/
│   ├── provider.toml
│   ├── models.json
│   ├── deepseek-low.config.toml
│   ├── deepseek-high.config.toml
│   └── deepseek-max.config.toml
│
├── scripts/
│   └── aes-tuned.ps1
│
├── tests/
│   └── qualification/
│
└── evidence/
```

這是建議的最小邏輯結構，不要求每一個目錄都建立獨立子系統。

| 工件 | 責任 |
|--------|--------|
| `README.md` | 使用方式及施工邊界 |
| `tuning.lock.json` | 版本、來源、相容性及配置摘要 |
| `provider.toml` | OpenCode Go 原生接入配置片段 |
| `models.json` | DeepSeek 官方 Catalog 適配 |
| Profiles | Low／High／Max 推理配置 |
| `aes-tuned.ps1` | 安裝、診斷、更新及回復 |
| Qualification | 雙宿主驗收 |
| Evidence | 實際配置及驗收證據 |

你目前的 AES 工程環境以 Windows／PowerShell 為主，因此我建議第一版直接採用 PowerShell，不需要另外引入 Python Runtime、Node.js Runtime 或跨平台安裝框架來管理這些配置。

這不代表 Codex、Hermes 或既有官方工具本身不需要各自的 Runtime。

## 5.1 選配 Codex Plugin 封裝

為了讓你能透過自然語言管理 AES Tuned，可以增加：

```text
AES-Tuned/
├── .codex-plugin/
│   └── plugin.json
└── skills/
    └── tuning-management/
        └── SKILL.md
```

這個 Skill 只需要負責識別你的操作意圖，並調用既有管理腳本，例如：

- 「檢查 AES Tuned 是否正常。」
- 「檢查 Desktop 和 Hermes 的 Codex 是否使用同一份模型配置。」
- 「更新 DeepSeek 官方 Catalog。」
- 「回復調校前的 Codex 配置。」

它不需要常駐、不需要攔截工具、不需要自行推理每一次工程任務的模型參數。

---

# 六、安裝後的實際生效位置

AES Tuned 套件本身不是 Codex 的有效配置根目錄。

安裝程序應將經過核定的配置投影至 Codex 原生配置位置。

Windows 預設示意：

```text
%USERPROFILE%\.codex\
│
├── config.toml
├── models.json
│
├── deepseek-low.config.toml
├── deepseek-high.config.toml
├── deepseek-max.config.toml
│
├── auth.json
├── plugins\
├── skills\
└── sessions\
```

實際位置以 `CODEX_HOME` 為準。

其中，AES Tuned 只管理它被授權管理的配置欄位及檔案，不接管 `auth.json`、歷史 Sessions 或其他 Plugins。

## 6.1 共用配置候選

```toml
# Codex user-level configuration

model = "deepseek-v4.1-flash"
model_provider = "opencode-go"
model_reasoning_effort = "high"
model_catalog_json = "models.json"

[model_providers.opencode-go]
name = "OpenCode Go"
base_url = "https://opencode.ai/inference/go/openai/v1"
env_key = "OPENCODE_API_KEY"
wire_api = "responses"
```

這是候選配置片段，正式施工應保留你目前已可用的 Provider ID、憑證接入方式及 Catalog 路徑，不能直接用此片段覆蓋整份配置。

尤其不能因為 AES Tuned 的安裝而破壞既有 Session 所引用的 Provider ID。

## 6.2 Native Profiles

例如 `deepseek-high.config.toml`：

```toml
model = "deepseek-v4.1-flash"
model_provider = "opencode-go"
model_reasoning_effort = "high"
```

Low 和 Max Profile 則只需調整對應推理等級，並採用經 OpenCode Go 准入的參數值。

不需要將完整 Provider、Catalog 或工程治理配置複製三份。

---

# 七、雙宿主具體使用方式

## 7.1 ChatGPT Desktop 中的 Codex

使用共用 `CODEX_HOME` 的原生配置，重新啟動本機 Desktop Codex，並在模型選擇介面使用相應的自訂模型。

預期生效範圍：

| 能力 | 配置來源 |
|--------|--------|
| DeepSeek 1214 | 共用 Model ID |
| OpenCode Go | 共用 Provider |
| 模型能力 | 共用 Catalog |
| Reasoning | 原生配置及 UI 選擇 |
| Code Mode | Catalog／Native Features |
| AES 工程能力 | 已安裝 AES Plugins |
| CKRS／PA-ASES | 既有原生 Plugins |

不需要額外開發 ChatGPT Desktop 專屬 Extension。

但這裡指的是**本機 Codex 執行環境**，不是將整個 ChatGPT 雲端聊天服務的底層模型替換成 DeepSeek，也不包含遠端 Work Cloud 的模型配置。

## 7.2 Hermes 連接的 Codex CLI

Hermes 所啟動的 Codex 使用相同的 `CODEX_HOME`，並透過原生 Profile 選擇所需施工策略。

例如：

```powershell
codex --profile deepseek-high
```

非互動施工的候選形式：

```powershell
codex exec --profile deepseek-high "執行已授權的工程任務"
```

Hermes 的 App Server Runtime 則直接使用共用配置及其原生 Thread 啟動介面，不需要為了 Profile 而強制改成 `codex exec`。

| Hermes 接線責任 | 處置 |
|--------|--------|
| Codex Binary Path | 使用核定版本 |
| CODEX\_HOME | 與 Desktop 共用配置 |
| Model Provider | OpenCode Go |
| Model Catalog | 共用 |
| Model Override | 遵守調校契約 |
| Reasoning Override | 按任務選擇 |
| Session | 獨立 |
| 任務調派 | Hermes 原生 |
| 工程治理 | AES／未來 H&amp;C |
| 模型調校 | AES Tuned |

Hermes 自身用來進行對話及調派的模型，仍然由 Hermes 自己的 Provider 配置管理。AES Tuned 不需要接管 Hermes Main Agent 的模型供應設定。

---

# 八、AES Tuned 應該具備哪些管理能力？

我建議只保留六項管理操作。

候選操作形式：

```powershell
.\aes-tuned.ps1 inspect
.\aes-tuned.ps1 install
.\aes-tuned.ps1 doctor
.\aes-tuned.ps1 status
.\aes-tuned.ps1 update
.\aes-tuned.ps1 rollback
```

這些是建議設計的管理指令，目前尚未實作。

不應加入 `serve`、`daemon`、`scheduler`、`agent-loop`、`proxy` 等常駐執行服務。

---

# 九、AES Tuned 與 AES 本體的責任分離

這是本回合需要正式修正前回合規劃的地方。

| 前回合 AES Tuned 調校項目 | 本回合重新歸屬 |
|--------|--------|
| OpenCode Go Provider | AES Tuned |
| DeepSeek Model Catalog | AES Tuned |
| Reasoning Profiles | AES Tuned |
| Code Mode | AES Tuned |
| Freeform Apply Patch | AES Tuned |
| Parallel Tool 能力 | AES Tuned |
| Context Window 配置 | AES Tuned |
| Codex 原生 Compaction 設定 | AES Tuned |
| Provider Session 相容性 | AES Tuned |
| Mission Checkpoint | AES／H&amp;C |
| Grant／Lease | AES／H&amp;C |
| FDE RCA | PA-ASES FDE |
| Intent Fidelity | AES／PA-ASES |
| CKRS Research | CKRS |
| Lane 調派 | AES／未來 Hermes |
| Single Canonical Writer | AES／H&amp;C |
| 無進展迴圈工程治理 | AES／H&amp;C |
| Oracle／Acceptance | AES／H&amp;C |
| 完整工程收斂 | H&amp;C Converged |

尤其需要注意：前回合提到的無進展迴圈防護、任務 Checkpoint、Lane 調度及工程治理，不應被搬入 AES Tuned。

否則 AES Tuned 將逐漸膨脹成另一套 Agent Harness，違反你希望它是小型插件或薄契約包的初衷。

---

# 十、是否需要修改 AES Repository？

## 正式裁決：不需要將修改 AES 本體列為前置工程。

以本回合承接的 AES v1.1.1／AMBP r19 基線而言，AES Tuned 的主要施工對象應是 Codex 執行環境。

**AES v1.1.1**

工程能力套件

---

Intent、Mission、Blueprint、FDE、Evidence、Acceptance。

保持原始產品基線

**AES Tuned 0.1.0**

模型協作調校套件

---

Provider、Catalog、Profiles、Native Tools、配置管理。

獨立版本生命週期

AES Repository 可以在後續施工紀錄中引用 AES Tuned 的版本及驗收證據，但沒有必要為了這次調校而升級 AES 的核心程式碼版本。

建議版本表達方式：

```text
AES:           1.1.1
AMBP:          r19
AES Tuned:     0.1.0
Codex:         qualified version
Model:         DeepSeek V4.1 Flash 1214
Provider:      OpenCode Go
```

而不是：

```text
AES v1.2.0 - DeepSeek Tuning Rewrite
```

這樣能保持產品版本與施工工具版本的獨立性，也能避免每次 DeepSeek 或 Codex 更新時，都被迫重新發布 AES。

---

# 十一、最小雙宿主驗收契約

AES Tuned 的驗收應聚焦模型與宿主接線，而不是重新執行一套完整 AES 產品開發工程。

| Gate | 驗收內容 |
|--------|--------|
| AT01 | 原始 Codex 配置可備份及回復 |
| AT02 | Desktop 與 Hermes Codex 配置來源可識別 |
| AT03 | OpenCode Go 1214 模型映射正確 |
| AT04 | Model Catalog 正確載入 |
| AT05 | Desktop 實際使用指定模型 |
| AT06 | Hermes Codex 實際使用指定模型 |
| AT07 | Reasoning 等級正確傳遞 |
| AT08 | Code Mode／Apply Patch／原生工具正常 |
| AT09 | 既有 AES Plugins 及工程能力無退化 |
| AT10 | 既有認證、Session、權限及配置未遭破壞 |
| AT11 | 真實工程任務具備調校增益證據 |
| AT12 | AES Tuned 可獨立更新及回復 |

其中 AT05、AT06 應以實際有效配置及模型請求證據為準，不能只讀取 `config.toml` 就宣告雙宿主正式通過。

這是正式交付驗收條件，而不是對本回合架構選型的猶豫。

---

# 十二、AES Tuned 最小施工 Roadmap

我建議將前回合五個 Wave 進一步收斂為四個階段。

## T0

**Baseline Recovery**

盤點現有 Desktop、Codex CLI、Hermes、OpenCode Go 及 AES 配置，建立可回復基線。

---

## T1

**Native Tuning Pack**

復用 DeepSeek 與 OpenCode Go 官方方案，製作獨立薄契約包及原生配置。

---

## T2

**Dual-host Qualification**

完成 Desktop 與 Hermes Codex 的原生接入、工程能力保真及效率驗收。

---

## T3

**Independent Release**

發布 AES Tuned 獨立版本，保存配置、來源、驗收及回復證據，交付 H&amp;C 自舉施工。

本階段不需要重新製作 AES 的 159 REQ、238 DAG、315 AC 全部工程規格，也不應新增一套大型 AMBP。

直接使用 AES 現有工程能力來施工及驗收 AES Tuned 即可。

---

# 十三、未來 GENIE MAKER H&amp;C 如何繼承？

獨立化之後，AES Tuned 的價值將不再侷限於 AES。

## AES Tuned

獨立 Codex 調校能力

```svg
<svg viewBox="0 0 320 32" width="100%" height="32px" xmlns="http://www.w3.org/2000/svg"><path d="M160 0 V12 H53 V32 M160 12 V32 M160 12 H267 V32" fill="none" stroke="currentColor" stroke-opacity=".4" stroke-width="1.5" /></svg>
```

**AES**

既有工程施工

**H&amp;C**

GENIE MAKER

**其他專案**

Codex 工程施工

因此，後續工程路線應修正為：

| 階段 | 工程目標 |
|--------|--------|
| S0 | AES v1.1.1 Frozen |
| S1 | 獨立製作 AES Tuned |
| S2 | AES 使用 AES Tuned 施工 |
| S3 | AES 重構為 GENIE MAKER H&amp;C |
| S4 | H&amp;C 直接復用 AES Tuned |
| S5 | H&amp;C Engineering Convergence |
| S6 | H&amp;C 自舉開發 H&amp;D |

當進入 H&amp;D 時，DSH 使用自身的原生模型協作配置，不應將 Codex 專屬調校參數強行移植至 DSH。

---

# 十四、CKRS 0.8.1 研究狀態及限制

(LIMITED) **架構選型已形成，尚未進行本機施工**

| 研究項目 | 狀態 |
|--------|--------|
| CKRS 0.8.1 Research Skill | 已掛載讀取及使用 |
| CKRS Technical Investigation | 已掛載讀取及使用 |
| 前回合研究整合 | 已完成 |
| 12 月 15 日後資料搜尋 | 已執行 |
| Codex 官方配置文件 | 已取得 |
| DeepSeek 官方 Codex 文件 | 已取得 |
| OpenCode 官方 Harness 文件 | 已取得 |
| Hermes Codex Runtime 文件 | 已取得 |
| Desktop／CLI 共用配置交叉核對 | 已完成文件層級核對 |
| GitHub 反方證據 | 已取得 |
| 本機 Desktop／CLI 版本盤點 | 未執行 |
| 本機 Hermes 啟動配置 | 未讀取 |
| AES Repo 全量重新稽核 | 未執行，沿用前回合已讀取基線 |
| CKRS CLI／JIT DAG／Evidence Ledger | 未執行 |
| 正式雙宿主 E2E | 未執行 |

本回合取得的官方文件具有很高的架構參考價值，但部分頁面只有近期擷取日期，沒有可確認的發布或修改日期。因此，不能將全部證據宣稱為 2026 年 12 月 15 日以後新發布的內容，也沒有足夠的近期獨立社群統計來宣稱整個技術社群已形成一致共識。

另外，AES Tuned 0.1.0、套件目錄、六項管理操作、AT01-AT12 驗收契約及四階段施工規劃，均為本回合提出的候選設計，尚未經 Owner 正式核定。本回合沒有修改任何 Repository 或本機配置。

---

# 十五、最終工程裁決

| 工程命題 | 裁決 | 信心程度 |
|--------|--------|--------|
| AES Tuned 應獨立於 AES？ | 是 | 高 |
| 是否需要升級 AES 核心？ | 不列為前置 | 高 |
| 是否應製作成薄契約包？ | 是，首選 | 高 |
| 是否應製作純 Codex Plugin？ | 不作為核心 | 高 |
| 是否提供 Plugin 操作入口？ | 選配 | 高 |
| 是否共用 Codex 原生配置？ | 是 | 高 |
| Desktop／CLI 是否有原生共用依據？ | 有 | 高 |
| Hermes 是否有原生共用接線依據？ | 有 | 高 |
| 是否共用所有 Session 及權限？ | 否 | 高 |
| 是否新增 Gateway？ | 否 | 高 |
| 是否新增常駐 Runtime？ | 否 | 高 |
| 是否獨立版本及回復？ | 是 | 高 |
| 是否可供 H&amp;C 直接復用？ | 架構上成立 | 高 |
| 目前本機雙宿主是否已正式通過？ | 尚未施工驗收 | 未取得實測證據 |

## 最終候選設計決策

```text
ADOPT_INDEPENDENT_AES_TUNED_PACK

SEPARATE_AES_PRODUCT_FROM_HARNESS_TUNING

ADOPT_ONE_TUNING_CONTRACT
ADOPT_TWO_NATIVE_CODEX_HOSTS
ADOPT_SHARED_CODEX_CONFIGURATION

RETAIN_OPENCODE_GO
TARGET_DEEPSEEK_1214
ADAPT_OFFICIAL_MODEL_CATALOG
ADOPT_NATIVE_PROFILES

ISOLATE_TASK_SESSIONS
PRESERVE_HOST_APPROVAL_POLICIES
PRESERVE_AES_ENGINEERING_CONTRACTS

OPTIONAL_CODEX_PLUGIN_ENTRY

ZERO_NEW_PERSISTENT_RUNTIME
ZERO_NEW_GATEWAY
NO_AES_CORE_REWRITE

INDEPENDENT_VERSIONING
INDEPENDENT_ROLLBACK

REUSE_IN_GENIE_MAKER_HC
```

## 最終結論

主人，我建議正式將 AES Tuned 定義為：

**AES Tuned - DeepSeek 1214 × Codex × OpenCode Go Native Tuning Pack**

其產品定位為：

# AES Tuned

Independent · Native-first · Configuration-only Runtime Path

---

必要新增常駐 Runtime

# 0

必要 AES 核心修改

# 0

統一調校契約

# 1

目標 Codex 宿主

# 2

---

ChatGPT Desktop Codex

原生配置

Hermes Codex CLI／App Server

原生配置

上述數量為推薦架構目標，而非已完成施工的統計。

**AES 是工程能力；AES Tuned 是施工工具調校；Codex 是工程執行宿主；Hermes 是未來的工程調派宿主。**

四者應各自保持責任邊界。

這比將 AES Tuned 製作成 AES 的升級修補版更符合 Native-first、Engineering Convergence、低耦合、低維護成本及後續 GENIE MAKER H&amp;C 自舉開發的長期目標。

## Prompt:
2026/12/26 下午4:35:31

你必須掛載使用「CKRS_0.8.1 」，再執行以下研究任務。\
\
任務目標：\
你必須整合前回合的「 鑑定、分析、評估、規劃 」，再進行以下項目的「研究分析 + 交叉比對 + 鑑定評估」：\
"\
那是否可以把本地對CODEX的opencode GO模型接入的相關套件、設置、契約、路由...等等，以及更換opencode GO模型方案API KEY的相關路由，都整合進這個「**AES Tuned**  」包?
"

"\
\
任務要求：\
\
你必須針對以上項目，進行網路搜索"2026年12月15日"以後相關主題的最新資料，並對「搜索資料」進行「研究分析+交叉比對」。\
\
你必須針對任務目標，對全部相關資料進行「研究分析+交叉比對」，再進行「客觀、中立、不帶預設立場」的鑑定、評估、高信心度裁決，不可用"如果、可能、須測試"的角度回答，最後以文字提出完整報告。

## Response:
2026/12/26 下午4:35:38 · gpt-6-2

> **⁨已搜尋⁩ ⁨⁨5⁩ 個網站⁩**
>
> 
>
> **⁨已搜尋⁩ ⁨⁨10⁩ 個網站⁩**
>
> 
>
> 運作了 17s

# AES Tuned：OpenCode Go 接入、配置、路由與 API Key 統一管理方案

## 一、核心工程裁決

主人，**可以，而且我建議將本機 Codex 對 OpenCode Go 的模型接入、相關套件、配置、契約、模型路由及 API Key 更換機制，統一納入 AES Tuned 的管理範圍。**

這比前回合僅將 AES Tuned 定位為 DeepSeek 1214 × Codex 模型協作調校包更加完整。

因為模型接入、供應鏈配置、憑證管理與 Harness 調校，本質上都屬於同一個工程責任領域：**Codex 的模型供應與原生協作環境管理**。

但必須明確區分三件事：

- **統一管理接入與路由**：應納入。
- **統一管理 API Key 的更換、引用及生效機制**：應納入。
- **將真實 API Key 寫入套件、Repository 或自行建造常駐 API Gateway**：不應納入。

因此，AES Tuned 可以從原先的 Model-Harness Tuning Pack，擴展為 **Native Model Integration &amp; Harness Tuning Pack（原生模型接入與 Harness 調校薄契約包）**。

仍然維持獨立於 AES 本體、Desktop／CLI 雙宿主共用、Native-first、零新增常駐 Runtime 的設計原則。

---

## 二、官方技術資料與交叉比對

### 2.1 OpenCode Go 官方已提供完整 Codex 接入機制

本回合直接取得的 [opencode.ai](https://opencode.ai/docs/console/harnesses/codex/?utm_source=chatgpt.com) 明確提供以下原生能力：

| 官方能力 | AES Tuned 整合裁決 |
|--------|--------|
| OpenCode Go Provider | 核心整合 |
| Responses API 接入 | 核心整合 |
| API Key 環境變數引用 | 核心整合 |
| Model ID 選擇 | 核心整合 |
| Native Profiles | 核心整合 |
| Console CLI 自動配置 | 復用官方能力 |
| Console MCP | 按需整合 |
| Go／Pay-as-you-go 分離 | 保留，禁止未授權切換 |

OpenCode 官方已經承擔模型 API 協定適配工作，Codex 可以直接連接其 Responses Endpoint。這意味著 AES Tuned 不需要自行重建 API 協定轉換器。\[[Codex](https://opencode.ai/docs/console/harnesses/codex/?utm_source=chatgpt.com)\]

### 2.2 Codex 原生支援外部憑證供應命令

本回合最有價值的新發現，是 [learn.chatgpt.com](https://learn.chatgpt.com/docs/config-file/config-advanced?utm_source=chatgpt.com) 已提供兩種值得採用的第三方 Provider 認證方式。

| 認證方式 | 工程特性 |
|--------|--------|
| `env_key` | 從環境變數取得 API Key |
| `model_providers.<id>.auth` | 透過外部命令取得 Token，支援更新週期 |

後者允許 Codex 原生呼叫一個憑證取得命令，從其標準輸出讀取 Token，並依配置重新取得憑證。

官方亦明確規定，外部認證命令不能與同一 Provider 的 `env_key`、`experimental_bearer_token` 或 `requires_openai_auth` 混用。\[[Advanced Configuration](https://learn.chatgpt.com/docs/config-file/config-advanced?site_locale=en&utm_source=chatgpt.com)\]

這項能力對你的 API Key 更換需求非常重要。

它提供了一條不需要新增本機 API Gateway、不需要攔截 Codex 請求，也不需要自行修改 Codex 原始碼的原生工程路線。

### 2.3 Provider 配置必須位於宿主層級

[learn.chatgpt.com](https://learn.chatgpt.com/docs/config-file/config-reference?utm_source=chatgpt.com) 明確指出，Project-level Config 不能覆寫使用者層級的部分 Provider、Authentication 及 Profile 配置。\[[Configuration Reference](https://learn.chatgpt.com/docs/config-file/config-reference?utm_source=chatgpt.com)\]

這進一步證實：

**OpenCode Go 接入及 API Key 管理，本來就應該屬於 AES Tuned 這種獨立宿主調校套件，而不是 AES Repository 的工程邏輯。**

### 2.4 OpenCode Go 訂閱、API Key 與 Workspace 的關係

OpenCode 官方 Repository 的 Go 文件說明，Go 訂閱與 Workspace、會員及 API Key 的使用資格存在關聯，同時受到 Workspace 隱私政策及用量限制管理。

官方亦要求 Coding Agent 使用適當的客戶端識別與穩定 Session ID，以維持供應路由及 Prompt Cache 效率。\[[opencode/services/site/src/docs/content/console/go.mdx at dev · anomalyco/opencode](https://github.com/anomalyco/opencode/blob/dev/services/site/src/docs/content/console/go.mdx?utm_source=chatgpt.com)\]

因此，AES Tuned 應管理的是合法訂閱下的憑證切換及配置一致性，而不是透過多組 API Key 輪替來規避 Go 訂閱配額。

---

### 2.5 12 月 15 日以後的最新技術發展

本回合另外針對 OpenCode Console、第三方憑證管理、Codex Provider 接入及 Gateway 方案進行搜尋。

| 最新資料 | 工程價值 | 裁決 |
|--------|--------|--------|
| [opencode.ai](https://opencode.ai/console/changelog?utm_source=chatgpt.com)，12/22 | 個人預算、每日支出及異常用量通知 | 復用官方能力 |
| [opencodeskills.dev](https://opencodeskills.dev/opencode-changelog/?utm_source=chatgpt.com)，12/22 前後 | Workspace 配置、認證及 Provider 持續演進 | 版本鎖定 |
| [github.com](https://github.com/kartikkabadi/opencode-go-proxy?utm_source=chatgpt.com) | 模型目錄同步、Codex 路由及代理 | 技術供體候選 |
| [github.com](https://github.com/openai/codex/blob/main/codex-rs/app-server/README.md?utm_source=chatgpt.com) | 原生 Gateway 認證及外部憑證取得 | 優先復用 |
| [opencode.ai](https://opencode.ai/docs/cli/providers?utm_source=chatgpt.com) | 原生帳號、API Key、OAuth 管理 | 參考，不重建 |

\[[Changelog](https://opencode.ai/console/changelog?utm_source=chatgpt.com); [OpenCode Changelog: Releases to v2.6.7](https://opencodeskills.dev/opencode-changelog/?utm_source=chatgpt.com); [opencode-go-proxy/README.md at main · kartikkabadi/opencode-go-proxy](https://github.com/kartikkabadi/opencode-go-proxy/blob/main/README.md?utm_source=chatgpt.com); [codex/codex-rs/app-server/README.md at main · openai/codex](https://github.com/openai/codex/blob/main/codex-rs%2Fapp-server%2FREADME.md?utm_source=chatgpt.com); [CLI providers](https://opencode.ai/docs/cli/providers?utm_source=chatgpt.com)\]

其中，12 月 22 日 OpenCode Console 新增的個人支出通知，進一步降低了 AES Tuned 自行開發配額監控系統的必要性。

另外，OpenCode Go Proxy 已經具備模型目錄同步及 Codex Catalog 適配等能力，值得作為技術供體研究。但本回合沒有取得足夠證據證明它比現有官方直連方案更高效，也沒有取得足夠的近期社群使用統計支持將其列為必要依賴。

上述部分官方文件及 Repository 是截至 12 月 26 日取得的現行版本，未提供明確發布日期，不能全部認定為 12 月 15 日後新增的功能。

## 三、重新定義 AES Tuned 的完整產品定位

前回合的 AES Tuned 主要有四項責任。本回合建議擴充為六個薄契約模組。

# AES Tuned

Native Model Integration &amp; Harness Tuning Pack

---

---

六個邏輯責任模組，不是六個 Runtime 或六套獨立服務。

| 模組 | 前回合 | 本回合 |
|--------|--------|--------|
| Provider Integration | 基本接入 | 完整管理 |
| Credential Binding | 保留既有認證 | 正式納入 |
| Model Routing | 固定模型映射 | 統一路由契約 |
| Harness Tuning | 核心 | 完整保留 |
| Host Binding | 雙宿主共用 | 完整接線管理 |
| Lifecycle Management | 安裝／回復 | 增加憑證更換及遷移 |

這不是擴張成大型工程平台，而是將原本分散於本機的相關配置及接線責任集中管理。

---

# 四、完整目標架構

## 4.1 管理鏈路與執行鏈路分離

**OWNER**

自然語言管理／安全憑證輸入

## AES Tuned 管理平面

僅在管理操作時執行

**原生配置**

config.toml

Catalog／Profiles

**安全憑證儲存**

OS Credential Store

Active Key Reference

```svg
<svg viewBox="0 0 320 35" width="100%" height="35px" xmlns="http://www.w3.org/2000/svg"><path d="M80 0 V12 H240 V0 M80 12 V35 M240 12 V35" fill="none" stroke="currentColor" stroke-opacity=".4" stroke-width="1.5" /></svg>
```

**GPT Desktop**

Native Codex

**Hermes**

Native Codex CLI

```svg
<svg viewBox="0 0 320 35" width="100%" height="35px" xmlns="http://www.w3.org/2000/svg"><path d="M80 0 V12 H240 V0 M160 12 V35 M155 29 L160 35 L165 29" fill="none" stroke="currentColor" stroke-opacity=".4" stroke-width="1.5" /></svg>
```

## OpenCode Go

官方 Responses API Gateway

# DeepSeek 1214

主要工程施工模型

這套架構有兩條不同的鏈路。

**管理鏈路（Management Plane）：**

Owner → AES Tuned → 原生配置／安全憑證儲存。

**工程執行鏈路（Execution Plane）：**

Codex → OpenCode Go → DeepSeek 1214。

AES Tuned 不成為模型請求的中間代理服務，因此不會因為新增管理功能，就必然增加每次推理的網路往返或模型呼叫成本。

---

# 五、本機現有 OpenCode Go 接入資產應如何整合？

你提到的「相關套件、設置、契約、路由等等」，我建議全部納入盤點及統一治理，但不應不加區分地全部複製進 AES Tuned。

## 5.1 資產整合裁決

| 本機既有資產 | 整合方式 |
|--------|--------|
| OpenCode Go Provider 配置 | 納入管理 |
| Responses API Endpoint | 納入契約 |
| Model ID Mapping | 納入契約 |
| Model Catalog | 適配整合 |
| Codex Profiles | 原生整合 |
| API Key 環境變數 | 統一引用 |
| API Key 更換腳本 | 收斂整合 |
| Codex 啟動腳本 | 最小化整合 |
| Hermes Codex 接線 | 納入宿主契約 |
| Desktop Codex 接線 | 納入宿主契約 |
| Session Header 設定 | 保留原生能力 |
| Proxy／Gateway 設定 | 盤點後裁決 |
| 既有第三方接入套件 | 依必要性保留 |
| 舊配置備份 | 本機安全保存 |
| 真實 API Key | 不納入套件 |
| Codex `auth.json` | 不接管 |
| AES 工程治理配置 | 不遷移 |
| CKRS／PA-ASES | 不遷移 |
| Codex 歷史 Sessions | 不遷移 |

## 5.2 整合不等於重新封裝全部依賴

應採用四種處置策略：

| 策略 | 定義 |
|--------|--------|
| Adopt | 直接採用官方原生能力 |
| Reference | 引用既有外部套件及版本 |
| Adapt | 最小化適配官方配置或腳本 |
| Retire | 淘汰已被原生能力取代的冗餘接線 |

例如，本機已存在的第三方代理套件，不應直接刪除，也不應無條件納入永久依賴。

先將其實際責任識別出來，再由 AES Tuned 管理保留、替換或退役。原有可用接入鏈路必須保留回復點。

這是一種**宿主接入層的局部工程收斂**，不是前幾回合所討論的 AES 全域 Engineering Convergence。

---

# 六、API Key 統一管理：本回合最重要的新增能力

## 6.1 你真正需要的操作效果

未來當你更換 OpenCode Go API Key 時，不應再需要分別修改：

- GPT Desktop Codex 的模型接入。
- Codex CLI 的環境變數。
- Hermes 的 Codex 啟動配置。
- 各種 Profile 或 Provider 配置。
- 本機代理及啟動腳本。
- AES 或 GENIE MAKER H&amp;C 的工程配置。

理想操作是只更換一次憑證，由 AES Tuned 管理所有相關宿主的生效及一致性。

**分散式 Key 更換**

多個配置來源容易不一致

**AES Tuned 統一管理**

**Active Key**

安全儲存

```svg
<svg viewBox="0 0 140 35" width="100%" height="35px" xmlns="http://www.w3.org/2000/svg"><path d="M70 0 V12 H35 V35 M70 12 H105 V35" fill="none" stroke="currentColor" stroke-opacity=".5" stroke-width="1.5" /></svg>
```

Desktop

CLI

兩個宿主引用同一個有效憑證來源

## 6.2 三種 API Key 管理方案交叉比對

| 比對項目 | 環境變數 | 原生 Auth Command＋OS Vault | 自製 API Gateway |
|--------|--------|--------|--------|
| Codex 原生支援 | 有 | 有 | 外部接入 |
| 初始施工成本 | 低 | 低至中 | 高 |
| 憑證集中管理 | 有限 | 強 | 強 |
| 憑證安全性 | 依儲存方式 | 較佳 | 依實作品質 |
| 長任務憑證更新 | 通常涉及程序更新 | 支援重新取得 | 可實作 |
| 新增常駐服務 | 無 | 無 | 通常需要 |
| 額外模型網路代理 | 無 | 無 | 有 |
| Desktop／CLI 共用 | 可配置 | 可配置 | 可配置 |
| 工程裁決 | 相容保留 | **目標首選** | 不預先導入 |

### 正式推薦

採用 **Codex Native Auth Command ＋ OS-native Credential Store** 作為 AES Tuned 的目標憑證管理方案。

同時保留目前已經成功使用的 `env_key` 接入作為相容及回復路線。

---

# 七、Native Auth Command 工程實現

## 7.1 現有原生環境變數方案

目前 OpenCode 官方提供的 Codex 配置形式：

```toml
[model_providers.opencode-go]
name = "OpenCode Go"
base_url = "https://opencode.ai/inference/go/openai/v1"
env_key = "OPENCODE_API_KEY"
wire_api = "responses"
```

這個方案簡單且已經具備官方支援。

但 Windows 程序通常會在啟動時繼承環境變數，因此更新使用者環境變數並不代表已經執行中的 Desktop、Hermes 或 Codex 子程序立即取得新值。

這是需要透過宿主生命週期管理處理的問題，而不是模型路由問題。

## 7.2 目標原生 Auth Command 方案

依 Codex 官方現行配置規格，可以採用以下候選結構：

```toml
[model_providers.opencode-go]
name = "OpenCode Go"
base_url = "https://opencode.ai/inference/go/openai/v1"
wire_api = "responses"

[model_providers.opencode-go.auth]
command = "powershell.exe"
args = [
    "-NoProfile",
    "-NonInteractive",
    "-File",
    "C:/AES-Tuned/scripts/credential-provider.ps1"
]
timeout_ms = 5000
refresh_interval_ms = 300000
```

其中：

- `credential-provider.ps1` 只負責從安全憑證儲存取得目前有效的 Key。
- Codex 原生 Runtime 負責認證及重新取得憑證。
- AES Tuned 負責更新有效憑證引用。
- 不建立 HTTP Listener。
- 不建立額外模型 Gateway。
- 不將真實 API Key 放進 TOML 或命令列參數。

這是根據官方 Auth Command 規格提出的候選配置，路徑及更新週期是示例，並非已經在你本機安裝的設定。

## 7.3 API Key 更換後的效果

| 操作 | `env_key` 方案 | Auth Command 方案 |
|--------|--------|--------|
| 更新安全憑證 | 支援 | 支援 |
| 新啟動 Codex 使用新 Key | 正確注入後成立 | 重新取得憑證 |
| 已執行 Codex 使用新 Key | 通常需要更新程序環境 | 依原生刷新機制 |
| 已送出的模型請求 | 不受追溯修改 | 不受追溯修改 |
| 既有 Session | 保留 | 保留 |
| Provider ID | 不改變 | 不改變 |

需要特別區分：**憑證更新不等於所有正在執行的模型請求立即切換，也不代表跨 Workspace 的遠端 Session 狀態必然相容。**

因此 AES Tuned 應管理憑證更新的生效邊界，而不是承諾無條件熱切換。

---

# 八、API Key 安全儲存選型

對你的 Windows、單人、單機 OWNER 環境，我建議優先復用 Windows 現有的憑證安全能力。

| 方案 | 裁決 |
|--------|--------|
| Windows Credential Manager | 首選候選 |
| PowerShell SecretManagement＋安全 Vault | 可復用候選 |
| Windows DPAPI 保護的本機儲存 | 次選 |
| 既有安全憑證管理器 | 優先保留可用方案 |
| 使用者環境變數 | 相容方案 |
| `.env` 明文檔案 | 不作為正式儲存 |
| `config.toml` 明文 Key | 不採用 |
| 自製加密演算法 | 不採用 |
| 自製 Secret Vault Runtime | 不採用 |

Windows Credential Manager 或其他 OS Vault 主要提供本機靜態儲存保護，不代表同一使用者權限下的所有程序都無法存取憑證。

因此，AES Tuned 還必須保留 Codex Sandbox、程序權限、秘密遮蔽及 Owner 授權邊界。

**API Key 不應進入模型上下文、AGENTS.md、Skill 指令、CKRS Evidence、AES Log 或 Git Repository。**

---

# 九、API Key 更換的正式工程流程

## 9.1 Credential Rotation Contract

我建議將 API Key 更換製作成一項獨立、可回復的管理交易。

1. **Owner 授權更換**
   
   確認此次操作屬於憑證更新、訂閱變更或 Workspace 遷移。
2. **安全輸入新 Key**
   
   使用本機安全輸入介面，不透過模型聊天內容傳遞。
3. **暫存候選憑證**
   
   新 Key 先存入安全憑證儲存，尚未取代有效 Key。
4. **供應鏈驗證**
   
   確認合法 Workspace、Go 使用資格、模型可用性及授權範圍。
5. **切換 Active Key Reference**
   
   更新唯一有效憑證引用，不修改 Model Catalog 或 Provider ID。
6. **雙宿主生效確認**
   
   確認 Desktop 與 Hermes Codex 使用新的憑證來源。
7. **完成或回復**
   
   保存不含秘密的操作紀錄；失敗則回復仍有效的舊憑證。

舊 Key 的撤銷應與本機切換分開處理。已經被 OpenCode 撤銷的 Key，不能靠 AES Tuned 本機 Rollback 恢復其遠端有效性。

## 9.2 四種不同的更換情境

| 情境 | 正確處置 |
|--------|--------|
| 同一 Workspace 更新 API Key | 更新 Credential Reference |
| Go 升級為 Go Plus | 更新訂閱資訊及能力契約 |
| 更換合法 Workspace | 更新憑證及重新核對隱私、模型、預算政策 |
| 更換施工模型 | 更新 Model Profile，不必更換 Key |

這四種操作不應混為一談。

尤其 OpenCode Go 訂閱配額與 API Key 並非一對一關係。新增 Key 不代表新增一份訂閱配額。

---

# 十、模型路由應如何統一整合？

## 10.1 區分四種路由

| 路由類型 | 管理責任 |
|--------|--------|
| Provider Route | AES Tuned |
| Model Route | AES Tuned |
| Credential Route | AES Tuned |
| Engineering Task Route | AES／Hermes／H&amp;C |

前三種屬於模型接入管理，最後一種屬於工程任務調派。

AES Tuned 不應接管 Hermes 的任務調度，也不應自行決定工程任務應由哪一個 Agent 執行。

## 10.2 推薦使用原生宣告式路由

**Native Codex Profile**

Model  
1214

Provider  
Go

Credential  
Active

**OpenCode Go 官方 Endpoint**

候選路由契約：

```yaml
route_id: deepseek-1214-go

provider:
  id: opencode-go
  protocol: responses
  endpoint: https://opencode.ai/inference/go/openai/v1

model:
  requested_id: deepseek-v4.1-flash
  target_release: "1214"

credential:
  reference: opencode-go/active
  storage: os-native-vault

reasoning:
  default: high
  profiles:
    - low
    - high
    - max

fallback:
  automatic_paid_fallback: false
  automatic_key_rotation_on_quota: false
```

這份 YAML 是 AES Tuned 的候選管理契約，不是 Codex 官方配置格式。實際生效仍應透過 Codex 原生 TOML、Catalog 及 Profile 完成。

不需要另外建造一個讀取 YAML 並攔截每次模型請求的 Runtime。

## 10.3 是否需要多模型路由能力？

建議保留擴充性，但第一版仍以 DeepSeek 1214 為主要施工模型。

| 路由 | 定位 |
|--------|--------|
| DeepSeek 1214 High | 主要工程施工 |
| DeepSeek 1214 Low | 輕量任務 |
| DeepSeek 1214 Max | 高難度任務 |
| 其他 OpenCode Go 模型 | Owner 按需選擇 |
| OpenAI 原生 Provider | 保留原有接入 |
| Pay-as-you-go Provider | 不自動切換 |
| 多 Key 自動負載平衡 | 不採用 |
| LLM 動態模型 Router | 不預先新增 |

這樣既能保留你現有的 OpenCode Go 模型方案彈性，又不會讓 AES Tuned 膨脹成另一套模型路由平台。

---

# 十一、AES Tuned 新版最小套件結構

建議在前回合基礎上調整為：

```text
AES-Tuned/
│
├── README.md
├── tuning.lock.json
│
├── contracts/
│   ├── provider-route.json
│   ├── credential-binding.json
│   └── host-binding.json
│
├── config/
│   ├── provider.toml
│   ├── models.json
│   └── profiles/
│       ├── deepseek-low.config.toml
│       ├── deepseek-high.config.toml
│       └── deepseek-max.config.toml
│
├── scripts/
│   ├── aes-tuned.ps1
│   └── credential-provider.ps1
│
├── tests/
│   └── qualification/
│
├── .codex-plugin/       # 選配
└── skills/              # 選配
```

相較於前回合，真正新增的必要責任只有 Credential Binding、Provider Route 管理及憑證取得入口。

不需要另外開發：

| 不必要的元件 | 數量目標 |
|--------|--------|
| 自製 API Gateway | 0 |
| 自製模型代理伺服器 | 0 |
| 自製 Secret Vault | 0 |
| 自製模型路由引擎 | 0 |
| 新增常駐 Agent Runtime | 0 |
| AES 核心修改 | 0 |

套件中的 JSON 契約亦可合併成單一 Manifest。上述目錄是責任分離示意，不是強制要求增加檔案數量。

---

# 十二、Owner 最終使用體驗

考量你的自然語言操作需求，我建議 AES Tuned 提供選配的 Codex Plugin／Skill 作為管理入口。

你可以直接在 GPT Desktop Codex 中下達以下指令：

其中更換 API Key 的操作，應由 Skill 啟動本機安全介面，而不是要求你將 Key 貼進 ChatGPT 對話。

如此一來，AES Tuned 就成為你唯一需要操作的 Codex 模型接入及調校管理入口。

---

# 十三、更新後的工程施工 Roadmap

| Wave | 工程內容 | 交付成果 |
|--------|--------|--------|
| T0 | 盤點現有本機接入資產 | 可回復基線 |
| T1 | 收斂 Provider、Model、Profile 路由 | 原生接入契約 |
| T2 | 整合 API Key 安全管理 | 統一 Credential Binding |
| T3 | DeepSeek 1214 × Codex 調校 | Catalog、Reasoning、Tools |
| T4 | Desktop／Hermes 雙宿主驗收 | 原生 E2E 證據 |
| T5 | AES Tuned 獨立發布 | 版本鎖、安裝及回復能力 |

T0 是重要的施工入口，因為你目前已經存在一套成功運作的 OpenCode Go × Codex 接入鏈路。

施工原則應是先識別既有資產，再整合與精簡，而不是先刪除全部設定，重新安裝另一套接入方案。

## 十四、正式工程驗收契約

| ID | 驗收要求 |
|--------|--------|
| AT01 | 既有接入配置完整盤點 |
| AT02 | 原始可用配置可回復 |
| AT03 | OpenCode Go 官方接入成立 |
| AT04 | DeepSeek 1214 模型映射正確 |
| AT05 | API Key 不進入明文工件 |
| AT06 | API Key 單一管理入口成立 |
| AT07 | Desktop 使用有效憑證 |
| AT08 | Hermes Codex 使用有效憑證 |
| AT09 | Key 更換不破壞 Provider ID |
| AT10 | 新舊憑證切換及失敗回復成立 |
| AT11 | Session 與工程權限保留 |
| AT12 | Codex 原生調校能力成立 |
| AT13 | AES 既有必要工程能力無退化 |
| AT14 | 不發生未授權付費路由 |
| AT15 | 不新增不必要常駐 Runtime |
| AT16 | AES Tuned 可獨立安裝、更新及回復 |

這些驗收責任應復用 AES 現有的工程驗收能力，不另建一套 TQAEP 或驗收平台。

---

# 十五、與 GENIE MAKER 長期工程路線的關係

完成本次責任擴充後，AES Tuned 的長期價值會比原先更高。

## AES Tuned

模型接入 × 憑證管理 × Harness 調校

```svg
<svg viewBox="0 0 320 32" width="100%" height="32px" xmlns="http://www.w3.org/2000/svg"><path d="M160 0 V12 H53 V32 M160 12 V32 M160 12 H267 V32" fill="none" stroke="currentColor" stroke-opacity=".4" stroke-width="1.5" /></svg>
```

**AES**

現有施工能力

**H&amp;C**

未來自舉施工

**其他 Codex 專案**

通用復用

當 AES 重構為 GENIE MAKER H&amp;C 時，不需要重新製作 OpenCode Go 接入、API Key 管理、模型 Catalog 或 Codex 調校方案。

H&amp;C 直接復用 AES Tuned 已建立的宿主環境。

後續 H&amp;D 則可以復用通用的 Provider／Credential 管理契約，但 DSH 的模型接入及 Harness 調校仍應使用 DSH 原生機制，不能直接套用 Codex 專屬配置。

---

# 十六、CKRS 0.8.1 研究狀態及限制

(LIMITED) **已形成工程架構裁決，未進行本機配置遷移**

| 研究項目 | 狀態 |
|--------|--------|
| CKRS 0.8.1 Research Skill | 已讀取及使用 |
| CKRS Technical Investigation Skill | 已讀取及使用 |
| 前回合研究整合 | 已完成 |
| 12 月 15 日後網路搜尋 | 已執行 |
| OpenCode 官方 Codex 文件 | 已直接取得 |
| Codex Native Auth Command | 已取得官方規格 |
| OpenCode Go 訂閱及 Workspace 規則 | 已取得 |
| 12 月 22 日 Console 更新 | 已取得 |
| 外部 Proxy／Gateway 方案 | 已取得部分資料 |
| 本機既有套件及路由盤點 | 未執行 |
| 本機真實 API Key | 未讀取 |
| Desktop／Hermes 憑證切換實測 | 未執行 |
| CKRS CLI／JIT DAG／Evidence Ledger | 未執行 |
| 正式安裝及配置修改 | 未執行 |

本回合的主要限制是尚未取得你本機的實際 Codex、Hermes、OpenCode Go 接入套件清單及配置拓撲，因此不能直接裁決某個既有代理套件已經可以刪除。

官方文件支持本報告的架構選型，但並非所有資料都有 12 月 15 日以後的明確發布日期。近期獨立社群證據亦不足以宣稱已形成普遍共識。

另外，六個責任模組、OS Vault 選型、Native Auth Command 優先策略、套件結構、T0-T5 及 AT01-AT16，都是本回合提出的候選工程決策，尚未經 Owner 正式核定。

---

# 十七、最終工程裁決

| 工程命題 | 裁決 | 信心程度 |
|--------|--------|--------|
| 統一整合 OpenCode Go 接入 | 採用 | 高 |
| 統一管理本機接入套件 | 採用 | 高 |
| 統一 Provider 配置 | 採用 | 高 |
| 統一 Model Routing Contract | 採用 | 高 |
| 統一 API Key 更換入口 | 採用 | 高 |
| Desktop／CLI 共用憑證來源 | 採用 | 高 |
| 使用 Codex Native Auth Command | 目標首選 | 高 |
| 使用 OS-native Credential Store | 採用 | 高 |
| 保留原有環境變數相容方案 | 採用 | 高 |
| 真實 Key 封裝進套件 | 否決 | 高 |
| 新建 API Gateway | 不列入必要工程 | 高 |
| 新建通用 Model Router | 否決為預設方案 | 高 |
| 多 Key 自動規避配額 | 否決 | 高 |
| 修改 AES 核心 | 不列為前置 | 高 |
| H&amp;C 復用 AES Tuned | 採用 | 高 |

最終候選工程決策：

```text
ADOPT_INDEPENDENT_AES_TUNED_PACK

CONSOLIDATE_OPENCODE_GO_INTEGRATION
CONSOLIDATE_PROVIDER_CONFIGURATION
CONSOLIDATE_MODEL_ROUTING
CONSOLIDATE_CREDENTIAL_BINDING

ADOPT_SINGLE_KEY_MANAGEMENT_ENTRY
PREFER_NATIVE_CODEX_AUTH_COMMAND
PREFER_OS_NATIVE_CREDENTIAL_STORE
RETAIN_ENV_KEY_COMPATIBILITY

ADOPT_SHARED_CREDENTIAL_REFERENCE
ADOPT_DUAL_NATIVE_CODEX_HOSTS

PRESERVE_PROVIDER_IDENTITY
PRESERVE_SESSION_COMPATIBILITY
PRESERVE_OWNER_AUTHORITY

REJECT_PLAINTEXT_SECRET_PACKAGING
REJECT_UNAUTHORIZED_PAID_FALLBACK
REJECT_QUOTA_EVASION
REJECT_UNNECESSARY_GATEWAY
REJECT_NEW_PERSISTENT_RUNTIME

PRESERVE_AES_CORE
REUSE_IN_GENIE_MAKER_HC
```

## 最終產品定義

# AES Tuned

Native Model Integration &amp; Harness Tuning Pack

---

統一管理入口

# 1

目標 Codex 宿主

# 2

新增常駐 Runtime 目標

# 0

AES 核心修改目標

# 0

---

以上為推薦產品規格，並非已完成施工的功能清單。

主人，我建議正式採用這個擴充後的產品定位。

**將本機所有與 OpenCode Go × Codex 有關的接入、配置、路由、憑證管理及模型調校責任，統一收斂至 AES Tuned；將實際模型推理、認證傳輸及工具執行，繼續交由 Codex 與 OpenCode Go 原生能力完成。**

如此既能解決目前本機接入配置分散及 API Key 更換的維護痛點，也能保持 AES Tuned 極薄、低耦合、低維護成本，並直接服務未來 GENIE MAKER H&amp;C 的自舉開發。

## Prompt:
2026/12/26 下午5:29:29

你必須掛載使用「[$ckrs-0-8-1](app://Plugin_2bf5fa808f588191ba24d56e370a5795) 」，再執行以下研究任務。\
\
任務目標：\
你必須整合整合本篇對話中，用戶對「**AES Tuned**  」提出的相關「用戶現況、原始意圖、設計/升級原意、需求/痛點、技術選型、目標、要求」，進行深度研究分析+交叉比對+鑑定評估，並進行以下評估：

"

1. 是否要對「**AES Tuned**」進行更正確、更符合其原始意圖的命名?避免其他AI、AGENT對此有誤解的風險?

2.是否要先規劃整合「CODEX接入DEEPSEEK 1214的相關調整」的初版、最小版或MVP版，並予以實作→驗收後，再進行後續相關完整原始意圖的升級。

"\
\
任務要求：\
\
你必須針對以上項目，進行網路搜索"2026年12月15日"以後相關主題的最新資料，並對「搜索資料」進行「研究分析+交叉比對」。\
\
你必須針對任務目標，對全部相關資料進行「研究分析+交叉比對」，再進行「客觀、中立、不帶預設立場」的鑑定、評估、高信心度裁決，不可用"如果、可能、須測試"的角度回答，最後以文字提出完整報告。

## Response:
2026/12/26 下午5:29:39 · gpt-6-2

> **⁨已搜尋⁩ ⁨⁨10⁩ 個網站⁩**
>
> 
>
> **⁨已搜尋⁩ ⁨⁨12⁩ 個網站⁩**
>
> 
>
> 運作了 16s

# AES Tuned 產品重新定義、命名修正與 MVP 漸進式開發研究報告

## 一、核心工程裁決

主人，整合本篇對話中你對 AES Tuned 提出的初始原意、使用現況、後續需求及長期 GENIE MAKER 自舉開發目標，我對本回合兩項議題的工程裁決如下：

| 評估議題 | 裁決 | 信心程度 |
|--------|--------|--------|
| 是否重新命名 AES Tuned？ | **建議重新命名** | 高 |
| 是否先開發最小可用版本？ | **採用** | 高 |
| MVP 是否聚焦 DeepSeek 1214 × Codex × OpenCode Go？ | **是** | 高 |
| 是否一次完成全部模型接入及憑證管理功能？ | 不採用 | 高 |
| 是否修改 AES 本體？ | 不列入施工範圍 | 高 |
| 是否保留完整原始意圖作為後續產品目標？ | 完整保留 | 高 |
| 是否等完整版完成才開始 H&amp;C 開發？ | 不需要 | 高 |

這次最重要的工程修正，是將**產品的完整目標**與**第一個可用版本的施工範圍**分開。

你的真正目的不是開發另一套大型模型管理平台，而是讓目前已經可用的 Codex × OpenCode Go 工程環境，充分發揮 DeepSeek V4.1 Flash 1214 的能力，降低模型與 Harness 之間的協作摩擦，然後直接利用這套經過調校的施工環境開發 GENIE MAKER H&amp;C。

因此，不應讓完整的憑證管理、配置遷移、模型路由治理及管理介面，反過來成為最初模型調校工作的阻塞因素。

---

## 二、最新技術資料與交叉比對

### 2.1 最新資料帶來的關鍵工程啟示

本回合以 2026 年 12 月 15 日以後的資料為主要研究範圍，並將既有官方文件作為架構交叉核對基線。

| 研究來源 | 時間 | 工程啟示 |
|--------|--------|--------|
| [github.com](https://github.com/deepseek-ai/deepseek-harness/discussions/15966?utm_source=chatgpt.com) | 12/17-18 | 模型供應商已更新模型，但 Harness 靜態 Catalog 未同步，造成模型識別落差 |
| [toolai.io](https://www.toolai.io/info/where-to-run-deepseek-v4-1-flash-1214-version-status-quotas-and-config-checks?utm_source=chatgpt.com) | 最近一週 | OpenCode Go 的模型別名與實際模型版本必須分開識別 |
| [bettertoken.ai](https://bettertoken.ai/en/blog/deepseek-v4-1-flash-1214-coding-benchmarks-cost/?utm_source=chatgpt.com) | 最近一週 | 已能接入模型，不代表本機 Catalog 已經反映新版工具能力 |
| [docs.byteplus.com](https://docs.byteplus.com/vi/docs/modelark/coding-plan-personal-plan-overview?redirect=1&utm_source=chatgpt.com) | 約 12/21 | 模型版本、Context、推理能力及供應商接入需要分別管理 |
| [github.com](https://github.com/anomalyco/opencode/blob/dev/services/site/src/docs/content/console/models.mdx?utm_source=chatgpt.com) | 現行版本 | `deepseek-v4.1-flash` 對應 1214；Fast 版本另外識別 |
| [developers.openai.com](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex?utm_source=chatgpt.com) | 較早官方基線 | 小範圍分階段施工、可觀測驗收、明確停止點、避免 Agent 越界 |

\[[\[Bug\] DSH does not fetch latest OpenCode Go's DeepSeek Models · deepseek-ai deepseek-harness · Discussion \#15966](https://github.com/deepseek-ai/deepseek-harness/discussions/15966?sort=top&utm_source=chatgpt.com); [DeepSeek 1214 Across OpenCode, Aliyun, OpenDesign &amp; WorkBuddy](https://www.toolai.io/info/where-to-run-deepseek-v4-1-flash-1214-version-status-quotas-and-config-checks?utm_source=chatgpt.com); [DeepSeek V4.1 Flash 1214 for Coding: Benchmarks, Task Cost, and Setup](https://bettertoken.ai/en/blog/deepseek-v4-1-flash-1214-coding-benchmarks-cost/?utm_source=chatgpt.com); [docs.byteplus.com](https://docs.byteplus.com/vi/docs/modelark/coding-plan-personal-plan-overview?redirect=1&utm_source=chatgpt.com); [opencode/services/site/src/docs/content/console/models.mdx at dev · anomalyco/opencode](https://github.com/anomalyco/opencode/blob/dev/services/site/src/docs/content/console/models.mdx?utm_source=chatgpt.com); [Iterating Development Workflows with Codex](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex?utm_source=chatgpt.com)\]

其中，12 月 17 日的 DSH 社群問題尤其值得重視。

使用者指出 OpenCode Go 已經更新至 1214，但 DSH 仍然受到上游靜態模型目錄的更新限制。12 月 18 日的回覆進一步定位至模型目錄依賴及本機模型覆寫配置。這是社群提出的程式碼層級分析，並非本回合獨立重現的缺陷。\[[\[Bug\] DSH does not fetch latest OpenCode Go's DeepSeek Models · deepseek-ai deepseek-harness · Discussion \#15966](https://github.com/deepseek-ai/deepseek-harness/discussions/15966?sort=top&utm_source=chatgpt.com)\]

這個案例雖然發生在 DSH，而非 Codex，卻直接支持一項重要工程原則：

**模型供應商已經提供新版模型、Harness 可以成功呼叫模型、Harness 已經正確配置新版模型能力，是三件不同的事情。**

你的第一版工程應專門解決第三件事情，同時維持前兩件事情已經建立的可用性。

### 2.2 OpenCode 與 DeepSeek 官方方案交叉比對

本回合重新取得兩份最重要的官方原始資料：

- [opencode.ai](https://opencode.ai/docs/console/harnesses/codex/?utm_source=chatgpt.com)
- [api-docs.deepseek.com](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com)

OpenCode 官方文件明確說明，Codex 對不在自身模型目錄中的模型，會採用通用的 Context Window 及 Reasoning 預設值。

而 DeepSeek 官方 Setup v1.7.0，正是透過專屬 Model Catalog、工具能力宣告及原生配置，讓 Codex 更充分地使用 DeepSeek 的能力。\[[Codex](https://opencode.ai/docs/console/harnesses/codex/?utm_source=chatgpt.com); [Integrate with Codex](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com)\]

| 技術項目 | OpenCode 官方方案 | DeepSeek 官方方案 |
|--------|--------|--------|
| 模型供應商接入 | 完整 | 完整 |
| OpenCode Go 訂閱支援 | 有 | 非其設計目標 |
| Responses API | 支援及協定轉換 | 原生支援 |
| DeepSeek 專屬 Catalog | 未完整提供 | 有 |
| DeepSeek Reasoning Levels | 通用配置 | 專屬配置 |
| Code Mode | 非專屬調校 | 專屬配置 |
| Freeform Apply Patch | 非專屬調校 | 專屬配置 |
| Parallel Tool Calls | 供應商協定能力 | 專屬能力宣告 |
| Computer／Browser Use | 依供應鏈能力 | 專屬配置 |
| 配置備份及回復 | 官方接入工具 | 官方 Setup |
| Desktop／CLI 共用 | 原生配置 | 官方明確支持 |

這正好說明你的產品為什麼有存在價值。

它不是重新開發 OpenCode Go 接入工具，也不是重新開發 DeepSeek 官方 Setup，而是**將兩套官方能力中適合你現有供應鏈的部分進行最小化整合與適配**。

### 2.3 12 月 23 日 Codex 0.180.0 的工程價值

[github.com](https://github.com/openai/codex/releases?per_page=10&utm_source=chatgpt.com) 顯示，12 月 23 日發布的 0.180.0 已增加：

- `codex exec` 與 `codex review` 原生 `--effort` 參數。
- 本機非互動施工的輸出詳細度及推理摘要控制。
- Approval Reviewer、Web Search、Memory Reads 等執行參數控制。
- 長時間 MCP 任務的原生進度追蹤。

另外，12 月 19 日的官方提交也涉及 Model Catalog 更新機制，以及 Code Mode 與多 Agent 協作工具的適配。\[[Releases · openai/codex](https://github.com/openai/codex/releases?per_page=10&utm_source=chatgpt.com); [Commits · openai/codex](https://github.com/openai/codex/commits?after=b8671c4a1df205b18aa30a965253c443ab03efbb+34&utm_source=chatgpt.com)\]

這代表許多原先需要額外腳本或外部管理工具完成的責任，已逐漸被 Codex 原生能力吸收。

**第一版應盡量直接消費 Codex 原生配置與參數，而不是自行製作 Reasoning Router、Tool Manager 或 Agent Runtime。**

---

# 三、完整用戶意圖還原與需求鑑定

## 3.1 用戶現況

| ID | 現況 |
|--------|--------|
| U01 | 唯一、單人、單機 OWNER |
| U02 | 已經使用 OpenCode Go 模型供應方案 |
| U03 | 不使用 DeepSeek 原廠 API 作為本次施工供應鏈 |
| U04 | OpenCode Go 已成功接入 Codex |
| U05 | AES 已透過該接入環境完成開發 |
| U06 | 尚未完成 DeepSeek 1214 × Codex 專屬工程調校 |
| U07 | 使用 GPT Desktop 的本機 Codex |
| U08 | 要求 Hermes 連接的 Codex CLI 同樣受益 |
| U09 | 後續將 AES 重構升級為 GENIE MAKER H&amp;C |
| U10 | 不希望重複開發外部已有的成熟工具及能力 |

## 3.2 初始原意與後續擴充意圖

經過本篇對話的逐步演進，你的需求實際上形成了三個層次。

第一層：初始核心意圖

## 模型 × Harness 協作調校

DeepSeek 1214 × Codex × OpenCode Go，降低協作摩擦，提升施工能力、效率及品質。

第二層：接入環境收斂

## 模型供應及配置管理

整合 Provider、Catalog、Profiles、路由、API Key 更換及雙宿主接線。

第三層：長期產品目標

## 可獨立復用的施工環境能力

提供安裝、更新、診斷、回復及自然語言管理，服務 AES、GENIE MAKER H&amp;C 與其他 Codex 專案。

第一層是原始核心需求；第二、三層是為了解決長期使用及維護痛點而增加的產品責任。

這三層不應被拆成三個互相競爭的產品，但也不應全部塞進第一版施工。

## 3.3 必須保持的工程原則

| 原則 | 正式設計要求 |
|--------|--------|
| Native-first | 優先復用 Codex、OpenCode、DeepSeek 官方能力 |
| Thin Contract | 最少必要的配置、契約及管理腳本 |
| Provider Preservation | 保留 OpenCode Go |
| AES Independence | 不修改 AES 核心 |
| Dual-host | 支援 Desktop 與 Hermes Codex |
| Capability Preservation | 不降低既有施工能力 |
| No Reinvention | 不重複造輪子 |
| Reversibility | 安裝、更新、回復可控 |
| Owner Sovereignty | 不擅自切換模型、付費方案或憑證 |
| Bootstrap-ready | 可直接服務 H&amp;C 自舉開發 |

---

# 四、AES Tuned 命名問題深度鑑定

## 4.1 現有名稱存在語義錯位

`AES Tuned` 這個名稱在最初討論階段是合理的暫時名稱。

但當產品責任已經明確獨立於 AES 本體後，名稱與實際產品邊界便出現錯位。

| 名稱元素 | 容易產生的理解 | 實際產品責任 |
|--------|--------|--------|
| AES | AES 工程套件本體 | Codex 宿主環境 |
| Tuned | AES 的調校版本 | 模型與 Harness 協作調校 |
| AES Tuned | AES 升級版或衍生版本 | 獨立、跨專案復用套件 |

對人類而言，可以透過前後文理解 AES Tuned 的真正含義。

但對後續 AI Agent、Codex Subagent、Hermes Agent、Blueprint Compiler 或自動施工系統而言，產品名稱通常也是任務識別、依賴識別及工程上下文的一部分。

繼續使用 AES Tuned，會增加以下語義誤解風險：

| 風險 | 影響 |
|--------|--------|
| 誤認為 AES 新版本 | 將調校施工範圍擴大至 AES Repository |
| 誤認為 AES 修補包 | 修改 AES 核心程式碼 |
| 誤認為 AES 專屬依賴 | 阻礙其他 Codex 專案復用 |
| 誤認為工程收斂套件 | 將 Mission、Lane、FDE 等治理責任搬入 |
| 誤認為 AES Fork | 產生不必要的版本分支 |
| 誤認為 Agent Harness | 新增 Runtime、Gateway 或 Orchestrator |

這些是依據名稱與責任邊界推導的工程風險，並非已經發生的 Agent 誤判紀錄。

## 4.2 命名應表達什麼？

正確名稱至少應傳達以下四項語義：

| 語義 | 是否應出現在產品定位 |
|--------|--------|
| Codex 是主要目標宿主 | 必須 |
| Model Integration | 必須 |
| Harness Tuning | 必須 |
| Pack／薄契約包 | 必須 |
| AES | 不需要 |
| DeepSeek 1214 | 放在版本或 Profile |
| OpenCode Go | 放在 Provider Binding |
| Hermes | 放在 Host Binding |
| Gateway | 不應出現 |
| Runtime | 不應出現 |
| Orchestrator | 不應出現 |

產品名稱不應綁死於 DeepSeek 1214，因為未來 DeepSeek 更新至下一版本時，產品本身仍然具有存在價值。

同樣，也不應將 Hermes 寫入主要名稱，因為 Desktop Codex 同樣是正式使用目標。

---

# 五、候選名稱交叉比對與裁決

## 5.1 命名候選

| 候選名稱 | 縮寫 | 主要問題或優勢 |
|--------|--------|--------|
| AES Tuned | - | 容易誤認為 AES 升級版本 |
| Codex Tuning Pack | CTP | 簡潔，但未表達模型接入及憑證管理 |
| Codex Harness Tuning Pack | CHTP | 調校語義清楚，但 Provider Integration 不明顯 |
| Codex Model Integration Pack | CMIP | 接入語義清楚，但調校責任不足 |
| Codex Model Adapter Pack | CMAP | 容易誤認為 API Adapter 或代理層 |
| Codex Model-Harness Optimization Pack | CMHOP | 容易將責任擴大至整體 Harness 效能優化 |
| Codex Model Integration &amp; Tuning Pack | CMITP | 完整表達模型接入與調校責任 |
| Codex Native Model Integration &amp; Tuning Pack | CNMITP | 語義最完整，但縮寫過長 |

## 5.2 命名評估矩陣

以下採用五項等權重工程評估，每項最高 5 分。這是本報告的設計評分，不是外部社群調查或 Agent 實測結果。

評估維度：語義精確、責任完整、AI 可辨識、獨立性、長期擴充

## 5.3 正式推薦名稱

推薦產品名稱

# CMITP

## Codex Model Integration &amp; Tuning Pack

Codex 模型接入與協作調校包

---

Repository Slug

**codex-model-integration-tuning-pack**

產品識別

**CMITP**

舊暫定名稱

AES Tuned

設計原則

Native-first · Thin Pack

我推薦使用 **CMITP**，而不是將 Native、DeepSeek、OpenCode Go、Hermes 等所有技術選型都塞進產品名稱。

Native-first 應屬於產品的強制架構原則，而非必須出現在縮寫中的文字。

---

# 六、如何真正降低其他 AI Agent 的語義誤解？

單純改名並不足以完全消除 AI Agent 的工程誤解。

本報告建議採用：

**正確產品名稱 ＋ Canonical Product Identity ＋ 明確責任邊界 ＋ 可執行驗收契約。**

## 6.1 Canonical Product Identity

建議在產品 README 或既有 Manifest 中，建立唯一產品定義。

```yaml
product_id: cmitp
product_name: Codex Model Integration & Tuning Pack

legacy_alias:
  - AES Tuned

product_type:
  native_configuration_and_tuning_pack

primary_host:
  codex

target_hosts:
  - chatgpt-desktop-local-codex
  - hermes-connected-codex-cli

initial_provider:
  opencode-go

initial_model:
  deepseek-v4.1-flash-1214

architecture:
  native_first: true
  independent_of_aes: true
  persistent_runtime: false
  model_request_proxy: false

scope:
  - model_integration
  - model_catalog
  - harness_tuning
  - provider_binding
  - host_binding
  - credential_management
  - configuration_lifecycle

non_goals:
  - aes_core_upgrade
  - agent_runtime
  - api_gateway
  - task_orchestrator
  - engineering_governance
```

這是候選產品識別契約，不是 Codex 官方配置格式，也不需要另外建造 Runtime 來解析它。

## 6.2 AI Agent 的強制識別邊界

| AI Agent 取得的產品識別 | 正確理解 |
|--------|--------|
| CMITP | 獨立模型接入與調校包 |
| AES Tuned | CMITP 的歷史暫定名稱 |
| AES | 獨立工程能力套件 |
| GENIE MAKER H&amp;C | CMITP 的未來使用者之一 |
| Codex | 實際工程執行宿主 |
| OpenCode Go | 模型供應商 |
| DeepSeek 1214 | 初始調校模型 |
| Hermes | 工程調派及 Codex 宿主接線方 |

OpenAI 官方漸進式 Codex 開發指南也支持透過清晰的目標、範圍、非目標及驗收條件限制 Agent 施工，並避免在多份 Harness 文件中重複定義同一事實。\[[Iterating Development Workflows with Codex](https://developers.openai.com/cookbook/examples/codex/iterating-development-workflows-with-codex?utm_source=chatgpt.com)\]

因此，不需要為了防止 AI 誤解，再開發一套新的 Ontology Runtime 或產品識別引擎。

一份清晰、唯一、可被 Agent 讀取的產品契約，配合既有 AES 工程治理能力即可。

---

# 七、是否應先製作 MVP？

## 7.1 正式裁決：應採用 MVP-first

而且我建議第一版不要稱為完整的 CMITP v1.0。

應明確定義為：

**CMITP v0.1.0 - DeepSeek 1214 Native Tuning MVP**

第一版只解決原始核心痛點：

> 讓已經可以透過 OpenCode Go 使用 DeepSeek 1214 的 Codex，取得正確且經供應鏈相容性約束的專屬模型配置，充分使用適合該模型的原生工程能力。

## 7.2 三種施工策略交叉比對

| 評估項目 | 一次完成完整版 | MVP-first | 只做手動配置 |
|--------|--------|--------|--------|
| 原始痛點解決速度 | 較慢 | **快** | 最快 |
| 工程施工範圍 | 大 | **小** | 極小 |
| 可獨立復用 | 高 | **高** | 低 |
| 版本管理 | 完整 | **最小必要** | 弱 |
| 配置回復 | 完整 | **具備** | 依人工 |
| API Key 管理 | 完整 | 後續升級 | 無 |
| 工程風險隔離 | 較複雜 | **清晰** | 較弱 |
| Agent 意圖漂移風險 | 較高 | **較低** | 較低 |
| H&amp;C 自舉阻塞 | 較高 | **低** | 低 |
| 長期維護性 | 高 | **可漸進提升** | 低 |
| 裁決 | 不採用為第一步 | **採用** | 不作正式交付 |

單純手動修改 `config.toml` 雖然施工量最少，但缺少版本化、可復用、回復及工程證據能力。

完整版則將大量尚未直接影響 DeepSeek 1214 施工能力的責任提前。

MVP 是兩者之間更符合你實際需求的工程方案。

---

# 八、CMITP v0.1.0 最小施工範圍

## 8.1 功能分級

**MUST - 第一版必要功能**

既有接入盤點、模型映射、官方 Catalog 適配、Reasoning、原生工具配置、備份、回復、雙宿主驗收。

---

**SHOULD - 最小必要管理能力**

版本鎖、配置摘要、診斷、非管理欄位保留、安裝證據。

---

**LATER - 後續完整升級**

API Key 安全更換、OS Vault、Provider 資產收斂、多模型管理、自然語言管理入口。

---

**NEVER - 非產品責任**

AES 核心重構、自製 API Gateway、Agent Loop、Scheduler、工程驗收平台、通用模型路由引擎。

## 8.2 MVP 詳細施工項目

| ID | 施工項目 | 裁決 |
|--------|--------|--------|
| M01 | 盤點本機現有 Codex 版本 | 納入 |
| M02 | 盤點 Desktop／CLI 有效配置 | 納入 |
| M03 | 保留 OpenCode Go 現有接入 | 納入 |
| M04 | 確認 1214 模型映射 | 納入 |
| M05 | 復用 DeepSeek 官方 Catalog | 納入 |
| M06 | 適配 OpenCode Go Model ID | 納入 |
| M07 | Reasoning Effort 調校 | 納入 |
| M08 | Context Window／Compaction 調校 | 納入 |
| M09 | Apply Patch／Tool Schema 調校 | 納入 |
| M10 | Code Mode 原生配置 | 納入 |
| M11 | Parallel Tool Calls 能力配置 | 納入 |
| M12 | Native Subagent 相容性 | 納入 |
| M13 | Computer／Browser Use | 僅納入供應鏈已確認支援的部分 |
| M14 | 原始配置備份及回復 | 納入 |
| M15 | 安裝、診斷及版本紀錄 | 納入 |
| M16 | Desktop／Hermes Codex 驗收 | 納入 |
| M17 | API Key 管理系統重構 | 延後 |
| M18 | 全部本機接入資產遷移 | 延後 |
| M19 | 多 Provider 管理 | 延後 |
| M20 | Codex Plugin／Skill 管理入口 | 延後 |
| M21 | AES 工程收斂 | 不屬於本產品 |

其中 M13 不應因為 DeepSeek 原廠 API 已支援某項能力，就直接宣告 OpenCode Go 同樣支援。

第一版應優先完成真正影響程式碼工程施工的模型能力，不讓額外的 Computer Use、Browser Use 或 Alpha Search 接入成為 MVP 的發布阻塞。

---

# 九、MVP 最重要的技術選型

## 9.1 雙官方方案的最小化融合

**OpenCode 官方**

Provider 供體

---

Go Endpoint

Responses API

Model ID

既有 API Key

**DeepSeek 官方**

調校供體

---

Model Catalog

Reasoning Levels

Tool Formats

Code Mode

```svg
<svg viewBox="0 0 320 35" width="100%" height="35px" xmlns="http://www.w3.org/2000/svg"><path d="M80 0 V14 H240 V0 M160 14 V35" stroke="currentColor" stroke-opacity=".45" fill="none" stroke-width="1.5" /></svg>
```

# CMITP v0.1.0

最小必要適配、配置保真、能力宣告

**Codex Native Configuration**

Desktop／CLI 共用配置來源

```svg
<svg viewBox="0 0 320 30" width="100%" height="30px" xmlns="http://www.w3.org/2000/svg"><path d="M160 0 V12 H80 V30 M160 12 H240 V30" stroke="currentColor" stroke-opacity=".45" fill="none" stroke-width="1.5" /></svg>
```

**GPT Desktop**

Local Codex

**Hermes**

Codex CLI

## 9.2 不應直接執行 DeepSeek 官方 Setup

DeepSeek 官方 Setup v1.7.0 的主要設計對象是 DeepSeek 原廠 API。

你的實際模型供應鏈是 OpenCode Go。

因此，第一版正確的技術選型是：

**復用 DeepSeek 官方 Catalog 及調校配置，保留 OpenCode Go 原生 Provider，僅適配兩者之間必要的模型識別與能力契約。**

不能直接執行官方 Setup 後，將你現有 OpenCode Go Provider 替換為 DeepSeek 原廠 Provider。

## 9.3 Model Catalog 適配裁決

| 官方 Catalog 欄位 | CMITP 處置 |
|--------|--------|
| `slug` | 適配 OpenCode Go Model ID |
| `display_name` | 明確標示 1214 及 Go 供應鏈 |
| `context_window` | 依 Go 有效供應能力設定 |
| `max_context_window` | 依供應鏈限制 |
| `supported_reasoning_levels` | 採用 Go 可傳遞的等級 |
| `default_reasoning_level` | High 作為初始候選 |
| `apply_patch_tool_type` | 復用官方 freeform 設計 |
| `supports_parallel_tool_calls` | 依實際協定能力宣告 |
| `tool_mode` | 復用官方 Code Mode 設計 |
| `multi_agent_version` | 依核定 Codex 版本 |
| `input_modalities` | 依 Go 支援能力 |
| `prefer_websockets` | 保留供應鏈相容設定 |
| `model_messages` | 檢查模型身分及工具指令 |
| Web Search | 不自動引入原廠付費 Search API |
| Approval／Sandbox | 保留 Owner 現有政策 |

DeepSeek 官方 Catalog 已提供上述多項專屬能力宣告，包括 `code_mode_only`、freeform patch、平行工具及 Low／High／Max 推理等級。\[[Integrate with Codex](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com)\]

但 Catalog 中的能力宣告不能創造供應商本身不支援的能力。

尤其不能直接把 DeepSeek 原廠 API 的 Context、圖像、工具或 Search 能力全部複製為 OpenCode Go 的有效能力。

---

# 十、MVP 是否應更新 Codex 至最新版本？

本回合最新取得的官方 Release 為 Codex 0.180.0，而 DeepSeek 官方 Setup 的最低版本要求為 0.164.0。\[[Releases · openai/codex](https://github.com/openai/codex/releases?per_page=10&utm_source=chatgpt.com); [Integrate with Codex](https://api-docs.deepseek.com/quick_start/agent_integrations/codex/?utm_source=chatgpt.com)\]

工程選型應採用**已核定版本鎖定**，而不是無條件追逐最新版。

| 版本 | 定位 |
|--------|--------|
| 本機現有可用版本 | LKG 回復基線 |
| Codex 0.164.0 | DeepSeek 官方 Setup 最低版本 |
| Codex 0.180.0 | 本回合取得的最新正式版候選 |
| Desktop 內建 Codex | 獨立盤點有效版本 |
| Hermes 所呼叫的 Codex | 獨立盤點有效版本 |

值得注意的是，12 月 18 日仍有使用者回報 Desktop Model Picker 與自訂 Provider 並存時的模型顯示差異。12 月 16-17 日亦有 Codex 官方處理模型顯示名稱一致性的問題。\[[\[Windows Desktop\] GPT-6.3 Astra missing from picker with bundled CLI 0.177.1, restored using 0.177.3 model catalog · Issue \#67357 · openai/codex](https://github.com/openai/codex/issues/67357?utm_source=chatgpt.com); [CLI model picker mixes spaces and hyphens in GPT display names · Issue \#68465 · openai/codex](https://github.com/openai/codex/issues/68465?utm_source=chatgpt.com)\]

因此，共用配置是正確架構，但不能把 Desktop 與獨立 CLI 視為必然使用完全相同的執行版本。

MVP 應保留兩個宿主的版本識別及有效配置證據。

---

# 十一、MVP 最小套件結構

前幾回合提出的完整版目錄，對第一版而言仍然過大。

本回合建議收斂為：

```text
CMITP/
├── README.md
├── cmitp.lock.json
├── config/
│   ├── models.json
│   └── deepseek-go.config.toml
├── scripts/
│   └── cmitp.ps1
└── tests/
    └── qualification/
```

| 工件 | 責任 |
|--------|--------|
| README | 產品識別、範圍、非目標、使用方式 |
| Lock Manifest | 官方供體版本、模型映射、配置摘要 |
| models.json | 適配後的 DeepSeek 專屬 Catalog |
| Profile | OpenCode Go × DeepSeek 1214 原生配置 |
| PowerShell | 安裝、診斷、回復 |
| Qualification | 可重複的驗收入口 |

第一版不需要獨立的：

- Credential Manager 模組。
- Provider Registry 系統。
- Host Binding Runtime。
- 多模型 Router。
- Plugin Marketplace。
- GUI Dashboard。
- 工程治理 Runtime。

這些責任或由原生能力提供，或保留至後續版本。

## 11.1 MVP 管理指令

候選操作入口只需四項：

```powershell
.\cmitp.ps1 inspect
.\cmitp.ps1 install
.\cmitp.ps1 doctor
.\cmitp.ps1 rollback
```

`inspect` 及 `doctor` 應以唯讀為主，`install` 僅管理明確核定的配置欄位，`rollback` 則恢復上一個可用基線。

不需要第一版就製作完整 CLI Framework。

---

# 十二、MVP 驗收契約

MVP 不是功能不完整的試作品，而是範圍較小、能正式交付及使用的產品版本。

## 12.1 最小功能驗收

| Gate | 驗收要求 |
|--------|--------|
| G01 | OpenCode Go 既有供應鏈保留 |
| G02 | 1214 模型映射具備來源證據 |
| G03 | Codex 正確載入專屬 Catalog |
| G04 | Reasoning 配置正確傳遞 |
| G05 | Apply Patch 正常執行 |
| G06 | Code Mode 及核定工具能力正常 |
| G07 | 平行工具結果完整返回 |
| G08 | Context／Compaction／Resume 正常 |
| G09 | Desktop 本機 Codex 生效 |
| G10 | Hermes Codex CLI 生效 |
| G11 | AES、CKRS、PA-ASES 既有必要能力保留 |
| G12 | 調校前後工程能力與效率比較 |
| G13 | API Key 未洩漏、未擅自變更 |
| G14 | 原始配置可回復 |

## 12.2 調校增益驗收

不能只以「配置成功寫入」作為最佳協作調校的驗收證據。

建議使用現有 AES 的真實工程任務作為共同基線，進行調校前後的配對比較。

| 評估維度 | 指標 |
|--------|--------|
| 工程能力 | 任務成功率、可完成任務複雜度 |
| 工程品質 | AC 通過、回歸缺陷、意圖保真 |
| 工程效率 | 每個驗收通過任務的總耗時 |
| 模型效率 | Token、請求數、快取利用率 |
| 工具協作 | Tool Call 成功率、格式錯誤、重試次數 |
| 長任務 | Session 恢復、Compaction 後意圖保留 |
| 自主性 | Owner 介入次數 |
| 供應成本 | Go 配額消耗及可取得的用量指標 |

比較時固定模型供應商、任務、Repository 基線、驗收條件及 Codex 版本，將調校配置作為主要變因。模型升級或 Codex 升級造成的增益不得全部歸功於 CMITP。

正式發布要求為：

**必要工程能力無退化、安全與權限無退化、至少取得明確的模型協作或工程效率增益證據。**

本報告不預先承諾提升 20%、30% 或 50%，因為目前沒有你的本機配對基準資料支持這些數字。

---

# 十三、完整原始意圖如何保留至後續版本？

## 13.1 建議產品演進路線

**v0.1.0**

MVP

**DeepSeek 1214 Native Tuning**

保留現有 Go 接入，完成專屬 Catalog、Reasoning、Tools、Context、雙宿主驗收及回復。

優先交付

---

**v0.2.0**

Integration

**Provider Integration Convergence**

整合本機既有接入套件、配置、Provider／Model 路由及冗餘接線。

---

**v0.3.0**

Credential

**Credential Binding &amp; Rotation**

API Key 安全儲存、更換、有效憑證引用、雙宿主生效及回復。

---

**v0.4.0**

Management

**Unified Lifecycle Management**

更新、診斷、配置遷移、選配自然語言管理入口及多模型 Profiles。

---

**v1.0.0**

Full Scope

**完整原始意圖正式交付**

完成全部核定責任、能力保真、整體工程收斂及正式發布。

這是候選版本路線，而不是強制要求每一項功能都必須形成獨立版本。後續可依實際施工量合併相鄰版本。

## 13.2 MVP 與完整版的責任矩陣

| 功能 | v0.1 MVP | v1.0 完整版 |
|--------|--------|--------|
| DeepSeek 1214 Catalog | ✓ | ✓ |
| OpenCode Go 原生接入 | ✓ | ✓ |
| Reasoning 調校 | ✓ | ✓ |
| Code Mode／Tools | ✓ | ✓ |
| Desktop／CLI 生效 | ✓ | ✓ |
| 安裝及回復 | ✓ | ✓ |
| 最小診斷 | ✓ | ✓ |
| 既有 API Key 引用 | ✓ | ✓ |
| 完整 Provider 資產收斂 | - | ✓ |
| API Key 統一更換 | - | ✓ |
| OS Vault | - | ✓ |
| Credential Rotation | - | ✓ |
| 多模型 Profiles 管理 | 最小 | ✓ |
| 自然語言管理入口 | - | 選配 |
| 完整配置生命週期 | 最小 | ✓ |
| 新增常駐 Runtime | 0 | 0 |
| AES 核心修改 | 0 | 0 |

這種漸進式設計保留了你完整的產品原始意圖，又避免第一版施工範圍膨脹。

---

# 十四、與 GENIE MAKER H&amp;C 自舉工程的關係

本回合建議進一步調整整體 SWNF 工程 Roadmap。

**現版 AES**

凍結可用工程能力基線

## CMITP v0.1.0 MVP

DeepSeek 1214 × Codex × OpenCode Go

**MVP 原生 E2E 驗收**

形成可回復的施工環境基線

```svg
<svg viewBox="0 0 320 35" width="100%" height="35px" xmlns="http://www.w3.org/2000/svg"><path d="M160 0 V14 H80 V35 M160 14 H240 V35" fill="none" stroke="currentColor" stroke-opacity=".45" stroke-width="1.5" /></svg>
```

主要產品工程

**GENIE MAKER H&amp;C**

---

AES 重構升級

Native E2E

Engineering Convergence

鏈路高效優化

後續 H&amp;D 自舉

施工環境工程

**CMITP 完整升級**

---

Provider 資產收斂

API Key 管理

模型路由管理

生命週期管理

v1.0 Full Scope

兩條獨立產品生命週期，不要求單機同時執行兩套大型施工任務。

**CMITP v0.1.0 驗收完成後，就可以開始 GENIE MAKER H&amp;C 的重構升級。**

不需要等到 CMITP v1.0.0 完成。

對單人、單機環境而言，後續 CMITP 升級可以安排在 H&amp;C 的安全施工邊界，避免正在執行長任務時修改 Provider、Catalog 或有效憑證。

---

# 十五、哪些外部原生能力應直接復用？

| 外部能力 | MVP 裁決 | 後續裁決 |
|--------|--------|--------|
| Codex Native Config | 採用 | 保留 |
| Codex Native Profiles | 採用 | 擴充 |
| Codex Native Code Mode | 採用 | 保留 |
| Codex Native Subagents | 採用相容能力 | 保留 |
| DeepSeek Setup v1.7.0 | 配置供體 | 受控更新 |
| DeepSeek Model Catalog | 適配採用 | 版本管理 |
| OpenCode Go Responses API | 保留 | 保留 |
| OpenCode Console CLI | 參考／按需復用 | 接入資產收斂 |
| Codex Native Auth Command | 不改現有接入 | 後續優先評估 |
| OS Credential Store | 延後 | 採用 |
| Codex Plugin／Skill | 延後 | 選配 |
| 第三方 API Gateway | 不導入 | 非預設依賴 |
| 自製模型代理 | 不開發 | 不開發 |
| LangChain／LangGraph | 不導入 | 非本產品責任 |

本回合最新資料最有價值的方向，是官方 Catalog、原生配置及 Codex 自身能力持續完善，而不是額外引入大量第三方套件。

這符合你不重複造輪子及低維護成本的原始要求。

---

# 十六、CKRS 0.8.1 研究狀態與證據限制

(LIMITED) **架構與產品裁決已形成，尚未進入實作**

| 研究項目 | 狀態 |
|--------|--------|
| CKRS Research Skill | 已掛載讀取及使用 |
| CKRS Technical Investigation Skill | 已掛載讀取及使用 |
| 本篇對話用戶意圖整合 | 已完成 |
| 12 月 15 日後資料搜尋 | 已執行 |
| OpenCode 官方 Codex 文件 | 已直接取得 |
| DeepSeek 官方 Codex 文件 | 已直接取得 |
| Codex 12/23 Release | 已取得 |
| 12/17-18 DSH 社群問題 | 已取得 |
| 最新 Catalog／Desktop 反方證據 | 已取得 |
| 命名與產品責任交叉比對 | 已完成 |
| MVP／完整版範圍規劃 | 已完成 |
| 本機配置盤點 | 未執行 |
| AES Repo 全量重新稽核 | 未執行 |
| CMITP 名稱全球唯一性檢索 | 未執行 |
| AI Agent 命名理解對照實驗 | 未執行 |
| CKRS CLI／JIT DAG／Evidence Ledger／Report Audit | 未執行 |
| 實作及 E2E 驗收 | 未執行 |

本回合的命名評分、CMITP 名稱、版本號、MVP 功能邊界、驗收契約及施工 Roadmap，均為我根據你的原始意圖提出的候選設計決策，尚未經 Owner 正式核定。

近期官方 Release 與社群問題具有明確日期；部分官方整合文件及 OpenAI 漸進式開發指南則屬於現行或較早架構基線，不能全部算作 12 月 15 日以後的新發布資料。

本回合也沒有足夠的獨立社群統計、影片及專業研究證據，支持將本報告的特定命名或版本規劃宣稱為整個技術社群的一致共識。

---

# 十七、最終高信心度工程裁決

| ID | 工程命題 | 裁決 |
|--------|--------|--------|
| D01 | 保留 AES Tuned 作為正式名稱 | 否決 |
| D02 | 改名為 CMITP | 推薦採用 |
| D03 | AES Tuned 保留為歷史 Alias | 採用 |
| D04 | 建立唯一產品識別契約 | 採用 |
| D05 | 獨立於 AES Repository 核心 | 採用 |
| D06 | 第一版採用 MVP-first | 採用 |
| D07 | 第一版聚焦 DeepSeek 1214 調校 | 採用 |
| D08 | 保留 OpenCode Go 現有供應鏈 | 採用 |
| D09 | 復用 DeepSeek 官方 Catalog | 適配採用 |
| D10 | 復用 Codex 原生能力 | 採用 |
| D11 | 第一版完成 Desktop／CLI 驗收 | 採用 |
| D12 | 第一版重構 API Key 管理 | 延後 |
| D13 | 第一版收斂全部本機接入資產 | 延後 |
| D14 | 第一版製作完整 Plugin | 延後 |
| D15 | 新增常駐 Runtime 或 Gateway | 否決 |
| D16 | 完整原始意圖納入長期 Roadmap | 採用 |
| D17 | 等 CMITP v1.0 才開始 H&amp;C | 否決 |
| D18 | MVP 驗收後直接服務 H&amp;C | 採用 |
| D19 | H&amp;C 完成後進行其工程收斂 | 保留 |
| D20 | CMITP 與 H&amp;C 獨立版本生命週期 | 採用 |

## 最終推薦產品定義

正式候選產品

# CMITP

### Codex Model Integration &amp; Tuning Pack

Codex 模型接入與協作調校包

---

第一版

# v0.1.0

Native Tuning MVP

完整目標版

# v1.0.0

Full Scope

新增常駐 Runtime 目標

# 0

AES 核心修改目標

# 0

---

初始模型

**DeepSeek 1214**

模型供應商

**OpenCode Go**

執行宿主

**Codex**

使用環境

**Desktop／Hermes**

## 最終結論

主人，我建議正式將原本的 AES Tuned 更名為 **CMITP（Codex Model Integration &amp; Tuning Pack）**。

並採用以下工程路線：

```text
AES Tuned → 更名為 CMITP
                 ↓
完整原始意圖與產品邊界鎖定
                 ↓
CMITP v0.1.0 MVP 規劃
                 ↓
DeepSeek 1214 × Codex × OpenCode Go
最小必要協作工程調校
                 ↓
實作 → 原生 E2E → 正式驗收
                 ↓
形成可用、可回復的施工環境
                 ↓
AES 重構升級為 GENIE MAKER H&C
                 ↓
H&C 工程收斂及鏈路高效優化
```

CMITP 則維持自己的獨立升級路線，逐步完成 Provider Integration、Credential Management、Model Routing 及完整生命週期管理。

**先鎖定完整原意，但只施工最小必要範圍；先取得真正可用的工程增益，再逐步擴充產品能力。**

這比一次性開發完整 AES Tuned，更符合你的單人單機現況、快速迭代需求、Native-first 原則，以及 GENIE MAKER H&amp;C 的自舉開發目標。



---
Powered by [ChatGPT Exporter](https://www.chatgptexporter.com)