#!/usr/bin/env python3
"""HTML を固定サイズの画像にする (Playwright と Chromium が必要)。

使い方: python render_html.py <file.html> --width 1280 --height 720 --out figure.png [--scale 2] [--force]
通信は遮断する。紙面からはみ出した要素と、読み込めなかった参照を警告する。
"""
import argparse
import sys
from pathlib import Path

OVERFLOW_JS = """([w, h]) => {
  const out = [];
  for (const el of document.body.querySelectorAll('*')) {
    const svg = el.closest('svg');
    if (svg && el !== svg) {
      // SVG の中は、文字が SVG の表示範囲や紙面から出ていないかだけを見る
      if (el.tagName.toLowerCase() === 'text') {
        const t = el.getBoundingClientRect(), f = svg.getBoundingClientRect();
        if (t.left < Math.max(0, f.left) - 1 || t.top < Math.max(0, f.top) - 1 ||
            t.right > Math.min(w, f.right) + 1 || t.bottom > Math.min(h, f.bottom) + 1)
          out.push('SVG の文字が範囲の外: ' + (el.textContent || '').trim().slice(0, 20));
      }
      continue;
    }
    const r = el.getBoundingClientRect();
    const name = el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className : '');
    const text = (el.textContent || '').trim().slice(0, 20);
    if (r.width && r.height && (r.left < -1 || r.top < -1 || r.right > w + 1 || r.bottom > h + 1))
      out.push('紙面の外: ' + name + ' ' + text);
    const s = getComputedStyle(el);
    if (s.display !== 'inline' && el.clientWidth && (el.scrollWidth > el.clientWidth + 1 ||
        // 縦は、字形が行の高さをわずかに超える分を許容する
        el.scrollHeight > el.clientHeight + Math.max(2, parseFloat(s.fontSize) * 0.25)))
      out.push('中身があふれる: ' + name + ' ' + text);
  }
  return out.slice(0, 30);
}"""


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--scale", type=float, default=2)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--force", action="store_true", help="出力先を上書きする")
    ap.add_argument("--channel", choices=["chrome", "msedge"], help="導入済みのブラウザを使う場合に指定する")
    args = ap.parse_args()
    if not args.file.is_file():
        print(f"ファイルがありません: {args.file}", file=sys.stderr)
        return 2
    if args.out.exists() and not args.force:
        print(f"出力先が既にあります (上書きは --force): {args.out}", file=sys.stderr)
        return 2
    if args.out.suffix.lower() != ".png":
        print("出力は .png にしてください", file=sys.stderr)
        return 2
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        print("画像化できません: Playwright がありません", file=sys.stderr)
        return 2
    warnings = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel=args.channel)
            page = browser.new_page(viewport={"width": args.width, "height": args.height},
                                    device_scale_factor=args.scale)

            def route(r):
                if r.request.url.startswith(("file:", "data:")):
                    r.continue_()
                else:
                    warnings.append(f"外部の参照を遮断しました: {r.request.url[:80]}")
                    r.abort()

            page.route("**/*", route)
            page.on("requestfailed", lambda q: q.url.startswith("file:") and warnings.append(f"読み込めません: {q.url}"))
            page.on("pageerror", lambda e: warnings.append(f"スクリプトのエラー: {e}"))
            page.goto(args.file.resolve().as_uri(), wait_until="load")
            page.evaluate("document.fonts.ready.then(() => true)")
            warnings += page.evaluate(OVERFLOW_JS, [args.width, args.height])
            page.screenshot(path=str(args.out), clip={"x": 0, "y": 0, "width": args.width, "height": args.height})
            browser.close()
    except Error as e:
        print(f"画像化できません: {e}", file=sys.stderr)
        return 2
    for w in dict.fromkeys(warnings):
        print(w)
    print(f"出力: {args.out} / 警告 {len(set(warnings))} 件。文字化けと見た目は画像を開いて確認してください。")
    return 1 if warnings else 0


if __name__ == "__main__":
    sys.exit(main())
