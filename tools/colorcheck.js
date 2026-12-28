// 候補の記号をブラウザで描いて、色が付く(カラー絵文字になる)ものと、何も描かれないものを外す。
const { chromium } = require('playwright'); const fs = require('fs');
const pool = JSON.parse(fs.readFileSync(process.argv[2]));
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.setContent('<html><body style="font-family:DejaVu Sans,Noto Sans CJK JP,sans-serif"></body></html>');
  const ok = await p.evaluate(pool => {
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d', { willReadFrequently: true });
    x.font = '48px "DejaVu Sans","Noto Sans CJK JP",sans-serif'; x.textBaseline = 'middle';
    const tofu = ch => { x.clearRect(0, 0, 64, 64); x.fillStyle = '#000'; x.fillText(ch, 4, 32); return x.getImageData(0, 0, 64, 64).data; };
    const ref = tofu('\u{10FFFD}').join(',');
    return pool.filter(ch => {
      const d = tofu(ch); let ink = 0, color = false;
      for (let i = 0; i < d.length; i += 4) { if (d[i + 3] > 20) { ink++; if (Math.max(d[i], d[i + 1], d[i + 2]) - Math.min(d[i], d[i + 1], d[i + 2]) > 30 || d[i] > 60) color = true; } }
      return ink > 0 && !color && d.join(',') !== ref;
    });
  }, pool);
  fs.writeFileSync(process.argv[3] || 'okchars.json', JSON.stringify(ok)); console.log(pool.length, ok.length); await b.close();
})();
