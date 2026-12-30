---
title: '把更大的工作交給 Claude Code：12 個技巧'
date: 2026-12-30
image: /images/AI筆記/how-to-hand-claude-code-bigger-work.jpg
category: AI筆記
tags: [Claude Code, 自我驗證, 對抗式審查, 雲端代理, 排程自動化]
description: '讓 Claude 有能力自行驗證它的工作成果。當你讓它能夠啟動應用程式、執行測試，並檢驗自己的論斷，它就不再只是修下一個 bug 的工具，而會成為能力強得多的問'
quote: '💡不要只因為你認為 Claude 會失敗，就習慣性地縮小任務。提出完整的要求，然後一起找出極限。'
action: '🎯完成大型任務後，找出一個你仍必須出手替 Claude 處理的地方並修正它，然後朝更大的目標前進。'
source_has_timestamps: false
---
## 一、12 個技巧的 4 階段實戰速查

1. 開工前：對齊意圖與拉高格局（技巧 2、3、4）
  * **拉高任務層級（技巧 2）**：不要只要求「修這一個 Bug」，而是提供完整現場資料（如整個 `crash-reports/` 與 commit 對應），請它追查所有根因並修復，最後反問「若要你每週自動做這件事，還缺哪些權限？」作為後續串接 Connectors 的清單。
  * **給目標與量化門檻，不寫死步驟（技巧 3）**：給出明確且偏樂觀的可量測指標（例如「20,000 筆匯出壓在 100 ms 內、輸出不變且測試全過」），執行過程長時可用 `/goal` 評估達標與否；只有發布流程等敏感步驟才需要規定做法。
  * **先讓 Claude 訪談你（技巧 4）**：大型任務動工前，先要它讀完程式碼後「一次問一題、從影響設計的關鍵決策問起、每題附上最佳猜測」，不熟程式碼時先加做「盲點掃描（blind spot pass）」。開工後要求它持續維護 `implementation-notes.md`，記錄任何偏離共識的權宜決定。

2. 執行中：建立自我驗證與確定性護欄（技巧 1、5、6、7、8）
  * **讓代理學會啟動並實測 App（技巧 1）**：測試全過不等於系統能跑。用 `/run-skill-generator` 讓它把啟動指令、token 與基本檢查寫成可複用的 Skill（commit 前務必人工看過），之後搭配 `/verify` 與桌面版 Browser 窗格實際操作驗證。
  * **用對抗式 Subagent 挑戰結論（技巧 5）**：針對關鍵程式碼，派第一個 subagent 找問題，再派**第二個全新隔離的 subagent 透過實際執行程式碼去推翻前者**，只保留禁得起實測的結論；遇到 race condition 可進一步要求用 TLA+ 建模重現。
  * **掛上 Stop Hook 強制收尾測試（技巧 6）**：在 repo 的 `.claude/settings.json` 設定 `Stop` hook 執行測試（失敗時 `exit 2`），防止它交出壞掉的建置。連續阻擋 8 次後系統會放行結束回合，若測試太慢則只跑核心子集。
  * **糾正兩次就規則化（技巧 7）**：第二次指出同一個錯誤時，直接寫進 `CLAUDE.md`（或將完整流程轉為 Skill），並反問「你當初需要看到什麼才能一次做對？」。`CLAUDE.md` 建議壓在 **200 行內**，換新模型時用 `/doctor prompt-audit` 清理過時規則。
  * **白話設定 Auto Mode 邊界（技巧 8）**：在個人 `~/.claude/settings.json`（專案層級會被忽略）設定 `soft_deny` 與 `allow`，務必保留 `"$defaults"`；雲端工作階段因讀不到本機設定，需同步把規則寫進 repo 根目錄的 `CLAUDE.md`。**絕對不可修改的目錄**不能只靠 `soft_deny`，必須在 repo 的 `.claude/settings.json` 加上權限拒絕規則（如 `Edit(data/tide-archive/**)`）。

3. 擴展規模：雲端非同步與例行自動化（技巧 9、10）
  * **耗時工作丟雲端（技巧 9）**：先 push 分支，透過桌面版 `Continue in cloud` 或終端機 `claude --cloud` 在獨立雲端副本執行，闔上筆電後用手機或網頁追蹤（本機執行則可用 `/rc` 遠端監看，雲端取回用 `claude --teleport`）；同時跑多個任務時可用 Projects（beta）由單一窗口統籌。
  * **排程消化反覆雜務（技巧 10）**：對無聊、易審查且做不完的雜務（如清 flaky tests、死碼、過期文件），用桌面版 Scheduled 或終端機 `/schedule` 設成每週雲端任務，要求附上「修改前失敗、修改後連續通過 20 次」的 draft PR 證明，沒找到就跳過不開 PR。

4. 收尾審查：自動化收斂與聚焦高風險（技巧 11、12）
  * **把 PR 推進到可合併狀態（技巧 11）**：先跑 `git status` 避免誤提交暫存檔或機密內容，再用 `/ship` 自動走完開 PR、修錯字、回覆審查意見與重跑檢查（務必關閉 auto-merge 並設定分支保護；公開 repo 需先手動 commit 並在終端機執行）。雲端 PR 則在 Changes 卡片開啟 `Auto-fix`。
  * **先問風險再讀 Diff（技巧 12）**：開 Diff 前先讓 Claude 條列「哪項變更錯了最難復原、每項跑了什麼檢查、漏了什麼沒測、做了哪些未明說的決定」，把人工審查集中在身分驗證、計費、刪除資料與資料遷移，其餘交給自動化驗證。中途想插話提問可用 `/btw`（`Cmd+;` / `Ctrl+;`），不汙染主對話脈絡。

## 如何把更大的工作交給 Claude Code

**原文標題：** How to hand Claude Code bigger work

**作者：** Addy Osmani

**日期：** 2026/12/27

**來源：** [https://addyo.substack.com/p/how-to-hand-claude-code-bigger-work](https://addyo.substack.com/p/how-to-hand-claude-code-bigger-work)

---

## 文章結構

```text
如何把更大的工作交給 Claude Code
├── 1. 教 Claude 如何執行並測試你的應用程式，這有助於驗證
├── 2. 把問題最有野心的完整版本交給 Claude
├── 3. 描述成果，把步驟留給 Claude
├── 4. 大型工作開始前，先讓 Claude 訪談你
├── 5. 用第二個 Claude 挑戰結論
├── 6. 用 Stop hook 觸發測試
├── 7. 同一件事糾正 Claude 兩次，就把它變成規則
├── 8. 用白話告訴 auto mode 什麼能做、什麼不能做
├── 9. 把耗時的工作移到雲端，然後闔上筆電
├── 10. 將反覆出現的雜務自動化
├── 11. 讓 Claude 把 pull request 準備到可以合併的狀態
├── 12. 在工作完成前，先決定你要審查什麼
└── 結語
```

---

我之前寫過自己如何使用 Claude Code，談到驗證（verification）、Projects，以及盡可能在雲端工作的威力。我也寫過代理式測試（agentic testing）。

這次讓我們更進一步，再多談一些技巧！你的目標應該是讓 Claude 有能力自行驗證它的工作成果。當你讓它能夠啟動應用程式、執行測試，並檢驗自己的論斷，它就不再只是修下一個 bug 的工具，而會成為能力強得多的問題解決者。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-01.jpg" alt="資訊圖表──我如何與 Claude Code 協作" width="720" style="max-width: 100%;">

以下是另外 12 個技巧。第一個著重於讓 Claude 能驗證自己，其餘則聚焦於如何交付更大的任務，同時保有掌控權。內容以桌面應用程式與雲端為主，終端機指令若有不同會另外註明。每個技巧都附有可直接複製貼上的片段。我建議你今天至少試一個，而且推薦從第一個開始！

## 1. 教 Claude 如何執行並測試你的應用程式，這有助於驗證

測試通過，不代表你的應用程式真的能啟動。也給 Claude 一個方法來測試這一點，但它得先學會你的應用程式如何啟動。如果專案比較複雜（例如需要 token、需要先啟動資料庫，或啟動指令不標準），可能要反覆嘗試幾次。而且，換一個新的工作階段（session）後，它可能又得重新摸索一遍。所以，給它一次性的學習時間，並讓它把學到的內容寫成一個技能（skill）。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-02.jpg" alt="資訊圖表──教 Claude 如何執行並測試你的應用程式" width="720" style="max-width: 100%;">

在一個很小的示範伺服器上，Claude 大約花了半分鐘，就寫出一個小巧的 skill，描述啟動指令、token 和一項基本測試。在反覆嘗試的過程中，它甚至發現：查詢一個不存在的港口（port）會讓整個伺服器掛掉。而在此之前，根本沒有人想過要問它這件事。

```text
/run-skill-generator
```

**小提醒：** 把 Claude 寫的 skill 提交（commit）到 repo 之前，記得先讀過一遍。你和團隊都會用到它，你們的 Claude 也會執行它，包括雲端上的那些。啟動方式寫成文件之後，就可以用 **/verify** 確認你的變更不只在測試中可行，在實際執行的應用程式裡也同樣可行。在桌面應用程式中，Claude 還能在 Browser 窗格開啟你的應用程式並逐一點擊操作，而你可以在旁邊看著它做。

文件：執行並驗證你的應用程式（Running and verifying your app）、預覽你的應用程式（Previewing your app）。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-03.jpg" alt="技巧 1 的 Claude Code 工作階段示意圖" width="720" style="max-width: 100%;">

驗證本身就是一個很大的主題，也是我建議團隊投入大量時間的地方。端對端測試（e2e tests）、功能地圖（feature maps）、性質測試（property tests）、TLA+、Lean，以及多代理對抗式審查（multi-agent adversarial reviews），都在這裡派上用場。它們都讓你有機會及早發現錯誤，在事情失控之前修好。給你的代理一個驗證自己工作的方法，產出品質就能大幅提升。

## 2. 把問題最有野心的完整版本交給 Claude

如果你對 Claude 說「修好這個當機問題」，你會得到一個被修好的當機問題。但你真正想要的，是一個不會當機的應用程式。

你可以直接這樣要求。但有個前提：你必須確保 Claude 看得到你所看到的東西。因此，重點應放在讓它能取得當機報告、知道哪個版本對應哪個 commit，以及重現問題的步驟。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-04.jpg" alt="資訊圖表──把問題最有野心的完整版本交給 Claude" width="720" style="max-width: 100%;">

在一個有 12 份當機報告的示範專案中，它把其中 11 份追溯到兩個根本原因，將兩者都重現並修復，還為兩種情況各寫了測試。它也說明最後一份當機報告它無法理解，並列出若要每週執行這項工作，它還需要哪些存取權限。

```text
Look at the crash reports in crash-reports/ and find the causes behind most of them. Reproduce each one, fix it, and show me it no longer happens. Then tell me what access you were missing, so that you could do this every week without me.
```

> **中文參考翻譯：** 查看 crash-reports/ 中的當機報告，找出造成其中大多數的原因。逐一重現、修復，並向我證明它不會再發生。然後告訴我你缺少哪些存取權限，讓你以後不需要我也能每週完成這件事。

不知道從哪裡開始？看看你上一次請它做的小事，然後把層級拉高一級。例如從「修好這個測試」提升為「修好我們所有不穩定的測試（flaky tests），並讓它們維持正常」；從「修好這個 bug」提升為「處理整個意見回饋佇列，修復並驗證每一個 bug」。

**小提醒：** 先挑單一領域，並仔細閱讀最初幾個修復。特別留意它對提示詞最後一句的回答，因為那基本上就是你接下來該串接的項目清單。（在桌面應用程式中，點選提示輸入框旁的 +，找到 Connectors。）

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-05.jpg" alt="技巧 2 的 Claude Code 工作階段示意圖" width="720" style="max-width: 100%;">

## 3. 描述成果，把步驟留給 Claude

我們很容易忍不住替 Claude 規定完整流程：做這個、把那個存成檔案、再啟動另一個代理等等，最後把結果給我。通常 Claude 會照著你指定的流程走，即使有更有效率的路徑也一樣。對於較大的任務，請描述你想要的成果、任何限制條件，以及如何判斷已經達成，其餘就保持開放。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-06.jpg" alt="資訊圖表──描述成果，把步驟留給 Claude" width="720" style="max-width: 100%;">

在我們的範例專案中，下面這個 CSV 匯出原本約需 3.2 秒。Claude 分析後發現三個瓶頸，將它最佳化到約 40 毫秒，同時驗證輸出結果完全相同。（注意，提示詞完全沒有提到瓶頸是什麼。）

```text
The CSV export in src/export.js is too slow. Get an export of 20,000 readings under 100 ms, with the same output as today and every test still passing. How you get there is up to you. Show me the times before and after.
```

> **中文參考翻譯：** src/export.js 中的 CSV 匯出太慢了。讓匯出 20,000 筆讀數的時間低於 100 毫秒，輸出要與現在相同，且所有測試仍須通過。怎麼做由你決定。請讓我看改善前後的時間。

**小提醒：** 這裡的數字發揮了很大的作用（因為 Claude 可以量測它，並反覆改進直到達標），所以儘管挑一個你自己都覺得偏樂觀的數字。執行時間較長時，可以使用 **/goal**，讓另一個模型告訴你是否已達成目標。如果沒有數字可用，就考慮其他比較基準（例如一個失敗的測試、一張螢幕截圖或先前的版本）。明確說明所有限制（例如「不要動這些檔案」）。只有在步驟真的很重要時才寫下步驟（例如發布版本）。

文件：給 Claude 一個可以執行的檢查（Give Claude a check to run）。更多類似的提示詞請見〈充分發揮 Opus 5.6〉（Getting the most out of Opus 5.6）。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-07.jpg" alt="技巧 3 的 Claude Code 工作階段示意圖" width="720" style="max-width: 100%;">

*▲ 示意圖。圖中的時間來自實際執行結果。*

## 4. 大型工作開始前，先讓 Claude 訪談你

大型任務中有許多你忘了提到的決定，而你往往要等到 Claude 已經替你做了決定才會發現。到那時，它基本上就是在猜。如果是小事，倒也無妨。但如果要執行好幾個小時，你絕對不會想到最後才發現，錯的正是第一個猜測。所以，讓它事先問你。

```text
I want to let customers download their tide history as CSV from this project. Before you plan or write anything, look at the code, then interview me about what’s still unclear. Ask one question at a time, start with the ones where my answer would change the design, and give me your best guess with each. Stop when the rest no longer matters, and sum up what we decided.
```

> **中文參考翻譯：** 我想讓客戶能從這個專案把自己的潮汐歷史紀錄下載成 CSV。在你規劃或撰寫任何東西之前，先看程式碼，然後就仍不清楚的地方訪談我。一次問一個問題，從我的答案會改變設計的問題開始，並為每個問題附上你的最佳猜測。當其餘問題已無關緊要時就停止，並總結我們的決定。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-08.jpg" alt="資訊圖表──大型工作開始前，先讓 Claude 訪談你" width="720" style="max-width: 100%;">

在前一個技巧的專案上，Claude 瀏覽了程式碼，它的第一個問題是：這個專案應該只負責產生檔案，還是也要處理客戶身分與下載方式？它已經附上自己的最佳猜測，所以很快就能回答。

**小提醒：** 趁你還在座位上時做這件事，然後把總結交給雲端工作階段。如果你對這份程式碼還不熟，先要求做一次「盲點掃描」（blind spot pass），這是 Thariq Shihipar 的說法：由 Claude 告訴你，有哪些事是你不知道自己不知道的。

而有些問題要等工作開始後才會浮現。你可以在提示詞中加上這段：

```text
Keep an implementation-notes.md as you go. If you have to depart from what we agreed, take the safer option, write down what you did and why, and carry on. Read that file first when you come back.
```

> **中文參考翻譯：** 過程中持續維護一份 implementation-notes.md。如果必須偏離我們先前的共識，就選擇較安全的做法，寫下你做了什麼以及原因，然後繼續進行。回來時先讀這個檔案。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-09.jpg" alt="技巧 4 的 Claude Code 工作階段示意圖" width="720" style="max-width: 100%;">

## 5. 用第二個 Claude 挑戰結論

當你要求 Claude 驗證自己的分析時，本質上是在請它驗證自己的假設。更好的做法是，把結論送給一個全新、隔離的子代理（subagent），要求它設法推翻這些結論。在技巧 1 的範例伺服器上，情況是這樣的：第二個 subagent 啟動了應用程式，並送出數個錯誤的請求。最後得到一份結論清單，大多附有實際執行過的指令，還修正了第一個 subagent 的幾項論斷。其中包括兩種讓伺服器當機的方法。

```text
Have one subagent list everything wrong with server.js. Then have a second, fresh subagent try to prove each finding wrong by running the code. Show me only the ones that survive, with what you ran.
```

> **中文參考翻譯：** 讓一個 subagent 列出 server.js 的所有問題。然後讓第二個全新的 subagent 透過執行程式碼，設法證明每項發現都是錯的。只給我看禁得起考驗的項目，並附上你執行了什麼。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-10.jpg" alt="資訊圖表──用第二個 Claude 挑戰結論" width="720" style="max-width: 100%;">

**小提醒：** 使用兩個 subagent 比一個昂貴，所以請留給關鍵程式碼。這個方法也能用於寫作：請第二個 subagent 找出缺乏依據的主張。在桌面應用程式中，Background tasks 窗格會顯示它們各自在做什麼。

如果 bug 與競爭條件（race condition）有關，例如兩個 worker 搶同一個工作，那就再進一步：要求 Claude 用 TLA+ 模擬，找出造成問題的事件順序，並在嘗試修復前先於真實程式碼中重現。更多內容請見我的文章〈為程式碼代理做測試〉（Testing for coding agents）。

文件：最佳實務（Best practices）。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-11.jpg" alt="技巧 5 的 Claude Code 工作階段示意圖" width="720" style="max-width: 100%;">

## 6. 用 Stop hook 觸發測試

加入一個 Stop hook，在 Claude 即將結束時執行測試。只要有任何測試失敗，它就會回頭修正問題。這樣可以避免你回來時看到一句「完成」，建置卻是壞的。

不過請注意，你必須確保 Stop hook 不會與你的提示詞衝突，而且一開始的測試一定要是能通過的。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-12.jpg" alt="資訊圖表──用 Stop hook 觸發測試" width="720" style="max-width: 100%;">

舉例來說，在一個簡單的範例專案中，Claude 被要求只能修改一個檔案，但修復其實需要動到第二個檔案。結果就陷入迴圈：Claude 堅守提示詞，Stop hook 則不斷阻擋，最後由 Claude Code 介入。

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          { "type": "command", "command": "npm test >&2 || { echo 'Tests failed'; exit 2; }" }
        ]
      }
    ]
  }
}
```

**小提醒：** 把它加到 `.claude/settings.json` 並 commit，這樣桌面應用程式和使用該單一 repo 的雲端工作階段都會執行它。（Project 中的討論串不會執行，所以在那裡要依靠你的 CI。）連續阻擋八次之後，Claude Code 會推翻下一次阻擋並結束該回合，這就是圖中顯示 9 的原因。請注意，每當 Claude 使用工具時，計數器就會重設。如果你的測試套件很慢，就只讓 Stop hook 執行其中一部分。請記住，測試只涵蓋你曾想到的情況，所以請連同第一個技巧一併考量。

文件：Stop hooks。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-13.jpg" alt="技巧 6 的 Claude Code 工作階段示意圖" width="720" style="max-width: 100%;">

## 7. 同一件事糾正 Claude 兩次，就把它變成規則

在對話中糾正，當下沒什麼問題，但誰知道下週開了新的工作階段會怎樣？你要重新輸入一次同樣的糾正嗎？所以，當你第二次糾正同一個問題時，該做的是：把它變成規則。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-14.jpg" alt="資訊圖表──同一件事糾正 Claude 兩次，就把它變成規則" width="720" style="max-width: 100%;">

在一個簡單的範例專案中，有一個舊的日期輔助函式（date helper）。Claude 的回應是：用一行寫出新 date helper 的名稱與路徑，並找出仍在使用舊 date helper 的檔案（它指出這很可能就是問題來源）。

```text
You used the old date helper again. Add a short rule to CLAUDE.md so this doesn’t happen next time, say where the new helper is, and show me the line before you save it.
```

> **中文參考翻譯：** 你又用了舊的 date helper。在 CLAUDE.md 加上一條簡短規則，避免下次再發生，寫明新的 helper 在哪裡，並在儲存前先讓我看那一行。

有些情況下，規則並不能解決問題，因為 Claude 只是缺少了某樣你手上有的東西。這一點你也可以直接問：

```text
What would you have needed to see to get this right the first time?
```

> **中文參考翻譯：** 你當初需要看到什麼，才能第一次就做對？

也許是 Claude 無法存取的日誌、工單或設計文件。只要整合一次這項資源，這個專案之後的任務就都能受益。

**小提醒：** 盡量讓 CLAUDE.md 保持在約 200 行以內（過長的 CLAUDE.md 效果會下降）。如果是完整流程，就改為要求它寫成 skill。兩者都放在你的 repo 裡，所以雲端工作階段也拿得到。你應該定期清理 CLAUDE.md，至少在換用新模型時清一次。使用 **/doctor prompt-audit** CLAUDE.md 指令，可以查看哪些行會被刪除或改寫，以及原因。在你核准之前，不會有任何變更。

延伸閱讀：如何在 CLAUDE.md 中加入內容。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-15.jpg" alt="技巧 7 的 Claude Code 工作階段示意圖" width="720" style="max-width: 100%;">

## 8. 用白話告訴 auto mode 什麼能做、什麼不能做

如果你使用自動模式（auto mode，它會自行決定可以執行哪些動作，可在提示輸入框下方的模式選擇器中選取），就應該像對待新進團隊成員一樣，用白話告訴它什麼能做、什麼不能做。舉例來說，它並不知道你專案裡的某個資料夾一旦沒了就無法復原。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-16.jpg" alt="資訊圖表──用白話告訴 auto mode 什麼能做、什麼不能做" width="720" style="max-width: 100%;">

用 `soft_deny` 告訴 auto mode 不該做什麼，用 `allow` 放行它經常卡住的常見動作。軟性規則可以在你針對該特定動作提出要求時被推翻；硬性規則（`hard_deny`）則無法推翻。

```json
{
  "autoMode": {
    "soft_deny": [
      "$defaults",
      "Deleting or rewriting anything under data/tide-archive/"
    ],
    "allow": [
      "$defaults",
      "Restarting the harbor-log dev server on port 4000"
    ]
  }
}
```

> **中文參考翻譯：** `soft_deny`──刪除或改寫 data/tide-archive/ 底下的任何內容；`allow`──重新啟動位於連接埠 4000 的 harbor-log 開發伺服器。

**小提醒：** 清單中一定要包含 `"$defaults"`，以免覆蓋預設行為。請設定在你的 `~/.claude/settings.json`（不是專案的 settings.json，auto mode 會忽略那一份）。桌面應用程式與終端機都會從那裡讀取。雲端工作階段則無法讀取，因為它在另一台機器上執行，所以你需要把規則以一般句子的形式，寫在 repo 根目錄的 CLAUDE.md 中。auto mode 也會將它納入考量。

最後，如果有個資料夾你永遠不希望被編輯，大概不該只依賴 `soft_deny`。auto mode 通常會直接核准專案內的檔案編輯，而不檢查這些規則。請再加上一條權限拒絕規則（permissions deny rule），例如 `Edit(data/tide-archive/**)`，並 commit 到 repo 的 `.claude/settings.json`，讓使用該 repo 的雲端工作階段也能套用。`soft_deny` 規則仍要保留，因為它涵蓋 `rm` 之類的 shell 指令。

在終端機中，你也可以在 `/permissions` 底下的 Auto mode 分頁設定，或使用 `/auto-mode-setup` 取得初稿。

延伸閱讀：設定 auto mode。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-17.jpg" alt="技巧 8 的 Claude Code 工作階段示意圖" width="720" style="max-width: 100%;">

## 9. 把耗時的工作移到雲端，然後闔上筆電

如果你要執行一項耗時很長的任務，沒有必要讓它在你的筆電上跑。改成在雲端啟動（在桌面應用程式中，開始工作階段時於 Cloud 底下選擇一個環境），這樣闔上筆電後，任務仍會在背景執行，你可以在 claude.ai 或手機上查看進度。如果你正在本機執行到一半，打開工作階段標題旁的 ⋯ 選單，選擇 Continue in cloud。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-18.jpg" alt="資訊圖表──把耗時的工作移到雲端，然後闔上筆電" width="720" style="max-width: 100%;">

你可以同時執行許多工作階段，因為每個都在各自的 repo 副本上運作。如果你寧願只跟一個 Claude 對話，而不是管理八個不同的工作階段，就使用 Project 指定成果，讓它負責啟動、管理工作階段並回報（Projects 目前為 beta 版，仍在陸續推出）。我們團隊中許多人現在有 90% 以上的工作都是這樣完成的。

```text
Fix the flaky test in auth.spec.ts
```

> **中文參考翻譯：** 修好 auth.spec.ts 中的不穩定測試。

**小提醒：** 你只需要連接 GitHub 一次。記得先 push，讓雲端能從 GitHub 拉取目前的分支。從桌面應用程式移到雲端時，Claude 會收到對話摘要。對話框會說明是否會轉移檔案。

如果有些工作必須在你的電腦上執行，但你不需要在旁邊盯著，可以用遠端控制（Remote Control）在手機上監看。在工作階段中輸入 **/rc**，桌面應用程式和終端機都適用。請確保筆電開著且工作階段處於作用中，因為它是在你的筆電上執行。也要確認你是以 Claude 帳號登入（而非 API 金鑰）；若使用 Team 或 Enterprise 方案，則需確認 Owner 已啟用 Remote Control。

在終端機中，使用 `claude --cloud "Fix the flaky test in auth.spec.ts"` 啟動，並用 **/desktop** 把工作階段移到桌面應用程式。使用 `claude --teleport` 可將雲端工作階段移回終端機。在那之前，請確認你已經 commit 或 stash 本機變更、位於同一個 repo，而且 Claude 已 push 它的分支。

文件：雲端工作階段（Cloud sessions）、桌面應用程式（Desktop）、遠端控制（Remote Control）。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-19.jpg" alt="技巧 9 的 Claude Code 工作階段示意圖" width="720" style="max-width: 100%;">

*▲ 此範例取自官方文件。*

最近我更喜歡用語音跟 Claude 說話，而不是打字。Claude Duet 和 Claude Code 的語音支援在這方面都很出色。我很喜歡能出門散個步、安排好幾個想法，在回來之前 PR 和影片預覽就已經準備好了。Duet 很適合主動式的工作，事情完成時它會直接通知我。非常值得一試。

## 10. 將反覆出現的雜務自動化

有些雜務永遠做不完。測試會壞掉、文件會過時，也總有更多無用程式碼（dead code）要移除。你是否已經請 Claude 做過兩次同樣的雜務？那就把它設成雲端上的每週任務，讓它在你闔上筆電時也能執行。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-20.jpg" alt="資訊圖表──將反覆出現的雜務自動化" width="720" style="max-width: 100%;">

在桌面應用程式中，它位於側邊欄的 Scheduled 底下。點選 New task，再選 Cloud，選擇你的 repo，並設定為每週一上午 9 點。至於提示詞：

```text
Go through our recent CI runs and pick the flakiest test that doesn’t have an open pull request yet. Fix its root cause. Then open a draft pull request showing that it failed before, and passes 20 times in a row now. If you can’t find one, or can’t reproduce it, skip the pull request and tell me what you checked.
```

> **中文參考翻譯：** 檢視我們最近的 CI 執行紀錄，挑出最不穩定、且尚無開啟中 pull request 的測試。修復它的根本原因。然後開一個草稿 pull request，證明它之前會失敗，而現在能連續通過 20 次。如果找不到，或無法重現，就不要開 pull request，並告訴我你檢查了什麼。

適合拿來起步的雜務，是那種無聊、容易審查、而且永遠做不完的工作。先從一個 repo 中的一項任務開始自動化。如果它產出了一個糟糕的 pull request，你可以手動修好那一個，但也要請 Claude 更新它的指示，否則下週你又得再來一次。

**小提醒：** 你不必把它們全部合併！在幾週的時間裡，Boris Cherny 的每日雜務在數個應用程式中產生了 388 個 PR，其中 180 個被合併，而且是由真人審查的。你需要 Claude 訂閱方案加上一個 GitHub repository，並且會計入你的用量。Claude 在 GitHub 上做的任何事都會掛在你的名下。你所有的 connector 預設都會納入，所以請移除該任務不需要的項目。請注意，這仍是研究預覽版（research preview）。習慣用終端機？那就用 **/schedule**。

文件：排程任務（Scheduled tasks）。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-21.jpg" alt="Claude 桌面應用程式中「新增排程任務」（New scheduled task）表單示意圖" width="720" style="max-width: 100%;">

## 11. 讓 Claude 把 pull request 準備到可以合併的狀態

變更已經做好了，但最慢的往往是最後一段：開 PR、等測試、改個錯字、再等一次測試、回覆審查意見等等。**/ship** 會帶你走完這段路，最後由你來合併。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-22.jpg" alt="pull request 示意圖──Claude 回覆審查意見、推送修正，所有檢查皆通過" width="720" style="max-width: 100%;">

注意：請先執行 `git status`，因為 /ship 可能會 commit 所有尚未提交的變更，包括你忘掉的那個暫存檔。此外，/ship 只會檢查檔名是否涉及機密資訊，不會檢查檔案內容。（在桌面應用程式中，`git status` 在 Terminal 窗格執行，/ship 則在對話中輸入。）

```text
git status
/ship
```

**小提醒：** 在桌面應用程式上，它可能會先顯示一張卡片，在你點選 Allow 之前，不會 commit 或 push 任何東西。請記得，工作階段必須保持開啟、電腦必須處於喚醒狀態，而且該分支必須已 checkout。使用 `/ship low` 可進行較輕量的審查，使用 `/ship stop` 可停止。務必先停用自動合併（auto-merge），以免檢查通過後 PR 就自動合併。雖然 Claude Code 會在 Claude 獨自工作時阻擋它自己的合併指令，但這並非絕對保證。如果這對你很重要，請為分支設定保護。

那雲端呢？目前還沒有 /ship。你可以直接從工作階段建立 pull request，之後在 Changes 卡片中，從標題旁的 ⋯ 選單開啟自動修復（Auto-fix），Claude 就會回應失敗的檢查與審查意見，即使你的筆電已經闔上。你的 repo 需要安裝 Claude GitHub App。

使用 GitHub 時，需要 Claude Code 2.1.333 或更新版本（Windows 為 2.1.339），以及已登入的 GitHub CLI。/ship 不會在公開 repo 中 commit，所以在那裡你得自己在分支上 commit。（而且這時要在終端機使用 /ship，因為桌面應用程式不會 push 到公開 repo。）GitLab、Bitbucket 與 Azure DevOps 則需要 2.1.348 或更新版本；若你使用 API 金鑰或雲端供應商，在這些平台上只會得到審查與有限的監看功能。

文件：/ship、自動修復（Auto-fix）。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-23.jpg" alt="技巧 11 的 Claude Code 工作階段示意圖" width="720" style="max-width: 100%;">

*▲ 取自官方文件。*

## 12. 在工作完成前，先決定你要審查什麼

長時間執行的工作所產生的變更，可能多到你沒有時間逐一審查。因此，在審查程式碼之前，先弄清楚 Claude 產出了什麼、遺漏了什麼，以及做了哪些決定。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-24.jpg" alt="資訊圖表──在工作完成前，先決定你要審查什麼" width="720" style="max-width: 100%;">

可以使用這個提示詞：

```text
Before I read the code: which of these changes would be hardest to undo if it’s wrong? For each change, show me what you ran to check it. Then list what you didn’t check, and any decision you made that I should know about.
```

> **中文參考翻譯：** 在我讀程式碼之前：這些變更中，哪一項如果錯了會最難復原？針對每項變更，讓我看你執行了什麼來檢查。然後列出你沒有檢查的部分，以及你做過、我應該知道的任何決定。

以技巧 3 的匯出功能為例，Claude 表示它只在一組資料上比較了新舊版本。它也注意到原始程式碼有個奇怪之處：如果兩個測站同名，同一分鐘的資料會被合併成一列。由於提示詞要求輸出必須相同，這個行為被保留了下來。這兩點都是合併前應該知道的事，但請注意，這仍是 Claude 自己的說法，所以最好親自重做其中一項檢查。

接著，在 Changes 卡片中點選行數統計（例如 +12 -1），即可在對話旁開啟差異（diff）。將游標移到某一行上，點選 + 就能留下評論。送出評論後，Claude 會加以處理。與其逐行閱讀 Claude 寫的每一行程式碼，不如專注於難以復原或復原代價高昂的變更（例如身分驗證、計費、刪除資料、資料遷移）。其他變更則使用技巧 1、5 和 6 的檢查。

順帶一提，如果你想在工作仍在進行時詢問相關問題，可以用 Cmd+;（Windows 為 Ctrl+;）開啟側邊對話，或輸入 **/btw**。它可以讀取到目前為止的工作階段內容，而它的回答不會進入主對話。

**小提醒：** 在雲端工作階段中，diff 可能會漏掉尚未 push 的變更。請要求 Claude commit 並 push 那些變更。在終端機中，**/diff** 會在側邊欄開啟變更內容。你必須使用 git repo、處於全螢幕模式（`/tui fullscreen`），且終端機寬度至少為 110 欄。

文件：在桌面應用程式中審查變更（Review changes in the desktop app）、/diff。

<img src="/images/AI筆記/how-to-hand-claude-code-bigger-work-25.jpg" alt="技巧 12 的 Claude Code 工作階段示意圖" width="720" style="max-width: 100%;">

## 結語

完成一項大型任務後，想想有哪些地方你仍然必須出手替 Claude 處理。也許是你得貼上一份日誌，或做出一個其實早就可以寫下來的決定。修正那一個地方，然後朝更大的目標前進。

把行不通的事列成清單，等新模型推出時再回頭檢視。不要只因為你認為 Claude 會失敗，就習慣性地縮小任務。提出完整的要求，然後一起找出極限。

希望這篇文章對你有幫助！
