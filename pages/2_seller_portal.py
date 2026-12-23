import streamlit as st
from datetime import datetime
from shared_store import save_order, load_order

st.set_page_config(
    page_title="Ticket Guard | 賣方履約保證台",
    page_icon="T",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Noto+Sans+TC:wght@400;500;700&display=swap');

.stApp {
    background-color: #f8fafc !important;
    font-family: 'Inter', 'Noto Sans TC', sans-serif !important;
    color: #0f172a !important;
}

.seller-banner {
    background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
    border-radius: 14px;
    padding: 1.5rem;
    color: #ffffff !important;
    margin-bottom: 1.5rem;
}
.seller-banner h2, .seller-banner p, .seller-banner div {
    color: #ffffff !important;
}

.saas-card {
    background: #ffffff !important;
    border-radius: 14px;
    padding: 1.35rem;
    border: 1px solid #e2e8f0;
    box-shadow: 0 1px 3px rgba(0,0,0,0.03);
    margin-bottom: 1.1rem;
    color: #0f172a !important;
}

.section-header {
    font-size: 0.9rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #1e293b !important;
    margin-bottom: 0.8rem;
}

.order-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.95rem;
}
.order-table tr {
    border-bottom: 1px solid #f1f5f9;
    height: 42px;
}
.order-table td.label-col {
    color: #475569 !important;
    font-weight: 500;
}
.order-table td.val-col {
    color: #0f172a !important;
    font-weight: 600;
    text-align: right;
}

label[data-testid="stWidgetLabel"] p, .stMarkdown p {
    color: #0f172a !important;
    font-weight: 600 !important;
    font-size: 0.92rem !important;
}

input, [data-baseweb="select"] > div, [data-baseweb="input"] > div {
    background-color: #ffffff !important;
    color: #0f172a !important;
    border-color: #cbd5e1 !important;
}

[data-testid="stCheckbox"] label p {
    color: #1e293b !important;
    font-size: 0.88rem !important;
    line-height: 1.5 !important;
}

[data-testid="stAlert"] p, [data-testid="stAlert"] div {
    color: #1e293b !important;
    font-weight: 600 !important;
}

.stButton > button[kind="primary"] p {
    color: #ffffff !important;
    font-weight: 700 !important;
}

[data-testid="stFileUploader"] section {
    background-color: #f8fafc !important;
    border: 1.5px dashed #94a3b8 !important;
    border-radius: 10px !important;
}
[data-testid="stFileUploader"] section * {
    color: #334155 !important;
}
</style>
""", unsafe_allow_html=True)

# 1. 初始化共享狀態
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
if "seller_info" not in st.session_state:
    st.session_state.seller_info = {"phone": "0912-345-678", "bank": "玉山銀行 (808)", "acc_last4": "9012"}

def add_audit_log(action_text: str):
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st.session_state.audit_logs.append(f"[{now_str}] {action_text}")

# 1.5 自動讀取賣方點開的專屬邀請連結參數，並與全站共用暫存庫同步
params = st.query_params
if "order_id" in params:
    url_order_id = str(params.get("order_id", "")).strip()
    if url_order_id:
        cached = load_order(url_order_id)
        if cached:
            st.session_state.active_order = cached["order"]
            st.session_state.order_status = cached["status"]
            st.session_state.seller_deal_accepted = cached["seller_deal_accepted"]
            if cached.get("seller_info"):
                st.session_state.seller_info = cached["seller_info"]
        elif st.session_state.active_order is None or st.session_state.active_order.get("order_id") != url_order_id:
            try:
                url_amount = int(str(params.get("amount", "0")).replace(",", ""))
            except ValueError:
                url_amount = 0
            url_event = str(params.get("event", "二手票券履約交易"))
            url_method = str(params.get("method", "官方系統取票序號 / 轉讓"))

            new_order = {
                "order_id": url_order_id,
                "event_name": url_event,
                "delivery_method": url_method,
                "deadline": "24 小時內",
                "amount": url_amount,
                "seller_id": "@verified_seller",
                "risk_level": "中風險",
                "risk_score": 0,
                "ai_note": "透過買方專屬履約邀請連結自動載入訂單。"
            }
            st.session_state.active_order = new_order
            st.session_state.seller_deal_accepted = False
            st.session_state.order_status = "AWAITING_PAYMENT"
            save_order(url_order_id, new_order, "AWAITING_PAYMENT", accepted=False)
            add_audit_log(f"賣方透過專屬邀請連結開啟託管單 {url_order_id}（金額 NT$ {url_amount:,}）。")
elif st.session_state.active_order:
    cached = load_order(st.session_state.active_order["order_id"])
    if cached:
        st.session_state.order_status = cached["status"]
        st.session_state.seller_deal_accepted = cached["seller_deal_accepted"]
        if cached.get("seller_info"):
            st.session_state.seller_info = cached["seller_info"]

# 2. 空狀態引導
if st.session_state.active_order is None or st.session_state.order_status == "NONE":
    st.markdown("""
<div class="seller-banner">
<h2 style="margin: 0; font-size: 1.5rem; font-weight: 700;">Ticket Guard 賣方履約保證確認台</h2>
<p style="margin: 0.3rem 0 0 0; font-size: 0.9rem; opacity: 0.9;">第三方安全履約專戶賣方接單與交票中心</p>
</div>
<div style="background: white; border: 2px dashed #cbd5e1; border-radius: 14px; padding: 3.5rem 1.5rem; text-align: center; color: #64748b; margin-bottom: 1.2rem;">
<div style="font-weight: 700; font-size: 1.1rem; color: #1e293b;">目前尚無待賣方確認的託管邀請</div>
<div style="font-size: 0.92rem; color: #64748b; margin-top: 0.4rem;">請先於首頁「買方防詐雷達」完成截圖檢測並發起安全託管下單，或透過買方提供的專屬連結開啟。</div>
</div>
""", unsafe_allow_html=True)
    col_c1, col_c2, col_c3 = st.columns([1, 2, 1])
    with col_c2:
        if st.button("返回首頁發起交易檢測", type="primary", use_container_width=True):
            st.switch_page("app.py")
    st.stop()

order = st.session_state.active_order
status = st.session_state.order_status

st.markdown(f"""
<div class="seller-banner">
<div style="display: flex; justify-content: space-between; align-items: center;">
<div>
<h2 style="margin: 0; font-size: 1.5rem; font-weight: 700;">Ticket Guard 賣方履約保證確認台</h2>
<p style="margin: 0.3rem 0 0 0; font-size: 0.9rem; opacity: 0.9;">買方已向您發起「零風險履約託管交易」，款項全額由第三方專戶暫扣</p>
</div>
<div style="background: rgba(255,255,255,0.2); padding: 0.45rem 1rem; border-radius: 9999px; font-size: 0.85rem; font-weight: 600;">
單號：{order['order_id']}
</div>
</div>
</div>
""", unsafe_allow_html=True)

col_s1, col_s2 = st.columns([3, 2], gap="large")

with col_s1:
    status_display = {
        "AWAITING_PAYMENT": ("待賣方核驗接單 / 買方入金", "#fef9c3", "#854d0e"),
        "FUNDS_LOCKED": ("買方款項已鎖定專戶・請賣方交票", "#dcfce7", "#166534"),
        "TICKET_DELIVERED": ("序號與憑證已交付・等待買方驗票確認", "#f3e8ff", "#6b21a8"),
        "COMPLETED": ("買方驗票無誤・款項已撥付入帳", "#dbeafe", "#1e40af"),
        "DISPUTED": ("買方提出爭議申訴・款項凍結審查中", "#fee2e2", "#991b1b")
    }
    st_text, st_bg, st_color = status_display.get(status, ("處理中", "#fef9c3", "#854d0e"))

    st.markdown(f"""
<div class="saas-card">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.8rem;">
<div class="section-header" style="margin-bottom: 0;">託管交易明細與保障項目</div>
<span style="font-size: 0.8rem; background: {st_bg}; color: {st_color}; padding: 4px 12px; border-radius: 9999px; font-weight: 700;">
{st_text}
</span>
</div>
<table class="order-table">
<tr>
<td class="label-col">活動項目</td>
<td class="val-col">{order['event_name']}</td>
</tr>
<tr>
<td class="label-col">約定交割方式</td>
<td class="val-col">{order['delivery_method']}</td>
</tr>
<tr>
<td class="label-col">最晚交割期限</td>
<td class="val-col" style="color: #dc2626 !important;">{order['deadline']} 前</td>
</tr>
<tr>
<td class="label-col">約定成交金額</td>
<td class="val-col" style="font-size: 1.05rem;">NT$ {order['amount']:,} 元</td>
</tr>
<tr>
<td class="label-col">金流託管機構</td>
<td class="val-col">綠界科技 ECPay 履約專戶</td>
</tr>
<tr>
<td class="label-col">平台手續費 (2.5%)</td>
<td class="val-col" style="color: #16a34a !important;">NT$ 0 (由買方全額吸收)</td>
</tr>
<tr style="border-bottom: none;">
<td class="label-col">賣方實收金額</td>
<td class="val-col" style="font-size: 1.2rem; font-weight: 700; color: #2563eb !important;">NT$ {order['amount']:,} 元</td>
</tr>
</table>
</div>
""", unsafe_allow_html=True)

    st.markdown(f"""
<div class="saas-card">
<div class="section-header">為什麼賣方也該使用 Ticket Guard 託管？</div>
<ul style="margin: 0; padding-left: 1.2rem; font-size: 0.92rem; color: #334155; line-height: 1.8;">
<li><b style="color: #0f172a;">杜絕買方跑單</b>：買方已先將款項刷卡/匯入第三方專戶，未取票前無法擅自退款。</li>
<li><b style="color: #0f172a;">防止三方詐騙警示帳戶</b>：不直接經由個人帳戶轉帳，降低收到問題款項導致凍結帳戶的風險。</li>
<li><b style="color: #0f172a;">撥款保證</b>：演出取票日確認後，由綠界科技系統自動將 NT$ {order['amount']:,} 撥付至指定銀行戶頭。</li>
</ul>
</div>
""", unsafe_allow_html=True)

with col_s2:
    st.markdown('<div class="saas-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-header">賣方操作中心</div>', unsafe_allow_html=True)
    
    # 階段 1：賣方核驗接單
    if not st.session_state.seller_deal_accepted:
        st.markdown("<div style='font-size: 0.9rem; font-weight: 600; color: #1e293b; margin-bottom: 0.8rem;'>請提供賣方核驗資訊以利後續撥款：</div>", unsafe_allow_html=True)
        seller_phone = st.text_input("收款通知手機號碼", value="0912-345-678")
        seller_bank = st.selectbox("撥款銀行", ["玉山銀行 (808)", "台灣銀行 (004)", "國泰世華 (013)", "台新銀行 (812)"])
        seller_acc = st.text_input("撥款銀行帳號", value="1234-5678-9012")
        agree_rule = st.checkbox("我保證票券來源正當，並同意於取票日交付真實取票代碼或實體票券", value=True)
        
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        if st.button("同意以此履約機制接單", type="primary", use_container_width=True, disabled=not agree_rule):
            st.session_state.seller_deal_accepted = True
            st.session_state.seller_info = {
                "phone": seller_phone,
                "bank": seller_bank,
                "acc_last4": seller_acc[-4:] if len(seller_acc) >= 4 else seller_acc
            }
            # 寫入全站共用暫存庫，讓買方端可跨裝置同步看到「已接單」
            save_order(order["order_id"], order, st.session_state.order_status, accepted=True, seller_info=st.session_state.seller_info)
            add_audit_log(f"賣方已完成實名與收款帳戶核驗（{seller_bank} 末四碼 {st.session_state.seller_info['acc_last4']}），正式接單。")
            st.rerun()

    # 階段 2：已接單，依買方入金狀態顯示對應操作
    else:
        s_info = st.session_state.seller_info
        st.markdown(f"""
<div style="background: #f1f5f9; border-radius: 8px; padding: 0.75rem 1rem; font-size: 0.85rem; color: #334155; margin-bottom: 1rem;">
<b>已綁定撥款帳戶：</b>{s_info['bank']}（帳號末四碼 <code>{s_info['acc_last4']}</code>）
</div>
""", unsafe_allow_html=True)

        if status == "AWAITING_PAYMENT":
            st.info("您已成功接單！目前正等待買方於「買方安全履約信託專區」完成託管入金，待款項鎖定後即可在此提交取票序號與憑證。")
            st.page_link("pages/1_escrow_orders.py", label="前往買方安全履約信託專區完成入金")

        elif status == "FUNDS_LOCKED":
            st.success(f"買方已將 NT$ {order['amount']:,} 匯入綠界專戶並完成鎖定！請於 **{order['deadline']}** 前交付真實取票序號與畫面憑證。")
            with st.form("seller_deliver_ticket_form"):
                t_code = st.text_input("輸入超商取票代碼 / 官方轉讓序號", placeholder="例如：IBON-8839201948")
                t_note = st.text_input("給買家的取票說明", value="已於官方系統釋出，請至 7-11 ibon 機台輸入代碼列印實體票券。")
                proof_file = st.file_uploader("上傳「已釋出 / 取票序號畫面截圖」（選填，供買方視覺核對）", type=["jpg", "jpeg", "png", "webp"])
                
                if st.form_submit_button("確認交付票券憑證給買方", type="primary", use_container_width=True):
                    if not t_code.strip():
                        st.warning("請務必輸入有效的取票代碼或轉讓序號！")
                    else:
                        proof_bytes = proof_file.getvalue() if proof_file else None
                        proof_name = proof_file.name if proof_file else ""
                        st.session_state.ticket_delivery_data = {
                            "code": t_code,
                            "note": t_note,
                            "proof_bytes": proof_bytes,
                            "proof_name": proof_name
                        }
                        st.session_state.order_status = "TICKET_DELIVERED"
                        save_order(order["order_id"], order, "TICKET_DELIVERED", accepted=True, seller_info=s_info)
                        proof_log_str = f"並附帶憑證截圖（{proof_name}）" if proof_name else "（未附截圖）"
                        add_audit_log(f"賣方已於賣方保證台提交交付憑證（序號：{t_code}）{proof_log_str}，通知買方驗票。")
                        st.rerun()

        elif status == "TICKET_DELIVERED":
            d_data = st.session_state.ticket_delivery_data
            st.markdown(f"""
<div style="background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 10px; padding: 1rem; margin-bottom: 1rem;">
<div style="font-size: 0.85rem; color: #166534; font-weight: 700;">票券憑證已成功交付給買方</div>
<div style="font-size: 1.05rem; font-weight: 700; color: #0f172a; margin: 6px 0;">已送出序號：<code>{d_data['code']}</code></div>
<div style="font-size: 0.85rem; color: #475569;">目前等待買方取票並點擊「驗收確認」，確認後 <b>NT$ {order['amount']:,}</b> 將自動撥入您的帳戶。</div>
</div>
""", unsafe_allow_html=True)
            if d_data.get("proof_bytes"):
                st.image(d_data["proof_bytes"], caption=f"已附交割截圖：{d_data['proof_name']}", use_container_width=True)
            st.page_link("pages/1_escrow_orders.py", label="切換至買方專區進行驗票確認")

        elif status == "COMPLETED":
            st.balloons()
            st.success(f"交易圓滿結案！綠界科技 ECPay 專戶已將 **NT$ {order['amount']:,}** 撥付至您的 **{s_info['bank']}**（末四碼 `{s_info['acc_last4']}`）帳戶。")

        elif status == "DISPUTED":
            st.error("此筆訂單已進入爭議凍結審查：買方回報逾期未交票或取票序號無效，專戶款項已暫停撥付，請聯繫平台客服或備妥官方購票證明進行申訴。")

    st.markdown("</div>", unsafe_allow_html=True)