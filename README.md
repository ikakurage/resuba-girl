# レスバ・ガール

LLMを用いたインタラクティブなチャットアプリケーションです。礼須場ヶ万出機内（れすばがまんできない）というキャラクターとレスバを楽しむことができます。

## 特徴

- 主人公の名前を自由に設定可能
- LINE風の読みやすいUI
- Streamlit Community Cloud対応
- パフォーマンス最適化済み
- AIを使った創造的な罵倒機能
- メモリ使用量と処理時間の最適化
- 勝利演出機能

## セットアップ

1. 依存関係のインストール:
```bash
pip install -r requirements.txt
```

2. 環境変数の設定:
`.env`ファイルを作成し、以下の内容を追加:
```
GEMINI_API_KEY=your_gemini_api_key_here
```

3. アプリケーションの実行:
```bash
streamlit run app.py
```

## 使用方法

1. アプリケーションを起動
2. あなたの名前を入力
3. 「チャットを始める」ボタンをクリック
4. 礼須場ヶ万出機内の罵倒に反論する
5. 「あなたの感想ですよね」と言わせると勝利演出が発生

## パフォーマンス最適化

### Streamlit Community Cloud対応
- `@st.cache_data`と`@st.cache_resource`デコレーターを使用した効率的なキャッシュ
- タイムアウト対策（10秒制限）
- メモリ使用量の最適化
- 不要なデータの保持を回避

### 最適化のポイント
- API呼び出しのキャッシュ機能
- エラー時のフォールバック機能
- 効率的なデータ処理
- レスポンシブデザイン対応

## 技術仕様

- Streamlit 1.28.1
- Python 3.8+
- Google Generative AI (Gemini)
- レスポンシブデザイン対応
- キャッシュ機能付き

## デプロイ

### Streamlit Community Cloud
1. GitHubリポジトリにコードをプッシュ
2. [Streamlit Community Cloud](https://share.streamlit.io/)にアクセス
3. GitHubアカウントでログイン
4. 「New app」をクリック
5. リポジトリ、ブランチ、メインファイル（app.py）を選択
6. 「Deploy!」をクリック
7. 環境変数`GEMINI_API_KEY`を設定（Settings > Secrets）
8. デプロイ完了

### 環境変数の設定方法
1. Streamlit Community Cloudのダッシュボードでアプリを選択
2. 「Settings」タブをクリック
3. 「Secrets」セクションで以下を追加:
```
GEMINI_API_KEY = your_actual_gemini_api_key_here
```

### ローカル環境
```bash
streamlit run app.py
```

## 注意事項

- Gemini APIキーが必要です（なくてもダミー罵倒で動作）
- APIキーがない場合は、ダミーの罵倒が使用されます
- パフォーマンス最適化のため、キャッシュ機能を活用しています
- 勝利演出は「あなたの感想ですよね」というフレーズで発動します

## トラブルシューティング

### よくある問題
1. **APIキーエラー**: 環境変数が正しく設定されているか確認
2. **デプロイエラー**: requirements.txtの依存関係が正しいか確認
3. **パフォーマンス問題**: キャッシュ機能が有効になっているか確認

### サポート
問題が発生した場合は、GitHubのIssuesで報告してください。
