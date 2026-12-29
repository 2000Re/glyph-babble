// 候補の記号を、動画と同じページの描き方(HTML の文字)で、赤と青の2回描いて比べる。
// ふつうの文字は色が変わる。カラー絵文字は自分の色(白黒に見える絵文字も)で描かれるので変わらない。表示できない文字は豆腐(□)になる。
// 使い方: node tools/colorcheck.js 候補.json 残す.json
// 色が変わらないもの・何も描かれないもの・豆腐と同じ形のものを外す。画面では黒で描くので、残った文字は黒く出る。
const { chromium } = require('playwright'); const fs = require('fs');
const pool = JSON.parse(fs.readFileSync(process.argv[2])); const outPath = process.argv[3] || 'okchars.json';
const C = 40, COLS = 50;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: C * COLS, height: C * Math.ceil((pool.length + 1) / COLS) } });
  const cells = ['\u{10FFFD}', ...pool].map(c => `<div>${c.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</div>`).join('');
  const shot = async color => {
    await p.setContent(`<html><body style="margin:0;font-family:'DejaVu Sans','Noto Sans CJK JP',sans-serif;color:${color}">
      <style>div{width:${C}px;height:${C}px;font-size:28px;line-height:${C}px;text-align:center;overflow:hidden;float:left;white-space:pre}</style>${cells}</body></html>`);
    await p.evaluate(() => document.fonts.ready);
    return (await p.screenshot({ fullPage: true })).toString('base64');
  };
  const red = await shot('#f00'), blue = await shot('#00f');
  // 画像の解析はページの中の canvas で行う
  const ok = await p.evaluate(async ({ red, blue, n, C, COLS, pool }) => {
    const load = async b64 => { const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
      const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
      const x = cv.getContext('2d'); x.drawImage(img, 0, 0); return x; };
    const R = await load(red), B = await load(blue);
    const cell = (x, i) => x.getImageData((i % COLS) * C, Math.floor(i / COLS) * C, C, C).data;
    const tofu = Array.from(cell(R, 0)).join(',');
    const res = [];
    for (let i = 1; i <= n; i++) {
      const r = cell(R, i), bl = cell(B, i); let ink = 0, same = 0;
      for (let k = 0; k < r.length; k += 4) {
        const white = r[k] > 250 && r[k + 1] > 250 && r[k + 2] > 250;
        if (white) continue;
        ink++;
        if (r[k] === bl[k] && r[k + 1] === bl[k + 1] && r[k + 2] === bl[k + 2]) same++;
      }
      // 文字の色で変わらない点が多い = 絵文字(自分の色で描かれる)
      if (ink > 0 && same / ink < 0.2 && Array.from(r).join(',') !== tofu) res.push(pool[i - 1]);
    }
    return res;
  }, { red, blue, n: pool.length, C, COLS, pool });
  fs.writeFileSync(outPath, JSON.stringify(ok)); console.log(pool.length, ok.length); await b.close();
})();
