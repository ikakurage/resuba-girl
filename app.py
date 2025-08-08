import streamlit as st
import google.generativeai as genai
import os
import random
import time
from datetime import datetime
import html

# ページ設定
st.set_page_config(
    page_title="レスバ・ガール",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Gemini APIキーの設定（キャッシュ付き）
@st.cache_resource
def configure_gemini():
    """Gemini APIの設定をキャッシュ"""
    gemini_api_key = None
    try:
        gemini_api_key = st.secrets.get("GEMINI_API_KEY")
        if gemini_api_key:
            genai.configure(api_key=gemini_api_key)
            return gemini_api_key
    except:
        pass
    
    try:
        gemini_api_key = os.getenv("GEMINI_API_KEY")
        if gemini_api_key:
            genai.configure(api_key=gemini_api_key)
            return gemini_api_key
    except:
        pass
    
    return None

gemini_api_key = configure_gemini()

# LINE風チャットUIのCSS
@st.cache_data
def get_css():
    return """
<style>
    /* メインコンテナ */
    .main {
        max-width: 800px;
        margin: 0 auto;
        padding: 0;
        font-family: 'Noto Sans JP', sans-serif;
        background: #f0f0f0;
        min-height: 100vh;
    }
    
    /* ヘッダー */
    .chat-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        position: sticky;
        top: 0;
        z-index: 100;
    }
    
    .chat-header h1 {
        margin: 0;
        font-size: 1.5rem;
        font-weight: bold;
    }
    
    .chat-header .subtitle {
        font-size: 0.9rem;
        opacity: 0.9;
        margin-top: 0.25rem;
    }
    
    /* チャットコンテナ */
    .chat-container {
        background: #f0f0f0;
        min-height: 400px;
        max-height: 60vh;
        overflow-y: auto;
        padding: 1rem;
        display: flex;
        flex-direction: column;
        gap: 1rem;
        scroll-behavior: smooth;
        border-radius: 8px;
        margin: 1rem 0;
    }
    
    /* メッセージ */
    .message {
        display: flex;
        margin-bottom: 1rem;
        animation: fadeIn 0.3s ease-in;
        align-items: flex-end;
    }
    
    .message.user {
        justify-content: flex-end;
        flex-direction: row-reverse;
    }
    
    .message.other {
        justify-content: flex-start;
    }
    
    /* メッセージバブル */
    .message-bubble {
        max-width: 70%;
        padding: 0.75rem 1rem;
        border-radius: 18px;
        position: relative;
        word-wrap: break-word;
        line-height: 1.4;
        box-shadow: 0 1px 2px rgba(0,0,0,0.1);
    }
    
    .message.user .message-bubble {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-bottom-right-radius: 4px;
        margin-left: 0.5rem;
    }
    
    .message.other .message-bubble {
        background: white;
        color: #333;
        border-bottom-left-radius: 4px;
        margin-right: 0.5rem;
    }
    
    /* 勝利演出のメッセージバブル */
    .message-bubble.victory-message {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%) !important;
        color: white !important;
        animation: victoryShake 0.5s ease-in-out;
        font-weight: bold;
        font-size: 1.1em;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
        box-shadow: 0 4px 8px rgba(255, 107, 107, 0.4);
    }
    
    @keyframes victoryShake {
        0%, 100% { transform: translateX(0); }
        25% { transform: translateX(-5px); }
        75% { transform: translateX(5px); }
    }
    
    /* 勝利演出のアバター */
    .message.other .avatar.victory-avatar {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
        animation: victoryCry 0.5s ease-in-out;
    }
    
    @keyframes victoryCry {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.2); }
    }
    
    /* Running表示を非表示にする */
    .stSpinner > div {
        display: none !important;
    }
    
    /* spinnerのテキストのみ表示 */
    .stSpinner > div:last-child {
        display: block !important;
    }
    
    /* デフォルトのRunning表示を非表示 */
    .stSpinner > div:first-child {
        display: none !important;
    }
    
    /* より確実にRunningを非表示にする */
    [data-testid="stSpinner"] > div:first-child,
    .stSpinner > div:first-child,
    .stSpinner > div[data-testid="stSpinner"] {
        display: none !important;
    }
    
    /* spinnerのテキスト部分のみ表示 */
    [data-testid="stSpinner"] > div:last-child,
    .stSpinner > div:last-child {
        display: block !important;
    }
    
    /* 包括的なRunning非表示 */
    .stSpinner [data-testid="stSpinner"],
    .stSpinner > div:first-child,
    .stSpinner > div:not(:last-child),
    [data-testid="stSpinner"] > div:first-child,
    [data-testid="stSpinner"] > div:not(:last-child) {
        display: none !important;
    }
    
    /* カスタムspinnerテキストのみ表示 */
    .stSpinner > div:last-child,
    [data-testid="stSpinner"] > div:last-child {
        display: block !important;
        visibility: visible !important;
    }
    
    /* より強力なRunning非表示 */
    .stSpinner,
    [data-testid="stSpinner"] {
        position: relative;
    }
    
    .stSpinner::before,
    .stSpinner::after,
    [data-testid="stSpinner"]::before,
    [data-testid="stSpinner"]::after {
        display: none !important;
    }
    
    /* すべてのspinner要素の最初の子要素を非表示 */
    .stSpinner > *:first-child,
    [data-testid="stSpinner"] > *:first-child,
    .stSpinner > div:first-child,
    [data-testid="stSpinner"] > div:first-child {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
    }
    
    /* テキスト部分のみ表示 */
    .stSpinner > *:last-child,
    [data-testid="stSpinner"] > *:last-child,
    .stSpinner > div:last-child,
    [data-testid="stSpinner"] > div:last-child {
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
    }
    
    /* JavaScript用のスタイル */
    .hide-running {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
    }
    
    /* Streamlit最新バージョン対応 - Running完全非表示 */
    .stSpinner,
    [data-testid="stSpinner"] {
        position: relative;
    }
    
    /* すべてのspinner内のRunning表示を非表示 */
    .stSpinner *,
    [data-testid="stSpinner"] * {
        display: none !important;
    }
    
    /* カスタムテキストのみ表示 */
    .stSpinner > div:last-child,
    [data-testid="stSpinner"] > div:last-child {
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
    }
    
    /* より具体的なセレクタ */
    .stSpinner > div:not(:last-child),
    [data-testid="stSpinner"] > div:not(:last-child),
    .stSpinner > span,
    [data-testid="stSpinner"] > span {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
    }
    
    /* Streamlitの特定のクラス名に対応 */
    .stSpinner [class*="spinner"],
    [data-testid="stSpinner"] [class*="spinner"],
    .stSpinner [class*="running"],
    [data-testid="stSpinner"] [class*="running"] {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
    }
    
    /* すべての可能なRunning表示を非表示 */
    .stSpinner div:first-child,
    .stSpinner div:first-of-type,
    [data-testid="stSpinner"] div:first-child,
    [data-testid="stSpinner"] div:first-of-type {
        display: none !important;
        visibility: hidden !important;
        opacity: 0 !important;
    }
    
    /* カスタムテキストの表示を確実にする */
    .stSpinner > div:last-child,
    [data-testid="stSpinner"] > div:last-child {
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
        position: relative !important;
        z-index: 1000 !important;
    }
    
    /* アバター */
    .avatar {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: bold;
        color: white;
        font-size: 0.9rem;
        flex-shrink: 0;
    }
    
    .avatar.user {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    .avatar.other {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
    }
    
    /* タイムスタンプ */
    .timestamp {
        font-size: 0.7rem;
        opacity: 0.7;
        margin-top: 0.25rem;
        text-align: center;
        color: #666;
        display: none !important; /* すべてのタイムスタンプを非表示 */
    }
    
    /* spinnerのテキストは表示する */
    .stSpinner > div:last-child,
    [data-testid="stSpinner"] > div:last-child,
    .stSpinner > div,
    [data-testid="stSpinner"] > div {
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
    }
    
    /* より確実にspinnerテキストを表示 */
    .stSpinner,
    [data-testid="stSpinner"] {
        display: block !important;
    }
    
    .stSpinner > *,
    [data-testid="stSpinner"] > * {
        display: block !important;
        visibility: visible !important;
        opacity: 1 !important;
    }
    
    /* 入力エリア */
    .input-area {
        background: white;
        padding: 1rem;
        border-top: 1px solid #e0e0e0;
        position: sticky;
        bottom: 0;
        box-shadow: 0 -2px 4px rgba(0,0,0,0.1);
        border-radius: 8px;
        margin-top: 1rem;
    }
    
    .input-container {
        display: flex;
        gap: 0.5rem;
        align-items: flex-end;
    }
    
    .input-container textarea {
        flex: 1;
        border: 1px solid #e0e0e0;
        border-radius: 20px;
        padding: 0.75rem 1rem;
        resize: none;
        font-family: inherit;
        font-size: 0.9rem;
        min-height: 40px;
        max-height: 120px;
    }
    
    .input-container textarea:focus {
        outline: none;
        border-color: #667eea;
        box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2);
    }
    
    /* 送信ボタン */
    .send-button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 50%;
        width: 40px;
        height: 40px;
        display: flex;
        align-items: center;
        justify-content: center;
        cursor: pointer;
        transition: transform 0.2s;
    }
    
    .send-button:hover {
        transform: scale(1.1);
    }
    
    /* アニメーション */
    @keyframes fadeIn {
        from { 
            opacity: 0; 
            transform: translateY(10px); 
        }
        to { 
            opacity: 1; 
            transform: translateY(0); 
        }
    }
    
    /* スクロールバー */
    .chat-container::-webkit-scrollbar {
        width: 6px;
    }
    
    .chat-container::-webkit-scrollbar-track {
        background: #f1f1f1;
    }
    
    .chat-container::-webkit-scrollbar-thumb {
        background: #c1c1c1;
        border-radius: 3px;
    }
    
    .chat-container::-webkit-scrollbar-thumb:hover {
        background: #a8a8a8;
    }
    
    /* レスポンシブ */
    @media (max-width: 768px) {
        .main {
            max-width: 100%;
        }
        
        .message-bubble {
            max-width: 85%;
        }
        
        .chat-container {
            max-height: 50vh;
        }
    }
    
    /* 初期設定画面 */
    .setup-container {
        background: white;
        padding: 2rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        margin: 2rem auto;
        max-width: 500px;
        text-align: center;
    }
    
    .setup-container h2 {
        color: #333;
        margin-bottom: 1rem;
    }
    
    .setup-container p {
        color: #666;
        margin-bottom: 2rem;
    }
    
    .name-input {
        width: 100%;
        padding: 1rem;
        border: 2px solid #e0e0e0;
        border-radius: 8px;
        font-size: 1rem;
        margin-bottom: 1rem;
    }
    
    .name-input:focus {
        outline: none;
        border-color: #667eea;
    }
    
    .start-button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 1rem 2rem;
        border-radius: 8px;
        font-size: 1rem;
        font-weight: bold;
        cursor: pointer;
        transition: transform 0.2s;
    }
    
    .start-button:hover {
        transform: translateY(-2px);
    }
    
    /* ボタンスタイル */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: bold;
        transition: transform 0.2s;
    }
    
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }

    /* 勝利演出メッセージのスタイル */
    .victory-message {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
        color: white;
        border-bottom-left-radius: 4px;
        margin-right: 0.5rem;
    }
</style>
"""

# セッション状態の初期化
if 'character_name' not in st.session_state:
    st.session_state.character_name = ""
if 'chat_started' not in st.session_state:
    st.session_state.chat_started = False
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'current_insult' not in st.session_state:
    st.session_state.current_insult = ""

# ダミー罵倒テンプレート（APIが使えない場合のフォールバック）
@st.cache_data
def get_dummy_insults():
    """ダミー罵倒テンプレートをキャッシュ"""
    return [
        "はぁ、冗談じゃないわよね。{name}？　まさか、あんたが{name}なの？　{name}なんて名前、聞いたことないし、そもそも{name}って何よ？　{name}って、まるで何かの商品名みたいじゃない。{name}って、どうせ親が適当につけたんでしょ？　{name}なんて、誰が覚えられるのよ。{name}って、本当に日本人の名前なの？　{name}って、どうせ偽名でしょ？　{name}なんて、恥ずかしくないの？　{name}って、まるで漫画のキャラクターみたい。{name}なんて、現実的じゃないわよね。",
        "え、{name}？　まさか、あんたが{name}なの？　{name}なんて名前、聞いたことないし、そもそも{name}って何よ？　{name}って、まるで何かの商品名みたいじゃない。{name}って、どうせ親が適当につけたんでしょ？　{name}なんて、誰が覚えられるのよ。{name}って、本当に日本人の名前なの？　{name}って、どうせ偽名でしょ？　{name}なんて、恥ずかしくないの？　{name}って、まるで漫画のキャラクターみたい。{name}なんて、現実的じゃないわよね。",
        "はぁ？{name}？　それ、本当に名前なの？　{name}なんて、まるで適当に考えたみたいじゃない。{name}って、どうせ親が{name}なんて名前をつけた時点で、あんたの人生は終わってるのよ。{name}なんて、誰も覚えてくれないし、{name}なんて、どうせ将来も{name}のままなんでしょ？　{name}って、本当に可哀想ね。{name}なんて、まるで罰ゲームみたいじゃない。",
        "あんた、{name}って名前なの？　{name}なんて、まるで何かの商品名みたいじゃない。{name}って、どうせ親が適当につけたんでしょ？　{name}なんて、誰が覚えられるのよ。{name}って、本当に日本人の名前なの？　{name}って、どうせ偽名でしょ？　{name}なんて、恥ずかしくないの？　{name}って、まるで漫画のキャラクターみたい。{name}なんて、現実的じゃないわよね。",
        "はぁ、{name}？　それ、本当に名前なの？　{name}なんて、まるで何かの商品名みたいじゃない。{name}って、どうせ親が適当につけたんでしょ？　{name}なんて、誰が覚えられるのよ。{name}って、本当に日本人の名前なの？　{name}って、どうせ偽名でしょ？　{name}なんて、恥ずかしくないの？　{name}って、まるで漫画のキャラクターみたい。{name}なんて、現実的じゃないわよね。",
        "え、{name}？　まさか、あんたが{name}なの？　{name}なんて名前、聞いたことないし、そもそも{name}って何よ？　{name}って、まるで何かの商品名みたいじゃない。{name}って、どうせ親が適当につけたんでしょ？　{name}なんて、誰が覚えられるのよ。{name}って、本当に日本人の名前なの？　{name}って、どうせ偽名でしょ？　{name}なんて、恥ずかしくないの？　{name}って、まるで漫画のキャラクターみたい。{name}なんて、現実的じゃないわよね。",
        "はぁ？{name}？　それ、本当に名前なの？　{name}なんて、まるで適当に考えたみたいじゃない。{name}って、どうせ親が{name}なんて名前をつけた時点で、あんたの人生は終わってるのよ。{name}なんて、誰も覚えてくれないし、{name}なんて、どうせ将来も{name}のままなんでしょ？　{name}って、本当に可哀想ね。{name}なんて、まるで罰ゲームみたいじゃない。",
        "あんた、{name}って名前なの？　{name}なんて、まるで何かの商品名みたいじゃない。{name}って、どうせ親が適当につけたんでしょ？　{name}なんて、誰が覚えられるのよ。{name}って、本当に日本人の名前なの？　{name}って、どうせ偽名でしょ？　{name}なんて、恥ずかしくないの？　{name}って、まるで漫画のキャラクターみたい。{name}なんて、現実的じゃないわよね。"
    ]

def detect_error_conditions(response_text, user_input=""):
    """エラー条件を検出して勝利演出をトリガーするかどうかを判定"""
    # 「あなたの感想ですよね」というフレーズでのみ勝利演出を発動
    victory_phrase = "あなたの感想ですよね"
    
    response_lower = response_text.lower()
    user_input_lower = user_input.lower()
    
    # 勝利フレーズが含まれているかチェック
    if victory_phrase in response_lower or victory_phrase in user_input_lower:
        return "victory_trigger"
    
    return None

def trigger_victory_sequence():
    """勝利演出をトリガー"""
    victory_message = "うるさい！ばかぁあああああっ！！（泣）"
    add_message("other", victory_message)
    return victory_message

def call_gemini_api_with_retry(prompt, max_retries=2):
    """Gemini APIをリトライ機能付きで呼び出し"""
    for attempt in range(max_retries + 1):
        try:
            model = genai.GenerativeModel('gemini-1.5-pro')
            start_time = time.time()
            response = model.generate_content(prompt)
            
            # 10秒でタイムアウト
            if time.time() - start_time > 10:
                raise Exception("API timeout")
            
            response_text = response.text.strip()
            
            # 勝利条件を検出
            victory_trigger = detect_error_conditions(response_text)
            if victory_trigger == "victory_trigger":
                # 勝利演出をトリガー
                return trigger_victory_sequence()
            
            return response_text
        
        except Exception as e:
            if attempt < max_retries:
                time.sleep(1)  # 1秒待機してリトライ
                continue
            else:
                # エラーメッセージから勝利条件を検出
                error_message = str(e).lower()
                if "あなたの感想ですよね" in error_message:
                    return trigger_victory_sequence()
                raise e
    
    return None

def ensure_complete_sentence(text):
    """文章が完全に終わるように補完する"""
    if not text:
        return text
    
    # 既に完全な文章の場合はそのまま返す
    if text.endswith(('。', '！', '？', '…', '」', '"', "'")):
        return text
    
    # 最後の句読点を探して、それ以降を削除
    sentence_endings = ['。', '！', '？', '…', '」', '"', "'"]
    last_punct_pos = -1
    
    for punct in sentence_endings:
        pos = text.rfind(punct)
        if pos > last_punct_pos:
            last_punct_pos = pos
    
    if last_punct_pos > 0:
        # 句読点が見つかった場合は、その位置までを返す
        return text[:last_punct_pos + 1]
    else:
        # 句読点がない場合は「。」を追加
        return text + '。'

@st.cache_data
def generate_insult(character_name):
    """礼須場ヶ万出機内による罵倒を生成（キャッシュ付き）"""
    try:
        # APIキーがない場合のダミー罵倒（開発用）
        if not gemini_api_key:
            dummy_insults = get_dummy_insults()
            selected_insult = random.choice(dummy_insults)
            return selected_insult.format(name=character_name)
        
        prompt = f"""
あなたは礼須場ヶ万出機内（れすばがまんできない）という名前の少女です。
人に対して当たりが強く、揚げ足を取り罵倒せずにはいられない、クソ女です。

以下の名前に対して、思いつく限りの罵倒を150字程度で、完全な文章として回答してください。
名前の特徴、響き、印象などを使って、徹底的に罵倒してください。
必ず完全な文章で終わるようにしてください。

対象の名前: {character_name}

礼須場ヶ万出機内としての罵倒を「」で囲んで回答してください。
"""
        
        insult = call_gemini_api_with_retry(prompt)
        
        if insult:
            # 勝利演出の場合はそのまま返す
            if "うるさい！ばかぁあああああっ！！" in insult:
                return insult
            
            # 「」で囲まれた部分を抽出
            if "「" in insult and "」" in insult:
                start = insult.find("「") + 1
                end = insult.find("」")
                if start < end:
                    insult = insult[start:end].strip()
            
            # 文章が途切れている場合は補完
            insult = ensure_complete_sentence(insult)
            
            return insult if insult else get_dummy_insults()[0].format(name=character_name)
        else:
            raise Exception("API response was empty")
    
    except Exception as e:
        # エラーが発生した場合の処理
        error_message = str(e).lower()
        if "timeout" in error_message:
            st.warning("礼須場ヶ万出機内が複雑すぎる名前の分析に混乱しました！")
        elif "quota" in error_message:
            st.warning("礼須場ヶ万出機内が利用制限に達しました！")
        else:
            st.warning(f"礼須場ヶ万出機内がエラーに遭遇しました: {str(e)}")
        
        # エラーの場合はダミーの罵倒を返す
        dummy_insults = get_dummy_insults()
        return random.choice(dummy_insults).format(name=character_name)

@st.cache_data
def generate_counter_response(user_input):
    """礼須場ヶ万出機内による悪辣な反論を生成（キャッシュ付き）"""
    try:
        # APIキーがない場合のダミー反論（開発用）
        if not gemini_api_key:
            dummy_responses = [
                "はぁ？何それ、意味わからないんですけど。そんな幼稚な反論で私に勝てるとでも思ってるの？笑わせないでよね。",
                "あんたの反論って、小学生レベルじゃない？もっとマシなこと言えないの？頭悪すぎて呆れるわ。",
                "その程度の返しで満足なの？つまらなすぎて眠くなっちゃう。もう少し頭使って話してよね。",
                "え、それで終わり？拍子抜けしちゃった。もっと面白いこと言えると思ったのに、がっかりだわ。"
            ]
            return random.choice(dummy_responses)
        
        prompt = f"""
あなたは礼須場ヶ万出機内（れすばがまんできない）という名前の少女です。
人に対して当たりが強く、揚げ足を取り罵倒せずにはいられない、クソ女です。
以下の相手の発言に対して、正確に、なおかつ悪辣に口悪く反論してください。
80字程度で、相手を論破するような完全な文章として回答してください。
必ず完全な文章で終わるようにしてください。

相手の発言: "{user_input}"

礼須場ヶ万出機内としての反論を「」で囲んで回答してください。
"""
        
        counter_response = call_gemini_api_with_retry(prompt)
        
        if counter_response:
            # 勝利演出の場合はそのまま返す
            if "うるさい！ばかぁあああああっ！！" in counter_response:
                return counter_response
            
            # 「」で囲まれた部分を抽出
            if "「" in counter_response and "」" in counter_response:
                start = counter_response.find("「") + 1
                end = counter_response.find("」")
                if start < end:
                    counter_response = counter_response[start:end].strip()
            
            # 文章が途切れている場合は補完
            counter_response = ensure_complete_sentence(counter_response)
            
            return counter_response if counter_response else "あんたの反論なんて聞いてられないわ。つまらなすぎて話にならない。"
        else:
            raise Exception("API response was empty")
    
    except Exception as e:
        # エラーが発生した場合の処理
        error_message = str(e).lower()
        if "timeout" in error_message:
            st.warning("礼須場ヶ万出機内が複雑すぎる論理に混乱しました！")
        elif "quota" in error_message:
            st.warning("礼須場ヶ万出機内が利用制限に達しました！")
        else:
            st.warning(f"礼須場ヶ万出機内がエラーに遭遇しました: {str(e)}")
        
        # エラーの場合はダミーの反論を返す
        dummy_responses = [
            "はぁ？何それ、意味わからないんですけど。そんな幼稚な反論で私に勝てるとでも思ってるの？笑わせないでよね。",
            "あんたの反論って、小学生レベルじゃない？もっとマシなこと言えないの？頭悪すぎて呆れるわ。",
            "その程度の返しで満足なの？つまらなすぎて眠くなっちゃう。もう少し頭使って話してよね。",
            "え、それで終わり？拍子抜けしちゃった。もっと面白いこと言えると思ったのに、がっかりだわ。"
        ]
        return random.choice(dummy_responses)

def add_message(sender, content, timestamp=None):
    """メッセージを追加"""
    if timestamp is None:
        timestamp = datetime.now().strftime("%H:%M")
    
    st.session_state.messages.append({
        "sender": sender,
        "content": content,
        "timestamp": timestamp
    })

def render_message(message):
    """メッセージをレンダリング"""
    # メッセージ内容をHTMLエスケープ
    content = html.escape(message["content"])
    
    # 勝利演出の判定（「うるさい！ばかぁあああああっ！！」が含まれているか）
    is_victory = "うるさい！ばかぁあああああっ！！" in content
    
    if message["sender"] == "user":
        return f"""
        <div class="message user">
            <div class="message-bubble">{content}</div>
            <div class="avatar user">{st.session_state.character_name[:2]}</div>
        </div>
        <div class="timestamp">{message["timestamp"]}</div>
        """
    else:
        # 勝利演出の場合は特別なスタイルを適用
        if is_victory:
            return f"""
            <div class="message other">
                <div class="avatar other victory-avatar">礼</div>
                <div class="message-bubble victory-message">{content}</div>
            </div>
            <div class="timestamp">{message["timestamp"]}</div>
            """
        else:
            return f"""
            <div class="message other">
                <div class="avatar other">礼</div>
                <div class="message-bubble">{content}</div>
            </div>
            <div class="timestamp">{message["timestamp"]}</div>
            """

def main():
    # CSSを適用
    st.markdown(get_css(), unsafe_allow_html=True)
    
    # session_stateの初期化
    if "chat_started" not in st.session_state:
        st.session_state.chat_started = False
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "character_name" not in st.session_state:
        st.session_state.character_name = ""
    
    # 初期設定画面
    if not st.session_state.chat_started:
        st.markdown("""
        <div class="setup-container">
            <h2>💬 レスバ・ガール</h2>
            <p>礼須場ヶ万出機内（れすばがまんできない）とチャットでレスバを楽しもう！</p>
        </div>
        """, unsafe_allow_html=True)
        
        # 名前入力フォーム
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            character_name = st.text_input(
                "あなたの名前",
                placeholder="例: 田中花子",
                key="name_input"
            )
            
            if st.button("チャットを始める", key="start_chat", use_container_width=True):
                if character_name.strip():
                    st.session_state.character_name = character_name.strip()
                    st.session_state.chat_started = True
                    st.session_state.messages = []
                    
                    # 初期メッセージを追加
                    add_message("other", f"はぁ？{character_name}？　それ、本当に名前なの？")
                    
                    # 罵倒メッセージを生成（spinner付き）
                    with st.spinner("礼須場ヶ万出機内が入力中..."):
                        insult_message = generate_insult(character_name)
                    add_message("other", insult_message)
                    
                    st.rerun()
                else:
                    st.error("名前を入力してください。")
    
    # チャット画面
    else:
        # ヘッダー
        st.markdown(f"""
        <div class="chat-header">
            <h1>💬 レスバ・ガール</h1>
            <div class="subtitle">礼須場ヶ万出機内とのチャット</div>
        </div>
        """, unsafe_allow_html=True)
        
        # チャットコンテナ - メッセージがある場合のみ表示
        if st.session_state.messages:
            st.markdown("""
            <div class="chat-container">
            """, unsafe_allow_html=True)
            
            for message in st.session_state.messages:
                rendered_message = render_message(message)
                st.markdown(rendered_message, unsafe_allow_html=True)
            
            st.markdown("</div>", unsafe_allow_html=True)
        
        # 入力エリア
        st.markdown('<div class="input-area">', unsafe_allow_html=True)
        
        # メッセージ入力と送信
        col1, col2 = st.columns([6, 1])
        with col1:
            # 動的なキーを使用して入力フィールドをクリア
            message_key = f"message_input_{len(st.session_state.messages)}"
            user_input = st.text_area(
                "メッセージを入力...",
                key=message_key,
                height=40,
                placeholder="ここにメッセージを入力してください...",
                label_visibility="collapsed"
            )
        
        with col2:
            send_button = st.button("送信", key="send_message", use_container_width=True)
        
        # 送信処理
        if send_button and user_input.strip():
            # ユーザーメッセージを追加
            add_message("user", user_input.strip())
            
            # AIの反論を生成
            with st.spinner("礼須場ヶ万出機内が入力中..."):
                counter_response = generate_counter_response(user_input.strip())
            
            # AIの反論を追加
            add_message("other", counter_response)
            
            # ページを再読み込みして入力フィールドをクリア
            st.rerun()
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # リセットボタン（ヘッダーの下に配置）
        if st.button("新しいチャットを始める", key="reset_chat", use_container_width=True):
            st.session_state.character_name = ""
            st.session_state.chat_started = False
            st.session_state.messages = []
            st.rerun()

if __name__ == "__main__":
    main()
