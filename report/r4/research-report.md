# CMITP v0.1.0 — R4 完整可執行 AMBP 研究與定案報告

> 本檔只描述 CMITP **v0.1.0** 與本次新編制 **AMBP R4**；R3 研究與收據保留為唯讀歷史。  
> Claim ceiling: local research, compiled AMBP bundle, local structural checks and isolated probes; `TEST_ENV_ONLY`; no product `RELEASED`, no formal J5.

## Recommendation／建議

**建議將 AMBP R4 作為 CMITP v0.1.0 的主用施工藍圖，並把產品發布狀態維持 `NOT_RELEASED`、下游 release gates 維持可執行但未宣稱 PASS。**

1. **正式路線只保留 OpenCode Go 官方 Responses 直連**：Codex → `https://opencode.ai/inference/go/openai/v1`（`wire_api=responses`、`env_key=OPENCODE_API_KEY`）→ `deepseek-v4.1-flash`。Legacy `desktop_router`／loopback 只作 baseline A 或 Owner 手動 fallback，禁止自動 fallback。
2. **AMBP R4 只驗收 CMITP v0.1.0 全量**：72 條需求（R3 46 + R4 26）、91 條 AC、42 個 WO、33 個契約、59 條具名工具帳本、22 條風險、34 個 oracle、72 列 trace。來源中的長期延展意圖只在非規範 `future-intents.tsv` 保存，不新增版本號或 v0.1 gate。
3. **薄契約、不新增 runtime**：CMITP 只管理原生 Codex config/profile/catalog、交易式 install/rollback、doctor 與 receipt；不新增 daemon/gateway/model router/vault/Codex fork，不改 AES 核心。
4. **先隔離驗證再宿主套用**：capability spike、portable Responses、credential launcher、最小 LOOP skeleton 均排在 install/rollout 之前；Real host mutation 由獨立薄 controller、lock、quiesce、重啟與 readback 交易完成。
5. **未證能力不升級**：`UNVERIFIED_PENDING` 保持 `false/null/observe`；oracle 證實 `CONFIRMED_UNSUPPORTED` 時必須 HOLD 並取得 Owner 明示新 revision/waiver，不得用 `observe/false` 偷渡為 PASS。
6. **Independent review 是結案門檻**：self-audit、CKRS strict report audit、bundle compile/import、manifests、secret/PII scan 與 fresh-context read-only review 全部完成後，方可更新 active admission。

## Trade-offs／取捨、成本與風險

| 選項 | 決策 | 取捨 |
|---|---|---|
| OpenCode Go 官方 Responses direct | 唯一正式路線 | 需守住 portable routing 的 `previous_response_id` 限制、credential env 注入與兩宿主實測 |
| Legacy desktop_router / loopback | baseline A／Owner manual fallback | 保留作為既有可用退回點，但不進 direct profile、不是默認或自動 fallback |
| Native Codex 薄配置 vs 自建 proxy/adapter | 選薄配置 | 若原生 Codex 無法完成 native continuation／tool loop，必須 STOP/HOLD 回 Owner；不得偷偷新增 gateway |
| OpenAI/DeepSeek donor catalog | donor/reference only | 需保留來源、版本、hash 與限制；不能全搬原廠 auth 或把 boolean 當 E2E |
| 全量 v0.1 AMBP vs 未來延展 | 本次只驗收 v0.1.0 全量 | 未來長期意圖保存為 non-normative register，避免版本混淆與範圍膨脹 |
| 多模型/OS-native credential store | 非本次 v0.1 驗收 | 來源長期意圖保留，但不得被寫成已實作或新的版本 gate |

主要工程風險與控制：

- **可移植 Responses**：HTTP 實測 `previous_response_id` 回 400；隔離 native CLI 單回合直連成功，工具回合在 sandbox policy 被阻擋；真正成功的 native tool-result continuation 由 `R4-WO-04` 在 install 前 gate。
- **Credential boundary**：一般 process env 無 `OPENCODE_API_KEY`；由 Owner 受控 launcher 只在 child env 注入，缺 env/401/403/429 fail-closed；receipt/config/log/argv/backup 不落 secret。
- **宿主差異**：Desktop/Store app、Hermes CLI 的實際 config/env/receipt 不可互代；Hermes install-state lock 需由 R4-WO-08 的 remediation gate 處理。
- **交易安全**：config 交易有遮罩 diff/journal、鎖、quiesce、readback 與 rollback/LKG；不複製含 secret 的原始檔，不覆蓋外部編輯。
- **A/B 品質**：Legacy baseline 先驗 listener trust/auth 邊界；A/B 每臂隔離 CODEX_HOME/session/cache、預註冊、全嘗試與品質非劣。
- **治理**：一個義務對應一個機器 gate；digest 快取與受影響節點重驗；發布、secret、安全、scope、預算例外保留 Owner。

## Evidence／證據與來源定位

### 1. 來源研究

| 來源 | 位置 | 用途 |
|---|---|---|
| Owner 方案 | `source_analysis.md:1`；`source_analysis.md:12` | 主文件角色、原意與需求重建；原意保真見 `source_analysis.md:60` |
| Owner 討論 | `source_analysis.md:75` | 歷史設計、痛點、命名與版本邊界；不將 AI 回覆升為 Owner 原話 |
| 本地整合盤點 | `local_integration.md:1`；`local_integration.md:20`；`local_integration.md:60` | 當前 root provider、Codex 版本、env presence 與 direct 缺口 |
| 公開 direct 研究 | `public_research_direct.md:1`；`public_research_direct.md:20`；`public_research_direct.md:50` | 官方 Go endpoint/model metadata 與已知限制 |
| 既有公開研究 | `public_research.md:1`；`public_research.md:8` | 反證、第三方方案與「不作必要依賴」邊界 |
| 工程評估 | `engineering_evaluation.md:1`；`engineering_evaluation.md:20`；`engineering_evaluation.md:50`；`engineering_evaluation.md:90` | 重用 vs 自建、交易/rollback、治理與 staged 施工 |

### 2. R4 實際本機證據

- `report/r4/evidence/direct-route-r4.json`：`/models` public/auth 200、未憑證 `/usage` 401；`/responses` text low/high/max 均 200 completed 回 `OK`；low 同回合回 `ping`、`echo` 兩個 function_call；`previous_response_id` 400；完整 conversation tool-result 200 completed（HTTP one-step，非 native E2E）。
- `report/r4/evidence/native-cli-probe.json`：在隔離暫存 CODEX_HOME、未改真實宿主 config 下，原生 Codex CLI 經官方 direct 單回合 exit 0，輸出 `OK`；只證明該隔離 CLI 情境，不是 Desktop/Hermes E2E。
- `report/r4/evidence/native-cli-probe-sandbox-network-failure.json`：預設沙箱網路限制下的 timeout/network failure 原樣保留，避免把失敗升格。
- `report/r4/evidence/native-cli-tool-probe-write.json`：模型可發起多輪 tool call/error 回合並完成 turn，但本機命令被 sandbox policy 拒絕；不宣稱實際工具執行成功。
- `report/r4/evidence/host-readonly-inventory.json`：版本、root 與 provider 盤點；使用者與 home path 已遮罩；native activation NOT_RUN。
- `report/r4/evidence/toolchain-readback.json`：AES 1.1.2 / CKRS 0.9.0 / PA Blueprint 0.6.1 / FDE 0.5.1 plugin manifest 與 platform tools 版本；`pa_ases_cli.py --version` 的共用 banner `pa-ases 0.1.0` 已單獨註記。

### 3. AMBP 可追溯 artifacts

- `report/r4/sources.json`：72 requirements、91 acceptance、42 DAG、33 contracts、12 intents / 8 outcomes。
- `report/r4/traceability.json` 與 `acceptance/traceability-matrix.tsv`：72 rows，含 AC/WO/oracle_ids/receipt_schema。
- `report/r4/acceptance/tools-technologies.tsv`：59 named rows，封閉 decision、closure_class 與 dependency closure。
- `report/r4/acceptance/risks-blockers.tsv`：22 risks/blockers；未執行的產品門檻明示 NOT_RUN/HOLD。
- `report/r4/construction-lease.json` 綁定授權範圍；Owner request 位於 `report/r4/OWNER-REQUEST.md` 並由 hash 綁定。
- `report/r4/bundle/`：PA 編譯驗證之 six-member bundle（四 PACK + dag + discovery），另有 `verification/bundle-build-receipt.json` 與 candidate import 證據。
- `report/r4/audits/`：原意保真、source reverse、destructive gaps、drift/coverage、feasibility/automation、conflicts/blockers、integration regression、governance efficiency。
- `report/r4/acceptance/findings-and-resolution.tsv`：所有 findings 已 disposition；無 OPEN blocking disposition。

## Limitations／限制與未證範圍

- **未實作 CMITP 軟體**：本交付是 Owner-authorized 可執行施工 AMBP 與研究/證據包，不是已編譯安裝的產品。
- **Desktop/Hermes Native E2E 未跑**：尚未修改真實 user `config.toml`，沒有 Desktop Store 或 Hermes native task receipt；不得把 HTTP smoke、native CLI 隔離單回合或 policy-blocked tool loop 寫成雙宿主 E2E。
- **Portable Responses native tool-result loop 尚未證**：`previous_response_id` 已證被官方 Go portable route 拒絕；native Codex 是否能以原生 config/flag 完成 full conversation replay，必須由 R4-WO-04 在 install 前驗證。不得以自建 adapter/gateway 偷偷解決。
- **Hermes 目前 UNAVAILABLE**：install-state lock 阻擋 version/live probe；R4-WO-08 定義 install-owner remediation 與 fail-closed HOLD。
- **A/B gain 未量測**：無宣稱百分比增益；R4-WO-12 先封存 protocol、先驗 Legacy listener trust，再於隔離 per-arm 執行。
- **Code Mode / parallel / Subagent / Compaction / Resume / image**：只有官方 metadata 與部分 HTTP/隔離 CLI 觀察，未經 native oracle，Catalog 保持保守。
- **Formal J5 / host attestation / RELEASED**：不可得且未宣稱；AES/PA/CKRS 本地結構性驗證的 claim ceiling 是 `TEST_ENV_ONLY`，不是獨立正式認證。
- **AMBP construction OPEN ≠ product release**：只有本 R4 AMBP 的來源、藍圖、DAG、工具鏈、lease、bundle、audits 與 independent review 齊備才可施工准入；全部實作/資格化/發布 gates 仍未達，產品狀態維持 `NOT_RELEASED`。
