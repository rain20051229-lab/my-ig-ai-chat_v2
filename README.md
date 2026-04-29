核心功能亮點：

長期記憶 (Long-term Memory)：透過本地 JSON 檔案持久化存儲多個「專案聊天室」，使用者關閉瀏覽器後對話紀錄仍會保留。

多模態理解 (Multimodal)：支援圖片上傳，利用 Llama-4-Scout 視覺模型進行圖像內容分析與程式碼 OCR 識別。

自動模型路由 (Auto Routing)：系統會分析使用者意圖，自動在輕量級模型 (Llama 8B) 與高性能模型 (Llama 70B) 之間切換，平衡回應速度與處理深度。

工具調用 (Tool Use / MCP)：整合自定義 Python 函數，讓 AI 能獲取「真實即時時間 (UTC+8)」解決 LLM 缺乏時效性的問題。
