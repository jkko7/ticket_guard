import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="Ticket Guard | 165 反詐騙自保與存證中心",
    page_icon="🚨",
    layout="wide"
)

# 強制亮白高對比 SaaS 樣式（解決深色模式白字隱形問題）
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
    
    .stApp {
        background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%) !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        color: #0f172a !important;
    }

    label, .stMarkdown p, [data-testid="stWidgetLabel"] p {
        color: #0f172a !important;
        font-weight: 600 !important;
    }

    input, [data-baseweb="select"] > div, [data-baseweb="input"] > div {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border-color: #cbd5e1 !important;
    }

    .order-header {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 16px;
        padding: 1.5rem 2rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.04);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .saas-card {
        background: #ffffff;
        border-radius: 14px;
        padding: 1.5rem;
        border: 1px solid #e2e8f0;
        box-shadow: 0 1px 3px rgba(0,0,0,0.03);
        margin-bottom: 1.25rem;
        color: #0f172a;
    }
    .section-header {
        font-size: 0.85rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #475569;
        margin-bottom: 0.8rem;
    }
</style>
""", unsafe_allow_html=True)

# 1. 初始化共享狀態（確保直接從側邊欄進入此頁也能正常運作）
if "active_order" not in st.session_state:
    st.session_state.active_order = None
if "seller_deal_accepted" not in st.session_state:
    st.session_state.seller_deal_accepted = False
if "order_status" not in st.session_state:
    st.session_state.order_status = "NONE"
if "audit_logs" not in st.session_state:
    st.session_state.audit_logs = []
if "ticket_delivery_data" not in st.session_state:
    st.session_state.ticket_delivery_data = {"code": "", "note": ""}
if "seller_info" not in st.session_state:
    st.session_state.seller_info = {"phone": "", "bank": "尚未綁定", "acc_last4": "----"}

# 2. 情境式反詐騙自保行動指引資料庫
FRAUD_GUIDELINES = {
    "假冒第三方支付/賣貨便連結": [
        "切勿掃描對方傳來的「實名制認證 QR Code」或點擊不明短網址。",
        "官方賣貨便 / 交貨便絕不會要求買家「加 LINE 聯繫假客服」或「操作網銀解除分期」。",
        "若已輸入銀行帳號或簡訊驗證碼，請立即撥打銀行客服掛失並通知 165 圈存止付。"
    ],
    "偽造購票訂單憑證": [
        "核對憑證上的字體間距、訂單編號格式與官方售票系統是否一致（詐騙常使用修圖修改日期與座位）。",
        "要求賣家提供「現場錄影重新整理網頁」的動態畫面，而非單張靜態截圖。",
        "拒絕「先匯款一半訂金才給看完整序號」的要求。"
    ],
    "誘導跳出平台私下交易": [
        "凡是以「平台手續費太高、帳號受限」為由要求改用私下轉帳或無卡存款者，均為高風險話術。",
        "完整保存社群對話紀錄（包含對方主頁網址、ID 與頭貼），避免對方封鎖後難以追查。"
    ],
    "託管交割異常（賣家失聯/假序號）": [
        "立即於「買方安全履約信託專區」點擊異常凍結，確保專戶款項不會撥付給賣方。",
        "保留平台自動生成的「交易存證時間軸（Audit Log）」與賣家提交的無效序號紀錄作為證據。",
        "若賣家已完成實名接單，可直接將存證報告內的「賣方綁定收款銀行與末四碼」提供給警方追查。"
    ]
}

def generate_165_evidence_report(
    order_info: dict,
    audit_logs: list,
    fraud_type: str,
    custom_notes: str,
    seller_accepted: bool,
    seller_info: dict,
    delivery_data: dict
) -> str:
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    has_order = (order_info is not None)

    # 整理賣方綁定帳戶資訊
    if seller_accepted and seller_info.get("bank") != "尚未綁定":
        seller_bank_str = f"{seller_info.get('bank')}（帳號末四碼：{seller_info.get('acc_last4')} / 聯絡電話：{seller_info.get('phone', '未填')}）"
    else:
        seller_bank_str = "賣方尚未完成平台實名帳戶綁定"

    # 整理異常交割序號資訊
    bad_code = delivery_data.get("code", "").strip()
    bad_code_str = f"{bad_code}（備註：{delivery_data.get('note', '無')}）" if bad_code else "無（尚未交付或逾時未交票）"

    lines = [
        "==================================================",
        "       Ticket Guard 交易風險檢測與 165 報案存證摘要",
        "==================================================",
        f"報告生成時間：{now_str}",
        f"關聯託管單號：{order_info.get('order_id') if has_order else '尚未建立託管訂單（純 AI 截圖檢測存證）'}",
        f"系統風險評估：{order_info.get('risk_level', '高風險') if has_order else '高風險警示'} (風險指數：{order_info.get('risk_score', 'N/A') if has_order else 'N/A'}/100)",
        f"判定異常類型：{fraud_type}",
        "",
        "【一、 AI 辨識異常特徵與交割提示】",
        f"  • {order_info.get('ai_note') if has_order else '系統偵測到疑似票券交易詐騙話術或異常憑證特徵。'}",
        "",
        "【二、 交易標的與賣方核驗線索】",
        f"  • 目標活動標的：{order_info.get('event_name') if has_order else '（請手動補充活動名稱）'}",
        f"  • 賣方社群帳號：{order_info.get('seller_id') if has_order else '（請手動補充對方帳號）'}",
        f"  • 賣方綁定收款帳戶：{seller_bank_str}",
        f"  • 賣方交付異常序號：{bad_code_str}",
        f"  • 交易涉及金額：NT$ {order_info.get('amount', 0):,} 元" if has_order else "  • 交易涉及金額：（請手動補充金額）",
        f"  • 報案人補充線索：{custom_notes if custom_notes.strip() else '（請於報案前填入對方私下提供的匯款帳號、銀行代碼或釣魚網址）'}",
    ]

    if audit_logs:
        lines.extend([
            "",
            "【三、 平台不可竄改交易存證時間軸（Audit Log）】"
        ])
        for log in audit_logs:
            lines.append(f"  • {log}")

    lines.extend([
        "",
        "【四、 165 反詐騙報案檢核清單（前往派出所或線上檢舉前請備妥）】",
        "  [ ] 1. 雙方完整聊天對話紀錄截圖（需清楚顯示對方帳號 ID 與時間軸）",
        "  [ ] 2. 對方提供的假購票證明、QR Code 或釣魚網站網址截圖",
        "  [ ] 3. 匯款明細、網銀轉帳截圖或超商代碼繳費收據（若有金流發生）",
        "  [ ] 4. 報案人身分證件（前往鄰近派出所開立「受（處）理案件證明單」用）",
        "",
        "※ 緊急聯絡窗口：內政部警政署 165 反詐騙諮詢專線（24小時全年無休）",
        "※ 線上檢舉網址：https://165.npa.gov.tw/",
        "=================================================="
    ])
    return "\n".join(lines)

order_data = st.session_state.get("active_order")
audit_logs = st.session_state.get("audit_logs", [])
is_disputed = (st.session_state.get("order_status") == "DISPUTED")
seller_accepted = st.session_state.get("seller_deal_accepted", False)
seller_info = st.session_state.get("seller_info", {})
delivery_data = st.session_state.get("ticket_delivery_data", {})

# 頁首
st.markdown("""
<div class="order-header">
    <div>
        <h2 style="margin: 0; font-size: 1.5rem; font-weight: 700; color: #0f172a;">🚨 165 反詐騙報案自保與存證中心</h2>
        <p style="margin: 0.3rem 0 0 0; font-size: 0.9rem; color: #64748b;">針對可疑或爭議票券交易，提供即時防詐指引與一鍵報案存證包匯出</p>
    </div>
    <div style="background: #fef2f2; color: #dc2626; padding: 0.45rem 1rem; border-radius: 9999px; font-size: 0.82rem; font-weight: 600;">
        內政部警政署 165 聯防指引
    </div>
</div>
""", unsafe_allow_html=True)

if is_disputed and order_data:
    st.markdown(f"""
    <div style="background: #fef2f2; border: 1px solid #fecaca; border-left: 5px solid #dc2626; border-radius: 12px; padding: 1rem 1.5rem; margin-bottom: 1.5rem; color: #991b1b;">
        <b>🔒 已自動載入異常/凍結訂單（{order_data['order_id']}）存證資料</b>：系統已彙整您的 AI 風險分析、賣方綁定資訊與完整交易時間軸，請直接補充線索並下載存證包。
    </div>
    """, unsafe_allow_html=True)

col1, col2 = st.columns([3, 2], gap="large")

with col1:
    st.markdown('<div class="saas-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-header">🛡️ 情境式反詐騙自保行動指引</div>', unsafe_allow_html=True)
    
    # 若為託管爭議凍結，預設選中第 4 項「託管交割異常」
    default_idx = 3 if is_disputed else 1
    selected_type = st.selectbox(
        "選擇目前遇到的異常情境：",
        list(FRAUD_GUIDELINES.keys()),
        index=default_idx
    )
    
    tips = FRAUD_GUIDELINES[selected_type]
    tips_html = "".join([f"<li style='margin-bottom: 0.5rem;'>{t}</li>" for t in tips])
    st.markdown(f"""
    <div style="background: #f8fafc; border-left: 4px solid #2563eb; padding: 1rem 1.2rem; border-radius: 8px; margin-top: 0.8rem;">
        <ul style="margin: 0; padding-left: 1.2rem; font-size: 0.92rem; color: #1e293b; line-height: 1.7;">
            {tips_html}
        </ul>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="saas-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-header">📄 165 報案存證資料自動彙整</div>', unsafe_allow_html=True)
    custom_info = st.text_input(
        "補充對方私下提供的銀行帳戶 / 釣魚網址 / LINE ID（將自動寫入存證報告）：",
        placeholder="例如：中國信託 822-1234567890 / 可疑賣貨便網址"
    )
    report_content = generate_165_evidence_report(
        order_data, audit_logs, selected_type, custom_info, seller_accepted, seller_info, delivery_data
    )
    st.code(report_content, language="text")
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown('<div class="saas-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-header">📥 存證匯出與緊急報案通道</div>', unsafe_allow_html=True)
    st.markdown("""
    <p style="font-size: 0.88rem; color: #475569; line-height: 1.6;">
        系統已將您的檢測結果、賣方核驗資料與交易時間軸整理為標準格式。點擊下方按鈕即可下載純文字存證檔，方便上傳至 <b>165 全民防騙網</b> 或提供給警方製作筆錄。
    </p>
    """, unsafe_allow_html=True)

    st.download_button(
        label="📥 一鍵下載 165 報案存證包 (.txt)",
        data=report_content.encode("utf-8"),
        file_name=f"TicketGuard_165_存證_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
        mime="text/plain",
        type="primary",
        use_container_width=True
    )

    st.markdown("""
    <div style="margin-top: 1.2rem; padding-top: 1rem; border-top: 1px solid #f1f5f9; font-size: 0.88rem; color: #334155; line-height: 1.8;">
        <div>📞 <b>24小時反詐騙專線：</b>手機或市話直撥 <code>165</code></div>
        <div>🌐 <b>線上檢舉/報案入口：</b><a href="https://165.npa.gov.tw/" target="_blank" style="color: #2563eb; text-decoration: none; font-weight: 600;">前往 165 全民防騙網 ↗</a></div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<hr style='margin: 1.2rem 0; border-color: #f1f5f9;'>", unsafe_allow_html=True)
    if st.button("🔍 返回首頁重新檢測其他截圖", use_container_width=True):
        st.switch_page("app.py")

    st.markdown('</div>', unsafe_allow_html=True)