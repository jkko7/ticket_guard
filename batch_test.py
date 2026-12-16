import sys
import io
import os
import glob
import time
from PIL import Image
from google import genai

# 解決 Windows 終端機中文編碼問題
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 1. 初始化 Gemini Client
API_KEY = "AQ.Ab8RN6Js61hYaucqrsJMXNfwfr_2s6Y6dtRRJPa6xbWqyO5w5A"
client = genai.Client(api_key=API_KEY)

# 2. 二手票券防詐專用 Prompt（修正時間偏差與增強判斷）
PROMPT = """
你是一位專業的二手票券與代購交易反詐騙分析師。
【重要背景設定】：本專案樣本包含 2026 年前後之演藝活動票券，請勿單純因截圖標註「2026年」或未來年份即認定為造假。

請綜合評估這張截圖：
1. 檢視交易方式與金流引導（是否有催促匯款、無卡存款、限時施壓，或賣方同意面交驗票、等取票後再付款）。
2. 檢視憑證細節與對話脈絡（排版、字體是否有修改痕跡，賣方態度是否合理正常）。

請以簡短格式回覆：
【風險等級】：(高風險 / 中風險 / 低風險)
【關鍵判定原因】：(條列 1~2 點關鍵特徵)
【建議處置】：(一句話建議)
"""

def analyze_image(image_path, max_retries=3):
    """讀取單張圖片並送交 API 進行多模態快篩（具備 503 重試機制）"""
    try:
        img = Image.open(image_path)
    except Exception as e:
        return f"圖片讀取失敗：{e}"

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[PROMPT, img]
            )
            return response.text.strip()
        except Exception as e:
            err_msg = str(e)
            # 若遇到伺服器繁忙 (503) 則等待重試
            if "503" in err_msg or "UNAVAILABLE" in err_msg:
                if attempt < max_retries - 1:
                    time.sleep(2.5)
                    continue
            # 若為其他錯誤則嘗試備援模型
            try:
                response = client.models.generate_content(
                    model="gemini-flash-latest",
                    contents=[PROMPT, img]
                )
                return response.text.strip()
            except Exception as e2:
                return f"分析失敗：{e2}"
    return "分析失敗：伺服器繁忙逾時"

def run_all_tests():
    safe_images = sorted(glob.glob("safe_cases/*.jpg") + glob.glob("safe_cases/*.png"))
    scam_images = sorted(glob.glob("scam_cases/*.jpg") + glob.glob("scam_cases/*.png"))

    print("========================================")
    print(f"找到正常對話樣本：{len(safe_images)} 張")
    print(f"找到詐騙對話樣本：{len(scam_images)} 張")
    print("========================================\n")

    print(">>> 【第一組：測試正常對話（預期：低風險）】<<<")
    for path in safe_images:
        filename = os.path.basename(path)
        print(f"\n[正在分析]：{filename}")
        result = analyze_image(path)
        print(result)
        print("-" * 30)

    print("\n>>> 【第二組：測試詐騙對話（預期：高風險）】<<<")
    for path in scam_images:
        filename = os.path.basename(path)
        print(f"\n[正在分析]：{filename}")
        result = analyze_image(path)
        print(result)
        print("-" * 30)

    print("\n所有圖片分析完畢！")

if __name__ == "__main__":
    run_all_tests()