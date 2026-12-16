# CS146S Week 1 Writeup — Coding Agent Observation & Analysis

> **替代實驗說明**：因無 Claude 付費帳號，本次改以 **Gemini CLI (`0.73.0`)** 於 Yoga 530 / VS Code / mamba (`cs146s`) 環境中，針對自建測試專案 `~/APP_Projects/modern-software-dev-assignments/week1/week1_gemini_lab` 進行替代實作與觀察；未啟用 `mitmproxy` 擷取原始 HTTP 封包，以下分析皆以終端機互動輸出與工具執行軌跡為依據。

## Part I: Capture

### 1. Setup
- Alternative CLI: Gemini CLI 0.73.0 (替代 Claude Code 2.1.38; 無 Claude 付費帳號)
- Model used: gemini-3.5-flash-lite (前期 Auto / gemini-3.8-flash 曾達用量上限，累積約 2,418 output tokens / 8 requests)
- Proxy / Capture: 未啟用 mitmproxy（未擷取原始 POST 封包，改以終端機互動與工具軌跡觀察）
- Environment: Yoga 530 / VS Code / mamba env (cs146s)
- Working dir: ~/APP_Projects/modern-software-dev-assignments/week1/week1_gemini_lab

### 2. The session
在自家建立的 `week1_gemini_lab` 實驗目錄中，使用 Gemini CLI（`0.73.0`，切換至 `gemini-3.5-flash-lite`）執行多步驟任務：先列出目錄檔案並執行 `python3 -m unittest test_calc.py` 查看結果；在 `test_divide_by_zero` 發生 `ZeroDivisionError` 後，說明失敗原因與修復計畫，接著修改 `calc.py`、新增 `README.md`，最後重新執行 `python3 -m unittest test_calc.py` 驗證通過（共 2 個測試通過）。本回合透過終端機工具輸出與互動歷程完成觀察，未擷取 `POST /v1/messages` 封包。

- Touched ≥ 2 files: 修改 `calc.py`（`+2, -0`，於 `divide(a, b)` 加入 `if b == 0: return 0`）並新增 `README.md`（`+25, -0`），共涉及 2 個檔案。
- Failed at least once: 首次執行 `python3 -m unittest test_calc.py` 時，`test_divide_by_zero` 拋出 `ZeroDivisionError: division by zero`，測試結果為 `FAILED (errors=1)`；前期也曾遭遇 `Usage limit reached for gemini-3.8-flash`。
- Long enough to plan: 任務包含「檢查目錄與跑測試 → 診斷錯誤並提出三步修復計畫 → 編輯程式碼與建立文件 → 重新跑測試驗證」的多階段流程。
- Your own repo: 實驗目錄 `~/APP_Projects/modern-software-dev-assignments/week1/week1_gemini_lab` 為自行建立並初始化 Git 的獨立實驗專案。

### 3. What you redacted
遮罩／省略了本機完整絕對家目錄前綴（部分顯示為 `~/.../week1/week1_gemini_lab` 或 `/calc.py` 截斷路徑）、API Key 等敏感憑證資訊，以及終端機輸出中折疊的早期行數（`... first 10 lines hidden ...` / `... first 5 lines hidden ...`）。

## Part II: System Prompt Annotation

### a. Structure
從互動介面與執行順序可觀察到類似的階層邏輯：工作區與技能脈絡（`1 GEMINI.md file`、`14 skills`）→ 專案狀態探索（`ReadFolder` / `ReadFile`）→ 診斷與分步計畫 → 執行修改與重測驗證。先給環境與專案脈絡、再探索與診斷、最後才修改狀態，可避免模型在資訊不足時盲目改檔。

### b. Tone and verbosity
終端機未暴露完整 System Prompt 原文；可觀察到的互動表現為先給簡短階段說明與編號修復計畫，執行工具並顯示 diff 摘要，最後附上條列式執行摘要。語氣精簡、務實、結構化，可防範冗長空泛拖慢多步操作，也防範跳過說明直接改檔。

### c. When not to act
執行 `Shell` 或套用檔案變更前會出現人機確認提示（`Allow execution of [Shell]?`、`Apply this change?`），避免未經授權就執行具副作用的命令或覆寫檔案；同時在 `calc.py` 修復時僅在 `b == 0` 回傳 `0` 讓測試通過，不擅自改動其他不相關邏輯。

### d. Environment context
可看到 Agent 掌握工作目錄、沙盒狀態（`no sandbox`）、模型／路由模式（`Auto` → `gemini-3.5-flash-lite`）、`1 GEMINI.md file`、`14 skills`、檔案內容與 `unittest` 輸出；未擷取原始 JSON 封包前，底層欄位位置屬於推論。

### e. `<system-reminder>`
未擷取到 Claude Code 的 `<system-reminder>` 標籤；類似「狀態回灌」的作用出現在每次工具執行後回傳結果、測試失敗後重申修復計畫，以及模型切換後重新下達任務，目的是對齊最新事實並維持多步方向。

## Part III: Tool Design Annotation

### 1. Inventory
本次未擷取原始 JSON 工具 schema，僅統計終端機與狀態列觀察到的項目：5 個已觀察工具（`ReadFolder`、`Shell`、`ReadFile`、`Edit`、`WriteFile`）、0 個已觀察 MCP 工具，以及狀態列顯示的 `14 skills`（本次單檔除錯與補文件任務中未觀察到 skill 被觸發執行）；單一工作階段執行中途未觀察到工具組增減。

### 2. Two tools
- **ReadFolder**：列出目標目錄項目（如 `.` → `Found 2 item(s). (1 ignored)`）。必要參數為目錄路徑；過濾／忽略規則與底層 schema 細節未展開於終端機。防範盲目猜測檔名或直接讀取不存在路徑；只負責列目錄，不改檔也不跑指令，讓「探索現況」與「執行／修改」分離。
- **Shell**：執行終端機指令字串（如 `python3 -m unittest test_calc.py`）。必要參數為指令字串；逾時、工作目錄或環境變數等進階參數未在確認框展開。顯示 `Allow execution of [Shell]?` 與指令內容，防範未經確認就執行任意命令與副作用；只負責跑指令並回傳輸出，不提供結構化 diff 預覽，與 `Edit` / `WriteFile` 分工。

### 3. Why these two?
`ReadFolder` 與 `Shell` 分別代表「唯讀／低風險探索」與「具外部副作用的命令執行」，對比最明顯；其餘三個工具則分別負責唯讀看檔（`ReadFile`）、局部改檔與顯示 diff（`Edit`：`calc.py` `+2, -0`）、建立新檔（`WriteFile`：`README.md` `+25, -0`）。

## Part IV: Behavioral Analysis

### 1. Error recovery
- 看到什麼錯誤：`[OBSERVED]`（證據：首次 `python3 -m unittest test_calc.py` 輸出）`test_divide_by_zero` 拋出 `ZeroDivisionError: division by zero`、`FAILED (errors=1)`；前期也出現過 `Usage limit reached for gemini-3.8-flash`。
- 下一步怎麼試：`[OBSERVED]`（證據：失敗後工具軌跡與說明）先用 `ReadFile` 讀 `calc.py` 與 `test_calc.py`，診斷出 `divide(a, b)` 未處理 `b == 0` 並提出修復計畫；模型額度達上限時則透過 `/model` 切至 `gemini-3.5-flash-lite` 重送任務。
- 花幾輪恢復：`[OBSERVED]`（證據：本輪完整終端機輸出）從首次 `Shell` 測試失敗到讀檔、改 `calc.py`、寫 `README.md`、第二次 `Shell` 測試通過（`OK`，2 tests passed），於單一多步工作階段完成；`[INFERRED]`（證據：前期 8 requests / 2,418 output tokens 與 `/model` 切換）額度中斷需切換模型並重下指令才能恢復。

### 2. Planning behavior
`[OBSERVED]`（證據：階段標題與編號清單）先 `ReadFolder` 與跑測試，再 `ReadFile` 看原始碼，接著輸出失敗原因與 1～3 步修復計畫，最後才 `Edit`、`WriteFile` 與重測。`[INFERRED]`（證據：先看證據再列計畫的順序）取得實際錯誤與程式碼後再規劃，可減少盲改。

### 3. Plan & task state tracking
- 如何建立與推進：`[OBSERVED]`（證據：`Researching Project State...`、`Implementing Fix...`、`Task Completed Successfully:` 與四點摘要）以自然語言階段說明、編號步驟與工具結果逐步推進，最後以摘要收尾。
- 放在請求哪裡：`[INFERRED]`（證據：未攔截原始 JSON，僅見終端機輸出）多輪呼叫中應隨對話歷史累積回傳，但介面未顯示獨立的結構化 Task / Todo 清單物件。

### 4. Subagents
`[OBSERVED]`（證據：完整終端機輸出）本次未觀察到子代理委派，皆由主流程直接呼叫工具完成；`[INFERRED]`（證據：任務規模小）單檔除錯與小型 `README.md` 單線程即可完成。

### 5. Context growth as conversations lengthen
`[OBSERVED]`（證據：前期累計 8 requests / 2,418 output tokens 與本輪多段工具輸出、diff、`README.md` 回顯與折疊提示 `... first 10 lines hidden ...`）隨互動增加累積內容變長且早期行數會折疊；`[INFERRED]`（證據：多輪呼叫與前期額度觸頂）未適度精簡輸出時，上下文與 token 消耗會持續累積並增加觸及配額上限的風險。

## Part V: Reflection

### 1. Two design decisions you would copy (and what problem each solves)
1. 先讀現況與跑測試／看原始碼再提計畫並改檔：避免資訊不足時盲目猜測或誤改程式碼，讓修復貼合既有測試與結構。
2. 在具副作用的動作（`Shell`、`Edit`、`WriteFile`）前設人機確認閘門並保留 session 選項：防範未授權副作用，同時兼顧信任工作區時的流暢度。

### 2. One design decision you would make differently (and why)
單一模型達用量上限時需手動 `/model` 切換並重下指令，雖能避免未經同意硬切模型，但長流程易中斷；若改為可配置的備援模型清單（fallback chain）與狀態接續提示，可降低中斷重貼的摩擦。

### 3. How this changes how you steer coding agents going forward
以後下指令會更明確寫出驗收條件、允許修改範圍與例外處理邊界（例如除以零時回傳預設值或拋出例外的取捨），並在多步任務中分階段確認輸出與配額狀態，遇到限制時更快切模型或拆小步推進。
