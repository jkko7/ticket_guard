import streamlit as st

@st.cache_resource
def get_global_orders():
    """全站共用的跨裝置訂單暫存庫（只要雲端 App 沒重啟，手機與電腦都讀寫同一份）"""
    return {}

def save_order(order_id: str, order_data: dict, status: str, accepted: bool = False, seller_info: dict = None):
    store = get_global_orders()
    store[order_id] = {
        "order": order_data,
        "status": status,
        "seller_deal_accepted": accepted,
        "seller_info": seller_info or {"phone": "0912-345-678", "bank": "玉山銀行 (808)", "acc_last4": "9012"}
    }

def load_order(order_id: str):
    return get_global_orders().get(order_id)