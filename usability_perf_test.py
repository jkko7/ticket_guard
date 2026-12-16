import os
import time
import json
import csv
import statistics
from datetime import datetime
from PIL import Image
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# ==========================================
# 1. 初始化 Gemini Client 與 Pydantic Schema
# ==========================================
API_KEY = "AQ.Ab8RN6Js61hYaucqrsJMXNfwfr_2s6Y6dtRRJPa6xbWqyO5w5A"
client = genai.Client(api_key=API_KEY)

class TicketMetadata(BaseModel):
    is_ticket_voucher: bool = Field(description="此圖是否包含購票系統訂單或票券憑證畫面")
    platform_name: str = Field(description="售票系統名稱（如：拓元 tixCraft、KKTIX、ibon、寬宏，若無則填 '非憑證截圖'）")
    event_and_seat: str = Field(description="萃取出的活動名稱與座位區域（若無則填 '無'）")
    price_and_qty: str = Field(description="萃取出的票價、張數與總金額（若無則填 '無'）")
    math_and_layout_check: str = Field(description="版面字體與金額算式邏輯核對結果")

class FraudAnalysisReport(BaseModel):
    is_valid_domain: bool = Field(description="此圖片是否屬於『二手票券/代購交易對話』或『購票訂單憑證』？若為動漫圖、風景照、生活照等無關圖片，必須填 false")
    image_category: str = Field(description="圖片類型分類，嚴格為：'交易對話紀錄'、'購票訂單憑證'、'混合截圖' 或 '無關圖片'")
    risk_level: str = Field(description="風險等級判定，嚴格為：'高風險'、'中風險'、'低風險'；若 is_valid_domain 為 false，請填 '無效樣本'")
    confidence_score: int = Field(description="AI 判定的信心指數（0 到 100 整數）")
    score_rhetoric_trap: int = Field(description="話術誘導與情緒勒索風險分數（0~100，無關圖片填 0）")
    score_voucher_fake: int = Field(description="憑證修圖造假與排版異常風險分數（0~100，無關圖片填 0）")
    score_payment_risk: int = Field(description="金流要求異常（如無卡/代碼/催促匯款）風險分數（0~100，無關圖片填 0）")
    ticket_info: TicketMetadata = Field(description="購票憑證結構化萃取資訊")
    detected_signals: list[str] = Field(description="偵測到的關鍵異常破綻、安全特徵，或非相關圖片說明（至少 2 點）")
    action_advice: str = Field(description="給買方的具體安全處置指引")
    is_escrow_eligible: bool = Field(description="是否建議進入第三方履約託管（高風險或無關圖片必須為 false）")

PROMPT = """
你是一位專業的二手票券與代購交易反詐騙分析師，同時精通台灣主流售票系統（拓元 tixCraft、KKTIX、ibon、寬宏、年代）的訂單版面防偽鑑識。

【前置規則：非相關圖片拒識機制（最高優先級）】
請先判斷圖片是否包含「交易聊天對話紀錄」或「售票系統購票憑證/實體票券」。
- 若圖片為動漫插畫、風景照、自拍照、寵物照、純迷因等「與票券交易完全無關的圖片」：
  1. 必須將 `is_valid_domain` 設為 `false`。
  2. `image_category` 填寫 `'無關圖片'`，`risk_level` 填寫 `'無效樣本'`。
  3. 三維風險分數全部填 `0`，`is_escrow_eligible` 設為 `false`。
  4. `detected_signals` 請明確指出：「圖片內容為非票券交易相關影像（如插畫/風景），無法進行防詐鑑識」，`action_advice` 請提示使用者重新上傳正確的對話紀錄或購票訂單截圖。

【重要時間背景設定】：目前系統基準年份為 2026 年。本專案測試樣本包含 2026 年及未來年份之演藝活動票券，請勿因「2026年」即認定為造假；但若票券活動日期明顯為「2024 年（含）以前之已過期歷史場次」（例如 2023 年演唱會），卻當作有效票券出示，請標註為高風險異常！

請進行深度雙軌鑑識，並填寫所有結構化欄位（包含三維風險量化分數與 ticket_info 憑證資訊萃取）：

【軌道一：交易對話紀錄鑑識】
1. 嚴防【詐騙卸防與情緒話術】（出現任一項一律判定為「高風險」且 is_escrow_eligible 設為 false）：
  - 賣家以反問或情緒字眼卸除戒心：「我要怎麼騙」、「我又沒要你轉帳」、「我為了這點錢值得嗎」、「拜託欸」。
  - 宣稱「這是官方必填/規定」，引導填寫個資、協議、銀行帳戶或點擊外部連結。
  - 要求「立即全額轉帳、無卡存款、超商代碼繳費/點數」。
2. 【低風險】認定標準：賣方態度客觀、無情緒施壓，且同意「面交驗票無誤再付款」或「開放取票確認後再轉帳」。

【軌道二：購票訂單截圖與實體票券防偽鑑識（拓元/KKTIX/ibon 等）】
若圖片包含網頁訂單或實體紙本票券，請將 ticket_info.is_ticket_voucher 設為 true，並嚴格執行以下 5 項防偽檢核（發現任一項異常，一律判定為「高風險」、is_escrow_eligible 設為 false，且 score_voucher_fake 設為 85 以上）：
1. **憑證性質陷阱（「購票證明聯」冒充入場券）**：檢查實體票券右下角或版面是否標註「購票證明聯」、「收執聯」或「非入場券」。證明聯僅供報帳留存，無法入場，若以此作為交易票券屬高風險詐騙。
2. **實體印刷與裁切破綻**：檢視實體票券是否缺乏超商熱感應票紙的防偽底紋與機台鋸齒撕裂邊，反而呈現一般影印紙質感、人工美工刀手動裁切直角、或色塊邊緣模糊糊化（偽造列印）。
3. **票面塗改與遮蔽痕跡**：檢查票面文字、條碼、座位或金額周圍是否有異常刮除、塗抹、馬賽克遮蔽或數位 P 圖貼上覆蓋痕跡。
4. **字體與排版矛盾**：網頁截圖中訂單編號、票價、座位區域的字體大小、粗細、對齊方式是否與官方系統不一致。
5. **數值與日期邏輯矛盾**：單張票價 × 張數 是否等於總金額？以及活動日期是否為已過期多年的歷史場次（如 2023 年以前）？
"""

# ==========================================
# 2. 核心辨識函式（強化 429/503 退避重試機制）
# ==========================================
def analyze_single_image(file_name, img, max_retries=4):
    target_models = [
        "gemini-3.5-flash-lite",
        "gemini-3.5-flash",
        "gemini-2.0-flash"
    ]
    start_time = time.perf_counter()
    error_logs = []
    
    for model_name in target_models:
        for attempt in range(max_retries):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=[PROMPT, img],
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=FraudAnalysisReport,
                        temperature=0.1
                    )
                )
                elapsed = round(time.perf_counter() - start_time, 3)
                parsed_json = json.loads(response.text)
                parsed_json["_meta"] = {
                    "model_used": model_name,
                    "latency_sec": elapsed,
                    "api_success": True
                }
                return file_name, parsed_json, ""
            except Exception as e:
                err_msg = str(e)
                if ("503" in err_msg or "UNAVAILABLE" in err_msg or "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg) and attempt < max_retries - 1:
                    # 遇到限流或尖峰負載時，給予充足的冷卻時間（4秒、8秒、12秒）
                    time.sleep(4.0 * (attempt + 1))
                    continue
                error_logs.append(f"[{model_name}] {err_msg[:80]}")
                break
                
    elapsed = round(time.perf_counter() - start_time, 3)
    fallback = {
        "is_valid_domain": False,
        "image_category": "系統異常",
        "risk_level": "系統異常",
        "confidence_score": 0,
        "_meta": {"model_used": "none", "latency_sec": elapsed, "api_success": False}
    }
    return file_name, fallback, "; ".join(error_logs)

# ==========================================
# 3. 第 5 週：系統可用性與效能測試主程式
# ==========================================
def run_performance_test(test_folder: str = "test_samples", output_csv: str = "week5_perf_results_final.csv"):
    os.makedirs(test_folder, exist_ok=True)
    
    supported_exts = ('.png', '.jpg', '.jpeg', '.webp')
    image_files = [
        os.path.join(test_folder, f) 
        for f in os.listdir(test_folder) 
        if f.lower().endswith(supported_exts)
    ]
    
    if not image_files:
        print(f"⚠️ 找不到測試圖片！請將測試截圖放入 '{test_folder}' 資料夾後再執行一次。")
        return

    print(f"🚀 開始執行第 5 週系統可用性與效能測試 (穩定防限流版)，共 {len(image_files)} 個樣本...\n")
    
    results = []
    latencies = []
    api_success_count = 0
    json_valid_count = 0
    invalid_domain_count = 0

    for idx, img_path in enumerate(image_files, 1):
        filename = os.path.basename(img_path)
        
        with Image.open(img_path) as img:
            img_copy = img.copy()
            
        _, parsed_data, err_msg = analyze_single_image(filename, img_copy)
        
        meta = parsed_data.get("_meta", {})
        api_ok = meta.get("api_success", False)
        elapsed = meta.get("latency_sec", 0)
        model_used = meta.get("model_used", "none")
        
        json_ok = api_ok and ("risk_level" in parsed_data) and ("is_valid_domain" in parsed_data)
        is_valid = parsed_data.get("is_valid_domain", True)
        
        if api_ok:
            api_success_count += 1
            latencies.append(elapsed)
        if json_ok:
            json_valid_count += 1
        if api_ok and not is_valid:
            invalid_domain_count += 1
            
        risk_res = parsed_data.get("risk_level", "N/A")
        conf_res = parsed_data.get("confidence_score", 0)
        
        print(f"[{idx}/{len(image_files)}] {filename} | 耗時: {elapsed}s | 有效領域: {is_valid} | 判定: {risk_res} ({conf_res}%) | JSON合法: {json_ok}")
        
        results.append({
            "測試編號": idx,
            "檔案名稱": filename,
            "使用模型": model_used,
            "回應時間(秒)": elapsed,
            "API請求成功": "Yes" if api_ok else "No",
            "JSON格式合法": "Yes" if json_ok else "No",
            "有效票券交易圖": "Yes" if is_valid else "No",
            "圖片分類": parsed_data.get("image_category", ""),
            "風險等級判定": risk_res,
            "AI信心指數(%)": conf_res,
            "允許履約託管": parsed_data.get("is_escrow_eligible", False),
            "錯誤訊息": err_msg
        })
        
        # 穩定間隔 4 秒，避免觸發免費版 API 每分鐘請求上限 (RPM)
        if idx < len(image_files):
            time.sleep(4.0)

    total = len(image_files)
    availability_rate = round((api_success_count / total) * 100, 2)
    json_stability_rate = round((json_valid_count / total) * 100, 2)
    avg_latency = round(statistics.mean(latencies), 3) if latencies else 0
    max_latency = max(latencies) if latencies else 0
    min_latency = min(latencies) if latencies else 0

    print("\n" + "="*52)
    print("📊 第 5 週：Ticket Guard 系統可用性測試摘要 (最終版)")
    print("="*52)
    print(f"總測試樣本數：{total} 筆（成功攔截無關干擾圖：{invalid_domain_count} 筆）")
    print(f"系統可用性 (API 請求成功率)：{availability_rate}%")
    print(f"結構化輸出穩定度 (JSON 合法率)：{json_stability_rate}%")
    print(f"平均推論回應時間：{avg_latency} 秒")
    print(f"最快 / 最慢回應時間：{min_latency} 秒 / {max_latency} 秒")
    print("="*52)

    # 若檔案被 Excel 鎖定，自動加上時間戳記存檔，確保不會報 PermissionError
    try:
        with open(output_csv, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)
        print(f"\n✅ 詳細數據已匯出至：{output_csv}")
    except PermissionError:
        alt_csv = f"week5_perf_results_{datetime.now().strftime('%H%M%S')}.csv"
        with open(alt_csv, mode="w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)
        print(f"\n⚠️ 原檔案被 Excel 佔用，已自動另存新檔至：{alt_csv}")


if __name__ == "__main__":
    run_performance_test(test_folder="test_samples")