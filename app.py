import streamlit as st
from PIL import Image, ImageDraw
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd
import io
import os
import json
import time
import re
import uuid
from urllib.parse import urlparse, quote
from datetime import datetime, timedelta
from shared_store import save_order, load_order

# ==========================================
# 1. 頁面基礎配置
# ==========================================
st.set_page_config(
    page_title="Ticket Guard | 票券防詐雷達",
    page_icon="T",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. 極簡高對比亮白 SaaS 視覺系統
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+TC:wght@400;500;700&display=swap');

.stApp {
    background-color: #F1F5F9 !important;
    font-family: 'Inter', 'Noto Sans TC', -apple-system, BlinkMacSystemFont, sans-serif;
    color: #0F172A !important;
}

header[data-testid="stHeader"] {
    background-color: #F1F5F9 !important;
    border-bottom: 1px solid #E2E8F0 !important;
}
header[data-testid="stHeader"] * {
    color: #475569 !important;
}

.block-container {
    padding-top: 2.5rem !important;
    padding-bottom: 3rem !important;
    max-width: 1320px !important;
}

/* 側邊欄：純白底與主工作區區隔 */
[data-testid="stSidebar"] {
    background-color: #FFFFFF !important;
    border-right: 1px solid #CBD5E1 !important;
}
[data-testid="stSidebar"] * {
    color: #1E293B !important;
}
[data-testid="stPageLink-NavLink"] {
    border-radius: 6px !important;
    padding: 0.45rem 0.75rem !important;
    margin-bottom: 2px !important;
}
[data-testid="stPageLink-NavLink"]:hover {
    background-color: #EEF2FF !important;
}
[data-testid="stPageLink-NavLink"] p {
    color: #1E293B !important;
    font-weight: 500 !important;
}

label, [data-testid="stWidgetLabel"] p {
    color: #0F172A !important;
    font-weight: 600 !important;
}
input, [data-baseweb="input"] > div {
    background-color: #FFFFFF !important;
    color: #0F172A !important;
    border-color: #CBD5E1 !important;
}

/* 頂部品牌列：深石板藍底，拉開視覺重心 */
.brand-header {
    background-color: #0F172A !important;
    border-radius: 10px !important;
    padding: 1.5rem 2rem !important;
    margin-bottom: 1.8rem !important;
    display: flex !important;
    justify-content: space-between !important;
    align-items: center !important;
    flex-wrap: wrap !important;
    gap: 1rem !important;
    border-left: 5px solid #4F46E5 !important;
}
.brand-eyebrow {
    font-size: 0.72rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.12em !important;
    color: #818CF8 !important;
    margin-bottom: 0.3rem !important;
}
.brand-header h1,
.brand-title {
    font-size: 1.75rem !important;
    font-weight: 700 !important;
    color: #FFFFFF !important;
    letter-spacing: -0.02em !important;
    margin: 0 !important;
    line-height: 1.15 !important;
}
.brand-subtitle {
    font-size: 0.9rem !important;
    color: #CBD5E1 !important;
    margin: 0.3rem 0 0 0 !important;
}
.status-chip {
    background: rgba(255, 255, 255, 0.08) !important;
    color: #E2E8F0 !important;
    border: 1px solid rgba(255, 255, 255, 0.18) !important;
    padding: 0.35rem 0.85rem !important;
    border-radius: 6px !important;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    display: inline-flex !important;
    align-items: center !important;
    gap: 0.45rem !important;
}
.status-dot {
    width: 7px;
    height: 7px;
    background-color: #34D399;
    border-radius: 50%;
    display: inline-block;
}

/* 區塊小標：加左側短色條區分段落 */
.eyebrow-label {
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #334155;
    margin-bottom: 0.75rem;
    padding-left: 0.6rem;
    border-left: 3px solid #4F46E5;
}

/* 區塊一：分析結果卡片（依風險狀態上淡底色） */
.result-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
}
.accent-high {
    background: #FFF1F2 !important;
    border: 1px solid #FECDD3 !important;
    border-left: 5px solid #E11D48 !important;
}
.accent-medium {
    background: #FFFBEB !important;
    border: 1px solid #FDE68A !important;
    border-left: 5px solid #D97706 !important;
}
.accent-low {
    background: #ECFDF5 !important;
    border: 1px solid #A7F3D0 !important;
    border-left: 5px solid #059669 !important;
}
.accent-invalid {
    background: #F8FAFC !important;
    border: 1px solid #CBD5E1 !important;
    border-left: 5px solid #64748B !important;
}

.badge-pill {
    display: inline-flex;
    align-items: center;
    padding: 0.25rem 0.75rem;
    font-size: 0.78rem;
    font-weight: 700;
    border-radius: 6px;
}
.badge-high { background: #E11D48; color: #FFFFFF; }
.badge-medium { background: #D97706; color: #FFFFFF; }
.badge-low { background: #059669; color: #FFFFFF; }
.badge-invalid { background: #64748B; color: #FFFFFF; }

.info-pill {
    display: inline-flex;
    align-items: center;
    padding: 0.25rem 0.65rem;
    font-size: 0.76rem;
    font-weight: 600;
    border-radius: 6px;
    background: rgba(255, 255, 255, 0.85);
    color: #334155;
    border: 1px solid #CBD5E1;
}

/* 區塊二 & 三：分析理由與憑證萃取（白底 + 頂部藍色系色條） */
.reason-card {
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-top: 3px solid #2563EB;
    border-radius: 10px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1rem;
}
.reason-title {
    font-size: 0.92rem;
    font-weight: 700;
    color: #1E3A8A;
    margin-bottom: 0.85rem;
    padding-bottom: 0.55rem;
    border-bottom: 1px solid #E2E8F0;
}
.reason-row {
    display: flex;
    align-items: flex-start;
    gap: 0.65rem;
    padding: 0.6rem 0.8rem;
    margin-bottom: 0.5rem;
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    font-size: 0.88rem;
    color: #1E293B;
    line-height: 1.6;
}
.reason-num {
    background: #DBEAFE;
    color: #1D4ED8;
    font-weight: 700;
    font-size: 0.74rem;
    min-width: 20px;
    height: 20px;
    border-radius: 4px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: 2px;
}

/* OCR 憑證網格：淡藍灰區分欄位 */
.ocr-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 0.65rem;
    margin-top: 0.6rem;
}
.ocr-item {
    background: #F0F9FF;
    padding: 0.7rem 0.9rem;
    border-radius: 6px;
    border: 1px solid #BAE6FD;
}
.ocr-key {
    font-size: 0.74rem;
    color: #0369A1;
    font-weight: 600;
    margin-bottom: 0.2rem;
}
.ocr-val {
    font-size: 0.88rem;
    color: #0F172A;
    font-weight: 600;
}

/* 履約託管行動區：淡靛紫底 + 頂部靛紫邊 */
.escrow-box {
    background: linear-gradient(145deg, #EEF2FF 0%, #FFFFFF 100%);
    border: 1px solid #C7D2FE;
    border-top: 3px solid #4F46E5;
    border-radius: 10px;
    padding: 1.25rem 1.4rem;
    margin-bottom: 1rem;
}

/* 按鈕區分主次 */
.stButton > button[kind="primary"] {
    background-color: #4F46E5 !important;
    color: #FFFFFF !important;
    border: 1px solid #4F46E5 !important;
    border-radius: 6px !important;
    padding: 0.55rem 1.1rem !important;
    font-weight: 600 !important;
    box-shadow: none !important;
}
.stButton > button[kind="primary"]:hover {
    background-color: #4338CA !important;
    border-color: #4338CA !important;
}
.stButton > button[kind="primary"] p {
    color: #FFFFFF !important;
}

.stDownloadButton > button, .stButton > button[kind="secondary"] {
    background-color: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 6px !important;
    font-weight: 500 !important;
    box-shadow: none !important;
}
.stDownloadButton > button:hover, .stButton > button[kind="secondary"]:hover {
    border-color: #4F46E5 !important;
    color: #4F46E5 !important;
    background-color: #EEF2FF !important;
}

/* 上傳區：淡靛藍虛線框 */
[data-testid="stFileUploader"] section {
    background-color: #FFFFFF !important;
    border: 1.5px dashed #818CF8 !important;
    border-radius: 8px !important;
    padding: 1.4rem !important;
}
[data-testid="stFileUploader"] section * {
    color: #475569 !important;
}
[data-testid="stFileUploader"] button {
    background-color: #EEF2FF !important;
    color: #4338CA !important;
    border: 1px solid #C7D2FE !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
}

button[data-baseweb="tab"] p {
    color: #475569 !important;
    font-weight: 500 !important;
    font-size: 0.9rem !important;
}
button[data-baseweb="tab"][aria-selected="true"] p {
    color: #4F46E5 !important;
    font-weight: 700 !important;
}

.empty-placeholder {
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 10px;
    padding: 3.5rem 2rem;
    text-align: center;
    color: #64748B;
}

[data-testid="stExpander"] {
    background-color: #FFFFFF !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 8px !important;
}
[data-testid="stExpander"] summary * {
    color: #1E293B !important;
    font-weight: 600 !important;
}

/* 隱藏右上角 Fork、GitHub 圖示與三點選單 */
[data-testid="stToolbarActions"],
[data-testid="stAppDeployButton"],
#MainMenu {
    display: none !important;
}

/* 隱藏頁尾與平台浮動徽章 */
[class^="viewerBadge_"],
[class*="viewerBadge_"],
footer {
    display: none !important;
    visibility: hidden !important;
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. 雲端 API Key 安全管理與流量防護
# ==========================================
def get_api_key() -> str:
    """優先從 Streamlit Cloud Secrets 讀取金鑰，本機環境則退回系統環境變數"""
    try:
        if "GEMINI_API_KEY" in st.secrets:
            return str(st.secrets["GEMINI_API_KEY"]).strip()
    except Exception:
        pass
    return os.getenv("GEMINI_API_KEY", "").strip()

def check_rate_limit(cooldown_seconds: int = 10) -> bool:
    """雲端公開展示防刷機制：限制單一連線每 N 秒最多呼叫一次 API"""
    if "last_request_time" not in st.session_state:
        st.session_state.last_request_time = 0.0
    
    elapsed = time.time() - st.session_state.last_request_time
    if elapsed < cooldown_seconds:
        remaining = int(cooldown_seconds - elapsed) + 1
        st.warning(f"雲端展示流量保護啟動中，請等待 {remaining} 秒後再進行下一次鑑識。")
        return False
    
    st.session_state.last_request_time = time.time()
    return True

API_KEY = get_api_key()
if not API_KEY:
    st.error("尚未設定 GEMINI_API_KEY！請於本機建立 .streamlit/secrets.toml 或至 Streamlit Cloud 後台 Secrets 設定金鑰。")
    st.stop()

client = genai.Client(api_key=API_KEY)

# ==========================================
# 4. 初始化跨頁面共享 Session State
# ==========================================
if "analysis_results" not in st.session_state:
    st.session_state.analysis_results = {}
if "demo_samples" not in st.session_state:
    st.session_state.demo_samples = []
if "show_escrow_target" not in st.session_state:
    st.session_state.show_escrow_target = None
if "active_order" not in st.session_state:
    st.session_state.active_order = None
if "seller_deal_accepted" not in st.session_state:
    st.session_state.seller_deal_accepted = False
if "order_status" not in st.session_state:
    st.session_state.order_status = "NONE"
if "audit_logs" not in st.session_state:
    st.session_state.audit_logs = []
if "ticket_delivery_data" not in st.session_state:
    st.session_state.ticket_delivery_data = {"code": "", "note": "", "proof_bytes": None, "proof_name": ""}

# 跨裝置同步：每次畫面載入時檢查共用暫存庫的最新狀態
if st.session_state.active_order:
    latest = load_order(st.session_state.active_order["order_id"])
    if latest:
        st.session_state.seller_deal_accepted = latest["seller_deal_accepted"]
        st.session_state.order_status = latest["status"]
        if latest.get("seller_info"):
            st.session_state.seller_info = latest["seller_info"]

# ==========================================
# 5. 雲端展示用：一鍵生成模擬測試截圖（無需外部圖檔）
# ==========================================
def create_demo_sample(sample_type: str):
    img = Image.new("RGB", (760, 480), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)

    if sample_type == "high_risk":
        draw.rectangle([0, 0, 760, 64], fill=(30, 41, 59))
        draw.text((24, 22), "LINE Chat - Ticket Seller (@fast_tix_2026)", fill=(255, 255, 255))
        draw.rectangle([28, 95, 560, 175], fill=(241, 245, 249), outline=(203, 213, 225))
        draw.text((44, 112), "Seller: VIP Front Row x2, urgent transfer NT$ 2800 total!", fill=(15, 23, 42))
        draw.text((44, 140), "Why would I scam you for this small money? Hurry up!", fill=(190, 18, 60))
        draw.rectangle([28, 198, 690, 295], fill=(255, 241, 242), outline=(254, 205, 211))
        draw.text((44, 216), "Seller: Official 7-11 MyShip real-name link (Required):", fill=(15, 23, 42))
        draw.text((44, 246), "https://myship-711-verify-auth.com/order/99281", fill=(37, 99, 235))
        draw.rectangle([240, 325, 730, 395], fill=(220, 252, 231), outline=(167, 243, 208))
        draw.text((260, 350), "Buyer: Can we meet face-to-face or use Escrow?", fill=(6, 95, 70))
        draw.rectangle([28, 415, 580, 462], fill=(241, 245, 249))
        draw.text((44, 430), "Seller: No face-to-face! ATM cardless deposit only right now.", fill=(190, 18, 60))
        fname = "Demo_高風險釣魚話術與假賣貨便.png"
    else:
        draw.rectangle([0, 0, 760, 64], fill=(37, 99, 235))
        draw.text((24, 22), "tixCraft Official Order Detail - #202612208891", fill=(255, 255, 255))
        draw.rectangle([28, 90, 732, 285], fill=(248, 250, 252), outline=(203, 213, 225))
        draw.text((48, 112), "Event: 2026 WORLD TOUR IN TAIPEI - ARENA", fill=(15, 23, 42))
        draw.text((48, 146), "Seat: VIP Area B2 - Row 8 - Seat 12, 13 (2 Tickets)", fill=(15, 23, 42))
        draw.text((48, 180), "Unit Price: NT$ 4,800 x 2 = Total NT$ 9,600 (Paid)", fill=(4, 120, 87))
        draw.text((48, 214), "Status: Official Transfer / ibon Pickup Ready", fill=(71, 85, 105))
        draw.rectangle([28, 310, 732, 445], fill=(236, 253, 245), outline=(167, 243, 208))
        draw.text((48, 330), "Chat Note: Seller agrees to Ticket Guard Escrow & F2F check.", fill=(6, 95, 70))
        draw.text((48, 365), "Seller: Original price transfer, pay after verifying ticket.", fill=(15, 23, 42))
        fname = "Demo_正常拓元訂單與安全交易.png"

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return {"name": fname, "bytes": buf.getvalue()}

# ==========================================
# 6. Pydantic 結構化 JSON Schema (V2.8)
# ==========================================
class TicketMetadata(BaseModel):
    is_ticket_voucher: bool = Field(description="此圖是否包含購票系統訂單或票券憑證畫面")
    platform_name: str = Field(description="售票系統名稱（如：拓元 tixCraft、KKTIX、ibon、寬宏，若無則填 '非憑證截圖'）")
    event_and_seat: str = Field(description="萃取出的活動名稱與座位區域（若無則填 '無'）")
    price_and_qty: str = Field(description="萃取出的票價、張數與總金額（若無則填 '無'）")
    extracted_total_price: int = Field(description="從對話或憑證中萃取出的交易總金額純數字（如 4800，若無標示填 0）")
    extracted_qty: int = Field(description="萃取出的票券張數純數字（如 2，若無標示填 1）")
    math_and_layout_check: str = Field(description="版面字體與金額算式邏輯核對結果（例如：'金額邏輯吻合、版面正常' 或 '發現字體粗細異常/金額不符'）")

class FraudAnalysisReport(BaseModel):
    is_valid_domain: bool = Field(description="此圖片是否屬於『二手票券/代購交易對話』或『購票訂單憑證』？若為動漫圖、風景照、生活照等無關圖片，必須填 false")
    image_category: str = Field(description="圖片類型分類，嚴格為：'交易對話紀錄'、'購票訂單憑證'、'混合截圖' 或 '無關圖片'")
    risk_level: str = Field(description="風險等級判定，嚴格為：'高風險'、'中風險'、'低風險'；若 is_valid_domain 為 false，請填 '無效樣本'")
    confidence_score: int = Field(description="AI 判定的信心指數（0 到 100 整數）")
    score_rhetoric_trap: int = Field(description="話術誘導與情緒勒索風險分數（0~100，無關圖片填 0）")
    score_voucher_fake: int = Field(description="憑證修圖造假與排版異常風險分數（0~100，無關圖片填 0）")
    score_payment_risk: int = Field(description="金流要求異常（如無卡/代碼/催促匯款）風險分數（0~100，無關圖片填 0）")
    extracted_urls: list[str] = Field(description="從截圖中辨識出的所有網址、網域或短連結（若無則填空陣列 []）")
    ticket_info: TicketMetadata = Field(description="購票憑證結構化萃取資訊")
    detected_signals: list[str] = Field(description="具體的分析特徵與判定理由（條列說明為何判定為此風險等級，包含觀察到的字體、話術、金流或畫面細節，至少 2 點）")
    action_advice: str = Field(description="給買方的具體安全處置指引")
    counter_script: str = Field(description="給買方直接複製回覆賣家的『防詐試探 / 索證 / 拒絕反制話術』（口氣自然像真實買家，若為無效樣本填 '無'）")
    is_escrow_eligible: bool = Field(description="是否建議進入第三方履約託管（高風險或無關圖片必須為 false）")

PROMPT = """
你是一位專業的二手票券與代購交易反詐騙分析師，同時精通台灣主流售票系統（拓元 tixCraft、KKTIX、ibon、寬宏、年代）的網頁訂單與實體票券防偽鑑識。

【前置規則：非相關圖片拒識機制（最高優先級）】
請先判斷圖片是否包含「交易聊天對話紀錄」或「售票系統購票憑證/實體票券」。
- 若圖片為動漫插畫、風景照、自拍照、寵物照、純迷因等「與票券交易完全無關的圖片」：
  1. 必須將 `is_valid_domain` 設為 `false`。
  2. `image_category` 填寫 `'無關圖片'`，`risk_level` 填寫 `'無效樣本'`。
  3. 三維風險分數全部填 `0`，`extracted_urls` 填 `[]`，`is_escrow_eligible` 設為 `false`，`counter_script` 填 `'無'`。
  4. `detected_signals` 請詳細描述畫面實際內容並說明判定理由。

【重要時間背景設定】：目前系統基準年份為 2026 年。本專案測試樣本包含 2026 年及未來年份之演藝活動票券，請勿因「2026年」即認定為造假；但若票券活動日期明顯為「2024 年（含）以前之已過期歷史場次」，卻當作有效票券出示，請標註為高風險異常！

【網址與價格萃取任務】：
1. 掃描截圖中出現的所有網址或短連結填入 `extracted_urls`。
2. 將交易總金額純數字填入 `ticket_info.extracted_total_price`（若無填 0），張數填入 `ticket_info.extracted_qty`（預設 1）。

【反制話術生成器 (`counter_script`) 規範】：
請針對本張截圖的情境，撰寫一段「買方可以直接複製貼上回覆賣家」的自然對話：
- 若為「中風險」：禮貌但堅定地要求賣家提供「現場手機錄影重新整理訂單網頁」的動態畫面（遮蔽個人身分證字號即可），並提出透過第三方履約託管交易。
- 若為「高風險」：明確表達拒絕點擊外部連結或無卡轉帳，並告知已保留相關對話與憑證紀錄。
- 若為「低風險」：禮貌確認取票時間與面交/託管細節的話術。

【軌道一：交易對話紀錄鑑識】
1. 嚴防【詐騙卸防與情緒話術】（出現任一項一律判定為「高風險」且 is_escrow_eligible 設為 false）：
  - 賣家以反問或情緒字眼卸除戒心：「我要怎麼騙」、「我又沒要你轉帳」、「我為了這點錢值得嗎」、「拜託欸」。
  - 宣稱「這是官方必填/規定」，引導填寫個資、協議、銀行帳戶或點擊外部連結。
  - 要求「立即全額轉帳、無卡存款、超商代碼繳費/點數」。
2. 【低風險】認定標準：賣方態度客觀、無情緒施壓，且同意「面交驗票無誤再付款」或「開放取票確認後再轉帳」。

【軌道二：購票訂單截圖與實體票券防偽鑑識（拓元/KKTIX/ibon 等）】
若圖片包含網頁訂單或實體紙本票券，請將 ticket_info.is_ticket_voucher 設為 true，並嚴格執行以下 5 項防偽檢核（發現任一項異常，一律判定為「高風險」、is_escrow_eligible 設為 false，且 score_voucher_fake 設為 85 以上）：
1. **憑證性質陷阱（「購票證明聯」冒充入場券）**：檢查實體票券右下角或版面是否標註「購票證明聯」、「收執聯」或「非入場券」。
2. **實體印刷與裁切破綻**：檢視實體票券是否缺乏超商熱感應票紙的防偽底紋與機台鋸齒撕裂邊，反而呈現一般影印紙質感、人工美工刀手動裁切直角。
3. **票面塗改與遮蔽痕跡**：檢查票面文字、條碼、座位或金額周圍是否有異常刮除、塗抹、馬賽克遮蔽或數位 P 圖貼上覆蓋痕跡。
4. **字體與排版矛盾**：網頁截圖中訂單編號、票價、座位區域的字體大小、粗細、對齊方式是否與官方系統不一致。
5. **數值與日期邏輯矛盾**：單張票價 × 張數 是否等於總金額？以及活動日期是否為已過期多年的歷史場次？
"""

# ==========================================
# 7. 可疑網址與釣魚網域規則比對引擎
# ==========================================
def apply_phishing_url_rules(parsed_json: dict) -> dict:
    if not parsed_json.get("is_valid_domain", True):
        parsed_json["_rule_engine_triggered"] = False
        return parsed_json

    official_domains = [
        "myship.7-11.com.tw", "famistore.famiport.com.tw", "www.famiport.com.tw",
        "ecpay.com.tw", "www.ecpay.com.tw", "tixcraft.com", "kktix.com",
        "ticket.ibon.com.tw", "kham.com.tw", "ticket.com.tw"
    ]
    brand_bait_keywords = ["7-11", "711", "myship", "fami", "ecpay", "tixcraft", "kktix", "ibon", "verify", "auth", "realname", "kyc"]
    shortener_domains = ["bit.ly", "reurl.cc", "tinyurl.com", "ppt.cc", "lihi1.com", "lihi2.com", "is.gd", "cutt.ly"]

    candidate_urls = list(parsed_json.get("extracted_urls", []))
    combined_text = " ".join(parsed_json.get("detected_signals", [])) + " " + parsed_json.get("action_advice", "")
    regex_urls = re.findall(r"(?:https?://)?(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?:/[^\s\)\"']*)?", combined_text)
    for u in regex_urls:
        if u not in candidate_urls:
            candidate_urls.append(u)

    rule_hits = []
    for raw_url in candidate_urls:
        clean_url = raw_url.strip().lower()
        if not clean_url or len(clean_url) < 5:
            continue
        parsed_uri = urlparse(clean_url if clean_url.startswith("http") else f"http://{clean_url}")
        host = parsed_uri.netloc.split(":")[0]
        if not host:
            continue

        is_official = any(host == off or host.endswith(f".{off}") for off in official_domains)
        if is_official:
            continue

        if any(kw in clean_url for kw in brand_bait_keywords):
            parsed_json["risk_level"] = "高風險"
            parsed_json["is_escrow_eligible"] = False
            parsed_json["score_payment_risk"] = max(int(parsed_json.get("score_payment_risk", 0)), 96)
            parsed_json["score_rhetoric_trap"] = max(int(parsed_json.get("score_rhetoric_trap", 0)), 88)
            msg = f"[規則庫網域攔截] 偵測到偽冒官方品牌的釣魚網址（{raw_url}），網域「{host}」非官方正版白名單。"
            if msg not in rule_hits:
                rule_hits.append(msg)
        elif any(host == sh or host.endswith(f".{sh}") for sh in shortener_domains):
            if parsed_json.get("risk_level") == "低風險":
                parsed_json["risk_level"] = "中風險"
            parsed_json["score_payment_risk"] = max(int(parsed_json.get("score_payment_risk", 0)), 75)
            msg = f"[規則庫短網址預警] 對話包含隱藏真實網域的短網址（{raw_url}），慎防跳轉至假賣貨便或釣魚頁面。"
            if msg not in rule_hits:
                rule_hits.append(msg)

    if rule_hits:
        existing_signals = parsed_json.get("detected_signals", [])
        parsed_json["detected_signals"] = rule_hits + existing_signals
        parsed_json["_rule_engine_triggered"] = True
    else:
        parsed_json["_rule_engine_triggered"] = False

    return parsed_json

def analyze_single_image(file_name, img, max_retries=4):
    target_models = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-2.0-flash"]
    start_time = time.time()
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
                elapsed = round(time.time() - start_time, 2)
                parsed_json = json.loads(response.text)
                parsed_json = apply_phishing_url_rules(parsed_json)
                parsed_json["_meta"] = {"model_used": model_name, "latency_sec": elapsed}
                updated_raw_json = json.dumps(parsed_json, ensure_ascii=False, indent=2)
                return file_name, parsed_json, updated_raw_json
            except Exception as e:
                err_msg = str(e)
                if ("503" in err_msg or "UNAVAILABLE" in err_msg or "429" in err_msg or "RESOURCE_EXHAUSTED" in err_msg) and attempt < max_retries - 1:
                    time.sleep(2.5 * (attempt + 1))
                    continue
                error_logs.append(f"[{model_name}] {err_msg[:80]}")
                break
                
    fallback = {
        "is_valid_domain": False,
        "image_category": "系統異常",
        "risk_level": "無效樣本",
        "confidence_score": 0,
        "score_rhetoric_trap": 0,
        "score_voucher_fake": 0,
        "score_payment_risk": 0,
        "extracted_urls": [],
        "ticket_info": {
            "is_ticket_voucher": False,
            "platform_name": "無",
            "event_and_seat": "無",
            "price_and_qty": "無",
            "extracted_total_price": 0,
            "extracted_qty": 1,
            "math_and_layout_check": "系統連線異常"
        },
        "detected_signals": [f"API 推論超時或異常：{'; '.join(error_logs)}"],
        "action_advice": "系統連線不穩定，請稍後再試。",
        "counter_script": "無",
        "is_escrow_eligible": False,
        "_rule_engine_triggered": False,
        "_meta": {"model_used": "none", "latency_sec": round(time.time() - start_time, 2)}
    }
    return file_name, fallback, json.dumps(fallback, ensure_ascii=False, indent=2)

# ==========================================
# 8. 跨頁面訂單資料橋接器
# ==========================================
def parse_amount_from_str(price_str: str, fallback_int: int = 0) -> int:
    if fallback_int and fallback_int >= 100:
        return int(fallback_int)
    if not price_str or price_str == "無":
        return 4800
    cleaned = price_str.replace(",", "")
    nums = [int(n) for n in re.findall(r"\d+", cleaned) if int(n) >= 100]
    return max(nums) if nums else 4800

def sync_ai_report_to_session(file_name: str, data: dict, target_status: str = "AWAITING_PAYMENT"):
    t_info = data.get("ticket_info", {})
    event_str = t_info.get("event_and_seat", "")
    if not event_str or event_str == "無":
        event_str = f"二手票券履約交易（來源：{file_name}）"

    parsed_amount = parse_amount_from_str(t_info.get("price_and_qty", ""), t_info.get("extracted_total_price", 0))
    max_risk_score = max(
        int(data.get("score_rhetoric_trap", 0)),
        int(data.get("score_voucher_fake", 0)),
        int(data.get("score_payment_risk", 0))
    )
    signals_summary = "；".join(data.get("detected_signals", [])[:2])

    order_id = f"TG-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:4].upper()}"
    st.session_state.active_order = {
        "order_id": order_id,
        "event_name": event_str,
        "delivery_method": f"{t_info.get('platform_name', '官方系統')} 取票序號 / 轉讓",
        "deadline": (datetime.now() + timedelta(hours=24)).strftime("%Y-%m-%d %H:%M"),
        "amount": parsed_amount,
        "seller_id": "@verified_seller",
        "risk_level": data.get("risk_level", "中風險"),
        "risk_score": max_risk_score,
        "ai_note": signals_summary or data.get("action_advice", "請依平台履約程序確認實體票券後再行撥款。")
    }
    st.session_state.seller_deal_accepted = False
    st.session_state.ticket_delivery_data = {"code": "", "note": "", "proof_bytes": None, "proof_name": ""}
    st.session_state.order_status = target_status
    st.session_state.audit_logs = [
        f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 系統完成『{file_name}』AI 語意與網域規則雙重防詐鑑識（判定：{data.get('risk_level')}）。"
    ]
    if target_status == "AWAITING_PAYMENT":
        st.session_state.audit_logs.append(
            f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 買方發起安全履約託管邀請（單號：{order_id}，金額 NT$ {parsed_amount:,}）。"
        )
    elif target_status == "DISPUTED":
        st.session_state.audit_logs.append(
            f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 系統偵測到高風險異常特徵，自動產生 165 反詐騙存證紀錄。"
        )
    # 寫入全站共用暫存庫，支援手機與電腦跨裝置同步
    save_order(order_id, st.session_state.active_order, target_status, accepted=False)
    return order_id

def generate_markdown_report(results_dict):
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    lines = [
        "# Ticket Guard 二手票券防詐 AI 鑑識報告書",
        f"- **報告生成時間**：{now_str}",
        f"- **本次檢測樣本總數**：{len(results_dict)} 件",
        "- **鑑識引擎版本**：Ticket Guard Multi-Modal + URL Rule Engine v2.8",
        "",
        "---",
        ""
    ]
    for idx, (fname, item) in enumerate(results_dict.items(), 1):
        d = item["data"]
        t_info = d.get("ticket_info", {})
        urls = d.get("extracted_urls", [])
        lines.append(f"## 樣本 {idx}：`{fname}`")
        lines.append(f"- **綜合風險等級**：**{d.get('risk_level')}** （AI 信心指數：{d.get('confidence_score')}%）")
        lines.append(f"- **影像場景分類**：{d.get('image_category')}")
        if urls:
            lines.append(f"- **萃取網址與網域比對**：`{', '.join(urls)}`")
        if t_info.get("is_ticket_voucher"):
            lines.append(f"- **售票憑證拆解**：系統 `{t_info.get('platform_name')}` ｜ 場次 `{t_info.get('event_and_seat')}` ｜ 票價 `{t_info.get('price_and_qty')}` ｜ 核對結果：{t_info.get('math_and_layout_check')}")
        lines.append("\n### 分析特徵與判定理由")
        for sig in d.get("detected_signals", []):
            lines.append(f"1. {sig}")
        lines.append("\n### 安全處置建議")
        lines.append(f"> {d.get('action_advice')}\n")
        lines.append("---\n")
    return "\n".join(lines)

def reset_dialog_state():
    st.session_state.show_escrow_target = None

# ==========================================
# 9. 側邊欄標準動線導航
# ==========================================
st.sidebar.markdown("<div style='font-size: 0.72rem; font-weight: 700; color: #64748B; letter-spacing: 0.1em; margin-bottom: 0.75rem;'>TICKET GUARD FLOW</div>", unsafe_allow_html=True)
st.sidebar.page_link("app.py", label="1. 買方防詐雷達")
st.sidebar.page_link("pages/1_escrow_orders.py", label="2. 買方安全履約信託")
st.sidebar.page_link("pages/2_seller_portal.py", label="3. 賣方履約確認台")
st.sidebar.page_link("pages/3_anti_fraud_165.py", label="4. 165 反詐騙存證中心")

if st.session_state.active_order and st.session_state.order_status != "NONE":
    curr_order = st.session_state.active_order
    curr_st = st.session_state.order_status
    st.sidebar.markdown("---")
    if curr_st == "DISPUTED":
        st.sidebar.error(f"單號 `{curr_order['order_id']}` 處於高風險/爭議存證狀態，請至「165 反詐騙存證中心」匯出資料。")
    elif curr_st == "COMPLETED":
        st.sidebar.success(f"單號 `{curr_order['order_id']}` 已驗票撥款結案。")
    elif st.session_state.seller_deal_accepted:
        st.sidebar.success(f"賣方已接單：`{curr_order['order_id']}`\n\n金額：NT$ {curr_order['amount']:,}")
    else:
        st.sidebar.info(f"進行中託管單：`{curr_order['order_id']}`\n\n金額：NT$ {curr_order['amount']:,}")

st.sidebar.markdown("---")
st.sidebar.caption("展示環境：履約託管與金流狀態為模擬流程，重新整理頁面可重置。")

# ==========================================
# 10. 頂部極簡品牌列
# ==========================================
st.markdown("""
<div class="brand-header">
<div>
<div class="brand-eyebrow">TICKET GUARD · V2.8</div>
<h1 class="brand-title">Ticket Guard</h1>
<p class="brand-subtitle">票券交易風險鑑識（含釣魚網域規則庫與溢價偵測）與模擬履約託管系統</p>
</div>
<div class="status-chip">
<span class="status-dot"></span> AI + Rule Engine
</div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 11. 主工作區雙欄佈局
# ==========================================
col_left, col_right = st.columns([1, 1.25], gap="large")

with col_left:
    st.markdown('<div class="eyebrow-label">01 / Upload Evidence · 上傳檢測截圖</div>', unsafe_allow_html=True)
    uploaded_files = st.file_uploader(
        "拖曳或點擊上傳對話紀錄、網頁訂單截圖或實體票券照片", 
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        label_visibility="collapsed"
    )

    st.markdown("<div style='font-size: 0.8rem; color: #64748B; margin: 0.5rem 0 0.35rem 0;'>手邊沒有截圖？一鍵載入展示測試案例：</div>", unsafe_allow_html=True)
    demo_c1, demo_c2, demo_c3 = st.columns([1.2, 1.2, 0.8])
    with demo_c1:
        if st.button("載入詐騙範例", use_container_width=True):
            st.session_state.demo_samples = [create_demo_sample("high_risk")]
            st.session_state.analysis_results = {}
            st.rerun()
    with demo_c2:
        if st.button("載入正常範例", use_container_width=True):
            st.session_state.demo_samples = [create_demo_sample("low_risk")]
            st.session_state.analysis_results = {}
            st.rerun()
    with demo_c3:
        if st.session_state.demo_samples and st.button("清除", use_container_width=True):
            st.session_state.demo_samples = []
            st.session_state.analysis_results = {}
            st.rerun()

    active_items = []
    if uploaded_files:
        for f in uploaded_files:
            f.seek(0)
            active_items.append({"name": f.name, "bytes": f.read()})
    elif st.session_state.demo_samples:
        active_items = st.session_state.demo_samples

    if active_items:
        st.markdown(f"<div style='font-size: 0.84rem; color: #475569; margin: 0.65rem 0 0.75rem 0;'>已載入 <b style='color:#0F172A;'>{len(active_items)}</b> 件待鑑識樣本</div>", unsafe_allow_html=True)
        grid_cols = st.columns(3)
        for idx, item in enumerate(active_items):
            with grid_cols[idx % 3]:
                img_preview = Image.open(io.BytesIO(item["bytes"]))
                st.image(img_preview, caption=item["name"], use_container_width=True)
        
        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)
        if st.button("執行智慧防詐鑑識", type="primary", use_container_width=True):
            if not check_rate_limit(cooldown_seconds=10):
                st.stop()

            st.session_state.analysis_results = {}
            st.session_state.show_escrow_target = None
            
            progress_bar = st.progress(0)
            status_text = st.empty()
            status_text.caption("正在進行多維度防偽特徵萃取、釣魚網域比對與反制話術生成...")
            
            total_files = len(active_items)
            completed_count = 0
            
            tasks = [
                (item["name"], Image.open(io.BytesIO(item["bytes"])).copy())
                for item in active_items
            ]
            
            with ThreadPoolExecutor(max_workers=min(3, total_files)) as executor:
                future_to_name = {
                    executor.submit(analyze_single_image, name, img): name 
                    for name, img in tasks
                }
                for future in as_completed(future_to_name):
                    fname, structured_data, raw_json_str = future.result()
                    st.session_state.analysis_results[fname] = {
                        "data": structured_data,
                        "raw_json": raw_json_str
                    }
                    completed_count += 1
                    progress_bar.progress(completed_count / total_files)
            
            status_text.empty()
            st.rerun()
            
        if st.session_state.analysis_results:
            st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
            st.markdown('<div class="eyebrow-label">02 / Export Report · 匯出鑑識存證</div>', unsafe_allow_html=True)
            dl_col1, dl_col2 = st.columns(2)
            
            with dl_col1:
                report_md = generate_markdown_report(st.session_state.analysis_results)
                st.download_button(
                    label="下載防詐報告書 (.md)",
                    data=report_md.encode("utf-8"),
                    file_name=f"TicketGuard_鑑識報告書_{datetime.now().strftime('%Y%m%d')}.md",
                    mime="text/markdown",
                    use_container_width=True
                )

            with dl_col2:
                export_rows = []
                for fname, item in st.session_state.analysis_results.items():
                    d = item["data"]
                    t_info = d.get("ticket_info", {})
                    export_rows.append({
                        "檔案名稱": fname,
                        "圖片分類": d.get("image_category"),
                        "風險等級": d.get("risk_level"),
                        "觸發釣魚網域規則": d.get("_rule_engine_triggered", False),
                        "AI信心度(%)": d.get("confidence_score"),
                        "分析特徵與判定理由": "；".join(d.get("detected_signals", [])),
                        "萃取網址": ", ".join(d.get("extracted_urls", [])),
                        "售票平台": t_info.get("platform_name"),
                        "允許履約託管": d.get("is_escrow_eligible")
                    })
                df_export = pd.DataFrame(export_rows)
                csv_bytes = df_export.to_csv(index=False).encode("utf-8-sig")
                st.download_button(
                    label="匯出結構化數據 (.csv)",
                    data=csv_bytes,
                    file_name=f"TicketGuard_檢測數據_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
    else:
        st.markdown("""
<div class="empty-placeholder">
<div style="font-weight: 600; font-size: 0.96rem; color: #0F172A;">尚未上傳檢測圖片</div>
<div style="font-size: 0.84rem; color: #64748B; margin-top: 0.4rem; line-height: 1.6;">
支援 LINE / IG 私訊對話截圖（自動比對釣魚網址）、拓元 / KKTIX 訂單畫面或實體票券照片，亦可點擊上方「一鍵載入展示測試案例」體驗
</div>
</div>
""", unsafe_allow_html=True)
        st.session_state.analysis_results = {}
        st.session_state.show_escrow_target = None

with col_right:
    st.markdown('<div class="eyebrow-label">03 / Analysis & Evidence · 分析結果與判定理由</div>', unsafe_allow_html=True)
    
    if st.session_state.analysis_results and active_items:
        tab_titles = [f"{item['name']}" for item in active_items if item["name"] in st.session_state.analysis_results]
        if tab_titles:
            tabs = st.tabs(tab_titles)
            for idx, item in enumerate(active_items):
                fname = item["name"]
                if fname not in st.session_state.analysis_results:
                    continue
                
                res_obj = st.session_state.analysis_results[fname]
                data = res_obj["data"]
                raw_json = res_obj["raw_json"]
                
                is_valid_domain = data.get("is_valid_domain", True)
                risk = data.get("risk_level", "中風險")
                if not is_valid_domain:
                    risk = "無效樣本"
                    
                category = data.get("image_category", "交易截圖")
                confidence = data.get("confidence_score", 85)
                reasons = data.get("detected_signals", [])
                action = data.get("action_advice", "")
                counter_script = data.get("counter_script", "")
                is_escrow_ok = data.get("is_escrow_eligible", False) and is_valid_domain
                latency = data.get("_meta", {}).get("latency_sec", 0)
                rule_triggered = data.get("_rule_engine_triggered", False)
                extracted_urls = data.get("extracted_urls", [])
                
                t_info = data.get("ticket_info", {})
                is_voucher = t_info.get("is_ticket_voucher", False) and is_valid_domain
                
                with tabs[idx]:
                    style_map = {
                        "高風險": {
                            "title": "高危險詐騙特徵 · 強烈建議中止交易",
                            "desc": "系統偵測到詐騙話術誘導、釣魚假網址、異常金流要求，或憑證存在修圖/偽造破綻。",
                            "accent": "accent-high",
                            "badge": "badge-high"
                        },
                        "中風險": {
                            "title": "具潛在交易風險 · 建議落實二次核驗",
                            "desc": "存在非即時面交匯款或部分憑證資訊不完整，請務必透過安全託管保障資金。",
                            "accent": "accent-medium",
                            "badge": "badge-medium"
                        },
                        "低風險": {
                            "title": "符合安全交易標準 · 未見明顯異常",
                            "desc": "符合當面驗票付款或官方取票流程，憑證排版與數值邏輯正常。",
                            "accent": "accent-low",
                            "badge": "badge-low"
                        },
                        "無效樣本": {
                            "title": "非票券交易影像 · 系統已自動攔截",
                            "desc": "此圖片非交易對話紀錄亦非購票憑證，無法進行防詐判讀，請重新上傳正確截圖。",
                            "accent": "accent-invalid",
                            "badge": "badge-invalid"
                        }
                    }
                    curr = style_map.get(risk, style_map["中風險"])
                    rule_badge_html = (
                        '<span class="info-pill" style="background:#FFF1F2; color:#BE123C; border-color:#FECDD3;">規則庫網域攔截</span>'
                        if rule_triggered else ""
                    )

                    result_html = f"""
<div class="result-card {curr['accent']}">
<div style="font-size: 0.74rem; font-weight: 700; color: #64748B; letter-spacing: 0.06em; margin-bottom: 0.65rem;">一、系統分析結果</div>
<div style="display: flex; align-items: center; flex-wrap: wrap; gap: 0.4rem;">
<span class="badge-pill {curr['badge']}">{risk}</span>
<span class="info-pill">{category}</span>
<span class="info-pill">AI 信心度 {confidence}%</span>
<span class="info-pill">耗時 {latency}s</span>
{rule_badge_html}
</div>
<div style="font-weight: 700; font-size: 1.12rem; color: #0F172A; margin-top: 0.85rem;">{curr['title']}</div>
<div style="font-size: 0.88rem; color: #475569; margin-top: 0.3rem; line-height: 1.6;">{curr['desc']}</div>
</div>
"""
                    st.markdown(result_html, unsafe_allow_html=True)

                    if is_valid_domain:
                        st.markdown("<div style='font-size:0.78rem; font-weight:700; color:#475569; margin: 0.2rem 0 0.45rem 0;'>三維風險指標拆解</div>", unsafe_allow_html=True)
                        c_s1, c_s2, c_s3 = st.columns(3)
                        with c_s1:
                            s1 = int(data.get("score_rhetoric_trap", 0))
                            st.metric("話術誘導風險", f"{s1} / 100")
                            st.progress(min(s1, 100) / 100)
                        with c_s2:
                            s2 = int(data.get("score_voucher_fake", 0))
                            st.metric("憑證造假風險", f"{s2} / 100")
                            st.progress(min(s2, 100) / 100)
                        with c_s3:
                            s3 = int(data.get("score_payment_risk", 0))
                            st.metric("金流異常風險", f"{s3} / 100")
                            st.progress(min(s3, 100) / 100)
                        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

                    reasons_rows_html = ""
                    for r_idx, r_text in enumerate(reasons, 1):
                        reasons_rows_html += f'<div class="reason-row"><div class="reason-num">{r_idx}</div><div>{r_text}</div></div>'

                    reason_card_html = f"""
<div class="reason-card">
<div class="reason-title">二、分析特徵與判定理由</div>
{reasons_rows_html}
<div style="margin-top: 0.85rem; padding: 0.8rem 1rem; background: #F8FAFC; border-left: 3px solid #3B82F6; border-radius: 4px; font-size: 0.88rem; color: #1E293B; line-height: 1.6;">
<b>處置建議：</b>{action}
</div>
</div>
"""
                    st.markdown(reason_card_html, unsafe_allow_html=True)

                    if is_valid_domain and counter_script and counter_script != "無":
                        with st.expander("賣家反制 / 索證話術（點擊右上角圖示一鍵複製）", expanded=(risk in ["高風險", "中風險"])):
                            st.caption("可直接複製下方話術回覆賣家，測試對方是否願意配合驗證：")
                            st.code(counter_script, language="markdown")

                    if extracted_urls and is_valid_domain:
                        urls_str = " 、 ".join([f"<code>{u}</code>" for u in extracted_urls])
                        st.markdown(f"""
<div style="background: #FFFFFF; border: 1px solid #CBD5E1; border-radius: 8px; padding: 0.85rem 1.1rem; margin-bottom: 1rem; font-size: 0.85rem; color: #334155;">
<b>網域規則庫比對明細：</b>共偵測到 {len(extracted_urls)} 組連結（{urls_str}），已完成官方白名單交叉核驗。
</div>
""", unsafe_allow_html=True)

                    if is_voucher:
                        voucher_html = f"""
<div class="reason-card">
<div class="reason-title">三、購票憑證結構化萃取與價格合理性試算</div>
<div class="ocr-grid">
<div class="ocr-item">
<div class="ocr-key">售票系統</div>
<div class="ocr-val">{t_info.get('platform_name', '未知')}</div>
</div>
<div class="ocr-item">
<div class="ocr-key">票價與張數</div>
<div class="ocr-val">{t_info.get('price_and_qty', '未標示')}</div>
</div>
<div class="ocr-item" style="grid-column: span 2;">
<div class="ocr-key">活動場次與座位</div>
<div class="ocr-val">{t_info.get('event_and_seat', '未標示')}</div>
</div>
<div class="ocr-item" style="grid-column: span 2;">
<div class="ocr-key">版面工藝與數值邏輯驗算</div>
<div class="ocr-val">{t_info.get('math_and_layout_check', '核驗完成')}</div>
</div>
</div>
</div>
"""
                        st.markdown(voucher_html, unsafe_allow_html=True)

                        detected_total = parse_amount_from_str(t_info.get("price_and_qty", ""), t_info.get("extracted_total_price", 0))
                        detected_qty = max(1, int(t_info.get("extracted_qty", 1)))
                        with st.expander("票價溢價率 / 異常低價檢測器（輸入官方原價試算）", expanded=True):
                            p_col1, p_col2 = st.columns([1.2, 1.8])
                            with p_col1:
                                orig_unit_price = st.number_input(
                                    "官方單張原價 (NTD)",
                                    min_value=100,
                                    value=max(100, int(detected_total // detected_qty)),
                                    step=100,
                                    key=f"orig_price_{fname}_{idx}"
                                )
                            with p_col2:
                                official_total = orig_unit_price * detected_qty
                                diff_ratio = ((detected_total - official_total) / official_total) * 100
                                if diff_ratio <= -30:
                                    st.markdown(f"""
<div style="background:#FFF1F2; border:1px solid #FECDD3; border-radius:6px; padding:0.75rem 1rem; color:#BE123C; font-size:0.86rem;">
<b>異常低價釣魚警報（折價 {abs(diff_ratio):.1f}%）</b>：賣家開價 NT$ {detected_total:,} 遠低於官方總原價 NT$ {official_total:,}，極高機率為「假低價真詐財」誘餌。
</div>
""", unsafe_allow_html=True)
                                elif diff_ratio >= 50:
                                    st.markdown(f"""
<div style="background:#FFFBEB; border:1px solid #FDE68A; border-radius:6px; padding:0.75rem 1rem; color:#B45309; font-size:0.86rem;">
<b>高溢價黃牛警示（溢價 +{diff_ratio:.1f}%）</b>：開價 NT$ {detected_total:,} 高出官方總原價 NT$ {official_total:,}，請注意《文創法》黃牛加價轉售風險並務必使用履約託管。
</div>
""", unsafe_allow_html=True)
                                else:
                                    st.markdown(f"""
<div style="background:#ECFDF5; border:1px solid #A7F3D0; border-radius:6px; padding:0.75rem 1rem; color:#047857; font-size:0.86rem;">
<b>價格區間合理（差異 {diff_ratio:+.1f}%）</b>：交易總額 NT$ {detected_total:,} 與官方總原價 NT$ {official_total:,}（{detected_qty} 張）相符。
</div>
""", unsafe_allow_html=True)
                    
                    if not is_valid_domain:
                        st.markdown("""
<div style="background: #F1F5F9; border: 1px solid #CBD5E1; border-radius: 8px; padding: 0.95rem 1.2rem; color: #475569; font-size: 0.88rem; margin-bottom: 1rem;">
<b>無效樣本攔截</b>：非票券交易相關截圖，系統已自動關閉履約託管功能。
</div>
""", unsafe_allow_html=True)
                    elif not is_escrow_ok or risk == "高風險":
                        st.markdown("""
<div style="background: #FFF1F2; border: 1px solid #FECDD3; border-radius: 8px; padding: 0.95rem 1.2rem; color: #BE123C; font-size: 0.88rem; margin-bottom: 0.8rem;">
<b>高風險交易阻斷</b>：系統已鎖定託管申請，請勿向對方進行任何形式之轉帳或代碼繳費。
</div>
""", unsafe_allow_html=True)
                        if st.button("前往 165 反詐騙自保中心匯出報案存證", key=f"btn_165_{fname}_{idx}", type="primary", use_container_width=True):
                            sync_ai_report_to_session(fname, data, target_status="DISPUTED")
                            st.switch_page("pages/3_anti_fraud_165.py")
                    else:
                        st.markdown("""
<div class="escrow-box">
<div style="font-size: 0.94rem; font-weight: 700; color: #0F172A; margin-bottom: 0.25rem;">啟用第三方履約保證</div>
<div style="font-size: 0.85rem; color: #475569; margin-bottom: 0.9rem; line-height: 1.5;">
避免私下先匯款風險。系統將自動帶入本張截圖解析的活動與金額，由綠界專戶暫扣款項，驗票無誤後才撥款。
</div>
""", unsafe_allow_html=True)
                        if st.button("發起安全履約託管下單", key=f"btn_escrow_{fname}_{idx}", type="primary", use_container_width=True):
                            sync_ai_report_to_session(fname, data, target_status="AWAITING_PAYMENT")
                            st.session_state.show_escrow_target = fname
                            st.rerun()
                        st.markdown("</div>", unsafe_allow_html=True)
                    
                    with st.expander("查看結構化 JSON 原始輸出"):
                        st.code(raw_json, language="json")
                        
    elif active_items:
        st.markdown("""
<div class="empty-placeholder">
<div style="font-weight: 600; font-size: 0.96rem; color: #0F172A;">樣本已就緒</div>
<div style="font-size: 0.84rem; color: #64748B; margin-top: 0.35rem;">點擊左側「執行智慧防詐鑑識」開始分析</div>
</div>
""", unsafe_allow_html=True)
    else:
        st.markdown("""
<div class="empty-placeholder">
<div style="font-weight: 600; font-size: 0.96rem; color: #0F172A;">等待檢測數據</div>
<div style="font-size: 0.84rem; color: #64748B; margin-top: 0.35rem;">上傳截圖並完成分析後，系統分析結果與判定理由將顯示於此</div>
</div>
""", unsafe_allow_html=True)

# ==========================================
# 12. 安全履約交易邀請彈窗（含跨裝置賣方專屬接單連結）
# ==========================================
target_file = st.session_state.show_escrow_target
current_uploaded_names = [item["name"] for item in active_items]

if target_file and (target_file in st.session_state.analysis_results) and (target_file in current_uploaded_names) and st.session_state.active_order:
    curr_order = st.session_state.active_order
    base_url = "https://ticketguard.streamlit.app/seller_portal"
    seller_link = (
        f"{base_url}?order_id={quote(curr_order['order_id'])}"
        f"&amount={curr_order['amount']}"
        f"&event={quote(curr_order['event_name'])}"
        f"&method={quote(curr_order['delivery_method'])}"
    )
    invite_message = (
        f"您好！為保障雙方票券交易安全，我已在 Ticket Guard 建立第三方履約託管訂單（單號：{curr_order['order_id']}）。\n"
        f"款項 NT$ {curr_order['amount']:,} 會由綠界第三方專戶暫扣，待取票驗證無誤後系統撥款，手續費由我負擔。\n"
        f"請點擊以下連結確認接單：\n{seller_link}"
    )
    try:
        @st.dialog("安全履約交易邀請已建立", on_dismiss=reset_dialog_state)
        def render_escrow_dialog():
            st.markdown(f"**檢測來源**：`{target_file}` ｜ **託管單號**：`{curr_order['order_id']}`")
            st.info("複製以下邀請訊息傳送給賣方。對方點擊連結後即可跨裝置開啟該筆訂單並核驗接單。")
            st.code(invite_message, language="markdown")
            
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"**託管本金**：`NT$ {curr_order['amount']:,}`")
                st.markdown("**履約機構**：綠界科技 ECPay 專戶")
            with c2:
                st.markdown("**服務費率**：2.5% (買方全額吸收)")
                st.markdown("**目前狀態**：待賣方核驗接單")
            
            st.markdown("---")
            col_go1, col_go2 = st.columns(2)
            with col_go1:
                if st.button("前往賣方確認台核驗接單", type="primary", use_container_width=True):
                    st.session_state.show_escrow_target = None
                    st.switch_page("pages/2_seller_portal.py")
            with col_go2:
                if st.button("查看買方託管專區狀態", use_container_width=True):
                    st.session_state.show_escrow_target = None
                    st.switch_page("pages/1_escrow_orders.py")
        render_escrow_dialog()
    except TypeError:
        @st.dialog("安全履約交易邀請已建立")
        def render_escrow_dialog_compat():
            st.markdown(f"**檢測來源**：`{target_file}` ｜ **託管單號**：`{curr_order['order_id']}`")
            st.code(invite_message, language="markdown")
            if st.button("前往賣方確認台核驗接單", type="primary", use_container_width=True):
                st.session_state.show_escrow_target = None
                st.switch_page("pages/2_seller_portal.py")
        render_escrow_dialog_compat()
else:
    st.session_state.show_escrow_target = None