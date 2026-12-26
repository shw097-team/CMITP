from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict, deque
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
R4 = ROOT / "report" / "r4"
SRC = ROOT / "source"


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def write_json(path: Path, obj: object) -> None:
    write_text(path, json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def write_tsv(path: Path, headers: list[str], rows: list[list[object]]) -> None:
    def clean(v: object) -> str:
        return re.sub(r"\s+", " ", str(v if v is not None else "")).strip()

    lines = ["\t".join(headers)]
    lines.extend("\t".join(clean(x) for x in row) for row in rows)
    write_text(path, "\n".join(lines) + "\n")


def file_meta(path: Path) -> dict:
    data = path.read_bytes()
    return {
        "name": path.name,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def md_escape(v: object) -> str:
    return str(v).replace("|", "\\|").replace("\n", " ")


r3 = json.loads((ROOT / "report" / "ambp-sources.json").read_text(encoding="utf-8"))
r3_trace = json.loads((ROOT / "report" / "traceability.json").read_text(encoding="utf-8"))
r3_bundle = json.loads(
    (ROOT / "report" / "ambp-bundle" / "bundle.json").read_text(encoding="utf-8")
)
r3_bundle_digest = r3_bundle["bundle_digest"]


# ---------------------------------------------------------------------------
# Owner authority, turns, atoms and intent ledger
# ---------------------------------------------------------------------------

r4_owner_turns = [
    {
        "id": "OWNER-R4-01",
        "role": "explicit",
        "speaker": "Owner",
        "text": (
            "整合 R3 AMBP 研究與《CMITP v0.1.0_方案》《CMITP v0.1.0_討論》，"
            "依 OpenCode Go 官方 Responses 直連、Legacy Loopback 僅既有 baseline A／Owner 手動 fallback 的路線，"
            "對齊原始意圖、設計/升級原意、需求/痛點、目標、要求，完成 CMITP v0.1.0 完整可執行 AMBP 編寫並自檢修補。"
        ),
        "refs": ["user:2026-12-26-r4-ambp-authorization"],
    },
    {
        "id": "OWNER-R4-02",
        "role": "explicit",
        "speaker": "Owner",
        "text": (
            "先設置可用的 goal、PLAN、任務清單；AMBP 不可直接縮小施工範圍或切片，要求在施工 LOOP 內分施工階段，"
            "但最終必須是完整全量的版本被落地實作施工；使用多子代理並行協作、AES、AES-CKRS、"
            "AES-PA-ASES Blueprint Compiler 與完整對應工具鏈，採 JIT orchestration + HARNESS + LOOP + 動態 DAG，"
            "自動化編制升級→檢測/審查→研究→RCA→修補→回歸→驗收。"
        ),
        "refs": ["user:2026-12-26-r4-ambp-authorization"],
    },
    {
        "id": "OWNER-R4-03",
        "role": "explicit",
        "speaker": "Owner",
        "text": (
            "授權使用 Owner 的 OpenCode Go API key 對官方 Responses 直連路由做必要實測；"
            "要求原意保真、破壞性缺漏、來源反向、整合/升級回歸、飄移、需求覆蓋、全部工具/技術/選型/工作流/開源項目"
            "具名與防降級、落地可行性、單一 Owner、Native E2E 自主執行閉環、無人值守高自動化、內部衝突、阻斷、鏈路、"
            "治理過重等檢查與修補；須收到獨立審查通知且無問題才可結案。"
        ),
        "refs": ["user:2026-12-26-r4-ambp-authorization"],
    },
    {
        "id": "OWNER-R4-04",
        "role": "explicit",
        "speaker": "Owner",
        "text": (
            "授權使用本地 GitHub 憑證把執行過程內容、證據、產物與交付推上目標 repo；過程產物放在 CMITP_Workspace；"
            "預先授權把修補升級新版 AMBP 直接升格、授權、宣達為「主用 + 可執行施工」；"
            "要求最後產出完整可執行、可直接進入實作施工的新版定案 AMBP。"
        ),
        "refs": ["user:2026-12-26-r4-ambp-authorization"],
    },
]

r3_owner_turns = [
    t for t in r3.get("turns", []) if t.get("id") in {"OWNER-06", "OWNER-07", "OWNER-08"}
]

owner_anchors = [
    {
        "id": "OWNER-CONTEXT-01",
        "role": "OWNER_QUESTION_OR_CONTEXT",
        "text": "CODEX HARNESS 專為 OpenAI 模型所寫，使用 DeepSeek 是否有摩擦稅；是否已有成熟可重用的最佳協作接入調校或套件？",
        "refs": ["source/CMITP v0.1.0_討論.md:17-19", "source/CMITP v0.1.0_討論.md:26-28"],
    },
    {
        "id": "OWNER-CONTEXT-02",
        "role": "OWNER_CONTEXT",
        "text": "使用 OpenCode Go 而非 DeepSeek 原廠 API；現有鏈路已可接入 Codex，尚未做 DeepSeek 1214 × Codex 最佳協作工程調校。",
        "refs": ["source/CMITP v0.1.0_討論.md:1159-1162"],
    },
    {
        "id": "OWNER-CONTEXT-03",
        "role": "OWNER_EXPLICIT_DIRECTION",
        "text": "做成對 Codex 的薄契約包而非 AES 升級或修補，且 GPT Desktop 的 Codex 與 Hermes 連接的 Codex CLI 都要生效。",
        "refs": ["source/CMITP v0.1.0_討論.md:3747-3749"],
    },
    {
        "id": "OWNER-CONTEXT-04",
        "role": "OWNER_QUESTION_OR_LONG_TERM_INTENT",
        "text": "長期要能把本機 OpenCode Go 接入套件、設定、契約、路由與更換 API Key 的路由整合進產品；MVP-first 分批，但不能取消完整意圖。",
        "refs": ["source/CMITP v0.1.0_討論.md:4611", "source/CMITP v0.1.0_討論.md:5406-5409", "source/CMITP v0.1.0_討論.md:6100-6178"],
    },
    {
        "id": "OWNER-CONTEXT-05",
        "role": "OWNER_QUESTION_OR_RECOMMENDATION_CONTEXT",
        "text": "命名應避免 AI/Agent 誤解；MVP-first 為 AI 建議並須由 Owner 的 R4 明示授權鎖定，不得回寫成 Owner 原始逐字指示。",
        "refs": ["source/CMITP v0.1.0_討論.md:5406-5409", "source/CMITP v0.1.0_討論.md:5779-5813"],
    },
]

turns = [
    *r3_owner_turns,
    *r4_owner_turns,
    {
        "id": "AI-PROPOSAL-R3",
        "role": "inferred",
        "speaker": "assistant",
        "text": "R3 的 46 REQ／61 AC／24 WO 與 MVP-first 屬研究與 AI 提案；R4 保留其全部覆蓋並以 Owner R4 授權升級為可施工修訂。",
        "refs": ["report/ambp-sources.json", "AMBP/history/r3-ADMISSION.json"],
    },
    {
        "id": "CONFLICT-NAMING-R4",
        "role": "conflict",
        "speaker": "assistant",
        "conflict_id": "C-NAMING-R4",
        "supersedes": ["CONFLICT-NAMING"],
        "text": "維持正式候選名稱 CMITP；AES Tuned 僅為歷史 alias，取代以 AES Tuned 作正式名稱的提案。",
        "refs": ["source/CMITP v0.1.0_討論.md:6305-6308"],
    },
    {
        "id": "CONFLICT-SCOPE-R4",
        "role": "conflict",
        "speaker": "Owner-R4",
        "conflict_id": "C-SCOPE-R4",
        "supersedes": ["CONFLICT-SCOPE", "R3-NONGOAL-V01-KEY-ROTATION"],
        "text": "R4 將完整長期意圖納入 full-intent coverage ledger 與後續版本 gates；v0.1 可分期施工，但不得把長期意圖從追蹤消失，也不得宣稱未實作能力已完成。",
        "refs": ["user:2026-12-26-r4-ambp-authorization", "source/CMITP v0.1.0_討論.md:6100-6178"],
    },
    {
        "id": "CONFLICT-DIRECT-ROUTE-R4",
        "role": "conflict",
        "speaker": "Owner",
        "conflict_id": "C-DIRECT-ROUTE-R4",
        "supersedes": ["AI-PLAN-LEGACY-LOOPBACK-PRIMARY-BASELINE"],
        "text": "OpenCode Go 官方 Responses 直連為唯一正式路線；Legacy Loopback 僅既有 baseline A／Owner 手動 fallback，禁止自動 fallback。",
        "refs": ["user:2026-12-26-r4-ambp-authorization", "direct-revision/research-report.md:9-28"],
    },
    {
        "id": "CONFLICT-EXECUTION-HOLD-R4",
        "role": "conflict",
        "speaker": "Owner-R4",
        "conflict_id": "C-EXECUTION-HOLD-R4",
        "supersedes": ["R3-EXECUTION-HOLD", "R3-MISSING-OWNER-RATIFICATION"],
        "text": "Owner 本輪預先授權新版 AMBP 升格為主用＋可執行施工；R4 construction scope_state=OPEN，但產品仍非 RELEASED，至少一項產品 release gate 未過不得宣稱產品發布。",
        "refs": ["user:2026-12-26-r4-ambp-authorization"],
    },
]

intents = [
    ("I-01", "降低整合摩擦稅", "辨識並降低 Codex × DeepSeek × OpenCode Go 的協作摩擦，先重用官方與成熟方案，不重造輪子。", "source/CMITP v0.1.0_方案.md:19-32,61-81; source/CMITP v0.1.0_討論.md:71-106,2299-2333", "OWNER_QUESTION + OWNER_R4_DIRECTIVE", "O-01,O-02,O-03"),
    ("I-02", "正式直連路線", "OpenCode Go 官方 Responses 直連為唯一正式路線；Legacy Loopback 僅 baseline A／Owner 手動 fallback，禁止自動 fallback。", "source/CMITP v0.1.0_方案.md:631-647; direct-revision/research-report.md:9-28; user:2026-12-26-r4-ambp-authorization", "OWNER_EXPLICIT", "O-01,O-04"),
    ("I-03", "獨立薄契約包", "CMITP 是獨立 Native-first 薄管理包，Desktop 與 Hermes 都生效；不新增常駐 runtime/gateway/router/fork，不改 AES 核心。", "source/CMITP v0.1.0_方案.md:271-322,392-407; source/CMITP v0.1.0_討論.md:3747-3793,4290-4326", "OWNER_CONTEXT + R4_DIRECTIVE", "O-02,O-04"),
    ("I-04", "完整長期意圖", "長期整合本機 Go 接入、Provider/Model/Credential route、API Key 更換、OS Vault 與生命週期；MVP-first 只分期，不取消完整意圖。", "source/CMITP v0.1.0_方案.md:59,253-267,1414-1428; source/CMITP v0.1.0_討論.md:4635-4653,5018-5142,6100-6178", "OWNER_LONG_TERM_INTENT + R4_FULL_SCOPE_LEDGER", "O-02,O-07,O-08"),
    ("I-05", "身份與能力誠實", "正確識別 DeepSeek 1214 Standard 與實際 Model ID；只宣告 model∩provider∩harness∩policy 有證據的能力，未證能力保守。", "source/CMITP v0.1.0_方案.md:103-124,536-625; run/research-report.md:250-271", "OWNER_CONTEXT + OFFICIAL_DOCUMENT", "O-03,O-05"),
    ("I-06", "原生工具與長任務調校", "調校 reasoning、Apply Patch、Code Mode、parallel tools、Native Subagents、Context/Compaction/Resume；必須真 oracle，session 期間不切換 provider/model/effort 或注入系統指令。", "source/CMITP v0.1.0_方案.md:688-786; source/CMITP v0.1.0_討論.md:3019-3141", "OWNER_CONTEXT + R4_DIRECTIVE", "O-03,O-05"),
    ("I-07", "雙宿主各自讀回", "共用 canonical 工件，但 Desktop/Hermes 的 binary、version、user、CODEX_HOME、profile、override、env 與 native receipt 各自獨立。", "source/CMITP v0.1.0_方案.md:926-985; source/CMITP v0.1.0_討論.md:4003-4076,4371-4392", "OWNER_EXPLICIT", "O-04,O-05"),
    ("I-08", "憑證安全與可逆交易", "秘密不得進 config/repo/log/argv/backup/receipt；憑證注入只到必要 child process；缺 env/401/403/429 fail-closed；不降 sandbox/approval；交易式 install/rollback/LKG。", "source/CMITP v0.1.0_方案.md:872-922,989-1010; source/CMITP v0.1.0_討論.md:4867-5061", "OWNER_EXPLICIT + R4_DIRECTIVE", "O-02,O-06"),
    ("I-09", "真實增益與獨立保證", "以真實工程任務做配對 A/B，計入全部嘗試/失敗/重試/成本、品質非劣；由既有 AES Assurance 獨立驗收並採合取 Release Gate。", "source/CMITP v0.1.0_方案.md:1130-1295,1338-1372; source/CMITP v0.1.0_討論.md:3433-3467,6050-6096", "OWNER_EXPLICIT + R4_DIRECTIVE", "O-06,O-07"),
    ("I-10", "單一 Owner 自主施工", "單一 Owner/單一 canonical writer；在明確授權 envelope 內可無人值守多階段施工，routine 不逐步問 Owner；超範圍/秘密/安全/發布才回 Owner。", "user:2026-12-26-r4-ambp-authorization; source/CMITP v0.1.0_討論.md:766-774,2010-2095", "OWNER_R4_DIRECTIVE", "O-02,O-08"),
    ("I-11", "治理恰當且不降安全", "命名與介面清楚、單一產品身份；治理自動化、無重複人工蓋章，但安全/秘密/發布 fail-closed 邊界保留。", "source/CMITP v0.1.0_討論.md:5588-5758,6301-6350; user:2026-12-26-r4-ambp-authorization", "OWNER_CONTEXT + R4_DIRECTIVE", "O-01,O-08"),
    ("I-12", "證據可重播與公開回讀", "所有交付、證據、決策與回歸可由 manifest/digest/raw 重播；R3 歷史不可改，R4 additive，公開 repo fresh-clone readback。", "source/CMITP v0.1.0_方案.md:1299-1372; user:2026-12-26-r4-ambp-authorization", "OWNER_EXPLICIT + R4_DIRECTIVE", "O-07,O-08"),
]

outcomes = [
    ("O-01", "官方 direct 契約與 Legacy 邊界在 AMBP 中一致且可機械檢查", "I-01,I-02,I-11"),
    ("O-02", "CMITP thin pack 的 artifact/CLI/交易/rollback 可直接實作", "I-01,I-03,I-04,I-08,I-10"),
    ("O-03", "模型身份、Catalog 與 capability promotion 保守且可追溯", "I-01,I-05,I-06"),
    ("O-04", "Desktop/Hermes 各自 native binding 與 receipt 定義完整", "I-02,I-03,I-07"),
    ("O-05", "完整工具/長任務/壓縮/子代理/續接 oracle 可執行", "I-05,I-06,I-07"),
    ("O-06", "A/B 協定封存、可重播、品質非劣的增益驗收", "I-08,I-09"),
    ("O-07", "AES 獨立 Assurance、合取 Release Gate 與產品無過度宣稱", "I-04,I-09,I-12"),
    ("O-08", "自主 LOOP、全意圖覆蓋、published readback 可持續升級", "I-04,I-10,I-11,I-12"),
]


# ---------------------------------------------------------------------------
# Requirements (R3 retained verbatim + additive R4)
# ---------------------------------------------------------------------------

r4_requirements = [
    ("R4-REQ-01", "AMBP 必須是自足且可執行的主藍圖＋四 PACK＋acceptance/trace/tool/risk/oracle/autonomy ledgers；所有原意原子須有來源定位與 requirement/outcome 投影；任何延後項仍有版本、責任與退出條件，不得 SILENT_DROP。"),
    ("R4-REQ-02", "施工必須在單一 LOOP 內分階段前進；每個階段只准收斂實作順序，不得縮小最終交付；本次 AMBP 的最終全量義務是 CMITP v0.1.0 全部 columns/requirements，不得以施工切片為由少做；來源中的長期延展意圖只作非規範 future-intents 記錄，不新增產品版本或本次驗收要求。"),
    ("R4-REQ-03", "必須在版本地板 registry 鎖定 Codex、donor、provider、OS、PowerShell/Python/TOML/編碼與 schema 版本；不支援版本、schema、路徑或編碼不得生成可安裝工件，必須 fail-closed。"),
    ("R4-REQ-04", "所有來源與方案提到的工具/技術/選型/工作流/開源項目必須進入具名 Tool & Dependency Ledger，decision 與 closure_class 使用封閉枚舉；只有 closure_class=V01_PRODUCT_SCOPE 可進入 v0.1 必要安裝或 runtime closure；DONOR_REFERENCE/FUTURE_NOT_V01/EVIDENCE_ONLY/OBSERVE_ONLY/REJECTED_NO_DEPENDENCY 不得隱性成為依賴。"),
    ("R4-REQ-05", "能力資格必須由 model∩provider∩harness∩policy 的證據矩陣晉升；未證能力保持 false/null/observe；上游版本、schema 或 metadata 漂移必須觸發重新資格化並保留舊 LKG。"),
    ("R4-REQ-06", "可攜 Responses 路由不得假定 previous_response_id；若官方 Gateway 要求完整對話，必須重放完整 conversation（含實際 tool calls/results）且不得截斷；保持 session header 與穩定 prompt prefix，長任務中不切 provider/model/effort、不注入 mid-session system updates。"),
    ("R4-REQ-07", "Desktop 與 Hermes 必須各自建立完整 Host Binding：binary/path/hash、version、OS user、CODEX_HOME、profile/override、launch method、env 注入存在性、effective provider/model/base_url/catalog digest、native task receipt；不得互相代替。"),
    ("R4-REQ-08", "v0.1 認證模式只允許 env_key=OPENCODE_API_KEY（或經明確定義並驗證的等價安全引用），不得同時配置 auth command、experimental bearer token 或 requires_openai_auth；Console API 只讀 preflight，Console CLI/MCP 不得自動改寫 user config；缺 env 或 401/403/429 必須停手，禁止重試放大、quota evasion、付費替代與自動 fallback。"),
    ("R4-REQ-09", "必須以真實 oracle 驗證完整 tool-result loop、Apply Patch、Code Mode、同回合 parallel tools、Native Subagents parent→child、Compaction/Resume、錯誤/取消/超時與未知效果對帳；metadata、單次 HTTP emission 或 catalog boolean 不得升格。"),
    ("R4-REQ-10", "非 CMITP 管理欄位（既有 MCP、Skills/Plugins、computer_use、其他 provider/model、trusted projects、sessions、sandbox/approval、auth.json）必須以 baseline diff 原值保留；CMITP 自有 Profile/Catalog 不主動啟用、不宣告、不搬入 donor 的 Alpha Search、Node REPL、Computer/Browser Use、image 等 vendor/optional 能力，也不得改寫既有宿主已啟用的同名能力或放寬權限。"),
    ("R4-REQ-11", "install/upgrade/rollback 必須是無 secret 的遮罩交易：Inspect→Freeze→Plan→Stage→Validate→Quiesce→Apply→Readback→Qualify→Commit/Rollback；驗鎖、崩潰/中斷、外部修改、三方衝突、冪等、LKG 一鍵回復；不得建立含 secret 的原始檔備份。"),
    ("R4-REQ-12", "產品正式驗收必須由既有 AES Assurance 以 exact-set/raw/oracle 執行；Release Gate 係合取（全部必要 AC、無 OPEN HOLD、lock/receipt/digest 一致）；R4 construction OPEN 不得被呈現為產品 RELEASED。"),
    ("R4-REQ-13", "A/B 必須在執行前封存 protocol：固定任務/倉庫/commit/codex version/oracle/權限/資源，配對交錯，主要終點/樣本數/power 理由/品質非劣界線/預算/停止與排除規則；所有嘗試、失敗、重試、成本計入，禁止事後選題或改門檻。"),
    ("R4-REQ-14", "單一 Owner／單一 canonical writer；maker、reviewer、publisher、controller 職責分離，任何共享檔案不得有並行 writer；自動化不得自行改寫 Owner 意圖或跳過獨立審查。"),
    ("R4-REQ-15", "無人值守 LOOP 必須在機器可讀授權 envelope 內運作：固定授權範圍、路徑、路由、預算/重試上限、checkpoint、resume、stop/graceful abort、receipts；routine 步驟不得要求 Owner 逐步確認；secret/safety/release/scope-change 保留 Owner 決策。"),
    ("R4-REQ-16", "必須分離 Provider Route、Model Route、Credential Route 與 Engineering Route；v0.1 僅以 env_key binding 實作，API Key 熱更換與 OS 原生憑證存放（例如 Windows Credential Manager、PowerShell SecretManagement、DPAPI；禁止自建 Secret Vault/常駐 credential service）為後續版本；禁止多 Key 配額規避、未授權 provider 或自動替換。"),
    ("R4-REQ-17", "R4 必須 additive：保留 R3 原檔與 archive bytes，不覆寫歷史收據；新舊 manifests 各自可驗、active R4 可追溯；發布後 fresh public clone 可重播 audit/manifest/bundle 驗證。"),
    ("R4-REQ-18", "治理必須簡化但 fail-closed：每個義務一個機器可檢 gate，禁止同名重複人工關卡；自動化以內容 digest 快取只重驗受影響節點；治理成本不得阻止無人值守施工。"),
    ("R4-REQ-19", "所有效果/命令/檢查必須留下可重播 receipt：actor、phase、輸入/輸出 digest、時間、exit、工具版本、錯誤分類與 evidence locator；失敗→RCA→修補→同 oracle 回歸→關閉，UNKNOWN 先對帳再重試。"),
    ("R4-REQ-20", "來源中的長期延展意圖（Provider 接入收斂、Credential Binding/Rotation、OS-native credential store、更新/診斷/配置遷移、選配自然語言管理入口、選配 Codex Plugin/Skill、多模型 Profiles、跨工程自舉）必須以非規範 future-intents register 保留來源定位，不得誤植為本次 AMBP 或 CMITP v0.1.0 的版本號、不得提升為本次驗收 gate、也不得 SILENT_DROP。"),
    ("R4-REQ-21", "AMBP 必須定義可施工介面：產品根 CMITP/、config/、scripts/cmitp.ps1、state/receipts 路徑、命令 inspect|plan|install|doctor|rollback|launch、每命令必要參數、stdout/stderr、exit codes、JSON envelope/receipt schema 與 launcher 環境注入責任；以 acceptance/cli-interface.tsv 與 cli-json-envelope.schema.json 為單一契約。"),
    ("R4-REQ-22", "Credential boundary 必須覆盖 child/grandchild shell、工具、MCP 與 hooks：以 canary 驗證 OPENCODE_API_KEY 不被非必要子程序取得；若原生宿主無法隔離，必須採用已驗證的安全引用/隔離措施或明列 residual risk 並 HOLD，不得假裝安全。"),
    ("R4-REQ-23", "公開 repo 只能放 allowlisted 去識別化證據；raw host inventory（user/path/commandline/env metadata）保留私有本地或僅公開遮罩投影；push 前必做秘密與 PII scan，命中即阻擋。"),
    ("R4-REQ-24", "所有 byte manifests/serialization 必須具決定性（無漂移 timestamp，或只以 subject digest 綁定）；manifest verify 必檢缺檔、未列檔、重複、unsafe path、bytes/hash、跨 manifest 與 R3/archive 不可變性。"),
    ("R4-REQ-25", "閘門必須兩軸分離：CONSTRUCTION_OPEN 只由 AMBP 完整性/來源/工具鏈/可行性/授權證據決定；PRODUCT_RELEASE_READY 才由完整實作、Native E2E、A/B、AES Assurance 全數通過決定；不得以尚未實作的 post-build receipt 反向阻擋 AMBP 施工准入，也不得把 OPEN 當 RELEASED。"),
    ("R4-REQ-26", "核心能力必須先做隔離可行性 spike：Apply Patch/Code Mode/parallel/Subagent/Compaction/Resume/image 等在安裝 rollout 前逐項測試；未證前狀態為 UNVERIFIED_PENDING，Catalog 保守 observe/false/null；若 oracle 證實 CONFIRMED_UNSUPPORTED，必須 HOLD 並由 Owner 明確新 revision/waiver，不得以 observe/false 視為通過、不得留下無處理方式的永久 HOLD 或默默降級。"),
]

requirements = [
    {"id": r["id"], "text": r["text"]} for r in r3["requirements"]
] + [{"id": i, "text": t} for i, t in r4_requirements]

req_intent_map = {
    "REQ-001": "I-03,I-11", "REQ-002": "I-03,I-11", "REQ-003": "I-03,I-07",
    "REQ-004": "I-03,I-11", "REQ-005": "I-02", "REQ-006": "I-07",
    "REQ-007": "I-05", "REQ-008": "I-05", "REQ-009": "I-05,I-06",
    "REQ-010": "I-06", "REQ-011": "I-06", "REQ-012": "I-06",
    "REQ-013": "I-06", "REQ-014": "I-06", "REQ-015": "I-06",
    "REQ-016": "I-06", "REQ-017": "I-02,I-08", "REQ-018": "I-08,I-10",
    "REQ-019": "I-08,I-10", "REQ-020": "I-08,I-11", "REQ-021": "I-08,I-10",
    "REQ-022": "I-08,I-10", "REQ-023": "I-05,I-08", "REQ-024": "I-08,I-10",
    "REQ-025": "I-08", "REQ-026": "I-08", "REQ-027": "I-08,I-10",
    "REQ-028": "I-08", "REQ-029": "I-08,I-11", "REQ-030": "I-07,I-09",
    "REQ-031": "I-09,I-11", "REQ-032": "I-09", "REQ-033": "I-09,I-10",
    "REQ-034": "I-09,I-12", "REQ-035": "I-09,I-12", "D-REQ-01": "I-02,I-11",
    "D-REQ-02": "I-05", "D-REQ-03": "I-05", "D-REQ-04": "I-08",
    "D-REQ-05": "I-08", "D-REQ-06": "I-09", "D-REQ-07": "I-05",
    "D-REQ-08": "I-02,I-08", "D-REQ-09": "I-02,I-07", "D-REQ-10": "I-08",
    "D-REQ-11": "I-05,I-06",
    "R4-REQ-01": "I-01,I-04,I-11", "R4-REQ-02": "I-01,I-04,I-09",
    "R4-REQ-03": "I-05,I-11", "R4-REQ-04": "I-01,I-11",
    "R4-REQ-05": "I-05,I-06", "R4-REQ-06": "I-02,I-06,I-08",
    "R4-REQ-07": "I-07,I-09", "R4-REQ-08": "I-02,I-08",
    "R4-REQ-09": "I-06,I-09", "R4-REQ-10": "I-05,I-08",
    "R4-REQ-11": "I-08,I-09", "R4-REQ-12": "I-09,I-12",
    "R4-REQ-13": "I-09", "R4-REQ-14": "I-10,I-11",
    "R4-REQ-15": "I-10", "R4-REQ-16": "I-04,I-08",
    "R4-REQ-17": "I-04,I-12", "R4-REQ-18": "I-10,I-11",
    "R4-REQ-19": "I-09,I-10", "R4-REQ-20": "I-04,I-12",
    "R4-REQ-21": "I-03,I-10", "R4-REQ-22": "I-08,I-10",
    "R4-REQ-23": "I-08,I-12", "R4-REQ-24": "I-09,I-12",
    "R4-REQ-25": "I-09,I-11", "R4-REQ-26": "I-05,I-09",
}

req_stage_map = {}
for rid in [r["id"] for r in requirements]:
    if rid.startswith("R4-REQ-") or rid in {"D-REQ-01", "D-REQ-08", "D-REQ-09", "D-REQ-10"}:
        req_stage_map[rid] = "S0-S1"
    elif rid in {"REQ-005", "REQ-020", "REQ-022", "REQ-025", "REQ-026", "REQ-027", "REQ-028", "D-REQ-04", "D-REQ-05"}:
        req_stage_map[rid] = "S2"
    elif rid in {"REQ-009", "REQ-010", "REQ-011", "REQ-012", "REQ-013", "REQ-014", "REQ-015", "REQ-016", "REQ-024", "REQ-030", "REQ-031", "REQ-032", "D-REQ-02", "D-REQ-03", "D-REQ-06", "D-REQ-07", "D-REQ-11"}:
        req_stage_map[rid] = "S3-S5"
    elif rid in {"REQ-033", "REQ-034", "REQ-035"}:
        req_stage_map[rid] = "S6-S7"
    else:
        req_stage_map[rid] = "S1-S2"


# ---------------------------------------------------------------------------
# Acceptance, work orders, contracts, terms, hosts
# ---------------------------------------------------------------------------

r4_acceptance = [
    ("R4-AC-01", "意圖/需求/AC/WO/source map 100% trace；Owner question 與 AI recommendation 分級正確，無 AI 升格 Owner explicit；deferred full intent 無 SILENT_DROP。"),
    ("R4-AC-02", "完整可執行且自足的主藍圖存在：四 PACK、acceptance ledgers、tool ledger、oracle/receipt schema、autonomous loop 與 release gates 全具名；不以 post-build receipt 阻擋有效 AMBP 施工准入。"),
    ("R4-AC-03", "施工 LOOP 的 S0-S7 階段計畫、依賴與退出閘門存在且無循環；每階段只排序不縮小 CMITP v0.1.0 最終全量；來源長期延展意圖只在非規範 future-intents register 保留，無虛構版本、無 SILENT_DROP。"),
    ("R4-AC-04", "Tool & Dependency Ledger 覆蓋全部來源具名項目；decision 與 closure_class 封閉且可機械驗證；無未決策 executable/package/provider/service；非 V01_PRODUCT_SCOPE 項目不出現在必要 install/runtime closure；所有 evidence locator 指向存在檔案。"),
    ("R4-AC-05", "認證模式互斥與控制面負向測試：只允許 env_key；無 auth-command/bearer-token/requires_openai_auth 衝突；Console CLI/MCP 未被內部自動執行；缺 env/401/403/429 fail-closed 且無重試放大。"),
    ("R4-AC-06", "Optional/vendor 功能隔離與保留面 baseline diff：CMITP 自有 Profile/Catalog 不宣告/不主動啟用/不搬入 Alpha/Node REPL/Computer/Browser/image；既有宿主 computer_use、MCP、Skills/Plugins、其他 provider/model、sessions、sandbox/approval、auth 的原值與啟用狀態不被關閉或降低。"),
    ("R4-AC-07", "Version/platform floor 測試：版本 registry 明列 Codex、donor、provider、OS、PowerShell、Python、TOML、編碼與 schema 地板；不支援 Codex 版本、schema、路徑、Unicode/空白、LF/CRLF、缺依賴或編碼不保真時，在 stage/validate 前停手或完整補償。"),
    ("R4-AC-08", "Portable Responses 契約實測：偵測 previous_response_id 不支援；以完整 conversation input 重送 tool calls/results 後 completed；session header/穩定 prefix 保留，不截斷工具結果。"),
    ("R4-AC-09", "Capability promotion matrix：每項能力有狀態/證據/oracle；未證為 false/null/observe；metadata/boolean 不得單獨升級；drift 可降級/重資格化並保留 LKG。"),
    ("R4-AC-10", "Native tool oracle：Apply Patch 真實檔案 diff、Code Mode 實際工具、同回合多工具無遺漏、工具錯誤正確回傳；不得只檢 catalog/欄位。"),
    ("R4-AC-11", "Native session oracle：parent→child Subagent 真任務完成；Compaction 保留必要任務/安全約束；Resume 保留 provider/model/effort；cancel/timeout/錯誤與未知效果對帳完整。"),
    ("R4-AC-12", "Desktop/Hermes Host Binding schema 完整；每個宿主有獨立 native task receipt，含 binary path/hash/version、masked OS user、CODEX_HOME、profile/override、launch method、env presence 與 effective provider/model/base_url/catalog digest；不以一般 CLI 代替 Hermes。"),
    ("R4-AC-13", "Credential launcher 兩宿主實測：secret 不入 config/argv/log/receipt/repo；missing env/401/403 fail-closed；child/grandchild shell、MCP、hook canary 無未授權取得；若用等價安全引用必須具名並有證據。"),
    ("R4-AC-14", "Direct effective route 負向測試：resolved provider/model/base_url/wire/request trace 不含 /zen/go/v1、desktop_router 或 127.0.0.1:10102；未選用 Legacy 定義允許保留。"),
    ("R4-AC-15", "Legacy manual fallback 為顯式交易且非自動路由：Owner 手動啟用才驗 listener PID/path/hash/user/commandline/127.0.0.1 trust；與 direct rollback 分離，外部修改不被覆蓋。"),
    ("R4-AC-16", "Transaction lifecycle 破壞測試：檔鎖、stage/apply/readback 中斷、崩潰、外部編輯、三方衝突、重複 install 冪等、rollback/LKG 成功；不建立含 secret 備份。"),
    ("R4-AC-17", "產品介面可施工：CMITP/ artifact tree、config、scripts/cmitp.ps1、state/receipts 依 cli-interface.tsv 實作每個命令的 argv、stdout/stderr、JSON envelope、exit codes、receipt schema 與 launcher env 注入，並在隔離 CODEX_HOME 實跑。"),
    ("R4-AC-18", "Secret/PII 邊界：exact key/token 與 regex/sentinel 掃描 0 命中；raw host inventory 不公開發布；public evidence 經 allowlist 去識別化，命中即禁止 push。"),
    ("R4-AC-19", "A/B protocol 在 run 前封存：任務/commit/codex/oracle/權限/資源、配對交錯、主要終點、樣本/power、品質非劣界線、預算、停止/排除規則齊備；所有嘗試/失敗/重試/成本計入，禁止事後改 threshold。"),
    ("R4-AC-20", "Independent AES Assurance 實跑 receipt：exact set 與 oracle/subject tree digest 綁定，逐案 raw exit=0；無 receipt、skip、stale、foreign、self-signed 替代不得 PASS。"),
    ("R4-AC-21", "Release Gate 合取：全部必要產品 AC PASS、AES Assurance PASS、無 OPEN HOLD、lock/receipt/digest 一致、Owner 發布授權；任一未過只能 CANDIDATE/HOLD/REJECTED；R4 OPEN 不等於 RELEASED。"),
    ("R4-AC-22", "RACI/single-owner 實證：每階段唯一 canonical writer；maker/reviewer/publisher/controller 分離；共享路徑無並行寫入，角色與 receipts 可追溯。"),
    ("R4-AC-23", "無人值守 dry-run 必須至少涵蓋 S1→S5（含隔離 install/readback、Desktop/Hermes Native E2E 或明示 UNAVAILABLE/HOLD、付費呼叫邊界、故障/超時/取消注入、checkpoint/resume、rollback/LKG），連續階段 routine Owner intervention=0 且有完整 receipt；僅跑 S0-S2 不得 PASS；scope/secret/safety/release/預算外變更會回 Owner。"),
    ("R4-AC-24", "Future-intents register 保留來源中全部長期延展意圖並標 NON_NORMATIVE_FUTURE、source_ref、boundary；不得為其虛構 AMBP 版本或提升為 v0.1 驗收 gate；CMITP v0.1.0 不冒稱已實作、無自建 Secret Vault/常駐 service、無多 Key 配額規避。"),
    ("R4-AC-25", "Receipt/observability 完整：命令、工具版本、輸入/輸出 hash、時間、exit、actor、phase、error class、evidence locator；RCA 修補後以同 oracle 回歸且關閉。"),
    ("R4-AC-26", "Additive revision/publication：R3 bytes 與 archive 未改、R4 active、manifest 決定性且跨 manifest/archive 不可變檢查通過、fresh public clone readback 可重現。"),
    ("R4-AC-27", "Governance efficiency audit：每一義務都有單一機器 gate，無重複人工同名關卡；以內容 digest 快取且只重驗受影響節點；routine Owner gate 數=0（不含預先授權/產品發布保留權）。"),
    ("R4-AC-28", "Two-axis gate：CONSTRUCTION_OPEN 以 AMBP 完整性、來源/工具鏈/可行性/授權證據決定；PRODUCT_RELEASE_READY 以全部 post-build AC 決定；兩狀態不互相冒充。"),
    ("R4-AC-29", "隔離 capability spike 在 rollout 前涵蓋 core capabilities；未證項目為 UNVERIFIED_PENDING（observe/false/null）；oracle 證實不支援必須 HOLD 並取得 Owner waiver 新 revision；不得以 observe/false 假裝 PASS，不存在無處理的永久 HOLD/沉默降級。"),
    ("R4-AC-30", "所有 R4 findings/blockers dispositioned；fresh-context independent reviewer PASS 且無 OPEN blocking；來源/連結/Manifest/Secret 全部一致。"),
]

acceptance = [{"id": a["id"], "expected": a["expected"]} for a in r3["acceptance_cases"]] + [
    {"id": i, "expected": e} for i, e in r4_acceptance
]

r4_dag = [
    ("R4-WO-01", "WO-006,WO-011", "CMITP/scripts/cmitp.ps1; CMITP/config", "實作產品樹/CLI/狀態/回執契約：CMITP/、config/、scripts/cmitp.ps1、state/receipts、inspect/plan/install/doctor/rollback/launch、exit/JSON schema與 launcher。"),
    ("R4-WO-02", "WO-005,WO-008", "report/r4/acceptance/tools-technologies.tsv; CMITP/", "建立版本化 Tool & Dependency Ledger，實作負向依賴閉包檢查；拒用/延後第三方不得成必要依賴。"),
    ("R4-WO-03", "WO-002,WO-023,R4-WO-01,R4-WO-04", "CMITP/scripts; CMITP/tests", "實作認證模式互斥與受控 launcher：host 啟動 child env 注入 OPENCODE_API_KEY；Console 只讀；缺 env/401/403/429 fail-closed。"),
    ("R4-WO-04", "WO-002,WO-007,WO-023", "CMITP/config; CMITP/tests", "先在隔離 native Codex 驗測 portable Responses：偵測 previous_response_id 是否被使用/拒絕；只可用原生 config/flag 讓 Codex 重播完整 conversation，保留 session header/prefix 與工具結果；若必須自建 adapter/proxy 才能運作，立即 STOP/HOLD 並回 Owner，不實作 gateway。"),
    ("R4-WO-05", "WO-007,WO-008,WO-023,R4-WO-04,R4-WO-06", "CMITP/config; CMITP/tests", "建立 capability promotion matrix、drift 偵測與重新資格化；UNVERIFIED_PENDING 保持 false/null/observe；CONFIRMED_UNSUPPORTED 必須 HOLD/Owner 新 revision。"),
    ("R4-WO-06", "WO-008,WO-009,WO-023,R4-WO-03,R4-WO-04", "run/r4/native-spike", "在 install/rollout 前完成隔離宿主 capability feasibility spike：Apply Patch、Code Mode、parallel、Subagent、Compaction/Resume、errors/cancel/image；不支援留 observe/waiver。"),
    ("R4-WO-07", "WO-008,WO-009,WO-023,R4-WO-03,R4-WO-04,R4-WO-06", "CMITP/tests/qualification", "在 install/rollout 前建 native tool-loop oracle harness：同回合多工具、tool-result 回送、Apply Patch diff、Code Mode、錯誤/取消/超時。"),
    ("R4-WO-08", "WO-001,WO-012,WO-024,R4-WO-03", "report/r4/evidence/host-binding", "實作 Desktop/Hermes Host Binding schema、per-host inventory 與 native receipt；各自 binary path/hash/version、masked user、CODEX_HOME、profile/override、launch method、env presence 與 effective config。Hermes install-state lock 權限不足時記錄 Owner/install-owner remediation gate 並 fail-closed，不捏造 receipt。"),
    ("R4-WO-09", "WO-003,WO-012,R4-WO-02", "CMITP/config; CMITP/tests", "實作 optional/vendor feature quarantine 與 preserved-surface baseline diff；MCP、Skills/Plugins、其他 provider/model、sessions、sandbox/approval、auth 保留。"),
    ("R4-WO-10", "WO-013,WO-020,R4-WO-03,R4-WO-09", "CMITP/state; CMITP/tests", "以獨立薄 controller（非常駐、與宿主內 Agent 行程分離）執行檔鎖、quiesce/重啟、中斷、崩潰、外部修改、三方衝突、冪等、rollback/LKG、無 secret 備份演練。"),
    ("R4-WO-11", "WO-011,R4-WO-03,R4-WO-08", "CMITP/scripts; report/r4/evidence", "執行 child/grandchild/MCP/hook credential canary 與 public privacy projector/PII-secret scan；命中即停手/禁止 push。"),
    ("R4-WO-12", "WO-004,R4-WO-07,R4-WO-08,R4-WO-11", "run/r4/ab", "封存 A/B protocol、Legacy baseline A listener-trust/auth 邊界與 per-arm 隔離 CODEX_HOME/session/cache trial harness：固定控制、交錯、全嘗試/失敗/重試/成本、品質非劣與不可事後改門檻。"),
    ("R4-WO-13", "WO-010,WO-021,R4-WO-02,R4-WO-10,R4-WO-12", "report/r4/verification", "整合 AES Assurance exact-set、決定性 manifest/cross-verifier、archive/R3 immutability 與 release gate receipts。"),
    ("R4-WO-14", "WO-011,R4-WO-01", "run/r4/autonomy", "在 install/rollout 前完成最小無人值守 LOOP skeleton：驗證 construction-lease、checkpoint/resume/stop/graceful abort/retry 與 receipt；之後用同一 LOOP 執行 S1→S5 dry-run，不以 S0-S2 充當。"),
    ("R4-WO-15", "R4-WO-02,R4-WO-03", "report/r4/acceptance/future-intents.tsv", "建立非規範 future-intents register，保留來源長期延展意圖與定位（Provider 收斂、Credential Binding/Rotation、OS-native store、更新/診斷/遷移、選配自然語言入口/Plugin-Skill、多模型 Profiles、自舉）；不虛構版本、不提升為 v0.1 驗收 gate、不冒稱實作。"),
    ("R4-WO-16", "WO-011,R4-WO-02,R4-WO-14", "report/r4/audits/governance-efficiency.md", "執行治理效率審查：每義務一機器 gate、digest 快取/局部重驗、移除重複人工關卡；保留秘密/安全/發布 fail-closed。"),
    ("R4-WO-17", "WO-006,WO-023,R4-WO-04", "CMITP/config; CMITP/tests", "建立版本/platform floor registry 與不支援版本/schema/路徑/編碼 fail-closed 測試矩陣。"),
    ("R4-WO-18", "WO-022,R4-WO-13,R4-WO-14,R4-WO-16", "report/r4/verification; GitHub", "發布與 fresh public clone readback：active R4、R3/archive 不可變、manifest/audit/bundle 全重驗、無秘密/PII。"),
]

r3_dag_rows = []
for d in r3["dag"]:
    row = {"task_id": d["task_id"], "depends_on": d["depends_on"], "write_scope": d["write_scope"], "expected": d["expected"]}
    if row["task_id"] == "WO-004":
        row["depends_on"] = "WO-003,R4-WO-04"
        row["expected"] = "在 R4-WO-04 通過後執行調校前真實工程基線與可得用量/耗時作為 A/B 的 A；Legacy baseline 的 listener trust preflight 必須先通過或隔離在已驗證 listener/auth 邊界，否則停止 A/B。"
    elif row["task_id"] == "WO-012":
        row["depends_on"] = "WO-011,R4-WO-06,R4-WO-07,R4-WO-14"
        row["expected"] = "在 capability spike、native tool-loop oracle 與最小 LOOP skeleton 通過後實作 direct install；以不含 secret 的遮罩 diff/journal 新增 managed provider/profile/root switch，保留 Legacy blocks，衝突停手。"
    elif row["task_id"] == "WO-014":
        row["depends_on"] = "WO-013,WO-024,R4-WO-05"
    elif row["task_id"] == "WO-015":
        row["depends_on"] = "WO-014,R4-WO-07"
    elif row["task_id"] == "WO-017":
        row["depends_on"] = "WO-015,R4-WO-08"
    elif row["task_id"] == "WO-019":
        row["depends_on"] = "WO-004,WO-018,R4-WO-12"
    r3_dag_rows.append(row)

dag = r3_dag_rows + [
    {"task_id": t, "depends_on": dep, "write_scope": scope, "expected": exp}
    for t, dep, scope, exp in r4_dag
]

r4_contracts = [
    ("C-FULL-SCOPE-CONSTRUCTION", "R4 AMBP 是 CMITP v0.1.0 的施工母約：S0-S6 只排序實作；v0.1 全量必須落地；來源長期延展意圖只在非規範 future-intents register 保存，不虛構版本、不作為本次驗收 gate、不得 SILENT_DROP。"),
    ("C-INTENT-CLASSIFICATION", "Owner explicit / Owner question-context / AI recommendation / conflict / decision 分離；AI 建議不得冒充 Owner 原文；R4 Owner 授權取代 R3 execution HOLD。"),
    ("C-TOOL-LEDGER", "所有具名工具/技術/選型/工作流/開源項目都須有封閉 decision、closure_class、status/source/qualification；只有 closure_class=V01_PRODUCT_SCOPE 進入 v0.1 必要 install/runtime closure，其他類別不得隱性成為產品依賴。"),
    ("C-AUTH-EXCLUSIVITY", "v0.1 僅 env_key=OPENCODE_API_KEY；auth command/bearer token/requires_openai_auth 互斥；Console API 只讀、CLI/MCP 不自動改 config；401/403/429 fail-closed。"),
    ("C-CAPABILITY-PROMOTION", "capability 狀態 = 模型∩供應商∩Harness∩安全政策之證據交集；promotion 需真 oracle；drift 自動 demote/re-qualify，保留 LKG。"),
    ("C-PORTABLE-RESPONSES", "官方 Go Responses portable routing 若拒 previous_response_id，呼叫方必須帶完整 conversation（含 tool calls/results）；保留 x-opencode-session、穩定 prefix，不切 provider/model/effort。"),
    ("C-HOST-BINDING", "Desktop/Hermes 各自讀回 binary/hash/version/user/CODEX_HOME/profile/override/env/effective provider-model-base_url-catalog；共享 canonical digest、不得共享未驗 receipt。"),
    ("C-UNATTENDED-LOOP", "以 construction-lease.json 機器可讀 envelope 為邊界，routine 零 Owner 介入；固定 allowed paths/route/budget/retry/timeout；checkpoint/resume/stop/retry 有界；secret/safety/scope/release/預算外決策保留 Owner。"),
    ("C-RACI-SINGLE-OWNER", "單一 Owner 與單一 canonical writer；maker/reviewer/publisher/controller 分離；controller 只寫 loop state/receipt、不改 artifact 內容；禁止並行 writer 改同一共享檔。"),
    ("C-GOVERNANCE-EFFICIENCY", "每項義務一個機器 gate；禁止重複人工關卡；以 digest 快取只重跑受影響節點；自動化不得移除安全/秘密/發布 fail-closed。"),
    ("C-RCA-REGRESSION", "失敗必留 raw；RCA→修補→同 oracle 回歸→關閉；UNKNOWN 先 reconcile；不得以新 PASS 掩蓋未解 finding。"),
    ("C-FUTURE-INTENTS", "來源長期延展意圖（OS-native credential store：Windows Credential Manager / PowerShell SecretManagement / DPAPI；自然語言入口/Plugin-Skill/多模型 Profiles/接入收斂）只可標 NON_NORMATIVE_FUTURE 並保留來源；本次不新增產品版本或驗收 gate；不自建 Secret Vault/常駐 service；禁止多 Key 配額規避或自動供應替換。"),
    ("C-CREDENTIAL-SOURCE", "v0.1 受控 launcher 從 Owner 指定憑證來源在記憶體取得金鑰，只注入必要 child process 的 OPENCODE_API_KEY；不在 config、argv、log、receipt、backup 或 repo 落盤；Console 只讀；缺 env 或 401/403/429 即 fail-closed。"),
    ("C-CLI-INTERFACE", "產品命令 inspect|plan|install|doctor|rollback|launch 的 argv/stdout/stderr/exit code/JSON envelope/receipt schema 以 acceptance/cli-interface.tsv 與 acceptance/cli-json-envelope.schema.json 為單一契約。"),
    ("C-CONTROLLER-QUIESCE", "config 變更由獨立、非常駐的薄 controller 取檔鎖、確認目標宿主 quiesce、交易式寫入、啟動／重啟目標宿主、讀回、釋放鎖；controller 不在被修改的同一個 Codex/Hermes 推理行程內執行。"),
    ("C-EXPERIMENT-ISOLATION", "A/B 每臂使用獨立 CODEX_HOME／session／cache 或可驗隔離方法，Legacy baseline A 的 listener PID/path/hash/user/commandline/127.0.0.1 trust 與 auth 邊界先通過；不得在共享 session 污染後聲稱因果增益。"),
    ("C-RECEIPT-V2", "Receipt 須綁定 subject_ref、candidate_sha256、run_id、phase/stage、actor/producer、environment_ref、tool_version、oracle_id、test_id、input/output digest、observed_at、exit_code、result 與可解析 raw_evidence；非 NOT_RUN 不得 UNAVAILABLE；UNKNOWN 先 reconcile。"),
    ("C-PROVIDER-DISPLAY-NAME", "Direct managed provider id=opencode-go 顯示名為 OpenCode Go Official Direct，以區分既有 Legacy underscore opencode_go；effective route 解析仍以 provider id/base_url/wire_api/env_key 為準。"),
]

contracts = r3["contracts"] + [{"name": n, "rule": r} for n, r in r4_contracts]

extra_terms = [
    ("完整可執行 AMBP", "本 R4 操作化為：自足 MASTER-BLUEPRINT + 四 PACK + intents/requirements/acceptance/work-orders/trace/tools/risks/oracles/autonomy ledgers + 來源反查、破壞測試、fresh-context 獨立審查與可重播證據。"),
    ("CONSTRUCTION_OPEN", "AMBP 施工准入狀態：藍圖、DAG、工具鏈、可行性、來源、授權 envelope 與必要開放契約齊備，允許在授權範圍內開始施工；非產品發布。"),
    ("PRODUCT_RELEASE_READY", "產品發布狀態：全部必要實作、Native E2E、A/B、獨立 Assurance、Owner 發布授權全通過；未達前不得 RELEASED。"),
    ("Capability Promotion", "能力只有由未證→候選→合格，且綁定 model/provider/harness/version/policy/evidence；drift 可將狀態降回候選/observe。"),
    ("Source Reverse Audit", "由 requirement/AC/交付物反查 Owner 原文、R3 證據、官方 raw/metadata 與 receipt；缺定位即 fail-closed。"),
    ("Authorization Envelope", "可機器讀取的授權範圍/路徑/路由/預算/重試/停止條件；routine 可在 envelope 內自主，超出即回 Owner。"),
]
domain_terms = r3["domain_terms"] + [{"term": t, "meaning": m} for t, m in extra_terms]

hosts = [
    {
        "host": "GPT Desktop 本機 Codex",
        "role": "正式施工宿主；共用 canonical 工件但需獨立 native task receipt",
        "state": "STATIC_INVENTORY_RECORDED: npm CLI 0.180.0 + Store app codex.exe 0.180.0-alpha.5.1; root currently Legacy desktop_router; native E2E NOT_RUN",
    },
    {
        "host": "Hermes 連接的 Codex CLI",
        "role": "正式施工宿主；主 Agent provider 不在治理內",
        "state": "UNAVAILABLE_VERSION_PROBE_INSTALL_LOCK; binding/profile/override/env/native receipt NOT_RUN; 不得以一般 CLI 代替",
    },
]


# ---------------------------------------------------------------------------
# Traceability: retain R3 rows, add R4 rows, and cover all new ACs/WOs
# ---------------------------------------------------------------------------

r3_trace_by_req = {row["req"]: row for row in r3_trace["rows"]}


def new_trace(rid: str, acs: list[str], wos: list[str], tests: str, receipts: list[str]) -> dict:
    return {"req": rid, "acceptance": acs, "work_orders": wos, "tests": tests, "receipts": receipts}


r4_trace_rows = [
    new_trace("R4-REQ-01", ["R4-AC-01", "R4-AC-02", "R4-AC-30"], ["R4-WO-14", "R4-WO-18"], "intent/source/traceability audit + independent review", ["r4-intent-audit.json", "r4-independent-review.json"]),
    new_trace("R4-REQ-02", ["R4-AC-03", "R4-AC-28"], ["R4-WO-06", "R4-WO-14", "R4-WO-15"], "staged loop ledger + full v0.1 scope coverage + two-axis gate audit", ["r4-loop-state.json", "r4-scope-gate.json", "future-intents.tsv"]),
    new_trace("R4-REQ-03", ["R4-AC-07"], ["R4-WO-17"], "version/platform floor fail-closed matrix", ["version-platform-floor.json"]),
    new_trace("R4-REQ-04", ["R4-AC-04"], ["R4-WO-02"], "tool ledger completeness + dependency negative closure", ["tool-ledger-audit.json"]),
    new_trace("R4-REQ-05", ["R4-AC-09"], ["R4-WO-05"], "capability promotion matrix + drift demotion oracle", ["capability-promotion.json"]),
    new_trace("R4-REQ-06", ["R4-AC-08"], ["R4-WO-04", "R4-WO-06"], "native Codex portable Responses full-conversation/session-stability probe; fail-to-Owner if proxy required", ["portable-responses-receipt.json", "capability-spike.json"]),
    new_trace("R4-REQ-07", ["R4-AC-12"], ["R4-WO-08"], "per-host binding schema and independent native receipts", ["desktop-binding.json", "hermes-binding.json"]),
    new_trace("R4-REQ-08", ["R4-AC-05", "R4-AC-13"], ["R4-WO-03", "R4-WO-11"], "auth-mode exclusivity + credential launcher negative tests", ["auth-exclusivity.json", "credential-launcher.json"]),
    new_trace("R4-REQ-09", ["R4-AC-10", "R4-AC-11"], ["R4-WO-07"], "full tool-result loop, Apply Patch, Code Mode, parallel, Subagent, Compaction/Resume oracles", ["native-tool-loop.json", "native-session.json"]),
    new_trace("R4-REQ-10", ["R4-AC-06"], ["R4-WO-09"], "optional-feature quarantine + preserved-surface baseline diff", ["preserved-surface-diff.json", "optional-quarantine.json"]),
    new_trace("R4-REQ-11", ["R4-AC-16"], ["R4-WO-10"], "transaction lock/crash/conflict/idempotence/rollback/LKG drills", ["transaction-drills.json", "rollback-receipt.json"]),
    new_trace("R4-REQ-12", ["R4-AC-20", "R4-AC-21", "R4-AC-30"], ["R4-WO-13"], "AES Assurance exact-set receipt + conjunctive release gate", ["aes-assurance-receipt.json", "release-gate.json"]),
    new_trace("R4-REQ-13", ["R4-AC-19"], ["R4-WO-12"], "sealed A/B protocol + all-attempt paired raw analysis", ["ab-protocol.json", "ab-gain-report.json"]),
    new_trace("R4-REQ-14", ["R4-AC-22"], ["R4-WO-14"], "RACI/single-writer/role-separation audit", ["raci-audit.json"]),
    new_trace("R4-REQ-15", ["R4-AC-23"], ["R4-WO-14"], "unattended loop dry-run with checkpoints/resume/stop/retry", ["autonomy-dry-run.json"]),
    new_trace("R4-REQ-16", ["R4-AC-05", "AC-036", "R4-AC-24"], ["R4-WO-03", "R4-WO-11", "R4-WO-15"], "route separation + credential source + non-normative future intent preservation", ["auth-exclusivity.json", "credential-launcher.json", "future-intents.tsv"]),
    new_trace("R4-REQ-17", ["R4-AC-26", "R4-AC-18"], ["R4-WO-18", "R4-WO-11"], "additive revision preserving R3/archive + fresh public clone readback", ["predecessor-integrity.json", "fresh-clone-readback.json"]),
    new_trace("R4-REQ-18", ["R4-AC-27"], ["R4-WO-16"], "governance efficiency, digest cache, partial re-verification and duplicate-manual-gate audit", ["governance-efficiency-audit.json"]),
    new_trace("R4-REQ-19", ["R4-AC-25"], ["R4-WO-13"], "receipt schema, observability and RCA regression audit", ["receipt-schema-audit.json", "rca-ledger.json"]),
    new_trace("R4-REQ-20", ["R4-AC-24"], ["R4-WO-15"], "non-normative future-intent register provenance audit", ["future-intents.tsv"]),
    new_trace("R4-REQ-21", ["R4-AC-17"], ["R4-WO-01"], "product artifact tree + CLI/flags/exit/state/receipt/launcher contract test", ["interface-contract.json"]),
    new_trace("R4-REQ-22", ["R4-AC-13", "R4-AC-18"], ["R4-WO-11"], "child/grandchild/MCP/hook credential canary and redaction audit", ["credential-canary.json", "secret-scan.json"]),
    new_trace("R4-REQ-23", ["R4-AC-18"], ["R4-WO-11"], "public allowlist projector and PII/secret pre-push scan", ["privacy-projection.json", "secret-scan.json"]),
    new_trace("R4-REQ-24", ["R4-AC-26"], ["R4-WO-13"], "deterministic manifest and cross-manifest/predecessor integrity verifier", ["manifest-integrity.json"]),
    new_trace("R4-REQ-25", ["R4-AC-21", "R4-AC-28"], ["R4-WO-13", "R4-WO-14"], "two-axis construction-open vs product-release gate oracle", ["two-axis-gate.json"]),
    new_trace("R4-REQ-26", ["R4-AC-29"], ["R4-WO-06"], "pre-rollout isolated capability feasibility spikes", ["capability-spike.json"]),
]

trace_rows: list[dict] = []
for rid in [r["id"] for r in requirements]:
    row = r3_trace_by_req.get(rid)
    if row is None:
        row = next(x for x in r4_trace_rows if x["req"] == rid)
    else:
        row = json.loads(json.dumps(row))
        if rid == "D-REQ-01":
            row["acceptance"].extend(["R4-AC-14", "R4-AC-15"])
            row["work_orders"].extend(["R4-WO-08", "R4-WO-17"])
            row["receipts"].extend(["r4-host-route-gate.json"])
        if rid == "D-REQ-08":
            row["acceptance"].extend(["R4-AC-14", "R4-AC-15"])
            row["work_orders"].extend(["R4-WO-10"])
            row["receipts"].extend(["legacy-trust-receipt.json"])
        if rid == "D-REQ-09":
            row["acceptance"].extend(["R4-AC-12", "R4-AC-14"])
            row["work_orders"].extend(["R4-WO-08"])
            row["receipts"].extend(["r4-host-binding.json"])
        if rid == "D-REQ-10":
            row["acceptance"].extend(["R4-AC-13"])
            row["work_orders"].extend(["R4-WO-03", "R4-WO-11"])
            row["receipts"].extend(["credential-launcher.json"])
    trace_rows.append(row)

oracles = [
    ("ORACLE-R3-STATIC-IDENTITY", "IMPLEMENTATION_QUALIFICATION", "product identity/version/no-AES-dependency static audit", "python -B scripts/validate_r4_ledgers.py", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R3-DIRECT-CONFIG", "IMPLEMENTATION_QUALIFICATION", "direct provider/profile/catalog schema and config isolation", "future isolated CODEX_HOME config oracle (WO-006/WO-008/WO-009)", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R3-CAPABILITY-MATRIX", "IMPLEMENTATION_QUALIFICATION", "capability matrix with model∩provider∩harness∩policy evidence", "future native oracle per WO-007/WO-014/WO-015", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R3-CONFIG-SECURITY", "IMPLEMENTATION_QUALIFICATION", "configuration transaction, preservation, secret boundary and auth exclusivity", "future isolated transaction/security oracle per WO-010/WO-011/WO-012/WO-013", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R3-HOST-E2E", "IMPLEMENTATION_QUALIFICATION", "Desktop/Hermes native task and independent receipts", "future native task oracle per WO-015/WO-016/WO-017", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R3-LIFECYCLE-ASSURANCE", "RELEASE_GATE", "rollback/LKG/A-B/assurance and release gate", "future FDE/AES/CKRS assurance oracle per WO-019/WO-020/WO-021/WO-022", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R4-DIRECT-ROUTE", "IMPLEMENTATION_QUALIFICATION", "official Go direct route and Legacy negative boundary", "report/r4/evidence/direct-route-r4.json", 0, "CMITPReceiptV2", "OBSERVED_HTTP_ONLY"),
    ("ORACLE-R4-MODEL-IDENTITY", "IMPLEMENTATION_QUALIFICATION", "model identity/canonical alias and Fast/Free rejection", "direct-revision/evidence/official-go-evidence.json; report/r4/evidence/direct-route-r4.json", 0, "CMITPReceiptV2", "OBSERVED_HTTP_ONLY"),
    ("ORACLE-R4-TRANSACTION", "IMPLEMENTATION_QUALIFICATION", "transaction lock/quiesce/diff/rollback/LKG preservation", "future isolated transaction oracle per R4-WO-10", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R4-AB", "IMPLEMENTATION_QUALIFICATION", "sealed paired interleaved A/B with all attempts and per-arm isolation", "future sealed A/B oracle per R4-WO-12", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R4-CAPABILITY", "IMPLEMENTATION_QUALIFICATION", "capability qualification/demotion matrix", "future native oracle per R4-WO-05", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R4-PORTABLE-RESPONSES", "IMPLEMENTATION_QUALIFICATION", "native Codex portable Responses previous_response_id/complete-conversation oracle", "future isolated native Codex probe per R4-WO-04; no adapter/proxy allowed", 0, "CMITPReceiptV2", "HTTP_PROBE_ONLY_NATIVE_NOT_RUN"),
    ("ORACLE-R4-HOST-BINDING", "IMPLEMENTATION_QUALIFICATION", "Desktop/Hermes independent host binding receipt", "future per-host oracle per R4-WO-08", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R4-AUTH-EXCLUSIVITY", "IMPLEMENTATION_QUALIFICATION", "auth mode exclusivity and launcher negative tests", "future credential/launcher oracle per R4-WO-03/R4-WO-11", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R4-NATIVE-TOOLS", "IMPLEMENTATION_QUALIFICATION", "native tool/session loop oracle with real diff/tool trace", "future native tool/session oracle per R4-WO-06/R4-WO-07", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R4-PRESERVED-SURFACE", "IMPLEMENTATION_QUALIFICATION", "non-managed surface baseline diff and optional feature quarantine", "future isolated install diff oracle per R4-WO-09", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R4-ASSURANCE", "RELEASE_GATE", "local AES/FDE/CKRS exact-set and formal release gate boundary", "python -B scripts/validate_r4_ledgers.py; manifest verify; report-audit", 0, "CMITPReceiptV2", "LOCAL_STRUCTURAL_ONLY"),
    ("ORACLE-R4-RACI", "CONSTRUCTION_OPEN_AUDIT", "single-writer/controller/maker/reviewer/publisher separation", "report/r4/audits/01-original-intent-fidelity.md; report/r4/evidence/self-audit.json", 0, "CMITPPreOpenAuditV1", "PASS"),
    ("ORACLE-R4-AUTONOMY", "IMPLEMENTATION_QUALIFICATION", "lease-bound unattended loop with checkpoints/fault injection", "future S1-S5 loop dry-run per R4-WO-14 and construction-lease.json", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R4-ROUTE-CREDENTIAL", "CONSTRUCTION_OPEN_AUDIT", "route separation and credential-source policy", "report/r4/audits/04-drift-coverage.md; report/r4/construction-lease.json", 0, "CMITPPreOpenAuditV1", "PASS"),
    ("ORACLE-R4-REGRESSION", "CONSTRUCTION_OPEN_AUDIT", "R3 immutability and R4 additive regression", "python -B scripts/validate_r4_ledgers.py; CKRS manifest-verify", 0, "CMITPPreOpenAuditV1", "PASS"),
    ("ORACLE-R4-GOVERNANCE", "CONSTRUCTION_OPEN_AUDIT", "one machine gate per obligation and no duplicate manual gate", "report/r4/audits/governance-efficiency.md", 0, "CMITPPreOpenAuditV1", "PASS"),
    ("ORACLE-R4-RECEIPT", "CONSTRUCTION_OPEN_AUDIT", "receipt schema v2 and evidence trace audit", "report/r4/audits/07-integration-regression.md; report/r4/acceptance/receipt-contract.tsv", 0, "CMITPPreOpenAuditV1", "PASS"),
    ("ORACLE-R4-FUTURE-INTENTS", "CONSTRUCTION_OPEN_AUDIT", "non-normative future intent register provenance/anti-version-invention", "report/r4/audits/05-feasibility-automation.md; report/r4/acceptance/future-intents.tsv", 0, "CMITPPreOpenAuditV1", "PASS"),
    ("ORACLE-R4-CLI-INTERFACE", "IMPLEMENTATION_QUALIFICATION", "CMITP CLI argv/stdout/stderr/exit/JSON envelope interface", "future isolated CLI oracle per R4-WO-01 and acceptance/cli-interface.tsv", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R4-SECRET-BOUNDARY", "IMPLEMENTATION_QUALIFICATION", "secret/PII boundary and canary scan", "report/r4/audits/04-drift-coverage.md; future canary per R4-WO-11", 0, "CMITPReceiptV2", "PREOPEN_SCAN_ONLY"),
    ("ORACLE-R4-PUBLIC-EVIDENCE", "CONSTRUCTION_OPEN_AUDIT", "public evidence allowlist/redaction and no PII/secret", "report/r4/audits/04-drift-coverage.md", 0, "CMITPPreOpenAuditV1", "PASS"),
    ("ORACLE-R4-MANIFEST", "CONSTRUCTION_OPEN_AUDIT", "deterministic manifests, missing/extra/hash/bytes/unsafe-path/duplicate and predecessor checks", "CKRS manifest-verify + scripts/build_release_manifest.py verify", 0, "CMITPPreOpenAuditV1", "PASS"),
    ("ORACLE-R4-TWO-AXIS", "CONSTRUCTION_OPEN_AUDIT", "two-axis construction-open vs product-release gate boundary", "report/r4/audits/06-conflicts-blockers.md; report/r4/evidence/self-audit.json", 0, "CMITPPreOpenAuditV1", "PASS"),
    ("ORACLE-R4-CAPABILITY-SPIKE", "IMPLEMENTATION_QUALIFICATION", "pre-rollout isolated capability feasibility spike", "future isolated spike per R4-WO-06", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
    ("ORACLE-R4-PREOPEN-INTENT", "CONSTRUCTION_OPEN_AUDIT", "intent/source/reverse coverage audit", "report/r4/audits/01-original-intent-fidelity.md", 0, "CMITPPreOpenAuditV1", "PASS"),
    ("ORACLE-R4-PREOPEN-LOOP", "CONSTRUCTION_OPEN_AUDIT", "DAG/stage/full-v0.1-loop admissibility audit", "report/r4/audits/05-feasibility-automation.md", 0, "CMITPPreOpenAuditV1", "PASS"),
    ("ORACLE-R4-TOOL-CLOSURE", "CONSTRUCTION_OPEN_AUDIT", "named tool coverage and negative dependency closure audit", "report/r4/audits/04-drift-coverage.md", 0, "CMITPPreOpenAuditV1", "PASS"),
    ("ORACLE-R4-VERSION-FLOOR", "IMPLEMENTATION_QUALIFICATION", "version/platform floor registry and fail-closed matrix", "future version-floor test oracle per R4-WO-17", 0, "CMITPReceiptV2", "PLANNED_NOT_RUN"),
]
oracle_by_id = {x[0]: x for x in oracles}

oracle_map = {
    "D-REQ-01": "ORACLE-R4-DIRECT-ROUTE", "D-REQ-08": "ORACLE-R4-DIRECT-ROUTE",
    "D-REQ-09": "ORACLE-R4-DIRECT-ROUTE", "D-REQ-10": "ORACLE-R4-DIRECT-ROUTE",
    "D-REQ-02": "ORACLE-R4-MODEL-IDENTITY", "D-REQ-03": "ORACLE-R4-MODEL-IDENTITY",
    "D-REQ-07": "ORACLE-R4-MODEL-IDENTITY", "D-REQ-11": "ORACLE-R4-MODEL-IDENTITY",
    "D-REQ-04": "ORACLE-R4-TRANSACTION", "D-REQ-05": "ORACLE-R4-TRANSACTION",
    "D-REQ-06": "ORACLE-R4-AB",
    "R4-REQ-01": "ORACLE-R4-PREOPEN-INTENT", "R4-REQ-02": "ORACLE-R4-PREOPEN-LOOP",
    "R4-REQ-03": "ORACLE-R4-VERSION-FLOOR", "R4-REQ-04": "ORACLE-R4-TOOL-CLOSURE",
    "R4-REQ-05": "ORACLE-R4-CAPABILITY", "R4-REQ-06": "ORACLE-R4-PORTABLE-RESPONSES",
    "R4-REQ-07": "ORACLE-R4-HOST-BINDING", "R4-REQ-08": "ORACLE-R4-AUTH-EXCLUSIVITY",
    "R4-REQ-09": "ORACLE-R4-NATIVE-TOOLS", "R4-REQ-10": "ORACLE-R4-PRESERVED-SURFACE",
    "R4-REQ-11": "ORACLE-R4-TRANSACTION", "R4-REQ-12": "ORACLE-R4-ASSURANCE",
    "R4-REQ-13": "ORACLE-R4-AB", "R4-REQ-14": "ORACLE-R4-RACI",
    "R4-REQ-15": "ORACLE-R4-AUTONOMY", "R4-REQ-16": "ORACLE-R4-ROUTE-CREDENTIAL",
    "R4-REQ-17": "ORACLE-R4-REGRESSION", "R4-REQ-18": "ORACLE-R4-GOVERNANCE",
    "R4-REQ-19": "ORACLE-R4-RECEIPT", "R4-REQ-20": "ORACLE-R4-FUTURE-INTENTS",
    "R4-REQ-21": "ORACLE-R4-CLI-INTERFACE", "R4-REQ-22": "ORACLE-R4-SECRET-BOUNDARY",
    "R4-REQ-23": "ORACLE-R4-PUBLIC-EVIDENCE", "R4-REQ-24": "ORACLE-R4-MANIFEST",
    "R4-REQ-25": "ORACLE-R4-TWO-AXIS", "R4-REQ-26": "ORACLE-R4-CAPABILITY-SPIKE",
}
for row in trace_rows:
    rid = row["req"]
    if rid in oracle_map:
        oid = oracle_map[rid]
    else:
        num = int(rid.split("-")[-1])
        if num <= 4:
            oid = "ORACLE-R3-STATIC-IDENTITY"
        elif num <= 8:
            oid = "ORACLE-R3-DIRECT-CONFIG"
        elif num <= 16:
            oid = "ORACLE-R3-CAPABILITY-MATRIX"
        elif num <= 29:
            oid = "ORACLE-R3-CONFIG-SECURITY"
        elif num <= 32:
            oid = "ORACLE-R3-HOST-E2E"
        else:
            oid = "ORACLE-R3-LIFECYCLE-ASSURANCE"
    assert oid in oracle_by_id, (rid, oid)
    row["oracle_ids"] = [oid]
    row["receipt_schema"] = oracle_by_id[oid][5]

req_ids = [r["id"] for r in requirements]
ac_ids = [a["id"] for a in acceptance]
wo_ids = [d["task_id"] for d in dag]
assert len(req_ids) == len(set(req_ids)), "duplicate requirement"
assert len(ac_ids) == len(set(ac_ids)), "duplicate AC"
assert len(wo_ids) == len(set(wo_ids)), "duplicate WO"
assert [r["req"] for r in trace_rows] == req_ids
used_ac = {a for r in trace_rows for a in r["acceptance"]}
used_wo = {w for r in trace_rows for w in r["work_orders"]}
assert used_ac == set(ac_ids), f"unmapped AC: {sorted(set(ac_ids) - used_ac)}; unknown: {sorted(used_ac - set(ac_ids))}"
assert used_wo == set(wo_ids), f"unmapped WO: {sorted(set(wo_ids) - used_wo)}; unknown: {sorted(used_wo - set(wo_ids))}"
for req in req_ids:
    assert req in req_intent_map and req_stage_map.get(req), f"missing intent/stage map for {req}"

# DAG checks and topological execution order.
depths = {d["task_id"]: d["depends_on"] for d in dag}
for tid, deps_s in depths.items():
    for dep in [d.strip() for d in deps_s.split(",") if d.strip()]:
        assert dep in depths, f"{tid} depends on missing {dep}"
indegree = {k: 0 for k in depths}
children = defaultdict(list)
for tid, deps_s in depths.items():
    for dep in [d.strip() for d in deps_s.split(",") if d.strip()]:
        indegree[tid] += 1
        children[dep].append(tid)
q = deque(sorted(k for k, v in indegree.items() if v == 0))
topo: list[str] = []
while q:
    n = q.popleft()
    topo.append(n)
    for c in sorted(children[n]):
        indegree[c] -= 1
        if indegree[c] == 0:
            q.append(c)
assert len(topo) == len(depths), "DAG cycle detected"


# ---------------------------------------------------------------------------
# Named tools/technology/selection/workflow/open-source ledger
# ---------------------------------------------------------------------------

tools = [
    ("TOOL-01", "GPT Desktop 本機 Codex", "host", "Store exe 0.180.0-alpha.5.1; npm CLI 0.180.0", "local static inventory", "正式施工宿主", "ADOPT_QUALIFY", "native E2E NOT_RUN", "run/lanes/local_integration.md:1; report/r4/evidence/host-readonly-inventory.json", "需 Desktop native task receipt；不得以 CLI/雲端對話代替"),
    ("TOOL-02", "Hermes 連接 Codex CLI/App Server", "host", "binary present; version probe UNAVAILABLE(install lock)", "local static inventory", "正式施工宿主", "ADOPT_QUALIFY", "binding NOT_RUN", "report/r4/evidence/host-readonly-inventory.json; run/lanes/local_integration.md:1", "需實錄 CODEX_HOME/profile/env 與獨立 receipt；不得以 shell CLI 代替"),
    ("TOOL-03", "Codex CLI 0.180.0 family", "host_tool", "npm 0.180.0 / Donor floor 0.164+", "official docs + local binary", "驗證路徑與 schema 對照", "REUSE", "version floor recorded; full E2E NOT_RUN", "run/lanes/public_research_direct.md:1; report/r4/evidence/host-readonly-inventory.json", "版本不足或 schema 不支援 fail-closed；CLI receipt 不等於 Hermes receipt"),
    ("TOOL-04", "Codex Native Config/Profile/Catalog", "technology", "Codex 0.180; TOML/JSON", "official docs + local config", "provider/profile/catalog 原生載入", "ADOPT", "schema check NOT_RUN", "run/research-report.md:152-167", "PACK03/04 contract；profile/catalog isolation 實測前不得升格"),
    ("TOOL-05", "Native Apply Patch / apply_patch freeform", "technology", "Codex native; donor metadata", "official/donor + R3 research", "真實檔案修改 oracle", "ADOPT_QUALIFY", "direct smoke only emission; native diff NOT_RUN", "report/ambp-sources.json; REQ-012", "需 fail→patch→test/pass 的 diff oracle；boolean 不得代替"),
    ("TOOL-06", "Native Code Mode", "technology", "Codex native; unverified on Go direct", "official/donor", "工具執行模式", "QUALIFY_BEFORE_ENABLE", "NOT_RUN", "report/ambp-sources.json; REQ-013", "無 actual search/read/edit/test trace 時保持 observe/null"),
    ("TOOL-07", "Parallel tool calls", "technology", "Go metadata tools=true; parallel unverified", "Go metadata + R4 probe", "同回合多工具", "OBSERVE_QUALIFY", "two function_call emission 200; full loop NOT_RUN", "report/r4/evidence/direct-route-r4.json; REQ-014", "真同回合呼叫與完整回傳才可 true；不得以 emission/boolean 宣稱"),
    ("TOOL-08", "Native Subagents", "technology", "Codex native; unverified on Go direct", "official/donor", "parent→child 任務", "OBSERVE_QUALIFY", "NOT_RUN", "report/ambp-sources.json; REQ-015", "需 real parent→child receipt；未證不得 multi_agent_version"),
    ("TOOL-09", "Context / Compaction / Session Resume", "technology", "Go metadata context 1M/output 384K; behavior unverified", "Go metadata + research", "長任務承接", "OBSERVE_QUALIFY", "compaction/resume NOT_RUN", "direct-revision/research-report.md:1; REQ-011/016", "需必要任務/安全約束保留與 provider/model/effort 不漂移"),
    ("TOOL-10", "Codex native auth command", "technology", "documented; v0.1 not adopted", "R3 research", "未來外部憑證引用", "DEFER_FUTURE", "not configured", "source/CMITP v0.1.0_討論.md:4924-4976", "與 env_key 互斥；新 revision 才可改"),
    ("TOOL-11", "MCP / existing Skills / Plugins", "technology", "existing host config", "local config + R3 research", "非管理保留面", "PRESERVE_UNMANAGED", "baseline not mutated", "report/r4/evidence/host-readonly-inventory.json", "baseline diff 保留；不得作為 runtime/安裝前提"),
    ("TOOL-12", "Alpha Search / Node REPL / Computer Use / Browser Use / Image input", "technology", "vendor/optional; image only Go metadata", "donor/official metadata", "非核心或未證能力", "QUARANTINE_OBSERVE", "NOT_RUN", "run/lanes/source_analysis.md:5; run/research-report.md:4", "默認 disabled/observe；不得整段搬 donor/假定 Go 提供"),
    ("TOOL-13", "OpenCode Go Official Responses Gateway", "service", "official endpoint; probes 200", "official docs + R4 direct probe", "唯一正式推論路徑", "ADOPT_FORMAL", "text low/high/max 200; tool emission 200; full-conv tool-result 200 completed; legacy baseline still current host", "report/r4/evidence/direct-route-r4.json; direct-revision/research-report.md:1", "唯一 endpoint https://opencode.ai/inference/go/openai/v1; 禁止自動 fallback/loopback"),
    ("TOOL-14", "OpenCode Console API /models /usage", "control_api", "42 models; auth/models/usage 200", "official docs + auth probe + R4 probe", "非計費 preflight/metadata", "ADOPT_READONLY", "R4 public/auth models 200; unauth usage 401", "report/r4/evidence/direct-route-r4.json; direct-revision/evidence/openai-go-auth-probe.json", "只讀；401/403/429 fail-closed；禁止 mutation/quota evasion"),
    ("TOOL-15", "OpenCode Console CLI", "tool", "documented; no local adoption", "official docs", "console 操作候選", "DEFER_REFERENCE", "not run", "run/lanes/source_analysis.md:125-153", "不得自動改寫 user config；非安裝前提"),
    ("TOOL-16", "OpenCode Console MCP", "tool", "documented; no local adoption", "discussion/source analysis", "console 操作候選", "DEFER_OPTIONAL", "not run", "source/CMITP v0.1.0_討論.md:4690-4700", "不接管 quota/secret；不得默認啟用"),
    ("TOOL-17", "models.dev", "metadata_upstream", "used by Console API", "official API research", "模型 metadata 上游", "UPSTREAM_ONLY", "degraded-field risk recorded", "run/research-report.md:4", "缺欄/降級不得升級能力；保存來源與時間"),
    ("TOOL-18", "DeepSeek official API / native Responses", "service", "official docs; not user's Go subscription", "official research", "替代供應面", "REJECT_FOR_V01", "not routed", "run/lanes/source_analysis.md:5", "不得替換使用者 Go 供應或拿原廠證據代替"),
    ("TOOL-19", "Legacy desktop_router / OpenCodeX / 127.0.0.1:10102", "legacy_service", "current host baseline observed", "local config inventory", "baseline A / Owner manual fallback only", "LEGACY_MANUAL_ONLY", "current root still points here; direct E2E NOT_RUN", "report/r4/evidence/host-readonly-inventory.json", "direct profile 不得選用；禁止自動 fallback；手動啟用才驗 listener trust"),
    ("TOOL-20", "Legacy provider opencode_go / /zen/go/v1", "legacy_config", "present in user config", "local config inventory", "既有 provider 定義", "PRESERVE_INACTIVE", "present; not direct target", "report/r4/evidence/host-readonly-inventory.json", "不得當 direct endpoint；保留供 rollback 但非 selected"),
    ("TOOL-21", "DeepSeek Codex Setup v1.7.0", "open_source_donor", "v1.7.0; Codex 0.164+", "official donor research", "schemas/catalog 供體", "DONOR_ONLY_NO_EXECUTE", "not executed", "run/research-report.md:5", "隔離下載/hash/欄位審查；禁一鍵安裝/原廠 auth/donor 全搬"),
    ("TOOL-22", "DeepSeek Model Catalog", "open_source_data", "v1.7.0 snapshot; Go metadata primary", "official donor + Go API", "candidate catalog 參考", "DONOR_SECONDARY", "not generated", "run/research-report.md:5", "Go metadata 為主；不得把 donor boolean 當 E2E"),
    ("TOOL-23", "Galaxy-Yearn codex-deepseek-gateway", "open_source_gateway", "v0.2.10 MIT; low adoption evidence", "public research", "第三方 proxy/catalog sync", "REJECT_AS_DEPENDENCY", "not in runtime", "run/lanes/public_research.md:1", "不重造自訂 proxy；不增 session/header 風險"),
    ("TOOL-24", "Galaxy-Yearn opencode-go-proxy", "open_source_proxy", "no mature adoption evidence", "public research", "第三方 proxy", "REJECT_AS_DEPENDENCY", "not in runtime", "run/lanes/public_research.md:1", "不進依賴樹"),
    ("TOOL-25", "WiscOBKenobi Codex-DeepSeek bridge / CodexMM / CC Switch", "open_source_launcher", "bridge older 1017; CodexMM 12/17; CC Switch unverified", "public research", "bridge/launcher/switcher", "DEFER_REFERENCE", "not in runtime", "source/CMITP v0.1.0_討論.md:514-538; source/CMITP v0.1.0_討論.md:2604-2635", "不增 orchestrator/launcher/provider switcher"),
    ("TOOL-26", "DSH (DeepSeek Harness)", "open_source_harness", "discussion only; no v0.1 adoption", "public/discussion research", "替代 harness", "DEFER_FUTURE", "not in v0.1", "run/lanes/source_analysis.md:5", "v0.1 宿主為 Desktop/Hermes；不得新增 dispatcher"),
    ("TOOL-27", "Vercel AI Gateway", "service_gateway", "12/14 added 1214; no Owner adoption", "public research", "外部 gateway", "DEFER_OWNER_ONLY", "not configured", "source/CMITP v0.1.0_討論.md:538-555", "不得成為未授權付費路由/自動 fallback"),
    ("TOOL-28", "LiteLLM / Bifrost / LangChain / LangGraph / generic proxy/router/fork", "open_source_stack", "no adopted version", "source analysis/discussion", "替代 gateway/agent orchestration", "REJECT_AS_DEPENDENCY", "not in dependency closure", "run/lanes/source_analysis.md:5; report/ambp-sources.json non_goals", "不新增第二 Runtime/Router/Fork"),
    ("TOOL-29", "CMITP Thin Management Pack (to implement)", "product", "v0.1.0 design; not implemented", "Owner authorization + R4 AMBP", "inspect/plan/install/doctor/rollback/launch", "BUILD_REQUIRED", "NOT_IMPLEMENTED; construction OPEN", "report/r4/blueprint/03-architecture-contracts.md; report/r4/OWNER-REQUEST.md", "必須依介面契約與 transaction/LKG；不得長駐 runtime"),
    ("TOOL-30", "AES 1.1.2 / AMBP r20", "governance", "1.1.2 / r20", "installed plugin + doctor", "控制面/loop audit", "REUSE_GOVERNANCE", "doctor ok; formal PA intent ledger not bound; local R4 structured audit only", "report/r4/evidence/toolchain-readback.json", "不進推論路徑；不冒充 J5 或 formal intent verification"),
    ("TOOL-31", "CKRS 0.9.0", "governance", "0.9.0", "installed plugin", "report-audit/manifest/JIT", "REUSE_GOVERNANCE", "version and tree readback ok", "report/r4/evidence/toolchain-readback.json", "formal_release local, claim ceiling TEST_ENV_ONLY"),
    ("TOOL-32", "PA Blueprint Compiler 0.6.1", "governance", "plugin manifest 0.6.1; CLI banner pa-ases 0.1.0", "installed plugin", "four-PACK compile/bundle-info/import", "REUSE_GOVERNANCE", "plugin manifest 0.6.1 verified; CLI banner package version 0.1.0; structural only", "report/r4/evidence/toolchain-readback.json", "scope_state OPEN only for construction admissibility; no product release claim"),
    ("TOOL-33", "PA FDE Stack 0.5.1", "governance", "plugin manifest 0.5.1; CLI banner pa-ases 0.1.0", "installed plugin", "FDE/Assurance", "REUSE_GOVERNANCE", "plugin manifest 0.5.1 verified; CLI banner package version 0.1.0; structural only", "report/r4/evidence/toolchain-readback.json", "local TEST_ENV_ONLY; no self-signed formal verdict"),
    ("TOOL-34", "Git / GitHub / gh CLI", "tooling", "Git 2.53.0.windows.1; GitHub; gh 2.108.0", "local toolchain", "version control/publication/readback", "ADOPT_IMPL_OR_EVIDENCE", "local versions recorded; push receipt pending", "report/r4/evidence/toolchain-readback.json; AGENTS.md", "semantic commits; no secret in argv/log; public clone re-verify"),
    ("TOOL-35", "PowerShell 7 / Python 3.11 / TOML/JSON", "platform", "PowerShell 7.7.0; Python 3.11.9", "local toolchain", "thin implementation/evidence", "ADOPT", "syntax and read-only probes run", "report/r4/evidence/toolchain-readback.json; scripts/inspect_host.py", "路徑/編碼/中斷/schema fail-closed；不得假定所有宿主相同路徑"),
    ("TOOL-36", "JIT orchestration + HARNESS + dynamic LOOP", "workflow", "AES/CKRS + R4 plan", "Owner directive + toolchains", "stage DAG, node evidence, RCA loop", "ADOPT_WORKFLOW", "R4 loop partially run; unattended dry-run NOT_RUN", "PLAN.md; report/r4/audits/05-feasibility-automation.md", "每個 gate 有 receipt；不重複人工關卡；fail-closed 不停擺"),
    ("TOOL-37", "Native E2E task oracle workflow", "workflow", "to implement", "R3/R4 acceptance", "real host task and receipt", "BUILD_REQUIRED", "isolated native CLI single-turn OK; tool calls policy-blocked; Desktop/Hermes NOT_RUN", "report/r4/evidence/native-cli-probe.json; report/r4/blueprint/04-implementation-verification.md", "Desktop/Hermes 各自 receipt；不得以 CLI/HTTP smoke 代替"),
    ("TOOL-38", "A/B paired interleaved experiment workflow", "workflow", "protocol to seal before run", "R3/R4 requirements", "causal gain verification", "BUILD_REQUIRED", "NOT_RUN", "report/r4/audits/05-feasibility-automation.md", "預註冊、全嘗試、品質非劣、禁止事後改 threshold"),
    ("TOOL-39", "Transactional install/rollback/LKG workflow", "workflow", "to implement", "R3/R4 contracts", "safe reversible config change", "BUILD_REQUIRED", "NOT_RUN", "report/r4/blueprint/03-architecture-contracts.md", "不含 secret backup；外部修改不覆蓋；Owner 手動 fallback 分離"),
    ("TOOL-40", "Fresh-context independent review workflow", "workflow", "reviewer scheduled after self-audit freeze", "Owner directive + AES workflow", "independent verdict", "ADOPT_WORKFLOW", "R4 review pending; outcome recorded only in reviews/", "report/r4/OWNER-REQUEST.md; report/r4/acceptance/owners-raci.tsv", "read-only/no-repair；綁 subject digest；PASS 前不得結案"),
    ("TOOL-41", "OS-native credential store / API-key rotation lifecycle", "future_capability", "not implemented; non-normative future intent", "Owner long-term intent", "future credential binding/rotation (not a v0.1 gate)", "DEFER_FUTURE_SPEC", "NOT_RUN", "source/CMITP v0.1.0_討論.md:4996-5010", "v0.1 只 env_key；使用 OS 原生能力而非自建 Secret Vault；禁止多 Key 配額規避；不得虛構版本"),
    ("TOOL-42", "web_search / public HTTP snapshot / LeanZero / Kodus / arXiv / YouTube / Reddit", "evidence_source", "snapshots in repo; some LIMITED/UNAVAILABLE", "R1/R2 research evidence", "external evidence and contrary evidence", "EVIDENCE_ONLY", "archived raw snapshots; no new broad research repeated", "run/evidence/public-evidence.json; direct-revision/evidence/official-go-evidence.json", "不作產品依賴；非 peer-reviewed 共識；保存日期/限制/反證"),
    ("TOOL-43", "ripgrep", "developer_tool", "source-named candidate; no v0.1 dependency", "source/CMITP v0.1.0_討論.md:1742-1743,1755", "高效程式碼搜尋", "DEFER_FUTURE", "not in v0.1 product closure", "source/CMITP v0.1.0_討論.md:1742-1743", "僅開發期選配；不得成為 v0.1 install/runtime 依賴"),
    ("TOOL-44", "ast-grep", "developer_tool", "source-named candidate; no v0.1 dependency", "source/CMITP v0.1.0_討論.md:1744,1755", "AST 結構搜尋重構", "DEFER_FUTURE", "not in v0.1 product closure", "source/CMITP v0.1.0_討論.md:1744", "語言/需求適用才評估；不進 v0.1 必要依賴"),
    ("TOOL-45", "Semgrep", "developer_tool", "source-named candidate; no v0.1 dependency", "source/CMITP v0.1.0_討論.md:1745,1755", "結構規則與安全掃描", "DEFER_FUTURE", "not in v0.1 product closure", "source/CMITP v0.1.0_討論.md:1745", "按需評估；不進 v0.1 必要依賴"),
    ("TOOL-46", "Knip", "developer_tool", "source-named candidate; JS/TS only", "source/CMITP v0.1.0_討論.md:1746,1755", "JS/TS 未使用依賴分析", "DEFER_FUTURE", "not in v0.1 product closure", "source/CMITP v0.1.0_討論.md:1746", "語言適用才評估；不進 v0.1 必要依賴"),
    ("TOOL-47", "Ruff", "developer_tool", "source-named candidate; Python only", "source/CMITP v0.1.0_討論.md:1747,1755", "Python lint/format", "DEFER_FUTURE", "not in v0.1 product closure", "source/CMITP v0.1.0_討論.md:1747", "語言適用才評估；不進 v0.1 必要依賴"),
    ("TOOL-48", "pytest", "test_tool", "source-named Python regression tool", "source/CMITP v0.1.0_討論.md:1748,3399-3408", "Python 回歸測試", "REUSE_NATIVE", "optional dev/test tooling; not runtime dependency", "source/CMITP v0.1.0_討論.md:1748", "不得因 pytest 通過即宣稱完整 Native E2E/效能"),
    ("TOOL-49", "OpenTelemetry", "observability", "source-named optional observability", "source/CMITP v0.1.0_討論.md:1749", "標準化觀測", "DEFER_FUTURE", "not in v0.1 product closure", "source/CMITP v0.1.0_討論.md:1749", "只在有觀測缺口另案導入；不得成為默認 runtime 依賴"),
    ("TOOL-50", "Git Worktree", "developer_tool", "source-named isolation/recovery tool", "source/CMITP v0.1.0_討論.md:1742", "隔離施工與回復", "REUSE_NATIVE", "local git worktree available; not product runtime", "source/CMITP v0.1.0_討論.md:1742", "施工旁支；不得替代 CMITP LKG rollback"),
    ("TOOL-51", "VS Code Codex Extension / IDE Extension", "host_surface", "official shared-config surface; no v0.1 mandatory adoption", "source/CMITP v0.1.0_討論.md:3884-3904", "共用配置的延伸宿主", "PRESERVE_UNMANAGED", "not targeted by v0.1 install", "source/CMITP v0.1.0_討論.md:3884-3904", "不主動改寫；既有配置不得破壞；不作第三正式宿主"),
    ("TOOL-52", "RepoDiet", "research_method", "discussion research reference only", "source/CMITP v0.1.0_討論.md:1407-1421,1750", "程式碼刪除研究", "EVIDENCE_ONLY", "not in product", "source/CMITP v0.1.0_討論.md:1750", "非產品方法依據"),
    ("TOOL-53", "Transparent Compaction", "research_method", "discussion research reference only", "source/CMITP v0.1.0_討論.md:1751", "長任務上下文研究", "EVIDENCE_ONLY", "not in product", "source/CMITP v0.1.0_討論.md:1751", "不得替代 Native Compaction oracle"),
    ("TOOL-54", "Windows Credential Manager", "credential_store", "OS-native candidate; non-normative future intent", "source/CMITP v0.1.0_討論.md:4996-5010", "OS 原生憑證儲存首選候選", "DEFER_FUTURE", "NOT_RUN; not used by v0.1 env binding", "source/CMITP v0.1.0_討論.md:4996-5004", "未來 Owner 新授權才實作；不新增 CMITP Secret Vault/常駐 service"),
    ("TOOL-55", "PowerShell SecretManagement + secure vault", "credential_store", "OS-native candidate; non-normative future intent", "source/CMITP v0.1.0_討論.md:5001", "可復用憑證儲存候選", "DEFER_FUTURE", "NOT_RUN; not used by v0.1 env binding", "source/CMITP v0.1.0_討論.md:5001", "未來 Owner 新授權才評估；不得以多 Key 配額規避"),
    ("TOOL-56", "Windows DPAPI local store", "credential_store", "OS-native secondary candidate; non-normative future intent", "source/CMITP v0.1.0_討論.md:5002", "本機憑證保護次選", "DEFER_FUTURE", "NOT_RUN; not used by v0.1 env binding", "source/CMITP v0.1.0_討論.md:5002", "仍保留 sandbox/process/secret 邊界"),
    ("TOOL-57", ".env plaintext / config.toml plaintext key", "credential_store_negative", "explicitly rejected by Owner discussion", "source/CMITP v0.1.0_討論.md:5005-5006", "明文金鑰方案", "REJECT_AS_DEPENDENCY", "never permitted", "source/CMITP v0.1.0_討論.md:5005-5006", "不得進 repo/config/backup/receipt/argv/log"),
    ("TOOL-58", "Langfuse", "observability", "full import explicitly not a necessary dependency", "source/CMITP v0.1.0_討論.md:1772", "外部觀測平台", "REJECT_AS_DEPENDENCY", "not in dependency closure", "source/CMITP v0.1.0_討論.md:1772", "不得成為必要依賴或外傳敏感資料"),
    ("TOOL-59", "DeepSeek V4.1 Flash 1214 / deepseek-v4.1-flash / canonical deepseek/deepseek-v4.1-flash-1214", "model_selection", "official Go metadata; official direct probe completed", "official docs + R4 direct probe", "唯一核定 Standard 模型", "ADOPT_FORMAL", "text low/high/max + tool emission + full-conversation HTTP 200; native E2E NOT_RUN", "report/r4/evidence/direct-route-r4.json; direct-revision/evidence/official-go-evidence.json", "Fast/Free/相似名稱不得自動選用或 fallback；identity 無 upstream 證據時僅 DOCUMENTED_ALIAS"),
]


# ---------------------------------------------------------------------------
# Stages, lifecycle, risks, autonomy and policy
# ---------------------------------------------------------------------------

stages = [
    ("S0", "Authority + source/inventory baseline", "Owner R4 authorization; R3 intact; toolchain readback; host/provider/route inventory; source hash map", "r4-owner-authorization.json; toolchain-readback.json; host-readonly-inventory.json", "no source/authority mismatch; no secret in evidence", "owner_authorized_scope_only"),
    ("S1", "Interface + catalog/auth/contracts + pre-rollout feasibility", "CMITP tree, cmitp.ps1/cli schema, config/profile/catalog candidate, tool ledger, auth exclusivity, version floor, portable Responses/native Codex feasibility, capability spike and minimal LOOP skeleton before install", "interface-contract.json; tool-ledger-audit.json; schema-report.json; auth-exclusivity.json; portable-responses-receipt.json; capability-spike.json; autonomy-dry-run.json", "bundle/import/structural checks; no loopback selected; unsupported platform fail-closed; spike/portable probe passes or HOLD/Owner escalation", "routine_automatic"),
    ("S2", "Isolated management + lifecycle", "Implement inspect/plan/install/doctor/rollback in isolated CODEX_HOME under minimal LOOP; destructive lock/interruption/conflict/rollback/LKG drills; preservation diff", "install-receipt.json; transaction-drills.json; preserved-surface-diff.json; rollback-receipt.json", "all transaction oracles exit 0; no secret-bearing backup; external edit preserved", "routine_automatic"),
    ("S3", "Capability qualification + native tools/session", "Extend isolated spikes to full tool-result loop, Apply Patch diff, Code Mode, parallel, Subagent, Compaction/Resume, error/cancel; credential canary", "capability-promotion.json; native-tool-loop.json; native-session.json; credential-canary.json", "each claimed capability has real oracle; UNVERIFIED_PENDING stays observe; CONFIRMED_UNSUPPORTED HOLD/Owner revision", "routine_automatic; paid calls within lease"),
    ("S4", "Dual-host native activation", "Per-host bindings and receipts for GPT Desktop and Hermes; effective provider/model/base_url/catalog readback; no Legacy route in direct sessions", "desktop-binding.json; hermes-binding.json; direct-activation-receipt.json", "two independent native task receipts; no loopback in effective direct route", "routine_automatic; real host mutation only in authorized lease"),
    ("S5", "A/B gain", "Seal protocol; run paired interleaved real tasks; all attempts/failures/retries/cost; quality non-inferiority", "ab-protocol.json; ab-gain-report.json; gain-raw-attempts.json", "pre-registered threshold met or CANDIDATE/NO_GAIN; no post hoc change", "routine_automatic; paid calls within lease"),
    ("S6", "Independent assurance + release gate", "AES / FDE local structural assurance and CKRS manifests; external formal J5/host attestation only if available; conjunctive release gate", "aes-assurance-receipt.json; release-gate.json; secret-scan.json; fresh-clone-readback.json", "all necessary v0.1 ACs PASS or explicitly UNAVAILABLE/HOLD; no OPEN HOLD; Owner release authorization; otherwise NOT_RELEASED", "release_owner_reserved"),
    ("S7", "Future-intent handoff (non-normative)", "Preserve source long-term intents in future-intents.tsv without inventing AMBP/product versions or adding v0.1 gates", "future-intents.tsv", "every future item carries NON_NORMATIVE_FUTURE and source ref; no v0.1 expansion or silent drop", "future_owner_authorization"),
]

future_intents = [
    ("FI-01", "Provider/接入收斂", "整合本機既有 OpenCode Go 接入套件、配置、Provider／Model 路由與冗餘接線（來源長期延展）。", "source/CMITP v0.1.0_討論.md:6116-6123; source/CMITP v0.1.0_方案.md:253-267", "NON_NORMATIVE_FUTURE", "不屬於本次 CMITP v0.1.0 AMBP 驗收；不新增版本；禁止自動落成 runtime/gateway"),
    ("FI-02", "Credential Binding & Rotation", "API Key 安全儲存、更換、有效憑證引用、雙宿主生效及回復；OS-native credential store（Windows Credential Manager / PowerShell SecretManagement / DPAPI），非自建 Secret Vault。", "source/CMITP v0.1.0_討論.md:4996-5010,6128-6132", "NON_NORMATIVE_FUTURE", "v0.1 只 env_key；本項非本次 gate；禁止多 Key 配額規避"),
    ("FI-03", "Unified Lifecycle Management", "更新、診斷、配置遷移、選配自然語言管理入口、選配 Codex Plugin/Skill、多模型 Profiles。", "source/CMITP v0.1.0_討論.md:6136-6143,6258", "NON_NORMATIVE_FUTURE", "本次不新增版本或驗收；選配入口不得成為默認 runtime"),
    ("FI-04", "完整原始意圖收斂", "長期整合全部核定責任、能力保真與整體工程收斂；不以此擴大本次 CMITP v0.1.0 的既定 REQ/AC。", "source/CMITP v0.1.0_討論.md:6146-6154", "NON_NORMATIVE_FUTURE", "本 AMBP 僅驗收 v0.1.0；未來由 Owner 明確新授權/revision 決定"),
]

workflow_loop = [
    ("L0", "Bind + authorize", "Owner explicit envelope + hashes + available tools", "Deny if scope missing/secret/unauthorized route", "r4-authorization-and-toolchain.json"),
    ("L1", "Plan + validate", "DAG acyclic, requirements→AC→WO→oracle mapped, source/schema/toolchain valid", "Hold if unmapped requirement/AC/WO or unsupported platform", "r4-trace-audit.json"),
    ("L2", "Execute bounded stage", "Single writer; time-boxed command; secret-free env; paid call lease", "Stop/branch on failure, timeout, budget, locked file, conflict", "stage-execution.json"),
    ("L3", "Readback + test", "Real outputs/diffs, oracle exit codes, raw receipts, secret/PII scan", "Fail if no raw or mismatch; no self-assert PASS", "stage-readback.json"),
    ("L4", "RCA + repair", "Root-cause record, at most 2 strategies per root cause, same oracle regression", "Escalate/block after limit; UNKNOWN reconcile first", "rca-and-regression.json"),
    ("L5", "Independent gate", "Fresh reviewer/AES Assurance bound to subject digest", "No PASS without raw exact-set; no self-signed substitute", "independent-review.json"),
    ("L6", "Commit/publish or rollback", "Semantic commit/push only after all gates; fresh clone readback", "Fail closed on secret/manifest drift; rollback to LKG", "publish-or-rollback.json"),
]

risks = [
    ("RISK-01", "Current real host root is Legacy desktop_router; official direct not active on real host", "HIGH", "OPEN_IMPLEMENTATION_RISK", "R4 AMBP requires transactional Desktop/Hermes activation; this session did not mutate real config", "R4-WO-08,R4-WO-03", "both host direct readbacks + rollback LKG"),
    ("RISK-02", "OPENCODE_API_KEY absent from general process env; Desktop Store inheritance unverified", "HIGH", "OPEN_IMPLEMENTATION_RISK", "Launcher binding work order + canary + fail-closed; R4 probes used owner file in memory only", "R4-WO-03,R4-WO-11", "host env proof + missing/401/403/429 tests"),
    ("RISK-03", "Hermes CLI version probe blocked by install-state lock; real binding unavailable", "HIGH", "UNAVAILABLE_NOT_RUN", "Recorded honestly; R4-WO-08 includes read-only remediation gate under install owner and fail-closed HOLD if not resolved", "R4-WO-08", "hermes binary/CONFIG/receipt without synthesizing"),
    ("RISK-04", "Official portable Responses rejects previous_response_id; native Codex successful tool-result continuation remains unverified", "HIGH", "OBSERVED_CONTRACT_RISK", "Isolated native CLI single-turn direct returned OK; policy-blocked tool loop completed at API level but did not prove successful tool execution; R4-WO-04 must qualify native continuation before install; adapter/proxy forbidden", "R4-WO-04,R4-WO-06,R4-WO-07", "isolated native Codex successful tool-result probe + no custom gateway; else HOLD/Owner decision"),
    ("RISK-05", "HTTP two-tool emission/full-conversation one-step is not native Code Mode/Subagent/parallel/Session evidence", "HIGH", "NOT_RUN", "Capability matrix keeps unverified capabilities observe/false; explicit native oracles", "R4-WO-06,R4-WO-07", "real native tool/session receipts"),
    ("RISK-06", "A/B gain unmeasured and no numeric minimum gain proven", "HIGH", "NOT_RUN", "Seal ab-protocol before any run; all attempts included; no promised 20/30/50%", "R4-WO-12", "sealed protocol + AES Assurance"),
    ("RISK-07", "system_updates=true and effort_updates=false may affect long task stability; mid-session switching forbidden", "MEDIUM", "OFFICIAL_METADATA_UNTIL_E2E", "Session stability contract + no mid-session provider/model/effort update", "R4-WO-04,R4-WO-07", "long-task/compaction/resume trace"),
    ("RISK-08", "Tool/MCP/hook child processes may inherit OPENCODE_API_KEY despite config/log boundary", "HIGH", "OPEN_SECURITY_RISK", "Grandchild canary required; safe reference/isolated mitigation or HOLD with residual risk", "R4-WO-11", "canary receipt + secret scan"),
    ("RISK-09", "Shared user config and external edits can race/corrupt or be overwritten by rollback", "HIGH", "OPEN_IMPLEMENTATION_RISK", "Transaction lock/diff/journal/managed-field ownership; conflicts stop; no raw secret backup", "R4-WO-10", "lock/interruption/external-edit drills"),
    ("RISK-10", "R4 scope_state OPEN could be misread as product RELEASED or host mutation grant", "HIGH", "MITIGATED_BY_CONTRACT", "Two-axis gate; admission explicitly construction OPEN only; product RELEASED remains NOT_RELEASED", "R4-WO-13,R4-WO-14", "two-axis gate oracle"),
    ("RISK-11", "R3 source roles overstate questions/AI MVP recommendation as explicit", "MEDIUM", "MITIGATION_DESIGNED_PENDING_AUDIT", "R4 separates Owner questions/context, OWNER-REQUEST.md transcription, R4 explicit authorization and AI proposal; R3 bytes retained", "R4-WO-14", "intent fidelity audit PASS"),
    ("RISK-12", "Source long-term intent (key rotation, OS-native store, natural-language/Plugin-Skill/multi-model Profiles, asset convergence) could be falsely promoted into AMBP versions or silently disappear", "MEDIUM", "MITIGATION_DESIGNED_PENDING_AUDIT", "future-intents register marks NON_NORMATIVE_FUTURE with source refs; no invented version and no v0.1 validation gate", "R4-WO-15", "future-intent provenance/anti-version-invention audit"),
    ("RISK-13", "Third-party gateways/launchers optional features could creep into dependency closure", "MEDIUM", "MITIGATION_DESIGNED_PENDING_AUDIT", "Named tool ledger with closed decision/closure_class + negative closure + quarantine; only V01_PRODUCT_SCOPE enters install/runtime", "R4-WO-02,R4-WO-09", "dependency tree audit"),
    ("RISK-14", "Version/schema/metadata drift can invalidate catalog/capability/route", "MEDIUM", "OPEN_IMPLEMENTATION_RISK", "Version floor + drift detector + re-qualification + LKG rollback", "R4-WO-17,R4-WO-05", "drift injection test"),
    ("RISK-15", "Governance overload / duplicate manual gates may block unattended loop", "MEDIUM", "MITIGATION_DESIGNED_PENDING_AUDIT", "One machine gate per obligation; digest cache and affected-node reverify; reserved Owner only for release/secret/safety/scope/budget exception", "R4-WO-16,R4-WO-14", "governance efficiency audit"),
    ("RISK-16", "Raw host paths/user/commandline/env metadata could leak on public push", "HIGH", "MITIGATION_DESIGNED_PENDING_SCAN", "Public allowlist projection masks $USER_HOME/user; PII/secret scan before push; scan hit blocks push", "R4-WO-11,R4-WO-18", "scan 0 hits + fresh clone"),
    ("RISK-17", "Official assurance/J5/host attestation not available; local evidence is TEST_ENV_ONLY", "MEDIUM", "ACCEPTED_LIMIT_NOT_RELEASE", "Record claim ceiling; AES local structural audits, no formal J5/RELEASED", "R4-WO-13", "release gate remains HOLD until external conditions"),
    ("RISK-18", "A/B post-hoc threshold change or dropping failed attempts could falsely create PASS", "HIGH", "MITIGATED_BY_SEALED_PROTOCOL", "Protocol hash sealed before run; all attempts ledger; validator rejects post-hoc policy flip", "R4-WO-12", "protocol/raw integrity audit"),
    ("RISK-19", "Legacy baseline A uses loopback with requires_openai_auth=true; A/B could send auth to unverified listener or contaminate shards", "HIGH", "OPEN_SECURITY_RISK", "R4-WO-12 requires verified listener trust/auth boundary and per-arm isolated CODEX_HOME/session/cache; WO-004 baseline cannot run before it", "WO-004,R4-WO-12", "listener trust + per-arm isolation receipts; else A/B HOLD"),
    ("RISK-20", "Single shared CODEX_HOME and self-hosting loop can conflict with quiesce during config mutation", "HIGH", "OPEN_IMPLEMENTATION_RISK", "Independent thin non-daemon controller with file lock/quiesce/restart/readback; controller not inside mutated host process", "R4-WO-10,R4-WO-14", "controller/quiesce/interruption/restart drill PASS"),
    ("RISK-21", "Credential source/launch injection contract undefined; launcher direct-read of plaintext file could become shadow secret management", "HIGH", "OPEN_IMPLEMENTATION_RISK", "C-CREDENTIAL-SOURCE defines Owner-controlled source, memory-only child env injection, ACL/minimal env, canary and fail-closed; no config/argv/log/receipt secret", "R4-WO-03,R4-WO-11", "credential-source/launcher/canary receipts + PII/secret scan"),
    ("RISK-22", "Immutable R3 public-raw YouTube HTML snapshots embed vendor public-client API-key-shaped identifiers", "MEDIUM", "DISCLOSED_ACCEPTED_LIMIT", "R3 bytes must not be rewritten; scanner detects Google API key shape and classifies these as VENDOR_PUBLIC_WEB_CLIENT_ID_IN_IMMUTABLE_R3_RAW with no values emitted; no Owner credential is present", "R4-WO-11,R4-WO-18", "secret-scan.json disclosure + F-26; Owner release remains responsible for accepting public vendor constants"),
]

r4_policy = {
    "full_scope_executable_ambp": True,
    "full_scope_roadmap_required": True,
    "target_construction_scope_state": "OPEN",
    "product_release_state": "NOT_RELEASED",
    "two_axis_gate": True,
    "intent_no_silent_drop": True,
    "direct_route_sole_formal": True,
    "direct_route_endpoint": "https://opencode.ai/inference/go/openai/v1",
    "direct_wire_api": "responses",
    "direct_env_key": "OPENCODE_API_KEY",
    "direct_model": "deepseek-v4.1-flash",
    "legacy_manual_only": True,
    "direct_auto_fallback": False,
    "auth_modes_allowed": ["env_key"],
    "console_control_plane_read_only": True,
    "secret_in_config_argv_log_receipt": False,
    "raw_secret_backup_allowed": False,
    "credential_source_defined": True,
    "tool_decision_enum_enforced": True,
    "tool_closure_class_required": True,
    "receipt_schema_version": 2,
    "separate_thin_controller_required": True,
    "per_arm_ab_isolation_required": True,
    "owner_request_ref": "report/r4/OWNER-REQUEST.md",
    "construction_lease_ref": "report/r4/construction-lease.json",
    "capability_promotion_requires_oracle": True,
    "pending_capabilities_conservative": ["parallel_tool_calls", "code_mode", "native_subagents", "auto_compact"],
    "portable_responses_full_conversation_required": True,
    "previous_response_id_observed_unsupported": True,
    "ab_preregistered_required": True,
    "ab_post_hoc_threshold_change_allowed": False,
    "ab_all_attempts_accounted": True,
    "ab_quality_non_inferior_required": True,
    "independent_assurance_required": True,
    "self_signed_assurance_allowed": False,
    "single_owner_canonical_writer": True,
    "unattended_loop_owner_routine_interventions": 0,
    "governance_duplicate_manual_gate_allowed": False,
    "r3_immutable": True,
    "public_paths_allowlisted": True,
    "runtime_or_gateway_added": False,
    "owner_authorization_ref": "report/r4/OWNER-AUTHORIZATION.json",
}


# ---------------------------------------------------------------------------
# Render markdown / TSV / JSON artifacts
# ---------------------------------------------------------------------------

def md_table(headers: list[str], rows: list[list[object]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        out.append("| " + " | ".join(md_escape(x) for x in row) + " |")
    return "\n".join(out)


source_entries = []
for rel, role in [
    ("source/CMITP v0.1.0_方案.md", "primary_owner_plan"),
    ("source/CMITP v0.1.0_討論.md", "owner_discussion_design_history"),
    ("run/research-report.md", "R3_canonical_research_report_retained"),
    ("direct-revision/research-report.md", "R3_direct_delta_report_retained"),
    ("report/ambp-sources.json", "R3_sources_retained"),
    ("report/ambp-bundle/bundle.json", "R3_bundle_retained"),
    ("AMBP/history/r3-ADMISSION.json", "R3_admission_retained"),
    ("report/r4/OWNER-REQUEST.md", "R4_owner_request_transcription_redacted"),
    ("report/r4/construction-lease.json", "R4_construction_lease_envelope"),
    ("report/r4/evidence/host-readonly-inventory.json", "R4_local_host_inventory"),
    ("report/r4/evidence/direct-route-r4.json", "R4_authorized_direct_probe"),
    ("report/r4/evidence/toolchain-readback.json", "R4_toolchain_readback"),
    ("report/r4/evidence/native-cli-probe.json", "R4_native_cli_isolated_single_turn_probe"),
    ("report/r4/evidence/native-cli-probe-sandbox-network-failure.json", "R4_native_cli_sandbox_network_failure_evidence"),
    ("report/r4/evidence/native-cli-tool-probe-write.json", "R4_native_cli_policy_blocked_tool_loop_probe"),
]:
    m = file_meta(ROOT / rel)
    source_entries.append([rel, role, m["bytes"], m["sha256"]])

write_tsv(R4 / "acceptance" / "source-map.tsv", ["path", "role", "bytes", "sha256"], source_entries)
write_tsv(
    R4 / "acceptance" / "intents.tsv",
    ["id", "title", "proposition", "source_refs", "classification", "outcome_ids"],
    [list(x) for x in intents],
)
write_tsv(R4 / "acceptance" / "outcomes.tsv", ["id", "outcome", "intent_ids"], [list(x) for x in outcomes])
write_tsv(
    R4 / "acceptance" / "requirements.tsv",
    ["id", "text", "stage", "intent_refs", "planning_status"],
    [[r["id"], r["text"], req_stage_map[r["id"]], req_intent_map[r["id"]], "PLANNED_CONSTRUCTION"] for r in requirements],
)

pre_open_ac = {"R4-AC-01", "R4-AC-02", "R4-AC-03", "R4-AC-04", "R4-AC-28"}
release_ac = {"AC-047", "AC-048", "R4-AC-20", "R4-AC-21", "R4-AC-30"}
ac_rows = []
for a in acceptance:
    aid = a["id"]
    phase = "CONSTRUCTION_OPEN_AUDIT" if aid in pre_open_ac else ("RELEASE_GATE" if aid in release_ac else "IMPLEMENTATION_QUALIFICATION")
    status = "PREOPEN_AUDIT_PENDING" if phase == "CONSTRUCTION_OPEN_AUDIT" else "PLANNED_NOT_RUN"
    ac_rows.append([aid, a["expected"], phase, status])
write_tsv(R4 / "acceptance" / "acceptance-cases.tsv", ["id", "expected", "phase", "status"], ac_rows)
write_tsv(
    R4 / "acceptance" / "work-orders.tsv",
    ["id", "depends_on", "write_scope", "expected"],
    [[d["task_id"], d["depends_on"], d["write_scope"], d["expected"]] for d in dag],
)
write_tsv(
    R4 / "acceptance" / "oracles.tsv",
    ["oracle_id", "phase", "description", "command_ref", "expected_exit", "receipt_schema", "status"],
    [list(x) for x in oracles],
)
cli_interface_rows = [
    ("inspect", "--host <auto|desktop|hermes>", "--json", "none (read-only)", "stdout JSON envelope when --json; else masked text; stderr diagnostics", "0/2/3", "inspect-readback"),
    ("plan", "--host <auto|desktop|hermes>", "--scope <path>; --json", "none (read-only)", "stdout JSON envelope with masked diff/impact; stderr diagnostics", "0/2/3/4", "plan-diff"),
    ("install", "--host <auto|desktop|hermes>", "--lease <path>; --dry-run; --json", "managed config fields; state; receipts; no raw secret backup", "stdout JSON envelope; stderr diagnostics", "0/2/3/4/5", "install-receipt.json"),
    ("doctor", "--host <auto|desktop|hermes>", "--json", "none (read-only)", "stdout JSON envelope; stderr diagnostics", "0/2/3", "doctor-report.json"),
    ("rollback", "--host <auto|desktop|hermes>", "--to-lkg; --json", "restore managed fields only; state; receipts", "stdout JSON envelope; stderr diagnostics", "0/2/3/4/5", "rollback-receipt.json"),
    ("launch", "--host <auto|desktop|hermes> -- <child-program> [args...]", "--json", "state/receipts; with --json captures child stdout/stderr to files", "without --json pass-through child stdout/stderr; with --json stdout JSON envelope with child capture paths; stderr diagnostics", "0/2/3/4/5 (or child exit on pass-through)", "launch-receipt.json"),
]
write_tsv(
    R4 / "acceptance" / "cli-interface.tsv",
    ["command", "required_args", "optional_args", "writes", "stdout_stderr_json_contract", "exit_codes", "receipts"],
    [list(x) for x in cli_interface_rows],
)
write_json(
    R4 / "acceptance" / "cli-json-envelope.schema.json",
    {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://github.com/shw097-team/CMITP/schemas/cli-json-envelope.schema.json",
        "title": "CMITP CLI JSON Envelope v1",
        "type": "object",
        "required": ["schema_version", "kind", "ok", "command", "host", "subject_ref", "receipt_path", "data", "warnings", "errors"],
        "properties": {
            "schema_version": {"const": 1},
            "kind": {"const": "CMITPCLIEnvelope"},
            "ok": {"type": "boolean"},
            "command": {"enum": ["inspect", "plan", "install", "doctor", "rollback", "launch"]},
            "host": {"type": "string"},
            "subject_ref": {"type": "string"},
            "receipt_path": {"type": ["string", "null"]},
            "data": {"type": "object"},
            "warnings": {"type": "array", "items": {"type": "string"}},
            "errors": {"type": "array", "items": {"type": "object"}}
        },
        "additionalProperties": False
    },
)
write_tsv(
    R4 / "acceptance" / "traceability-matrix.tsv",
    ["requirement", "acceptance", "work_orders", "oracle_ids", "receipt_schema", "tests", "receipts"],
    [[r["req"], ",".join(r["acceptance"]), ",".join(r["work_orders"]), ",".join(r["oracle_ids"]), r["receipt_schema"], r["tests"], ",".join(r["receipts"])] for r in trace_rows],
)
DECISION_ALIASES = {
    "ADOPT_FORMAL": "ADOPT_FORMAL",
    "ADOPT": "ADOPT_FORMAL",
    "ADOPT_READONLY": "ADOPT_READONLY",
    "ADOPT_QUALIFY": "ADOPT_QUALIFY",
    "QUALIFY_BEFORE_ENABLE": "ADOPT_QUALIFY",
    "ADOPT_WORKFLOW": "ADOPT_QUALIFY",
    "OBSERVE_QUALIFY": "OBSERVE_ONLY",
    "QUARANTINE_OBSERVE": "OBSERVE_ONLY",
    "BUILD_REQUIRED": "BUILD_REQUIRED",
    "REUSE": "REUSE_NATIVE",
    "REUSE_NATIVE": "REUSE_NATIVE",
    "REUSE_GOVERNANCE": "REUSE_NATIVE",
    "ADOPT_IMPL_OR_EVIDENCE": "REUSE_NATIVE",
    "PRESERVE_UNMANAGED": "PRESERVE_EXISTING",
    "PRESERVE_INACTIVE": "PRESERVE_EXISTING",
    "LEGACY_MANUAL_ONLY": "LEGACY_MANUAL_ONLY",
    "DONOR_ONLY_NO_EXECUTE": "DONOR_REFERENCE",
    "DONOR_SECONDARY": "DONOR_REFERENCE",
    "DEFER_FUTURE": "DEFER_FUTURE",
    "DEFER_REFERENCE": "DEFER_FUTURE",
    "DEFER_OPTIONAL": "DEFER_FUTURE",
    "DEFER_FUTURE_SPEC": "DEFER_FUTURE",
    "DEFER_OWNER_ONLY": "DEFER_FUTURE",
    "REJECT_AS_DEPENDENCY": "REJECT_AS_DEPENDENCY",
    "REJECT_FOR_V01": "REJECT_AS_DEPENDENCY",
    "EVIDENCE_ONLY": "EVIDENCE_ONLY",
    "UPSTREAM_ONLY": "EVIDENCE_ONLY",
}
DECISION_ENUM = {
    "ADOPT_FORMAL", "ADOPT_READONLY", "ADOPT_QUALIFY", "OBSERVE_ONLY",
    "BUILD_REQUIRED", "REUSE_NATIVE", "PRESERVE_EXISTING",
    "LEGACY_MANUAL_ONLY", "DONOR_REFERENCE", "DEFER_FUTURE",
    "REJECT_AS_DEPENDENCY", "EVIDENCE_ONLY",
}
CLOSURE_BY_DECISION = {
    "ADOPT_FORMAL": "V01_PRODUCT_SCOPE",
    "ADOPT_READONLY": "V01_PRODUCT_SCOPE",
    "ADOPT_QUALIFY": "V01_PRODUCT_SCOPE",
    "BUILD_REQUIRED": "V01_PRODUCT_SCOPE",
    "OBSERVE_ONLY": "OBSERVE_ONLY",
    "REUSE_NATIVE": "V01_TOOLCHAIN_OR_NATIVE",
    "PRESERVE_EXISTING": "PRESERVED_UNMANAGED",
    "LEGACY_MANUAL_ONLY": "LEGACY_MANUAL_ONLY",
    "DONOR_REFERENCE": "DONOR_REFERENCE_ONLY",
    "DEFER_FUTURE": "FUTURE_NOT_V01",
    "REJECT_AS_DEPENDENCY": "REJECTED_NO_DEPENDENCY",
    "EVIDENCE_ONLY": "EVIDENCE_ONLY",
}
tool_rows = []
for x in tools:
    assert x[6] in DECISION_ALIASES, f"unmapped tool decision {x[6]} on {x[0]}"
    decision = DECISION_ALIASES[x[6]]
    assert decision in DECISION_ENUM
    closure = CLOSURE_BY_DECISION[decision]
    tool_rows.append(
        [x[0], x[1], x[2], x[3], x[4], x[5], decision, closure,
         "yes" if closure == "V01_PRODUCT_SCOPE" else "no",
         x[7], x[8], x[9]]
    )
write_tsv(
    R4 / "acceptance" / "tools-technologies.tsv",
    ["id", "name", "type", "version_or_snapshot", "source_basis", "role", "decision", "closure_class", "in_v01_dependency_closure", "qualification_status", "evidence_locator", "anti_downgrade_or_gate"],
    tool_rows,
)
write_tsv(
    R4 / "acceptance" / "risks-blockers.tsv",
    ["id", "risk_or_blocker", "severity", "status", "mitigation_or_boundary", "work_orders", "exit_gate"],
    [list(x) for x in risks],
)
write_tsv(
    R4 / "acceptance" / "stages.tsv",
    ["stage", "name", "execution", "required_receipts", "exit_gate", "owner_intervention"],
    [list(x) for x in stages],
)
write_tsv(
    R4 / "acceptance" / "autonomy-loop.tsv",
    ["node", "action", "required_input_or_effect", "fail_closed_condition", "receipt"],
    [list(x) for x in workflow_loop],
)
write_tsv(
    R4 / "acceptance" / "future-intents.tsv",
    ["id", "source_intent", "intent_summary", "source_refs", "disposition", "boundary"],
    [list(x) for x in future_intents],
)
write_tsv(
    R4 / "acceptance" / "contracts.tsv",
    ["name", "contract"],
    [[c["name"], c["rule"]] for c in contracts],
)
write_tsv(
    R4 / "acceptance" / "domain-terms.tsv",
    ["term", "meaning"],
    [[t["term"], t["meaning"]] for t in domain_terms],
)
write_tsv(
    R4 / "acceptance" / "owners-raci.tsv",
    ["role", "actor", "responsibility", "write_authority", "gate"],
    [
        ["Owner", "single human Owner", "intent, scope, budget, safety exceptions, product release authorization", "final decision only", "reserved"],
        ["Maker / canonical writer", "main agent", "sole writer to R4 acceptance/blueprint/bundle/active manifests", "single writer per artifact", "receipts + diff"],
        ["Research lanes", "Lane A/B/C read-only subagents", "intent, tools coverage and destructive review", "none", "return findings; main integrates"],
        ["Controller", "separate main-agent loop role or thin controller process", "schedule inside lease, enforce locks/quiesce, verify receipts, stop/rollback; never trusts self-asserted PASS", "loop state/receipts only; no artifact content", "fail-closed"],
        ["Independent reviewer", "fresh-context reviewer", "read-only review bound to subject digest", "none", "PASS required"],
        ["AES Assurance", "AES/PA/CKRS toolchain", "structural checks, bundle/import, independent exact-set verification", "verification receipts only", "fail-closed"],
        ["Publisher", "Owner-authorized git credential", "push after gates, fresh-clone readback", "commit/push only after PASS", "secret scan + readback"],
    ],
)
receipt_fields = [
    ["schema_version", "yes", "integer 2 for CMITPReceiptV2"],
    ["kind", "yes", "named receipt type"],
    ["subject_ref", "yes", "candidate/artifact path + digest"],
    ["candidate_sha256", "yes", "SHA-256 of complete candidate/tree (or explicitly UNAVAILABLE only for NOT_RUN)"],
    ["run_id", "yes", "unique bounded execution id"],
    ["captured_at", "yes", "UTC ISO-8601; never secret"],
    ["phase/stage", "yes", "S0-S7 / L0-L6"],
    ["actor", "yes", "Owner/maker/lane/controller/tool/reviewer/publisher"],
    ["producer", "yes", "exact command or role that produced the receipt"],
    ["environment_ref", "yes", "host/version/CODEX_HOME masked ref; no credential content"],
    ["tool_version", "yes", "exact toolchain/binary/plugin version where applicable"],
    ["oracle_id", "yes", "ID from acceptance/oracles.tsv"],
    ["test_id", "yes", "AC/test identifier or command id"],
    ["command_or_operation", "yes", "semantic action, no secret in argv"],
    ["input_digest", "yes", "SHA-256 of canonical inputs or artifact bytes"],
    ["output_digest", "yes", "SHA-256 of output artifact bytes"],
    ["observed_at", "yes", "UTC ISO-8601 observation time"],
    ["exit_code", "yes", "integer; no exit means NOT_RUN/UNKNOWN"],
    ["result", "yes", "PASS/FAIL/HOLD/UNKNOWN/NOT_RUN; never inferred from absence"],
    ["raw_evidence", "yes", "relative path to readable raw; UNAVAILABLE only when result is NOT_RUN/UNAVAILABLE with reason"],
    ["error_class", "when_failed", "fail-closed; RCA required"],
    ["claims", "yes", "TEST_ENV_ONLY / OBSERVED / NOT_RUN / UNAVAILABLE; never upgrade"],
]
write_tsv(
    R4 / "acceptance" / "receipt-contract.tsv",
    ["field", "required", "rule"],
    receipt_fields,
)

owner_auth = {
    "schema_version": 1,
    "kind": "CMITPR4OwnerAuthorization",
    "authorization_id": "CMITP-v0.1.0-R4-OWNER-EXPLICIT-2026-12-26",
    "authority_class": "OWNER_EXPLICIT",
    "actor": "Owner",
    "source": "user:2026-12-26-r4-ambp-authorization",
    "owner_request_ref": "report/r4/OWNER-REQUEST.md",
    "owner_request_sha256": file_meta(ROOT / "report/r4/OWNER-REQUEST.md")["sha256"],
    "construction_lease_ref": "report/r4/construction-lease.json",
    "construction_lease_sha256": file_meta(ROOT / "report/r4/construction-lease.json")["sha256"],
    "statement_summary": (
        "Owner 授權整合 R3 研究、方案與討論，沿 OpenCode Go 官方 Responses 直連／Legacy 僅 baseline A 與手動 fallback 路線，"
        "以多代理、AES/CKRS/PA-ASES 與 JIT orchestration + HARNESS + LOOP + 動態 DAG 編制完整可執行 AMBP 並自檢修補；"
        "授權使用 OpenCode Go key 做必要 direct 實測、使用 GitHub 憑證發布證據，且預先授權修補升級新版 AMBP 升格為主用＋可執行施工。"
    ),
    "authorized_scope": {
        "amppgmbp_authoring_and_self_repair": True,
        "official_direct_route_sole_formal": True,
        "legacy_loopback_baseline_a_or_manual_fallback_only": True,
        "opencode_go_key_for_necessary_direct_tests": True,
        "github_credential_for_evidence_and_artifact_publication": True,
        "authorized_construction_scope_state": "OPEN",
        "authorized_promotion_target": "ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION",
        "product_release_state": "NOT_RELEASED",
        "product_reimplementation_authorized_under_this_ambp": True,
        "real_host_config_mutation_exercised_by_this_authoring_turn": False,
        "paid_tests_used": [
            "direct-route-r4.json: low/high/max text and two-tool emission, full-conversation tool-result continuation"
        ],
    },
    "reserved_owner_decisions": [
        "product RELEASED declaration",
        "secret value rotation/revocation or OS-native credential store migration",
        "sandbox/approval/security downgrade or secret-boundary exception",
        "scope change away from official Responses direct / no-auto-fallback",
        "real-host mutation outside the downstream transactional construction lease",
        "budget/quota increase or multi-key quota workaround",
    ],
    "non_claims": [
        "R4 is a primary executable-construction AMBP admission, not implemented CMITP software",
        "R4 OPEN does not declare the product RELEASED or grant automatic real-host mutation",
        "R4 OPEN does not convert HTTP smoke into Desktop/Hermes native E2E, A/B gain or formal J5",
    ],
    "rollback": "R4 is additive documentation/evidence; revert the R4 commit to restore previous active pointers; R3 historical copy is retained at AMBP/history/r3-ADMISSION.json.",
}
write_json(R4 / "OWNER-AUTHORIZATION.json", owner_auth)

components = list(r3.get("components", [])) + [
    {"name": "R4 Acceptance & Evidence Ledgers", "role": "唯一意圖→需求→AC→WO→oracle→receipt trace、tool/risk/future-intent/autonomy governance"},
    {"name": "Independent Reviewer / AES Assurance", "role": "fresh-context read-only review 與 local exact-set structural assurance；不得自簽.product release"},
]

non_goals = list(r3.get("non_goals", [])) + [
    "不得將 R4 construction OPEN 宣稱為產品 RELEASED 或正式 J5",
    "不得為降低施工難度而刪除 R3 原始需求／AC／歷史檔；變更必須新 revision",
    "不得把 HTTP smoke 或 catalog boolean 升格為 Native E2E／Code Mode／Subagent／A/B 增益",
    "不得把 API Key、Authorization header 或 token 寫入 config/repo/log/argv/receipt/backup",
    "不得以多 Key 配額規避、自動供應替換或未授權付費路由維持可用性",
]

sources = {
    "mission_id": "cmitp-v0.1.0-ambp-research",
    "revision": "2026.12.26-cmitp-v010-r4-full-executable",
    "base_ref": r3_bundle_digest,
    "target_ref": "github:shw097-team/CMITP@main",
    "acceptance_ref": "AMBP/ADMISSION.json",
    "scope_ref": "CMITP-MVP-BP-001/R4-FULL-SCOPE-CONSTRUCTION-OPEN",
    "turns": turns,
    "attachments": [file_meta(SRC / "CMITP v0.1.0_方案.md"), file_meta(SRC / "CMITP v0.1.0_討論.md")],
    "non_goals": non_goals,
    "requirements": requirements,
    "domain_terms": domain_terms,
    "components": components,
    "contracts": contracts,
    "hosts": hosts,
    "dag": dag,
    "acceptance_cases": acceptance,
    "owner_intent_anchors": owner_anchors,
    "atoms": [
        {"atom_id": x[0], "modality": x[4], "quote": f"{x[1]}: {x[2]}", "refs": x[3]}
        for x in intents
    ],
    "r4_policy": r4_policy,
    "r4_counts": {
        "inherited_from_r3": {
            "requirements": len(r3["requirements"]),
            "acceptance_cases": len(r3["acceptance_cases"]),
            "work_orders": len(r3["dag"]),
        },
        "added_in_r4": {
            "requirements": len(r4_requirements),
            "acceptance_cases": len(r4_acceptance),
            "work_orders": len(r4_dag),
        },
        "total": {
            "requirements": len(requirements),
            "acceptance_cases": len(acceptance),
            "work_orders": len(dag),
            "contracts": len(contracts),
            "intents": len(intents),
            "outcomes": len(outcomes),
            "tool_ledger_rows": len(tools),
            "risk_rows": len(risks),
        },
    },
    "r4_evidence_refs": {
        "host_readonly_inventory": "report/r4/evidence/host-readonly-inventory.json",
        "direct_route_probe": "report/r4/evidence/direct-route-r4.json",
        "toolchain_readback": "report/r4/evidence/toolchain-readback.json",
        "native_cli_probe": "report/r4/evidence/native-cli-probe.json",
        "native_cli_sandbox_failure": "report/r4/evidence/native-cli-probe-sandbox-network-failure.json",
        "native_cli_policy_blocked_tool_probe": "report/r4/evidence/native-cli-tool-probe-write.json",
    },
}
write_json(R4 / "sources.json", sources)

traceability = {
    "schema_version": 1,
    "kind": "CMITPR4TraceabilityMatrix",
    "mission_id": sources["mission_id"],
    "revision": sources["revision"],
    "base_ref": r3_bundle_digest,
    "note": "R3 rows retained verbatim unless explicitly extended with R4 AC/WO; all mappings are design obligations. No receipt exists until executed.",
    "counts": {
        "requirements": len(requirements),
        "acceptance": len(acceptance),
        "work_orders": len(dag),
        "rows": len(trace_rows),
    },
    "topological_order": topo,
    "rows": trace_rows,
}
write_json(R4 / "traceability.json", traceability)

master = f"""# CMITP v0.1.0 — R4 完整可執行 AMBP Master Blueprint

> **Revision:** `{sources["revision"]}`  
> **Base:** R3 bundle `{r3_bundle_digest}`  
> **AMBP target after independent review:** `ADMITTED_FOR_AMBP_EXECUTION_CONSTRUCTION` / construction target `OPEN`; active state is read only from `AMBP/ADMISSION.json`; product `RELEASED` = **false / NOT_RELEASED**  
> **Route:** Codex → OpenCode Go official Responses direct `{r4_policy["direct_route_endpoint"]}` → `deepseek-v4.1-flash`; Legacy Loopback = baseline A / Owner manual fallback only, no automatic fallback.  
> **Single canonical writer:** main agent; research lanes read-only; independent review read-only.

## 1. Decision and two-axis gate

This R4 AMBP is the primary executable-construction package for CMITP v0.1.0. It preserves R3 history and all 46 R3 requirements, then adds R4 governance, interface, portable Responses, credential, capability and autonomy requirements. Source long-term intents are preserved only in a non-normative future-intents register; they do not invent product/AMBP versions or add v0.1 acceptance gates. **Construction OPEN** means this v0.1 AMBP, DAG, contracts, evidence boundaries, toolchain and authorization are complete enough to begin implementation. It does **not** mean the product is implemented, qualified, accepted or released. **Product RELEASE_READY** requires every necessary implementation/qualification/release acceptance case and independent AES/FDE local assurance; absent that, the product remains `CANDIDATE/HOLD/NOT_RELEASED`.

## 2. 完整可執行 AMBP 套件標準（本修訂操作化）

本修訂以「完整可執行 AMBP」為完整度門檻：套件必須自足、可追溯、可測試並可直接進入下游施工；這不是產品發布聲明。套件必須包含：

1. a self-contained master blueprint and four PACKs;
2. source map and intent ledger separating Owner explicit/context/question, AI proposal, conflict and supersession;
3. requirements, acceptance cases, work orders, dependency DAG, and requirement→AC→WO→oracle→receipt trace;
4. named tool/technology/selection/workflow/open-source ledger with negative dependency closure;
5. risk/blocker ledger, capability promotion matrix, non-normative future-intent register, autonomy loop and receipt contract;
6. actual local evidence, source-reverse check, destructive gap tests, regression, self-repair and fresh-context independent review;
7. byte-verifiable bundle/manifests and public-clone readback.

## 3. Counts

| Dimension | Count |
|---|---:|
| Intent atoms | {len(intents)} |
| Outcomes | {len(outcomes)} |
| Requirements | {len(requirements)} |
| Acceptance cases | {len(acceptance)} |
| Work orders | {len(dag)} |
| Contracts | {len(contracts)} |
| Tool/workflow/OSS ledger rows | {len(tools)} |
| Risk/blocker rows | {len(risks)} |
| R3 inherited REQ/AC/WO | 46 / 61 / 24 |
| R4 added REQ/AC/WO | {len(r4_requirements)} / {len(r4_acceptance)} / {len(r4_dag)} |

## 4. Architecture in one view

```text
OWNER
  └─ CMITP thin management pack (local, intermittent; no daemon)
       ├─ inspect / plan / install / doctor / rollback / launch
       ├─ config/models.json + config/deepseek-go.config.toml
       ├─ cmitp.lock.json + state/receipts
       └─ credential launcher (env only; no secret persisted)

Desktop Codex / Hermes Codex
  └─ official direct: https://opencode.ai/inference/go/openai/v1/responses
       └─ OpenCode Go official Gateway
            └─ deepseek-v4.1-flash (DeepSeek V4.1 Flash 1214, DOCUMENTED_ALIAS)

Legacy desktop_router / OpenCodeX / 127.0.0.1:10102
  └─ baseline A / Owner manual fallback only; never selected by direct profile; no auto fallback
```

## 5. Implementation interface (fixed for downstream construction)

```text
CMITP/
  README.md
  cmitp.lock.json
  config/models.json
  config/deepseek-go.config.toml
  scripts/cmitp.ps1
  tests/qualification/
```

Local state root: `%LOCALAPPDATA%/CMITP/{{releases,state,backups,receipts}}`; effective Codex home is discovered per host, never assumed. Commands: `inspect`, `plan`, `install`, `doctor`, `rollback`, `launch`; all emit machine-readable JSON when `-Json` is supplied and return deterministic exit codes: `0` success/no-op, `2` usage/input error, `3` fail-closed gate/unsupported, `4` conflict/mutation not applied, `5` rollback/recovery required. Receipts follow `acceptance/receipt-contract.tsv`.

## 6. Stage and autonomous loop

{md_table(["Stage", "Name", "Exit focus", "Owner intervention"], [[s[0], s[1], s[4], s[5]] for s in stages])}

The loop is S0→S7 within one governed construction; phases sequence work and never remove remaining final-scope obligations. Routine steps require no Owner prompt; release, secrets, safety exceptions, scope changes and budget exceptions are reserved. See `04-implementation-verification.md` and `acceptance/autonomy-loop.tsv`.

## 7. Key hard boundaries

- Only official direct is formal. Direct resolved route must never be `/zen/go/v1`, `desktop_router`, or `127.0.0.1:10102`.
- Secrets never appear in config, repo, argv, logs, backups or receipts; child/grandchild/MCP/hook canary is required.
- v0.1 uses `env_key=OPENCODE_API_KEY`; auth command/bearer-token conflict and multi-key quota workaround are forbidden.
- Portable Responses `previous_response_id` is observed unsupported; full conversation replay (including tool calls/results) is required.
- Unproven capabilities stay `false/null/observe`; metadata or single HTTP emission is not native qualification.
- Every external tool/technology decision is named in the ledger; rejected/deferred options are not dependency closure.
- Product `RELEASED` requires all necessary ACs, independent AES Assurance and Owner release authorization.

## 8. Claim ceiling of this document

This is a construction-admissible blueprint and evidence package. It does not claim implemented product software, Desktop/Hermes native E2E, Apply Patch/Code Mode/Subagent/Compaction qualification, A/B gain, formal J5, host attestation or product `RELEASED`. All such items are `NOT_RUN/HOLD` until their oracles execute.
"""
write_text(R4 / "MASTER-BLUEPRINT.md", master)

pack01 = f"""# PACK01 · 意圖、成果、衝突與非目標（R4）

> Scope: CMITP v0.1.0 full-scope executable-construction AMBP; activation state is read from `AMBP/ADMISSION.json`; product `NOT_RELEASED`; canonical writer = main agent.

## 1. Owner intent atoms（原文/定位/分類）

{md_table(["ID", "意圖", "說明", "來源定位", "分類", "Outcome"], [list(x[:3]) + [x[3], x[4], x[5]] for x in intents])}

## 2. Outcomes

{md_table(["ID", "Outcome", "Intent refs"], [list(x) for x in outcomes])}

## 3. Source-attributed Owner context and constraints

{md_table(["ID", "Role", "Text", "Refs"], [[a["id"], a["role"], a["text"], "; ".join(a["refs"])] for a in owner_anchors])}

## 4. Explicit turns and supersession

{md_table(["Turn", "Role", "Text", "Refs"], [[t["id"], t["role"], t["text"], "; ".join(t.get("refs", []))] for t in turns])}

## 5. Non-goals / anti-downgrade boundaries

{chr(10).join("- " + x for x in non_goals)}

## 6. Non-normative source future intents（非本次版本／驗收）

{md_table(["ID", "來源意圖", "說明", "來源", "處置", "邊界"], [list(x) for x in future_intents])}
"""
write_text(R4 / "blueprint" / "01-intent-outcomes.md", pack01)

pack02 = f"""# PACK02 · 領域需求（R4）

> 本檔索引唯一 R4 source ledger；不自行縮小 R3 46 條需求。

## 1. Requirements

{md_table(["ID", "Stage", "Intents", "Requirement"], [[r["id"], req_stage_map[r["id"]], req_intent_map[r["id"]], r["text"]] for r in requirements])}

## 2. Domain terms

{md_table(["Term", "Meaning"], [[t["term"], t["meaning"]] for t in domain_terms])}

## 3. Two-axis admission semantics

- `CONSTRUCTION_OPEN`：AMBP 自足、來源/工具鏈/授權/可行性與必要契約齊備，可在授權 lease 內實作施工。
- `PRODUCT_RELEASE_READY`：所有必要實作、Native E2E、A/B、獨立 AES Assurance 與 Owner release 授權通過；本 R4 不宣稱達成。
"""
write_text(R4 / "blueprint" / "02-domain-requirements.md", pack02)

pack03 = f"""# PACK03 · 架構、契約與宿主（R4）

## 1. Components

{md_table(["Component", "Role"], [[c["name"], c["role"]] for c in components])}

## 2. Contracts

{md_table(["Contract", "Rule"], [[c["name"], c["rule"]] for c in contracts])}

## 3. Host bindings

{md_table(["Host", "Role", "State"], [[h["host"], h["role"], h["state"]] for h in hosts])}

## 4. Product interface contract

`CMITP/README.md`, `CMITP/cmitp.lock.json`, `CMITP/config/models.json`, `CMITP/config/deepseek-go.config.toml`, `CMITP/scripts/cmitp.ps1`, `CMITP/tests/qualification/`. State under `%LOCALAPPDATA%/CMITP/`; JSON receipts per `acceptance/receipt-contract.tsv`; deterministic exit codes 0/2/3/4/5. Launcher owns credential injection into the minimal child environment; no secret in config/argv/log/receipt.

Command arguments, stream behavior, write effects, receipt names, and exit codes are fixed by `acceptance/cli-interface.tsv`; the `--json` envelope schema is `acceptance/cli-json-envelope.schema.json`.

{md_table(["Command", "Required args", "Optional args", "Writes", "stdout/stderr/JSON", "Exit", "Receipt"], [list(x) for x in cli_interface_rows])}

## 5. Architecture and data-flow constraints

- Management plane is local, intermittent, single-writer; execution plane is native Codex plus official OpenCode Go Gateway.
- No CMITP daemon, gateway, model router, task orchestrator, vault or Codex fork.
- Direct route = `[model_providers.opencode-go]`, base `{r4_policy["direct_route_endpoint"]}`, `env_key={r4_policy["direct_env_key"]}`, `wire_api=responses`; Codex appends `/responses`.
- Portable Responses continuation uses full conversation input when `previous_response_id` is unsupported; preserve tool results, session header and stable prefix.
- Legacy provider definitions may remain in config, but effective direct route/selection/request trace must not use them; manual fallback is a separate trusted transaction.
"""
write_text(R4 / "blueprint" / "03-architecture-contracts.md", pack03)

pack04 = f"""# PACK04 · 施工、驗收、LOOP 與交付（R4）

## 1. Stage plan

{md_table(["Stage", "Name", "Execution", "Receipts", "Exit gate", "Owner intervention"], [list(x) for x in stages])}

## 2. Work orders and DAG

{md_table(["WO", "Depends", "Write scope", "Expected / oracle"], [[d["task_id"], d["depends_on"], d["write_scope"], d["expected"]] for d in dag])}

## 3. Acceptance cases

{md_table(["AC", "Expected", "Phase"], [[a["id"], a["expected"], ("CONSTRUCTION_OPEN_AUDIT" if a["id"] in pre_open_ac else ("RELEASE_GATE" if a["id"] in release_ac else "IMPLEMENTATION_QUALIFICATION"))] for a in acceptance])}

## 4. Autonomous loop

{md_table(["Node", "Action", "Required input/effect", "Fail-closed condition", "Receipt"], [list(x) for x in workflow_loop])}

## 5. Receipt contract

{md_table(["Field", "Required", "Rule"], receipt_fields)}

## 6. Non-claims and stop conditions

- No product RELEASED claim from R4 OPEN.
- Any secret leakage, R3/archive overwrite, missing raw receipt, unsupported platform without fail-closed handling, effective route to loopback, or unverified capability promotion stops the stage.
- Unverified capabilities stay `UNVERIFIED_PENDING` (false/null/observe); confirmed unsupported core capabilities require HOLD plus an explicit Owner revision/waiver; no hidden permanent HOLD.
"""
write_text(R4 / "blueprint" / "04-implementation-verification.md", pack04)

write_text(
    R4 / "README.md",
    """# CMITP v0.1.0 — R4 完整可執行 AMBP (activation state per AMBP/ADMISSION.json)

- Master blueprint: `MASTER-BLUEPRINT.md`
- Four PACKs: `blueprint/01-intent-outcomes.md` … `04-implementation-verification.md`
- Canonical machine sources: `sources.json`; traceability: `traceability.json`
- Acceptance ledgers: `acceptance/*.tsv`
- Oracles / CLI interface: `acceptance/oracles.tsv`, `acceptance/cli-interface.tsv`, `acceptance/cli-json-envelope.schema.json`
- Non-normative source future intents: `acceptance/future-intents.tsv` (not AMBP/product versions or v0.1 gates)
- Evidence: `evidence/*.json`; verification: `verification/`
- Audits: `audits/*.md`; independent review: `reviews/`
- Compiled PA bundle: `bundle/` (six validated members; bundle `scope_state=OPEN` is an AMBP artifact, not active product release)

Status: Owner-authorized R4 AMBP package; active admission/activation state is authoritative only in `AMBP/ADMISSION.json` and requires fresh independent review PASS. Product `NOT_RELEASED`. R3 history is preserved; this revision is additive.
""",
)

print(
    json.dumps(
        {
            "revision": sources["revision"],
            "requirements": len(requirements),
            "acceptance": len(acceptance),
            "work_orders": len(dag),
            "contracts": len(contracts),
            "tools": len(tools),
            "risks": len(risks),
            "trace_rows": len(trace_rows),
            "topological_order_count": len(topo),
        },
        ensure_ascii=False,
        indent=2,
    )
)
