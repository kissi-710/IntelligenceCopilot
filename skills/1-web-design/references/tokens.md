# デザイン方針 (S3) と基本 CSS

指定や既存の方針がない場合の初期値。比率以外の数値は本書の推奨値で、規格の要求ではない。値は言語・フレームワークに依存しない。JSX/Vueでの書き方 (CSS Modules、styled-components、Tailwind、scoped CSS等) は `3-language-knowledge` の `react.md`・`vue.md`・`css.md` を使う。下の実装例は素のCSS記法だが、値の意味は変わらない。

## 文字

| 役割 | 狭い幅 / 広い幅 (px) | 行間 | 太さ |
|------|----------------------|------|------|
| ページ見出し h1 | 26 / 32〜40 | 1.3〜1.4 | 700 |
| 節見出し h2 | 22 / 24 | 1.4 | 700 |
| 小見出し h3 | 18 / 20 | 1.5 | 700 |
| 本文 | 16 / 16〜18 | 1.7〜1.9 | 400 |
| UI (ボタン、表) | 14〜16 | 1.4〜1.6 | 400 / 700 |
| 注記 | 13〜14 (最小12) | 1.6 | 400 |

CSS では `rem` を使う (16px = 1rem)。段階は5〜6個まで。入力欄の文字は16px以上 (iOS Safari の自動拡大を避ける)。

## 日本語組版

- `<html lang="ja">` を指定する (漢字が他言語の字形になるのを防ぐ)。
- 行の長さは広い幅で全角25〜40字 (`max-width: 40em`)。表やコードには適用しない。
- 端末の和文フォントを使う。和文の Web フォントは重いので指定がなければ読み込まない。太さは400と700にし、本文に細字を使わない。
- 字間は本文 0〜0.04em。`font-feature-settings: "palt"` は見出しだけにし、本文に使わない。
- 和文に斜体を使わない。左揃えを基本にし、両端揃えと長文の中央揃えを避ける。
- 禁則は `line-break: strict`、長い URL は `overflow-wrap: anywhere`。見出しの不自然な改行は文言か幅で直し、`<br>` で固定しない (`word-break: auto-phrase` は未対応のブラウザがある)。

## 余白

段階: `4 / 8 / 12 / 16 / 24 / 32 / 48 / 64 / 96` px。これ以外は理由を書く。

| 場所 | 狭い幅 | 広い幅 |
|------|--------|--------|
| ラベルと入力欄 | 4〜8 | 4〜8 |
| 関連する要素の間 | 8〜12 | 8〜16 |
| 入力項目の間、段落の間 | 16〜24 | 16〜24 |
| 節の間 | 32〜48 | 48〜96 |
| 画面の左右 | 16 | 24〜32 |

まとまりの外の余白は、内の2倍以上にする。まず余白と見出しで区切り、足りない場合に線、背景、枠を使う。

角丸は `0 / 4 / 8` px から選び統一する (丸い形は状態の札など意味がある場合)。影は重なって浮く要素 (メニュー、ダイアログ) に限る。

## コントラストの基準 (WCAG 2.2)

| 対象 | AA | AAA |
|------|----|-----|
| 通常の文字 | 4.5:1 以上 | 7:1 以上 |
| 大きい文字 (24px 以上、太字は約18.66px 以上) | 3:1 以上 | 4.5:1 以上 |
| 入力欄の枠、操作の状態、意味のある図やアイコン | 3:1 以上 | - |

- AA を必須にする。和文の「大きい文字」は同等の大きさとされ判断が分かれるため、迷ったら 4.5:1 を使う。
- 無効状態の部品、装飾、ロゴは対象外。プレースホルダーや注記は対象。
- 色だけで意味を伝えない。文字、形、アイコンを併用する。
- 画像の上の文字は、最も条件の悪い箇所で満たすか、不透明な下地を敷く。

## 色の役割と初期値

下の組は計算で確認済み: 文字色は `bg` と `surface` の両方で 5.9:1 以上、`on-primary` は `primary` 上で 6.9:1 以上、`border-strong` は両背景で 3.7:1 以上。`border` は装飾の区切り専用 (3:1 未満)。値を変えたら再確認する。

| 役割 | 変数 | 明 | 暗 |
|------|------|----|----|
| 背景 / 区画の背景 | `bg` / `surface` | #ffffff / #f4f5f7 | #121417 / #1c1f24 |
| 本文 / 補助 | `text` / `muted` | #1a1d21 / #555d68 | #e8eaed / #a9b1bc |
| 区切り / 部品の枠 | `border` / `border-strong` | #d5d9df / #767f8c | #363b43 / #7b8490 |
| 主操作・リンク / その上の文字 | `primary` / `on-primary` | #0b57b0 / #ffffff | #8ab8ff / #0b1b33 |
| 危険 / 成功 / 注意 | `danger` / `success` / `warning` | #b3261e / #1e6b34 / #7a4f00 | #ffb4ab / #8fd6a0 / #f2c265 |

配分: 大部分を無彩色にし、`primary` は主操作、リンク、選択中に限る。状態色は状態にだけ使う。ブランド色が基準未満なら、文字用に濃淡を調整した色を提案する。

コード実行ができれば比率を計算する。できなければ「未計算」とし、ブラウザの開発者ツールでの確認を依頼する。

```python
def lum(h):  # h は "#rrggbb"
    c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b
ratio = lambda a, b: (max(lum(a), lum(b)) + 0.05) / (min(lum(a), lum(b)) + 0.05)
```

## 基本 CSS

暗色が不要なら `@media` の部分を除き、`color-scheme: light` にする。

```css
:root{color-scheme:light dark;--bg:#fff;--surface:#f4f5f7;--text:#1a1d21;--muted:#555d68;--border:#d5d9df;--border-strong:#767f8c;--primary:#0b57b0;--on-primary:#fff;--danger:#b3261e;--success:#1e6b34;--warning:#7a4f00;--s1:.25rem;--s2:.5rem;--s3:.75rem;--s4:1rem;--s6:1.5rem;--s8:2rem;--s12:3rem;--radius:4px}
@media (prefers-color-scheme:dark){:root{--bg:#121417;--surface:#1c1f24;--text:#e8eaed;--muted:#a9b1bc;--border:#363b43;--border-strong:#7b8490;--primary:#8ab8ff;--on-primary:#0b1b33;--danger:#ffb4ab;--success:#8fd6a0;--warning:#f2c265}}
*,*::before,*::after{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--text);font-family:"Hiragino Sans","Noto Sans JP","BIZ UDPGothic","Yu Gothic UI",Meiryo,sans-serif;font-size:1rem;line-height:1.8;line-break:strict;overflow-wrap:break-word}
h1,h2,h3{line-height:1.4;font-feature-settings:"palt"}
img,video,svg{max-width:100%;height:auto}
a{color:var(--primary);overflow-wrap:anywhere}
button,input,select,textarea{font:inherit;color:inherit}
input:not([type=checkbox],[type=radio]),select,textarea{background:var(--bg);border:1px solid var(--border-strong);border-radius:var(--radius);padding:var(--s2) var(--s3);min-height:2.75rem;max-width:100%}
.button{display:inline-flex;align-items:center;justify-content:center;min-height:2.75rem;padding:var(--s2) var(--s4);border:1px solid var(--primary);border-radius:var(--radius);background:var(--primary);color:var(--on-primary);cursor:pointer}
.button--secondary{background:var(--bg);color:var(--primary)}
:focus-visible{outline:2px solid var(--primary);outline-offset:2px}
.container{width:min(100% - 2rem,75rem);margin-inline:auto}
.prose{max-width:40em}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important;scroll-behavior:auto!important}}
```
