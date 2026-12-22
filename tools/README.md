# tools/build_reel_motion.py

daily-reel スキルの `build_reel.py` と同じ台本JSONで、**動く背景**のリールを作る版。

- 背景：グラデーションのパン＋色相のゆらぎ／ぼかした光の玉がゆっくり流れる／2層の粒子が上昇（奥行き）／斜めの光が横切る
- テロップ：ばねのように弾んで出る（ポップイン）
- 画面上端に進捗バー（あと何秒か分かると最後まで見られやすい）
- シーンごとに任意で `"tag": "経済"` などを付けると、テロップ上にジャンルのラベルが出る

```bash
pip install pyopenjtalk numpy pillow --break-system-packages -q
bash tools/setup_voicevox.sh 20
python3 tools/build_reel_motion.py script.json   # 70秒で約4分
```

# tools/make_chart.py

ニュースの数字を図解した背景画像（PNG）を作る。できた画像をシーンの `image` に入れて daily-reel の `build_reel.py` に渡す。
図は画面の上半分、テロップはいつもどおり下に出る。

- `change`：前 → 後 と差（上昇は赤、下落は青）
- `bars`：2〜4個の値を棒グラフで比較（注目の棒は黄色）
- `big`：大きな数字を1つ強調

```bash
python3 tools/make_chart.py chart.json /home/claude/chart.png
```
JSONの書き方はスクリプト冒頭の説明を参照。数字は信頼できる報道で確認できたものだけを使う。
