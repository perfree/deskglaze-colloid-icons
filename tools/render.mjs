// 把一个文件夹里的 SVG 全渲染成 PNG，由 build.py 调用：node render.mjs 素材文件夹 输入 输出 边长
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';

const [, , work, from, to, size] = process.argv;
const { Resvg } = createRequire(path.resolve(work, 'x.js'))('@resvg/resvg-js');
fs.mkdirSync(to, { recursive: true });
let bad = 0;
for (const f of fs.readdirSync(from)) {
  try {
    const b = new Resvg(fs.readFileSync(path.join(from, f)), { fitTo: { mode: 'width', value: +size } }).render().asPng();
    fs.writeFileSync(path.join(to, f.replace(/svg$/, 'png')), b);
  } catch (e) { bad++; console.error('渲染失败', f, String(e).slice(0, 200)); }
}
process.exit(bad ? 1 : 0);
