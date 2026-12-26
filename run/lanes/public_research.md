# M3 公開資料初搜報告（LIMITED）

> 擷取日：2026-12-26。此檔記錄子代理 M3 的初始平台搜尋結果；後續 Main 的直接 HTTP 讀回補充見 `public_research_direct.md` 與 `../evidence/public-evidence.json`。

## 狀態

`LIMITED`：M3 的平台搜尋只在額度耗盡前完成 3 個查詢，取得 Codex／DeepSeek 官方資料；未完成 OpenCode Go、GitHub Issues、arXiv、影片、教學與獨立 benchmark 的完整覆蓋。因此 M3 不作廣泛共識裁決。

## 已取得線索

1. **Codex 0.180.0（2026-12-23）**：官方 Release／Changelog 新增 `--effort`、`--verbosity`、`--reasoning-summary`、長時 MCP 任務進度、turn 中 session 操作；`codex exec resume`/`fork` 保留已存 model/provider/effort。支持優先復用原生控制面，不自建 Reasoning Router、MCP Manager 或 Session Runtime。
2. **Codex MCP 文件**：standalone `codex mcp-server` 已移除，整合改用 app-server protocol；頁面無明確日期，只能作官方相容性證據。
3. **DeepSeek 1214（2026-12-14）**：模型發布早於門檻，屬必要背景；官方宣稱平行工具呼叫、較少等待工具結果、縮短 agent 端到端時間。DeepSeek Models/Pricing 列 `deepseek-flash`、1M context、384K output、tool calls、Responses、vision 等，但均為 DeepSeek 原廠 API，不能推導成 OpenCode Go 有效能力。
4. **尚未由 M3 證實**：OpenCode Go 的 Standard/Fast 模型 ID、Codex Responses Endpoint、有效 context/reasoning/tool/image 能力；arXiv 近期研究；GitHub 社群近期實作/Issue；影片與教學。

## M3 裁決

只可支持「Codex 原生能力優先、避免重造 reasoning/MCP/session 控制面」。不能支持任何關於 OpenCode Go×1214 有效能力、第三方工具共識或 CMITP 增益幅度的正面斷言；後續由 `public_research_direct.md` 補證。
