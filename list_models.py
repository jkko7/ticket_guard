from google import genai

API_KEY = "AQ.Ab8RN6Js61hYaucqrsJMXNfwfr_2s6Y6dtRRJPa6xbWqyO5w5A"
client = genai.Client(api_key=API_KEY)

print("正在查詢你帳號支援的模型清單...")
for m in client.models.list():
    if "generateContent" in m.supported_actions:
        print(m.name)
        