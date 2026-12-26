from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "source"


def file_meta(name: str, role: str) -> dict:
    p = SRC / name
    data = p.read_bytes()
    return {
        "id": role,
        "name": name,
        "role": role,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


turns = [
    {
        "id": "OWNER-01",
        "role": "explicit",
        "speaker": "Owner",
        "text": "CODEX HARNESS 專為 OpenAI 模型所寫，使用 DeepSeek 是否有摩擦稅；是否已有成熟可重用的最佳協作接入調校或套件？",
        "refs": ["source/CMITP v0.1.0_討論.md:17-19", "source/CMITP v0.1.0_討論.md:26-28"],
    },
    {
        "id": "OWNER-02",
        "role": "explicit",
        "speaker": "Owner",
        "text": "使用 OpenCode Go 而非 DeepSeek 原廠 API；現有鏈路已可接入 Codex，但尚未做 DeepSeek 1214 × Codex 最佳協作工程調校；先調校再工程收斂與重構。",
        "refs": ["source/CMITP v0.1.0_討論.md:1159-1162"],
    },
    {
        "id": "OWNER-03",
        "role": "explicit",
        "speaker": "Owner",
        "text": "應做成對 Codex 的薄契約包而非 AES 升級或修補，且 GPT Desktop 的 Codex 與 Hermes 連接的 Codex CLI 都要生效。",
        "refs": ["source/CMITP v0.1.0_討論.md:3747-3749"],
    },
    {
        "id": "OWNER-04",
        "role": "explicit",
        "speaker": "Owner",
        "text": "長期要能把本機 OpenCode Go 接入套件、設定、契約、路由與更換 API Key 的路由整合進產品。",
        "refs": ["source/CMITP v0.1.0_討論.md:4611"],
    },
    {
        "id": "OWNER-05",
        "role": "explicit",
        "speaker": "Owner",
        "text": "評估更正命名避免 AI/Agent 誤解，並先做 Codex 接入 DeepSeek 1214 的最小 MVP，實作驗收後再升級完整意圖。",
        "refs": ["source/CMITP v0.1.0_討論.md:5406-5409"],
    },
    {
        "id": "OWNER-06",
        "role": "explicit",
        "speaker": "Owner",
        "text": "目前 Legacy 本機 Loopback 轉接路由已經在用；另外建立非閹割版 OpenCode Go 官方 Responses 直連路由，才符合用戶原始意圖。",
        "refs": ["user:2026-12-26-direct-route-corrective-clarification"],
    },
    {
        "id": "OWNER-07",
        "role": "explicit",
        "speaker": "Owner",
        "text": "必須以「OpenCode Go 官方 Responses 直連路由」路線，對本地 Codex 與 DeepSeek 1214 模型接入修正研究報告，並只補充相關所需研究，不重複已做研究。",
        "refs": ["user:2026-12-26-direct-route-revision-request"],
    },
    {
        "id": "OWNER-08",
        "role": "explicit",
        "speaker": "Owner",
        "text": "授權把新版研究報告升格為准入 AMBP 編制並發布、上推相關測試證據，重構 README 與 AGENTS，檢查過審項目是否晉升並併入主 manifest 與本地指定資料夾，完成工程衛生與 CLOSEOUT/HANDOFF。",
        "refs": ["user:2026-12-26-r3-admission-hygiene-closeout-authorization"],
    },
    {
        "id": "AI-PLAN",
        "role": "inferred",
        "speaker": "assistant",
        "text": "CMITP-MVP-BP-001 是 AI 提案：Codex Model Integration & Tuning Pack v0.1.0、Native-first、薄配置管理包、MVP-first；仍為 DRAFT，REQ/AC/WO 未經 Owner 正式核定。",
        "refs": ["source/CMITP v0.1.0_方案.md:19-38", "source/CMITP v0.1.0_方案.md:1529", "source/CMITP v0.1.0_方案.md:1586-1590"],
    },
    {
        "id": "CONFLICT-NAMING",
        "role": "conflict",
        "speaker": "assistant",
        "conflict_id": "C-NAMING",
        "supersedes": ["AI-PROPOSAL-AES-TUNED-FORMAL"],
        "text": "先前將 AES Tuned 作正式名稱的提案被取代：正式候選名為 CMITP，AES Tuned 僅保留歷史 alias。",
        "refs": ["source/CMITP v0.1.0_討論.md:6305-6308", "source/CMITP v0.1.0_方案.md:282"],
    },
    {
        "id": "CONFLICT-SCOPE",
        "role": "conflict",
        "speaker": "assistant",
        "conflict_id": "C-SCOPE",
        "supersedes": ["AI-PROPOSAL-V01-FULL-CREDENTIAL"],
        "text": "先前 v0.1 一次包含完整 provider 收斂與 API Key 更換的提案被 MVP 切割取代：credential 與完整接入移到 v0.2/v0.3，v0.1 只保留認證引用。",
        "refs": ["source/CMITP v0.1.0_討論.md:4635-4653", "source/CMITP v0.1.0_討論.md:6104-6178", "source/CMITP v0.1.0_方案.md:1418-1428"],
    },
    {
        "id": "CONFLICT-DIRECT-ROUTE",
        "role": "conflict",
        "speaker": "Owner-correction",
        "conflict_id": "C-DIRECT-ROUTE",
        "supersedes": ["AI-PLAN-LEGACY-LOOPBACK-PRIMARY-BASELINE"],
        "text": "Owner 明確否決先前把 Legacy Loopback 當 v0.1 正式目標的基線：v0.1 正式目標改為 OpenCode Go 官方 Responses 直連；Legacy Loopback 只保留為既有 baseline A／手動 fallback。",
        "refs": ["user:2026-12-26-direct-route-corrective-clarification", "user:2026-12-26-direct-route-revision-request"],
    },
    {
        "id": "MISSING-OWNER-RATIFICATION",
        "role": "missing",
        "speaker": "Owner",
        "blocking": False,
        "text": "Owner 已明確給定官方 Responses 直連路線；但尚未對 R2 Blueprint 的完整 REQ／AC／WO 與發布條件作正式逐項核定。",
        "refs": ["source/CMITP v0.1.0_方案.md:38", "source/CMITP v0.1.0_方案.md:1529"],
    },
    {
        "id": "MISSING-HERMES-BINDING",
        "role": "missing",
        "speaker": "environment",
        "blocking": False,
        "text": "Hermes 實際呼叫的 Codex binary、版本、使用者、CODEX_HOME、Profile 覆寫、auth 引用與有效配置尚未取得。",
        "refs": ["source/CMITP v0.1.0_方案.md:946-969"],
    },
    {
        "id": "MISSING-GO-CAPABILITY",
        "role": "missing",
        "speaker": "environment",
        "blocking": False,
        "text": "R2 官方 direct /responses smoke 已通過：high 文字回 OK；low 同 response 回 ping/echo 兩個 function_call；model=deepseek-v4.1-flash、billing_source=go。尚未跑完整 tool-result loop、Desktop/Hermes direct native E2E、Code Mode／Subagent／Compaction 與 A/B gain。",
        "refs": ["direct-revision/evidence/official-go-evidence.json", "direct-revision/evidence/official-responses-smoke.json"],
    },
]

requirements = [
    ("REQ-001", "CMITP 必須具備獨立產品識別及版本。"),
    ("REQ-002", "必須獨立於 AES 核心。"),
    ("REQ-003", "必須採用 Codex 原生配置機制。"),
    ("REQ-004", "不得新增常駐模型代理或 Agent Runtime。"),
    ("REQ-005", "必須保留 OpenCode Go 訂閱與既有憑證來源，但 v0.1 正式接入改為官方 Responses 直連，不是保留 Legacy Loopback 作正式路由。"),
    ("REQ-006", "必須同時支援 GPT Desktop 本機 Codex 與 Hermes Codex CLI，且各宿主獨立讀回。"),
    ("REQ-007", "正確識別 DeepSeek 1214 Standard 及實際 Provider Model ID，禁止與 Fast/Free 等混用。"),
    ("REQ-008", "復用可追溯、已鎖定版本的 DeepSeek 官方 Model Catalog 供體。"),
    ("REQ-009", "只宣告經 OpenCode Go 與 Codex 證實的有效能力，不得虛假宣告。"),
    ("REQ-010", "提供有效 Reasoning Effort 配置；未證實等級不得宣告。"),
    ("REQ-011", "提供有效 Context 與 Compaction 配置，保留原生機制。"),
    ("REQ-012", "保留 Native Apply Patch。"),
    ("REQ-013", "整合相容的 Native Code Mode，不另造工具 runtime。"),
    ("REQ-014", "保留平行工具呼叫能力，但不能只憑 catalog 欄位宣稱。"),
    ("REQ-015", "保留 Codex Native Subagents。"),
    ("REQ-016", "保留 Session Resume 及長任務能力。"),
    ("REQ-017", "不引入未授權模型、付費路由或自動 fallback。"),
    ("REQ-018", "提供唯讀本機環境盤點。"),
    ("REQ-019", "提供安裝前變更預覽及秘密遮罩差異。"),
    ("REQ-020", "提供最小範圍、受控的配置更新。"),
    ("REQ-021", "保留非 CMITP 管理欄位。"),
    ("REQ-022", "安裝操作必須具備冪等性。"),
    ("REQ-023", "提供版本鎖及供體來源證據。"),
    ("REQ-024", "提供有效配置診斷。"),
    ("REQ-025", "提供 LKG 回復能力。"),
    ("REQ-026", "安裝中斷不得留下不可辨識的配置狀態。"),
    ("REQ-027", "不得輸出、收集、封裝或提交真實 API Key 或授權資料。"),
    ("REQ-028", "不得修改既有認證方式。"),
    ("REQ-029", "不得降低 Sandbox 或 Approval 安全政策。"),
    ("REQ-030", "必須完成 Desktop 與 Hermes 雙宿主 Native E2E。"),
    ("REQ-031", "必須完成 AES、CKRS、PA-ASES 既有能力回歸。"),
    ("REQ-032", "必須取得調校前後配對比較證據，納入全部失敗與重試。"),
    ("REQ-033", "必須具備可重現的安裝及回復驗收。"),
    ("REQ-034", "必須由既有 AES Assurance 執行正式驗收。"),
    ("REQ-035", "未取得驗收證據不得宣告正式發布。"),
    ("D-REQ-01", "正式目標 Provider Binding 固定為 OpenCode Go 官方 Responses 直連：base_url https://opencode.ai/inference/go/openai/v1、wire_api responses、env_key OPENCODE_API_KEY；Legacy Loopback 不得作為正式目標或預設路由，只可作 baseline A／手動 fallback。"),
    ("D-REQ-02", "分離產品、Provider、API Model ID、canonical release、display name 與 Fast；別名只可 DOCUMENTED_ALIAS，除非具 upstream 證據。"),
    ("D-REQ-03", "模型身份與 alias 漂移須可追蹤；receipt 記錄 requested/canonical/可得 returned、catalog digest、時間與 identity status。"),
    ("D-REQ-04", "配置交易須有並發保護、中斷恢復、readback、三方衝突停手；不得宣稱跨檔天然原子。"),
    ("D-REQ-05", "Plan/log/journal/backup/receipt 均不得包含秘密值；CMITP 以遮罩欄位 diff 與 non-secret digest 保存可回復狀態，rollback 只還原 CMITP managed fields；不自行複製 auth.json 或整份可能含秘密的原始檔。"),
    ("D-REQ-06", "增益判定須預註冊、可重播、全嘗試計入、按宿主分層；未達門檻不得稱最佳。"),
    ("D-REQ-07", "上游 Codex/donor/Provider Schema/能力漂移須可偵測並重新資格化，保留舊 LKG 可回復。"),
    ("D-REQ-08", "Legacy Loopback 只保留為既有 baseline A／手動 fallback；不得由新 direct profile 選用或自動 fallback。若 Owner 明確使用 fallback，才需 listener PID/path/hash/user/commandline/127.0.0.1 信任驗證與 fail-closed。"),
    ("D-REQ-09", "v0.1 必須為 Desktop 與 Hermes 建立並啟用官方 Responses 直連 Provider/Profile：新增 managed provider 區塊 [model_providers.opencode-go]，建立 direct profile；Desktop 以交易式 root switch 或等效原生機制啟用，Hermes 以其真實 CODEX_HOME/Profile 接線；保留 Legacy provider 區塊供退回。"),
    ("D-REQ-10", "官方直連認證只能由啟動程序環境變數 OPENCODE_API_KEY 或等價安全引用提供；可用現有憑證來源在 launcher 內注入 child process env，但不得寫進 config/repo/log/argv；缺少 env 或 401/403 必須 fail-closed 並提示修復。"),
    ("D-REQ-11", "官方 Go Model Metadata 必須成為候選 Catalog 主供體：deepseek-v4.1-flash 對應 1214、context 1,000,000、output 384,000、tools/reasoning low/high/max、system_updates=true、effort_updates=false；官方直連的 Responses→Go translation 與未列能力（parallel/code_mode/subagent）須以原生 E2E 資格化。"),
]

domain_terms = [
    ("CMITP", "Codex Model Integration & Tuning Pack；獨立模型接入與協作調校薄契約包，非 AES 本體。"),
    ("Native-first", "優先復用 Codex、OpenCode、DeepSeek 官方能力，不自建 Harness/runtime/gateway。"),
    ("Host Binding", "實際執行宿主的 binary、版本、CODEX_HOME、profile/參數覆寫與有效配置。"),
    ("Provider Binding", "正式 role=OpenCode Go 官方 Responses direct；解析實際 provider ID/endpoint/wire/auth 引用；Legacy Loopback 僅 baseline A/fallback。"),
    ("LKG", "Last Known Good；已驗證且可回退的本機施工基線。"),
    ("DOCUMENTED_ALIAS", "供應商文件將模型 ID 對應到文件版本，但無不可變權重 digest；不得標為 VERIFIED 權重。"),
    ("Accepted Task", "在預定 Oracle、時限、資源與重試上限內通過驗收的任務；分母計入所有嘗試。"),
    ("Capability Intersection", "有效能力 = 模型 ∩ 供應商 ∩ Harness ∩ 安全政策；Catalog 宣告不能創造能力。"),
]

components = [
    {"name": "Owner", "role": "意圖、授權、配置選擇與發布權"},
    {"name": "CMITP Thin Management Pack", "role": "唯讀盤點、差異計畫、受控安裝、doctor、rollback、lock/receipts；非常駐 runtime"},
    {"name": "Codex Native Host", "role": "agent loop、tools、session、subagents、compaction 與 native config/profile/catalog 載入"},
    {"name": "OpenCode Go Official Responses Gateway", "role": "v0.1 正式模型接入路徑：Codex 以 Responses 呼叫 https://opencode.ai/inference/go/openai/v1；OpenCode 官方 Gateway 將請求轉為模型原生 API"},
    {"name": "Legacy Loopback Route", "role": "既有 desktop_router/OpenCodeX 路由；只保留為 baseline A 與 Owner 手動 fallback，不由 direct profile 選用"},
    {"name": "DeepSeek 1214 Standard", "role": "DeepSeek V4.1 Flash 1214；官方 Go metadata canonical_id=deepseek/deepseek-v4.1-flash-1214、API id=deepseek-v4.1-flash"},
    {"name": "AES / PA-ASES / CKRS", "role": "工程施工、Blueprint/FDE/Assurance 與研究證據旁支，不進入每次模型推理路徑"},
]

contracts = [
    ("C-IDENTITY", "所有機器介面用 cmitp；AES Tuned 僅歷史 alias，不出現在 provider/profile/catalog slug。"),
    ("C-MANAGEMENT-EXECUTION", "CMITP 僅本地管理平面；不代理推理；正式 runtime path 是 Codex → OpenCode Go 官方 Responses Gateway → DeepSeek；Legacy Loopback 僅 baseline/fallback。"),
    ("C-PROVIDER-BINDING", "正式 provider 為 [model_providers.opencode-go] name=OpenCode Go、base_url=https://opencode.ai/inference/go/openai/v1、env_key=OPENCODE_API_KEY、wire_api=responses；不得沿用舊 /zen/go/v1 或 desktop_router 冒充直連；Legacy blocks 保留不受管。"),
    ("C-MODEL-SELECTION", "只選 Standard deepseek-v4.1-flash；Fast/Ultra Fast/Free 不以相似名稱自動路由或 fallback。"),
    ("C-CAPABILITY", "Catalog 欄位只在模型∩供應商∩Harness∩政策證據支持時宣告；未證能力保持 false/null/observe。"),
    ("C-CATALOG-ISOLATION", "優先自有 Profile 疊層+自有 Catalog；若需 merge 既有 catalog，先驗證其他模型/會話不退化；否則 fail closed。"),
    ("C-OWNERSHIP", "CMITP 管理自有 direct provider block、profile、catalog、profile/root model keys、state/receipt，及不含 secret 的遮罩交易 journal；不接管 API key 值、auth.json、MCP、trusted projects、sandbox/approval、sessions、AES repo 或 Legacy provider blocks。"),
    ("C-SECRET", "Plan/log/journal/CMITP backup/receipt/public repo 均不得出現 secret；CMITP 不建立含 secret 的原始檔備份；sentinel test 為必要驗收。"),
    ("C-TRANSACTION", "Inspect→Freeze→Plan→Stage→Validate→Quiesce→Apply→Readback→Qualify→Commit/Rollback；外部新修改衝突即停。"),
    ("C-IDENTITY-EVIDENCE", "Model Identity Receipt 記錄 requested/provider/canonical/documented/returned(可得)/catalog digest/host/effort/time/identity_status。"),
    ("C-SESSION-STABILITY", "官方 Go metadata effort_updates=false、system_updates=true；長任務中不切換 provider/catalog/model/effort；CMITP 不注入 mid-session instructions/system updates、不重寫 reasoning replay。"),
    ("C-EXPERIMENT", "A/B 以 CMITP 配置為主要變因，控制 provider/model/host/codex version/repo commit/WO/oracle/權限/資源；全嘗試計入。"),
    ("C-DIRECT-ROUTE", "v0.1 direct profile/root effective selection 的 model_provider 必須解析到官方 opencode-go provider，endpoint 必須是官方 /inference/go/openai/v1，wire_api=responses；effective route/請求紀錄不得使用 127.0.0.1:10102；config 中未選用的 Legacy provider 定義可保留。"),
    ("C-CREDENTIAL-ENV", "OPENCODE_API_KEY 由啟動 child process 的環境注入或等效安全引用；不得寫入 config、command-line 或日誌；缺失/401/403 fail-closed。"),
    ("C-LEGACY-FALLBACK", "Legacy Loopback profile 不列入 direct 預設；自動 fallback 禁止。只有 Owner 手動切回才可啟用舊 route，且需保留其 listener trust 防護。"),
]

hosts = [
    {"host": "GPT Desktop 本機 Codex", "role": "正式施工宿主；需真實本機 Desktop/Native task receipt", "state": "PARTIAL_LOCAL_OBSERVED_VERSION_0.180.0-alpha.5.1_NO_NATIVE_E2E"},
    {"host": "Hermes 連接的 Codex CLI", "role": "正式施工宿主；需取得實際 binary、版本、CODEX_HOME、profile 與 receipt", "state": "UNVERIFIED_NO_LOCAL_READBACK"},
]

dag = [
    ("WO-001", "", "run/host-inventory", "雙宿主唯讀盤點：binary/version/user/CODEX_HOME/profile/override，遮罩敏感值；CLI 僅列獨立驗證路徑，不新增第三正式宿主。"),
    ("WO-002", "", "run/provider-inventory", "盤點 Legacy baseline 與官方 Go direct：現有 desktop_router/opencode_go 舊設定、官方 endpoint https://opencode.ai/inference/go/openai/v1、wire_api responses、env OPENCODE_API_KEY、/models 與 /usage 非計費探測；不重用 /zen/go/v1 作 direct。"),
    ("WO-003", "WO-001,WO-002", "run/baseline-receipt", "凍結遮罩配置摘要與欄位 diff；CMITP backup/journal 不含 secret，rollback 只還原 managed fields。"),
    ("WO-004", "WO-003", "run/baseline-results", "執行調校前真實工程基線與可得用量/耗時，作為 A/B 的 A。"),
    ("WO-005", "", "run/donor-lock", "隔離下載 DeepSeek v1.7.0 donor、保存 SHA-256、審查 script 與允許欄位，不執行。"),
    ("WO-006", "WO-001,WO-005", "run/schema-report", "以目標 Codex 版本核對 catalog/profile schema、profile layer 與其他模型保留行為。"),
    ("WO-007", "WO-002,WO-005", "run/capability-contract", "以 OpenCode Go /inference/go/v1/models metadata 與 Codex schema 建 capability contract：1M context、384K output、low/high/max、tools/image/system_updates/effort_updates；平行/CodeMode/Subagent 留待 E2E。"),
    ("WO-008", "WO-006,WO-007", "run/candidate-catalog", "生成候選適配 Catalog；未證能力保守，不覆蓋其他模型。"),
    ("WO-009", "WO-008", "run/candidate-profile", "生成 official direct profile：model=deepseek-v4.1-flash、model_provider=opencode-go、官方 Responses base URL、自有 catalog；另定 Desktop root activation 與 Hermes profile 映射。"),
    ("WO-010", "WO-005,WO-008,WO-009", "run/lock-manifest", "建立版本鎖；正式發布不留必要版本/hash 空值，identity 無證據只能 DOCUMENTED_ALIAS。"),
    ("WO-011", "WO-003,WO-010", "run/readonly-tools", "實作 inspect/plan 唯讀與遮罩差異，零寫入、零祕密；顯示 direct provider/profile/root switch diff 與 Legacy fallback 分離。"),
    ("WO-012", "WO-011", "run/install", "實作 direct install：以不含 secret 的遮罩 diff/journal 在 user config 新增 managed [model_providers.opencode-go]、建立 profile/Desktop root switch；保留 Legacy blocks、stage/validate/readback；衝突停手。"),
    ("WO-013", "WO-012", "run/doctor-rollback", "doctor 驗 direct endpoint/wire/env/catalog/model 與無 loopback；rollback 只還原 managed fields（遮罩 diff/journal，不建立 raw secret backup），測中斷/檔案鎖/外部修改/缺少 env。"),
    ("WO-014", "WO-013,WO-024", "run/static-ac", "配置/安全/靜態 AC 與 sentinel secret、ACL、官方 direct 身分測試。"),
    ("WO-015", "WO-014", "run/cli-e2e", "CLI Native E2E：真實隔離工作區的模型、工具、錯誤、取消、resume。"),
    ("WO-016", "WO-014", "run/desktop-e2e", "Desktop 本機 Codex Native E2E 真實任務 receipt。"),
    ("WO-017", "WO-015", "run/hermes-e2e", "Hermes 實際 Codex 接線官方 direct profile Native E2E；不得以 CLI shell 結果替代。"),
    ("WO-018", "WO-015,WO-016,WO-017", "run/regression", "AES/CKRS/PA-ASES 必要能力回歸與其他模型回歸。"),
    ("WO-019", "WO-004,WO-018", "run/gain-report", "預註冊分層交錯 A/B，計入全部失敗/重試/成本；至少一項可重現協作或效率增益且品質非劣。"),
    ("WO-020", "WO-013,WO-019", "run/lifecycle", "獨立安裝/升級/中斷/rollback/LKG 可回復驗收。"),
    ("WO-021", "WO-020", "run/acceptance", "由既有 AES Assurance 執行正式驗收，不借宿主結果。"),
    ("WO-022", "WO-021", "run/release-handoff", "Release Grant/LKG 與 H&C handoff；未過閘門不得 RELEASED。"),
    ("WO-023", "WO-002,WO-007", "run/direct-auth-preflight", "官方 direct 非計費 preflight：/inference/go/v1/models 200 且 deepseek-v4.1-flash 存在、/v1/usage 200、啟動 env OPENCODE_API_KEY 注入可用且不外洩；無 env/401/403 fail-closed。"),
    ("WO-024", "WO-008,WO-009,WO-012,WO-013,WO-023", "run/direct-activation", "官方 direct 啟用與 readback：Desktop root／Hermes profile 都指向官方 provider 與 deepseek-v4.1-flash，direct session 無 127.0.0.1:10102；Legacy blocks 保留但 inactive；使用 WO-013 的一鍵 rollback 回 Legacy LKG。"),
]

acceptance = [
    ("AC-001", "產品識別正確，AES Tuned 僅 history，無 AES 核心依賴。"),
    ("AC-002", "版本及官方供體來源/摘要可追溯。"),
    ("AC-003", "Catalog JSON 合法且符合實際目標 Codex schema。"),
    ("AC-004", "Native Profile 合法，profile layer 與 catalog 隔離行為已讀回。"),
    ("AC-005", "Provider Model ID 為核定 Standard，實際 requested ID 可證，非 Fast/Free。"),
    ("AC-006", "既有認證未被改寫或輸出。"),
    ("AC-007", "Sandbox/Approval 政策未降低。"),
    ("AC-008", "其他模型/既有 provider/session 未因安裝消失或退化。"),
    ("AC-009", "未新增 CMITP 常駐 Runtime。"),
    ("AC-010", "CMITP direct install 不新增或改寫 Legacy proxy；Legacy 僅盤點、作既有 baseline A 或 Owner 手動 fallback；direct route 不經 loopback。"),
    ("AC-011", "模型請求成功、路由正確並留下 Model Identity Receipt。"),
    ("AC-012", "核定 Reasoning effort 在真實請求有效；未證等級不宣告。"),
    ("AC-013", "多輪工具呼叫正常且 session 保持。"),
    ("AC-014", "Native Apply Patch 正確修改目標工件並由 diff/oracle 驗證。"),
    ("AC-015", "Native Code Mode 實際執行核定工具；不可只檢 catalog 欄位。"),
    ("AC-016", "Parallel tools 真同回合呼叫、結果完整無遺漏；不可只檢 boolean。"),
    ("AC-017", "工具錯誤正確回傳且不默默丟失。"),
    ("AC-018", "取消、超時、中斷可處理且不留下未知效果。"),
    ("AC-019", "Session Resume 保留核定 model/provider/effort 並可續做。"),
    ("AC-020", "Compaction 後保留必要任務/安全約束，不因切換 selector 失敗。"),
    ("AC-021", "Native Subagents 真實 parent→child 任務完成；不可只檢欄位。"),
    ("AC-022", "GPT Desktop 真實本機 Codex 生效並成立 Native task receipt。"),
    ("AC-023", "CLI Native Profile 在真實 CODEX_HOME 生效。"),
    ("AC-024", "Hermes 實際 Codex 接線生效並成立獨立 receipt。"),
    ("AC-025", "雙宿主使用同一 canonical 工件 digest，但各自有效配置讀回一致。"),
    ("AC-026", "重複安裝冪等，無不必要重寫。"),
    ("AC-027", "安裝失敗/中斷可清理或回復，狀態可辨識。"),
    ("AC-028", "原始 LKG 配置可恢復。"),
    ("AC-029", "外部/使用者後續修改不被 rollback 盲目覆蓋。"),
    ("AC-030", "Doctor 正確辨識版本/schema/hash/provider/router/權限/秘密異常；區分 sandbox loopback 限制。"),
    ("AC-031", "AES 必要能力無新增回歸。"),
    ("AC-032", "CKRS 既有接入正常。"),
    ("AC-033", "PA-ASES Blueprint/FDE 接入正常。"),
    ("AC-034", "真實工程任務通過既定 Oracle。"),
    ("AC-035", "Plan/log/backup/receipt/public repo 無 API key/Token 洩漏。"),
    ("AC-036", "無未授權付費路由、Fast fallback 或 quota evasion。"),
    ("AC-037", "調校前後配對可重現，所有嘗試/失敗/重試納入。"),
    ("AC-038", "至少一項可重現協作或效率增益達預註冊門檻。"),
    ("AC-039", "無不可接受的品質/精度/穩定度退化。"),
    ("AC-040", "Release 工件、receipts、lock 與 digest 一致。"),
    ("AC-041", "inspect 唯讀盤點零寫入、零秘密：Desktop/Hermes 真實 binary/version/user/CODEX_HOME/profile/override、canonical role→resolved provider/endpoint/auth 引用與代理依賴均留下 masked readback。"),
    ("AC-042", "direct plan/preflight 在任何寫入前產生完整遮蔽 diff 與影響範圍；零寫入、零秘密；驗 direct provider/profile/root/env/route，不以 Legacy listener 健康作通用前置。只有 Owner 明確啟用 Legacy baseline/fallback 時才驗 listener trust。"),
    ("AC-043", "保留 OpenCode Go 訂閱與既有憑證來源；新增官方 direct provider block，舊 Legacy provider blocks 保留不刪；不得把舊 /zen/go/v1 或 desktop_router 當作官方 direct；root/profile managed fields 變更可經遮罩 diff/journal readback 回退。"),
    ("AC-044", "有效 Context/Compaction 契約有證據：候選 context 宣告、auto-compact 行為與壓縮後必要任務/安全約束保留均通過；不得超過已證有效上限。"),
    ("AC-045", "非 CMITP 管理欄位（MCP、trusted projects、其他 providers/models、sandbox/approval、sessions、auth.json）以 baseline diff 證明未被改寫；無法證明即停手。"),
    ("AC-046", "Model Identity Receipt 必要欄位完整：requested/canonical/documented/可得 returned、catalog digest、host/version、reasoning effort、時間、identity_status；缺任一必要欄位或狀態不明即 fail-closed。"),
    ("AC-047", "既有 AES Assurance 已實際獨立執行並產生 receipt，綁定當前 subject bundle digest、Oracle 與 exact set；無 receipt 或自簽替代均不得通過。"),
    ("AC-048", "Release gate 合取：全部必要 AC 通過、AES Assurance PASS、無 OPEN HOLD、lock/receipt/digest 一致；任一未過只能 CANDIDATE/HOLD/REJECTED，不得 RELEASED。"),
    ("AC-049", "Legacy Loopback 只作 baseline/手動 fallback；direct profile 不得選用。只有 Owner 明確啟用 fallback 時才檢查 listener PID/path/hash/user/commandline/127.0.0.1，不符/佔用/缺失 fail-closed，且不得把 OpenAI auth 送往未驗證 loopback。"),
    ("D-AC-01", "Host/Provider Binding 缺任一必要欄位時不可生成可安裝 release。"),
    ("D-AC-02", "錯誤 alias/Fast 請求被拒絕或阻止；Standard 路由與 identity 狀態可追溯。"),
    ("D-AC-03", "Alias/版本漂移可觸發 doctor 警示與重資格化，舊 LKG 仍可回退。"),
    ("D-AC-04", "檔案鎖、Stage/Apply/Readback 中斷與外部變更衝突注入皆可安全停手。"),
    ("D-AC-05", "Sentinel secret 不出現在 CMITP 輸出/journal/備份/receipt/公開證據；CMITP 不建立含 secret 的原始檔備份；rollback 只還原 managed fields。"),
    ("D-AC-06", "A/B 協定、原始有序資料、分層統計與預註冊門檻齊備；否則只可 no-gain candidate。"),
    ("D-AC-07", "Donor/Codex/Provider 版本或 schema 改變不能靜默沿用舊 qualification。"),
    ("D-AC-08", "Legacy Loopback fallback 與 direct route 隔離；fallback 非預設/非自動，只有 Owner 手動啟用時 listener 身分/執行檔 hash/使用者/命令列/綁定位址/port 所有權符合預期；不符即 fail-closed。"),
    ("D-AC-09", "官方 direct provider contract：managed [model_providers.opencode-go] 的 base_url=https://opencode.ai/inference/go/openai/v1、env_key=OPENCODE_API_KEY、wire_api=responses；resolved direct profile/root 的 effective provider=opencode-go、model=deepseek-v4.1-flash；effective selection/request trace 不得使用 /zen/go/v1、desktop_router 或 127.0.0.1:10102；config 內未選用 Legacy provider 定義允許保留。"),
    ("D-AC-10", "官方 direct preflight 實跑：GET /inference/go/v1/models 200 且 deepseek-v4.1-flash 存在、GET /v1/usage 200 且 rolling/weekly/monthly 非 rate-limited；啟動環境有 OPENCODE_API_KEY 但無 secret 落盤；跑一次經 Owner 授權的 /responses smoke，requested model 為 Standard；response 有 model 欄位時須為 Standard/等價，無欄位則 returned=UNAVAILABLE，不得據缺欄位判 Fast/Free；Fast/Free 由 requested/usage/route 證據判定。"),
    ("D-AC-11", "Desktop 與 Hermes 均以官方 direct 生效並各自留下 native task receipt、effective provider/model/base_url/catalog digest；direct session 無 Legacy Loopback；Legacy provider blocks 仍保留但 inactive；OpenCode Go 官方 Responses translation 的唯讀 identity/trace 可得。"),
    ("D-AC-12", "Direct rollback：以不含 secret 的遮罩 diff/journal 交易式還原先前 managed root/profile/provider/catalog fields 後，Legacy baseline 可立即啟動；不複製整份原始檔；安裝後外部修改不被覆蓋；無自動 direct→legacy fallback；rollback receipt 不含 secret。"),
]

def trace(req, acs, wos, tests, receipts):
    return {
        "req": req,
        "acceptance": acs,
        "work_orders": wos,
        "tests": tests,
        "receipts": receipts,
    }


traceability = [
    trace("REQ-001", ["AC-001", "AC-040", "AC-048"], ["WO-010", "WO-014", "WO-022"], "identity/manifest static check", ["product-identity.json", "release-gate.json"]),
    trace("REQ-002", ["AC-001", "AC-041"], ["WO-014", "WO-018", "WO-020"], "dependency scan + AES regression", ["static-ac.json", "aes-regression.json"]),
    trace("REQ-003", ["AC-003", "AC-004", "AC-041"], ["WO-006", "WO-009"], "TOML/JSON schema + isolated profile readback", ["schema-report.json", "profile-readback.json"]),
    trace("REQ-004", ["AC-009", "AC-010", "AC-049"], ["WO-001", "WO-011", "WO-014", "WO-024"], "process/listener inventory; Legacy router only baseline/fallback, direct route no loopback", ["host-inventory.json", "static-ac.json"]),
    trace("REQ-005", ["AC-011", "AC-036", "AC-043", "D-AC-09", "D-AC-11"], ["WO-001", "WO-002", "WO-003", "WO-018", "WO-024"], "official Go subscription/auth preserved while direct route replaces loopback target", ["provider-inventory.json", "model-identity-receipt.json", "direct-activation-receipt.json"]),
    trace("REQ-006", ["AC-022", "AC-024", "AC-025", "D-AC-11"], ["WO-015", "WO-016", "WO-017", "WO-024"], "separate Desktop and Hermes direct native task receipts; CLI is verification path only", ["desktop-e2e.json", "hermes-e2e.json", "direct-activation-receipt.json"]),
    trace("REQ-007", ["AC-005", "AC-046"], ["WO-002", "WO-007", "WO-010", "WO-011"], "requested model ID + Standard-only identity receipt", ["model-identity-receipt.json"]),
    trace("REQ-008", ["AC-002", "AC-003"], ["WO-005", "WO-006", "WO-008", "WO-010"], "donor isolated download/hash/manual review", ["donor-lock.json", "schema-report.json"]),
    trace("REQ-009", ["AC-003", "AC-012", "AC-015", "AC-016", "AC-021", "AC-044"], ["WO-006", "WO-007", "WO-008", "WO-015"], "capability intersection matrix + negative probes", ["capability-contract.json", "native-e2e.json"]),
    trace("REQ-010", ["AC-012"], ["WO-007", "WO-009", "WO-015"], "real reasoning effort request/response and usage check", ["model-identity-receipt.json", "native-e2e.json"]),
    trace("REQ-011", ["AC-020", "AC-044"], ["WO-006", "WO-008", "WO-015"], "long-context compaction/handover oracle", ["native-e2e.json", "compaction-trace.json"]),
    trace("REQ-012", ["AC-014"], ["WO-008", "WO-015"], "baseline fail -> apply patch -> tests pass", ["native-e2e.json"]),
    trace("REQ-013", ["AC-013", "AC-015"], ["WO-007", "WO-008", "WO-015"], "multi-turn tool + code-mode search/read/edit/test/result trace", ["capability-contract.json", "native-e2e.json"]),
    trace("REQ-014", ["AC-016", "AC-017"], ["WO-007", "WO-008", "WO-015"], "same-turn multi-call trace + complete error/result oracle", ["native-e2e.json"]),
    trace("REQ-015", ["AC-021"], ["WO-015", "WO-018"], "real parent-to-child delegation trace", ["native-e2e.json"]),
    trace("REQ-016", ["AC-018", "AC-019", "AC-020"], ["WO-015", "WO-016", "WO-017"], "cancel/interrupt/resume/compaction long-task sequence", ["native-e2e.json"]),
    trace("REQ-017", ["AC-005", "AC-036", "AC-043"], ["WO-002", "WO-009", "WO-014", "WO-019"], "no Fast/free/paid fallback config+route audit", ["static-ac.json", "model-identity-receipt.json"]),
    trace("REQ-018", ["AC-041"], ["WO-001", "WO-002", "WO-011"], "read-only filesystem/process snapshot before/after inspect", ["host-inventory.json", "provider-inventory.json", "readonly-proof.json"]),
    trace("REQ-019", ["AC-042"], ["WO-011"], "plan preflight masked diff, zero-write sentinel test", ["plan-diff.json", "readonly-proof.json"]),
    trace("REQ-020", ["AC-003", "AC-004", "AC-041", "AC-042"], ["WO-006", "WO-008", "WO-009", "WO-012"], "staged minimal apply/readback in isolated CODEX_HOME", ["profile-readback.json", "install-receipt.json"]),
    trace("REQ-021", ["AC-008", "AC-045"], ["WO-003", "WO-011", "WO-012", "WO-014"], "non-managed-field baseline diff", ["baseline-receipt.json", "install-receipt.json"]),
    trace("REQ-022", ["AC-026"], ["WO-012", "WO-020"], "repeat install no-op/idempotence test", ["lifecycle-receipt.json"]),
    trace("REQ-023", ["AC-002", "AC-040", "AC-046"], ["WO-005", "WO-010"], "lock source/hash/version completeness and identity fields", ["donor-lock.json", "cmitp.lock.json"]),
    trace("REQ-024", ["AC-030", "AC-049"], ["WO-013"], "doctor positive + negative drift/listener/schema tests", ["doctor-receipt.json"]),
    trace("REQ-025", ["AC-027", "AC-028", "AC-029"], ["WO-013", "WO-020"], "failure and external-edit rollback/LKG drill", ["lifecycle-receipt.json", "rollback-receipt.json"]),
    trace("REQ-026", ["AC-027", "AC-029", "AC-042"], ["WO-012", "WO-013", "WO-020"], "stage/apply/readback interruption injection", ["journal.json", "rollback-receipt.json"]),
    trace("REQ-027", ["AC-035", "AC-045"], ["WO-003", "WO-011", "WO-014", "WO-020"], "sentinel secret redaction + public tree scan", ["secret-scan.json", "static-ac.json"]),
    trace("REQ-028", ["AC-006", "AC-043"], ["WO-002", "WO-003", "WO-014"], "auth-reference/config digest preservation diff", ["baseline-receipt.json", "static-ac.json"]),
    trace("REQ-029", ["AC-007"], ["WO-014", "WO-018"], "sandbox/approval policy diff", ["static-ac.json", "aes-regression.json"]),
    trace("REQ-030", ["AC-022", "AC-023", "AC-024", "AC-025"], ["WO-015", "WO-016", "WO-017"], "Desktop + Hermes host-native E2E; CLI is separate verification path", ["desktop-e2e.json", "hermes-e2e.json", "cli-e2e.json"]),
    trace("REQ-031", ["AC-031", "AC-032", "AC-033"], ["WO-018"], "AES/CKRS/PA-ASES regression oracle", ["aes-regression.json"]),
    trace("REQ-032", ["AC-034", "AC-037", "AC-038", "AC-039"], ["WO-004", "WO-019"], "pre-registered paired A/B on real tasks + all-attempt accounting", ["baseline-results.json", "gain-report.json", "gain-raw-attempts.json"]),
    trace("REQ-033", ["AC-026", "AC-027", "AC-028", "AC-029"], ["WO-020"], "independent install/recovery reproducibility drill", ["lifecycle-receipt.json"]),
    trace("REQ-034", ["AC-047"], ["WO-021"], "existing AES Assurance exact-set receipt", ["acceptance-report.json"]),
    trace("REQ-035", ["AC-048"], ["WO-022"], "all-gates conjunctive release decision receipt", ["release-gate.json"]),
    trace("D-REQ-01", ["AC-005", "AC-041", "AC-043", "D-AC-01", "D-AC-09", "D-AC-11"], ["WO-001", "WO-002", "WO-009", "WO-011", "WO-012", "WO-024"], "official direct target binding; Legacy Loopback only baseline/manual fallback", ["provider-inventory.json", "profile-readback.json", "direct-activation-receipt.json"]),
    trace("D-REQ-02", ["AC-005", "AC-036", "AC-046", "D-AC-02", "D-AC-10"], ["WO-002", "WO-007", "WO-010", "WO-019"], "official Go canonical_id/API id separation + Standard-only/Fast-Free rejection", ["model-identity-receipt.json", "static-ac.json"]),
    trace("D-REQ-03", ["AC-030", "AC-040", "AC-046", "D-AC-03"], ["WO-007", "WO-010", "WO-013", "WO-021"], "identity/documented-alias/drift receipt completeness", ["model-identity-receipt.json", "doctor-receipt.json"]),
    trace("D-REQ-04", ["AC-026", "AC-027", "AC-029", "AC-042", "D-AC-04"], ["WO-011", "WO-012", "WO-013", "WO-014", "WO-020"], "transaction journal + lock/conflict/interruption injection", ["journal.json", "rollback-receipt.json"]),
    trace("D-REQ-05", ["AC-006", "AC-035", "AC-045", "D-AC-05"], ["WO-003", "WO-011", "WO-014", "WO-020"], "sentinel secret, backup ACL, public evidence redaction", ["secret-scan.json", "static-ac.json"]),
    trace("D-REQ-06", ["AC-034", "AC-037", "AC-038", "AC-039", "D-AC-06"], ["WO-004", "WO-018", "WO-019", "WO-021"], "pre-registration, stratified paired analysis, quality non-inferiority", ["gain-report.json", "acceptance-report.json"]),
    trace("D-REQ-07", ["AC-030", "AC-040", "AC-048", "D-AC-07"], ["WO-005", "WO-007", "WO-010", "WO-013", "WO-021"], "version/schema change detection and re-qualification", ["doctor-receipt.json", "release-gate.json"]),
    trace("D-REQ-08", ["AC-049", "D-AC-08", "D-AC-12"], ["WO-001", "WO-002", "WO-011", "WO-013", "WO-014", "WO-024"], "Legacy fallback only; direct profile excludes loopback; explicit fallback trust tests and rollback", ["loopback-trust-receipt.json", "rollback-receipt.json"]),
    trace("D-REQ-09", ["AC-043", "D-AC-09", "D-AC-11", "D-AC-12"], ["WO-001", "WO-006", "WO-009", "WO-011", "WO-012", "WO-024"], "official provider/profile/Desktop root/Hermes activation readback and rollback", ["profile-readback.json", "direct-activation-receipt.json", "rollback-receipt.json"]),
    trace("D-REQ-10", ["AC-006", "AC-035", "D-AC-09", "D-AC-10", "D-AC-12"], ["WO-002", "WO-011", "WO-012", "WO-014", "WO-023"], "OPENCODE_API_KEY child-process env bound; missing/401/403 fail-closed; no secret persisted", ["direct-auth-preflight.json", "secret-scan.json"]),
    trace("D-REQ-11", ["AC-012", "AC-015", "AC-016", "AC-021", "AC-044", "AC-046", "D-AC-10"], ["WO-005", "WO-007", "WO-008", "WO-015", "WO-023"], "official Go metadata used as candidate-catalog donor; unlisted parallel/code-mode/subagent still require native tool oracle", ["capability-contract.json", "native-e2e.json", "model-identity-receipt.json"]),
]

req_ids = {i for i, _ in requirements}
ac_ids = {i for i, _ in acceptance}
wo_ids = {r[0] for r in dag}
assert {r["req"] for r in traceability} == req_ids
used_ac = {a for r in traceability for a in r["acceptance"]}
assert used_ac == ac_ids, f"unmapped AC: {sorted(ac_ids - used_ac)}; unknown: {sorted(used_ac - ac_ids)}"
for row in traceability:
    assert set(row["work_orders"]) <= wo_ids

sources = {
    "mission_id": "cmitp-v0.1.0-ambp-research",
    "revision": "2026.12.26-cmitp-v010-r3-admitted",
    "base_ref": "581331f2c5f30a55bff863740de62927736b8c7a419241249f29bc5b03dd961d",
    "target_ref": "github:shw097-team/CMITP@main",
    "acceptance_ref": "AMBP/ADMISSION.json",
    "scope_ref": "CMITP-MVP-BP-001/R3-ADMITTED-AMBP-EXECUTION-HOLD",
    "turns": turns,
    "attachments": [
        file_meta("CMITP v0.1.0_方案.md", "primary_plan"),
        file_meta("CMITP v0.1.0_討論.md", "design_history"),
    ],
    "non_goals": [
        "AES 核心升級或工程收斂",
        "Codex 核心 Fork",
        "新增常駐 Agent Runtime / Task Orchestrator",
        "新增模型 API Gateway / Model Router / Secret Vault",
        "把 Legacy 本機 Loopback 當 v0.1 正式目標、預設路由或自動 fallback",
        "沿用舊 https://opencode.ai/zen/go/v1（非 openai）或 desktop_router 冒充官方 Responses 直連",
        "v0.1 內重構 API Key 管理、OS Vault 或完整 Provider 資產收斂",
        "未授權付費路由、Fast 自動 fallback、quota evasion",
        "降低 Sandbox/Approval 或以 Plugin 取代核心配置",
    ],
    "requirements": [{"id": i, "text": t} for i, t in requirements],
    "domain_terms": [{"term": t, "meaning": m} for t, m in domain_terms],
    "components": components,
    "contracts": [{"name": n, "rule": r} for n, r in contracts],
    "hosts": hosts,
    "dag": [
        {"task_id": tid, "depends_on": dep, "write_scope": scope, "expected": exp}
        for tid, dep, scope, exp in dag
    ],
    "acceptance_cases": [{"id": i, "expected": e} for i, e in acceptance],
}

out = ROOT / "report" / "ambp-sources.json"
out.write_text(json.dumps(sources, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"wrote {out}: turns={len(turns)} reqs={len(requirements)} ac={len(acceptance)} dag={len(dag)}")
trace_out = ROOT / "report" / "traceability.json"
trace_out.write_text(json.dumps({
    "schema_version": 1,
    "kind": "CMITPTraceabilityMatrix",
    "mission_id": sources["mission_id"],
    "revision": sources["revision"],
    "note": "Each requirement maps to one or more acceptance criteria, work orders, executable tests, and expected receipts. Mapping is design-level; no receipt exists until execution.",
    "counts": {"requirements": len(requirements), "acceptance": len(acceptance), "work_orders": len(dag)},
    "rows": traceability,
}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"wrote {trace_out}: rows={len(traceability)}")
