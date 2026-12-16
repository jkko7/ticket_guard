import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="Ticket Guard | 買方安全履約信託專區",
    page_icon="📦",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

.stApp {
    background: linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    color: #0f172a !important;
}

label, .stRadio label, .stCheckbox label, [data-testid="stWidgetLabel"] p {
    color: #0f172a !important;
    font-weight: 600 !important;
}

input, [data-baseweb="select"] > div, [data-baseweb="input"] > div {
    background-color: #ffffff !important;
    color: #0f172a !important;
    border-color: #cbd5e1 !important;
}

[data-testid="stAlert"] p, [data-testid="stAlert"] div {
    color: #1e293b !important;
    font-weight: 600 !important;
}

.stButton > button[kind="secondary"] {
    background-color: #ffffff !important;
    color: #dc2626 !important;
    border: 1.5px solid #fca5a5 !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
}
.stButton > button[kind="secondary"] p {
    color: #dc2626 !important;
}
.stButton > button[kind="secondary"]:hover {
    background-color: #fef2f2 !important;
    border-color: #dc2626 !important;
}

.stButton > button[kind="primary"] p {
    color: #ffffff !important;
    font-weight: 700 !important;
}

[data-testid="stExpander"] {
    background-color: #ffffff !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 12px !important;
}
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary p {
    background-color: #f8fafc !important;
    color: #0f172a !important;
    font-weight: 700 !important;
}

.order-header {
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 16px;
    padding: 1.5rem 2rem;
    margin-bottom: 1.25rem;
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
    margin-bottom: 0.9rem;
}
.stepper-wrap {
    display: flex;
    justify-content: space-between;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 14px;
    padding: 1.1rem 1.4rem;
    margin-bottom: 1.5rem;
}
.step-item { flex: 1; text-align: center; font-size: 0.82rem; font-weight: 600; color: #94a3b8; }
.step-active { color: #2563eb; font-weight: 700; }
.step-done { color: #16a34a; font-weight: 700; }
.step-danger { color: #dc2626; font-weight: 700; }
.audit-log-item { font-size: 0.85rem; color: #334155; padding: 6px 0; border-bottom: 1px dashed #e2e8f0; }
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
    st.session_state.seller_info = {"phone": "", "bank": "尚未綁定", "acc_last4": "----"}
if "buyer_info" not in st.session_state:
    st.session_state.buyer_info = {
        "name": "",
        "phone": "",
        "refund_bank": "尚未設定",
        "refund_acc_last4": "----",
        "payment_method": "",
        "payment_ref": ""
    }

def add_audit_log(action_text: str):
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    st.session_state.audit_logs.append(f"[{now_str}] {action_text}")

st.markdown("""
<div class="order-header">
<div>
<h2 style="margin: 0; font-size: 1.5rem; font-weight: 700; color: #0f172a;">📦 買方安全履約信託專區</h2>
<p style="margin: 0.3rem 0 0 0; font-size: 0.9rem; color: #64748b;">買家專屬資金託管下單、驗票確認與爭議止付控制台</p>
</div>
<div style="background: #eff6ff; color: #2563eb; padding: 0.45rem 1rem; border-radius: 9999px; font-size: 0.82rem; font-weight: 600;">
🔒 綠界科技 ECPay 雙向履約信託防護
</div>
</div>
""", unsafe_allow_html=True)

if st.session_state.active_order is None or st.session_state.order_status == "NONE":
    st.markdown("""
<div style="background: white; border: 2px dashed #cbd5e1; border-radius: 14px; padding: 3.5rem 1.5rem; text-align: center; color: #64748b; margin-bottom: 1.2rem;">
<div style="font-size: 2.4rem; margin-bottom: 0.6rem;">🔍</div>
<div style="font-weight: 700; font-size: 1.1rem; color: #1e293b;">目前尚無進行中的履約信託訂單</div>
<div style="font-size: 0.92rem; color: #64748b; margin-top: 0.4rem; margin-bottom: 1.2rem;">
為確保交易安全，所有託管訂單皆須先經由「買方防詐雷達」上傳對話或憑證截圖進行 AI 風險檢測。
</div>
</div>
""", unsafe_allow_html=True)
    col_c1, col_c2, col_c3 = st.columns([1, 2, 1])
    with col_c2:
        if st.button("🚀 前往「買方防詐雷達」上傳截圖檢測", type="primary", use_container_width=True):
            st.switch_page("app.py")
    st.stop()

order = st.session_state.active_order
status = st.session_state.order_status
seller_accepted = st.session_state.seller_deal_accepted
s_info = st.session_state.seller_info
b_info = st.session_state.buyer_info
fee = int(round(order["amount"] * 0.025))
total_payable = order["amount"] + fee

if order["risk_level"] == "高風險":
    st.markdown(f"""
<div style="background: #fef2f2; border: 1px solid #fecaca; border-left: 5px solid #dc2626; border-radius: 12px; padding: 1.5rem; margin-bottom: 1.5rem;">
<div style="font-weight: 700; color: #991b1b; font-size: 1.05rem; margin-bottom: 0.4rem;">
🚫 安全防呆攔截：此筆交易 AI 風險指數達 {order['risk_score']}/100（高風險），系統已禁止託管下單
</div>
<div style="font-size: 0.9rem; color: #7f1d1d; line-height: 1.6;">
<b>攔截原因：</b>{order['ai_note']}<br>
為避免資金受損，系統已鎖定金流通道。請勿私下轉帳，並立即匯出報案存證資料。
</div>
</div>
""", unsafe_allow_html=True)
    if st.button("🚨 前往 165 反詐騙自保中心匯出存證", type="primary"):
        st.switch_page("pages/3_anti_fraud_165.py")
    st.stop()

step_classes = ["step-item", "step-item", "step-item", "step-item", "step-item"]
if status == "AWAITING_PAYMENT" and not seller_accepted:
    step_classes[0] = "step-item step-active"
elif status == "AWAITING_PAYMENT" and seller_accepted:
    step_classes[0] = "step-item step-done"
    step_classes[1] = "step-item step-active"
elif status == "FUNDS_LOCKED":
    step_classes[0] = step_classes[1] = "step-item step-done"
    step_classes[2] = "step-item step-active"
elif status == "TICKET_DELIVERED":
    step_classes[0] = step_classes[1] = step_classes[2] = "step-item step-done"
    step_classes[3] = "step-item step-active"
elif status == "COMPLETED":
    step_classes = ["step-item step-done"] * 5
elif status == "DISPUTED":
    step_classes[0] = "step-item step-done"
    step_classes[3] = "step-item step-danger"

st.markdown(f"""
<div class="stepper-wrap">
<div class="{step_classes[0]}">① 賣方實名核驗接單</div>
<div class="{step_classes[1]}">② 買方填單入金鎖款</div>
<div class="{step_classes[2]}">③ 賣家提交取票序號</div>
<div class="{step_classes[3]}">④ 買方取票驗偽確認</div>
<div class="{step_classes[4]}">⑤ 專戶撥款全案結案</div>
</div>
""", unsafe_allow_html=True)

if status == "AWAITING_PAYMENT" and not seller_accepted:
    badge_text, badge_bg, badge_color = ("🟠 等待賣方核驗帳戶並接單", "#ffedd5", "#9a3412")
elif status == "AWAITING_PAYMENT" and seller_accepted:
    badge_text, badge_bg, badge_color = ("🟡 賣方已接單・請買方填寫入金資料", "#fef9c3", "#854d0e")
elif status == "FUNDS_LOCKED":
    badge_text, badge_bg, badge_color = ("🟢 款項已鎖定・等待賣家交票中", "#dcfce7", "#166534")
elif status == "TICKET_DELIVERED":
    badge_text, badge_bg, badge_color = ("🟣 賣家已交票・請買家驗票確認", "#f3e8ff", "#6b21a8")
elif status == "COMPLETED":
    badge_text, badge_bg, badge_color = ("🔵 驗票無誤・專戶已撥款結案", "#dbeafe", "#1e40af")
else:
    badge_text, badge_bg, badge_color = ("🔴 異常爭議凍結・資金保護中", "#fee2e2", "#991b1b")

seller_bank_display = (
    f"<code>{order['seller_id']}</code>（✅ 已綁定 {s_info['bank']} 末四碼 {s_info['acc_last4']}）"
    if seller_accepted
    else f"<code>{order['seller_id']}</code>（⏳ 尚未完成帳戶綁定）"
)

buyer_refund_display = (
    f"{b_info['name']}（✅ 退款帳戶：{b_info['refund_bank']} 末四碼 {b_info['refund_acc_last4']}）"
    if status != "AWAITING_PAYMENT" and b_info.get("name")
    else "⏳ 將於下方入金表單一併綁定"
)

col1, col2 = st.columns([3, 2], gap="large")

with col1:
    st.markdown(f"""
<div class="saas-card">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
<div style="font-size: 1.05rem; font-weight: 700; color: #0f172a;">
託管合約編號：<code>{order['order_id']}</code>
</div>
<span style="font-size: 0.8rem; background: {badge_bg}; color: {badge_color}; padding: 4px 12px; border-radius: 9999px; font-weight: 700;">
{badge_text}
</span>
</div>
<table style="width: 100%; border-collapse: collapse; font-size: 0.92rem; color: #0f172a;">
<tr style="border-bottom: 1px solid #f1f5f9; height: 38px;">
<td style="color: #64748b;">目標活動標的</td>
<td style="font-weight: 600; text-align: right;">{order['event_name']}</td>
</tr>
<tr style="border-bottom: 1px solid #f1f5f9; height: 38px;">
<td style="color: #64748b;">賣方實名核驗狀態</td>
<td style="font-weight: 600; text-align: right;">{seller_bank_display}</td>
</tr>
<tr style="border-bottom: 1px solid #f1f5f9; height: 38px;">
<td style="color: #64748b;">買方與爭議退款帳戶</td>
<td style="font-weight: 600; text-align: right;">{buyer_refund_display}</td>
</tr>
<tr style="border-bottom: 1px solid #f1f5f9; height: 38px;">
<td style="color: #64748b;">約定交割方式</td>
<td style="font-weight: 600; text-align: right;">{order['delivery_method']}</td>
</tr>
<tr style="border-bottom: 1px solid #f1f5f9; height: 38px;">
<td style="color: #64748b;">最晚交割期限（逾時自動退款）</td>
<td style="font-weight: 600; text-align: right; color: #dc2626;">{order['deadline']} 前</td>
</tr>
<tr style="border-bottom: 1px solid #f1f5f9; height: 38px;">
<td style="color: #64748b;">票券託管本金</td>
<td style="font-weight: 600; text-align: right;">NT$ {order['amount']:,} 元</td>
</tr>
<tr style="border-bottom: 1px solid #f1f5f9; height: 38px;">
<td style="color: #64748b;">履約信託保障費 (2.5%)</td>
<td style="color: #2563eb; font-weight: 600; text-align: right;">NT$ {fee:,} 元</td>
</tr>
<tr style="height: 42px; background: #f8fafc;">
<td style="color: #0f172a; font-weight: 700; padding-left: 8px;">買方應匯入專戶總額</td>
<td style="color: #0f172a; font-weight: 700; text-align: right; padding-right: 8px; font-size: 1rem;">NT$ {total_payable:,} 元</td>
</tr>
</table>
</div>
""", unsafe_allow_html=True)

    st.markdown(f"""
<div class="saas-card">
<div class="section-header">🛡️ AI 風險交割提醒 & 資金安全承諾</div>
<div style="background: #fffbeb; border-left: 4px solid #f59e0b; padding: 0.75rem 1rem; border-radius: 6px; font-size: 0.88rem; color: #92400e; margin-bottom: 0.8rem;">
<b>AI 雷達提示（{order['risk_level']}・{order['risk_score']}分）：</b>{order['ai_note']}
</div>
<ul style="margin: 0; padding-left: 1.2rem; font-size: 0.88rem; color: #334155; line-height: 1.7;">
<li><b>雙向實名保障：</b>買方入金前需綁定爭議退款帳戶，若賣方逾時未交票或提供假序號，專戶款項將直接退回買方指定帳戶。</li>
<li><b>資金隔離託管：</b>款項暫存於綠界科技 ECPay 履約專戶，買方未確認驗票前賣方無法提領。</li>
</ul>
</div>
""", unsafe_allow_html=True)

    with st.expander("🕒 檢視不可竄改交易存證時間軸（Audit Log）", expanded=True):
        for log in st.session_state.audit_logs:
            st.markdown(f"<div class='audit-log-item'>✅ {log}</div>", unsafe_allow_html=True)

with col2:
    st.markdown('<div class="saas-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-header">📍 買方履約下單與驗票控制台</div>', unsafe_allow_html=True)

    if status == "AWAITING_PAYMENT" and not seller_accepted:
        st.markdown(f"""
<div style="background: #fff7ed; border: 1px solid #fed7aa; border-left: 4px solid #ea580c; border-radius: 10px; padding: 1.1rem; margin-bottom: 1rem;">
<div style="font-size: 0.95rem; font-weight: 700; color: #9a3412; margin-bottom: 0.4rem;">
🔒 入金通道暫時鎖定：等待賣方完成實名接單
</div>
<div style="font-size: 0.86rem; color: #7c2d12; line-height: 1.6;">
為防止賣家不接單或失聯導致資金卡在專戶，系統規定<b>必須由賣方先填寫收款銀行並同意履約條款</b>後，才會開放您的入金填單通道。<br><br>
👉 請先切換至 <b>「3. 賣方履約確認台」</b> 完成賣方接單核驗。
</div>
</div>
""", unsafe_allow_html=True)

        st.page_link("pages/2_seller_portal.py", label="👉 前往「賣方履約確認台」完成賣方核驗接單", icon="🤝")
        st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
        st.button(f"🔒 等待賣方接單後方可填單入金（NT$ {total_payable:,}）", disabled=True, use_container_width=True)

    elif status == "AWAITING_PAYMENT" and seller_accepted:
        st.success(f"✅ **賣方已完成實名與收款帳戶核驗**（{s_info['bank']} 末四碼 `{s_info['acc_last4']}`），請填寫買方保障資料並完成託管入金。")

        st.markdown("##### 1️⃣ 買方聯絡與異常退款帳戶設定")
        b_col1, b_col2 = st.columns(2)
        with b_col1:
            buyer_name = st.text_input("買方真實姓名（實名核對用）", value="王小明")
        with b_col2:
            buyer_phone = st.text_input("通知手機號碼（接收取票碼用）", value="0988-123-456")

        r_col1, r_col2 = st.columns(2)
        with r_col1:
            refund_bank = st.selectbox("爭議退款收款銀行", ["中國信託 (822)", "國泰世華 (013)", "玉山銀行 (808)", "台新銀行 (812)", "中華郵政 (700)"])
        with r_col2:
            refund_acc = st.text_input("爭議退款銀行帳號", value="9876-5432-1098")

        st.markdown("---")
        st.markdown("##### 2️⃣ 選擇綠界 ECPay 託管入金方式")
        payment_method = st.radio(
            "付款管道：",
            ["虛擬帳號 ATM 轉帳（即時入帳鎖定）", "信用卡安全託管授權（預授權暫扣）"],
            horizontal=False
        )

        if "ATM" in payment_method:
            st.markdown(f"""
<div style="background: #f8fafc; border: 1px solid #cbd5e1; border-radius: 10px; padding: 0.9rem 1rem; margin: 0.5rem 0;">
<div style="font-size: 0.8rem; color: #64748b;">綠界科技 ECPay 專屬履約虛擬帳號（中國信託 822）</div>
<div style="font-size: 1.05rem; font-weight: 700; color: #0f172a; margin: 4px 0;"><code>822 - 9910 - {order['order_id'].split('-')[-1]} - 001</code></div>
<div style="font-size: 0.82rem; color: #2563eb;">應轉入精確金額：<b>NT$ {total_payable:,} 元</b></div>
</div>
""", unsafe_allow_html=True)
            payment_ref = st.text_input("請輸入您的轉出帳號後五碼（供專戶自動對帳）", value="54321", max_chars=5)
        else:
            c_card1, c_card2 = st.columns(2)
            with c_card1:
                card_last4 = st.text_input("信用卡卡號末四碼", value="8899", max_chars=4)
            with c_card2:
                card_exp = st.text_input("有效期限 (MM/YY)", value="08/29", max_chars=5)
            payment_ref = f"卡號末四碼 {card_last4}"

        st.markdown("<div style='height: 6px;'></div>", unsafe_allow_html=True)
        agree_1 = st.checkbox("我已確認絕不點擊賣家提供的外部「賣貨便/交貨便」連結，僅在本平台完成託管。")
        agree_2 = True
        if order["risk_level"] == "中風險":
            agree_2 = st.checkbox("⚠️ 此單為「中風險」，我承諾取得實體票券驗偽無誤後才按撥款。")

        if st.button(f"💰 確認送出資料並匯入託管金（NT$ {total_payable:,}）", type="primary", disabled=not (agree_1 and agree_2), use_container_width=True):
            if not buyer_name.strip() or not buyer_phone.strip() or not refund_acc.strip() or not payment_ref.strip():
                st.warning("⚠️ 請完整填寫買方姓名、手機、退款帳號與付款對帳資訊！")
            else:
                acc_last4 = refund_acc[-4:] if len(refund_acc) >= 4 else refund_acc
                st.session_state.buyer_info = {
                    "name": buyer_name,
                    "phone": buyer_phone,
                    "refund_bank": refund_bank,
                    "refund_acc_last4": acc_last4,
                    "payment_method": payment_method,
                    "payment_ref": payment_ref
                }
                st.session_state.order_status = "FUNDS_LOCKED"
                add_audit_log(
                    f"買方（{buyer_name}）完成實名與退款帳戶綁定（{refund_bank} 末四碼 {acc_last4}），"
                    f"並透過「{payment_method}（對帳資訊：{payment_ref}）」匯入 NT$ {total_payable:,} 至綠界專戶完成鎖款。"
                )
                st.rerun()

    elif status == "FUNDS_LOCKED":
        st.markdown(f"""
<div style="background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 10px; padding: 1.1rem; margin-bottom: 1rem;">
<div style="font-size: 0.95rem; font-weight: 700; color: #1e40af; margin-bottom: 0.4rem;">
⏳ 款項已安全鎖定（NT$ {total_payable:,}），等待賣家交付票券
</div>
<div style="font-size: 0.86rem; color: #1e3a8a; line-height: 1.6;">
• <b>對帳方式：</b>{b_info['payment_method']}（{b_info['payment_ref']}）<br>
• <b>退款保障帳戶：</b>{b_info['refund_bank']}（末四碼 <code>{b_info['refund_acc_last4']}</code>）<br>
• 系統已通知賣方 <code>{order['seller_id']}</code> 款項到位，請前往 <b>「3. 賣方履約確認台」</b> 提交取票代碼。
</div>
</div>
""", unsafe_allow_html=True)

        st.page_link("pages/2_seller_portal.py", label="👉 切換至「賣方履約確認台」模擬賣家交票", icon="🤝")
        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)

        if st.button("⏰ 賣家逾時未交票 / 失聯：申請退還專戶全額", use_container_width=True):
            st.session_state.order_status = "DISPUTED"
            add_audit_log(f"賣家未依約定時間交付票券，買方發起逾時凍結並申請全額退回 {b_info['refund_bank']}（末四碼 {b_info['refund_acc_last4']}）。")
            st.rerun()

    # 【功能 3 買方端核驗】同步展示賣方提交的序號與交割截圖
    elif status == "TICKET_DELIVERED":
        d_data = st.session_state.ticket_delivery_data
        st.markdown(f"""
<div style="background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 10px; padding: 1rem; margin-bottom: 1rem;">
<div style="font-size: 0.82rem; color: #166534; font-weight: 700;">🎟️ 賣家已於賣方專區提交取票資訊</div>
<div style="font-size: 1.1rem; font-weight: 700; color: #0f172a; margin: 6px 0;">序號：<code>{d_data['code']}</code></div>
<div style="font-size: 0.85rem; color: #475569;">賣家備註：{d_data['note']}</div>
</div>
""", unsafe_allow_html=True)

        if d_data.get("proof_bytes"):
            st.image(d_data["proof_bytes"], caption=f"📸 賣家上傳之交割畫面憑證（{d_data['proof_name']}）", use_container_width=True)

        st.markdown("""
<div style="background: #fffbeb; border: 1px solid #fde68a; border-left: 4px solid #d97706; border-radius: 8px; padding: 0.85rem 1rem; margin-bottom: 1rem; font-size: 0.88rem; color: #92400e; line-height: 1.5;">
⚠️ <b>驗票提醒：</b>請務必前往超商機台成功列印出實體票券，確認座位與場次無誤後再點擊撥款！
</div>
""", unsafe_allow_html=True)

        if st.button("✅ 買方驗票無誤：確認解除託管並撥款給賣家", type="primary", use_container_width=True):
            st.session_state.order_status = "COMPLETED"
            add_audit_log(f"買方（{b_info['name']}）確認實體票券無誤，綠界專戶正式撥付 NT$ {order['amount']:,} 予賣方（{s_info['bank']} 末四碼 {s_info['acc_last4']}）。")
            st.rerun()

        st.markdown("<div style='height: 8px;'></div>", unsafe_allow_html=True)
        if st.button("🚨 序號無效 / 無法取票：緊急凍結資金並申訴", use_container_width=True):
            st.session_state.order_status = "DISPUTED"
            add_audit_log(
                f"買方回報取票序號（{d_data['code']}）異常無效，資金緊急凍結並啟動原路退款至 "
                f"{b_info['refund_bank']}（末四碼 {b_info['refund_acc_last4']}）。"
            )
            st.rerun()

    elif status == "COMPLETED":
        st.balloons()
        st.success(f"🎉 **全案圓滿結案！** 託管本金 NT$ {order['amount']:,} 已撥付至賣方帳戶，履約保障費 NT$ {fee:,} 結算完成。")
        if st.button("🔍 返回首頁分析下一筆交易", use_container_width=True):
            st.session_state.active_order = None
            st.session_state.order_status = "NONE"
            st.switch_page("app.py")

    elif status == "DISPUTED":
        st.error(
            f"🚨 **專戶資金已緊急凍結（NT$ {total_payable:,}）**！平台已停止撥款給賣方，"
            f"並啟動退款審查（將退回您的 **{b_info['refund_bank']}** 末四碼 `{b_info['refund_acc_last4']}`）。"
        )
        if st.button("🚨 立即前往 165 反詐騙自保中心下載報案存證包", type="primary", use_container_width=True):
            st.switch_page("pages/3_anti_fraud_165.py")

    st.markdown('</div>', unsafe_allow_html=True)