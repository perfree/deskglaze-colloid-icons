"""按 map.txt 生成图标包：python tools/build.py 素材文件夹
素材文件夹里要有 colloid、fluent、papirus 三个上游仓库和 node_modules（见 README）。两个图标包共用这套脚本。
生成 icons.zip、plugin.ini、NOTICE.txt、LICENSE、icon.png、preview.jpg；核对用的拼图放在素材文件夹的 out-<ID>/。"""
import base64, io, json, os, re, shutil, subprocess, sys, zipfile
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); W = os.path.abspath(sys.argv[1]).replace('\\', '/')
ID = re.search(r"const ID = '([^']+)'", io.open(f'{HERE}/package.mjs', encoding='utf-8').read()).group(1)
ME = ID[0]
UP = {
    'c': ('Colloid', 'colloid/src/{d}/scalable/{n}.svg', 'https://github.com/vinceliuice/Colloid-icon-theme', 'ceac6608ecd0e40025cbc2ebbd32bf0e0f4ebc6a', 'LICENSE'),
    'f': ('Fluent', 'fluent/src/scalable/{d}/{n}.svg', 'https://github.com/vinceliuice/Fluent-icon-theme', 'c8a244f571ef8fb47812bdc9dbce76546cedce69', 'COPYING'),
    'p': ('Papirus', 'papirus/Papirus/64x64/{d}/{n}.svg', 'https://github.com/PapirusDevelopmentTeam/papirus-icon-theme', 'e37bfc3183379430e26bf46769c7e8cd715a8c10', 'LICENSE'),
}
STYLE = {'c': ('圆角方块', 'Rounded-square'), 'f': ('Fluent 风格的半透明', 'Fluent-style')}[ME]
SYS = {'prefs', 'apps', 'logo', 'control', 'bell', 'bin', 'bin1'}
OUT = f'{W}/out-{ID}'
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(f'{OUT}/svg')

def real(p, n=0):
    """别名在 Windows 上取下来是写着目标的文本；links/ 里的别名装好后和 src/ 在一起"""
    for q in (p, p.replace('/src/', '/links/')):
        if n < 9 and os.path.isfile(q):
            b = open(q, 'rb').read(300)
            if len(b) < 250 and b'<' not in b:
                return real(os.path.normpath(os.path.join(os.path.dirname(p), b.decode().strip())).replace('\\', '/'), n + 1)
            return q

# Colloid 的底板：阴影图取自上游的 notion.svg，尺寸和上下两道明暗也照它
SHADOW = re.search(r'<image [^>]*/>', io.open(real(f'{W}/' + UP['c'][1].format(d='apps', n='notion')), encoding='utf-8').read()).group(0)
SVG = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="64" height="64">'
SHADE = ('<path d="M3.998 45.998v1c0 7.203 5.8 13.004 13.004 13.004h29.996c7.203 0 13.004-5.8 13.004-13.004v-1c0 7.203-5.8 13.002-13.004 13.002H17.002A12.975 12.975 0 0 1 3.998 45.998" opacity=".1"/>'
         '<path fill="#fff" d="M3.998 18.004v-1C3.998 9.801 9.798 4 17.002 4h29.996c7.203 0 13.004 5.8 13.004 13.004v1c0-7.203-5.8-13.002-13.004-13.002H17.002A12.975 12.975 0 0 0 3.998 18.004" opacity=".5"/>')
RECT = '<rect x="4" y="3.969" width="56.002" height="56.002" rx="13.002" {}/>'
def pic(s, k): a = 64 * k; return f'<image x="{32 - a / 2}" y="{32 - a / 2}" width="{a}" height="{a}" xlink:href="data:image/svg+xml;base64,{base64.b64encode(s.encode()).decode()}"/>'
def attr(t, k, d=None): m = re.search(rf'[\s;"]{k}[=:]"?([^";/>]+)', t); return m.group(1).strip() if m else d
def side(s): v = re.search(r'viewBox="([^"]+)"', s); return float(v.group(1).split()[2]) if v else 64.0
def adapt(s, op):
    if op[:1] == '+': return SVG + SHADOW + RECT.format(f'fill="#{op[1:] or "f2f2f2"}"') + SHADE + pic(s, .74) + '</svg>'
    if op == '*':
        # 原来的底：最大的那块带颜色的方形。没有的（用路径画的）本来就占满
        big = [(attr(m, 'width'), c.group(1)) for m in re.findall(r'<rect[^>]*>', s) if float(attr(m, 'width', 0)) > side(s) * .7 and (c := re.search(r'fill[:="]+(#\w+)', m.split('style=')[-1]) or re.search(r'fill="(#\w+)', m))]
        w, fill = big[0] if big else (side(s) * .875, '#f2f2f2')
        k = 56 / (float(w) * 64 / side(s))
        return SVG + SHADOW + '<clipPath id="k">' + RECT.format('') + '</clipPath>' + RECT.format(f'fill="{fill}"') + f'<g clip-path="url(#k)">{pic(s, k)}</g>' + SHADE + '</svg>'
    if op == '~':  # 去掉阴影图和两道明暗，圆角改小，整个缩到 Fluent 方底的大小
        s = re.sub(r'<image [^>]*/>', '', s, count=1)
        r = re.search(r'<rect[^>]*/>', s); a, b = s[:r.start()], s[r.end():]
        x = re.sub(r'\br([xy])="[^"]+"', lambda m: f'r{m.group(1)}="{side(s) * 8.6 / 64:.3f}"', r.group(0))
        b, n = re.subn(r'<path [^>]*opacity="\.\d+"[^>]*/>', '', b, count=2)
        if n != 2: sys.exit('底板结构不认识')
        return SVG + pic(a + x + b, 52 / 56) + '</svg>'
    return s

icons, apps, sysm, seen, bad = {}, [], [], set(), []
for no, l in enumerate(io.open(f'{HERE}/map.txt', encoding='utf-8'), 1):
    l = l.strip()
    if not l or l[0] == '#': continue
    c, ks = l.split(' = ', 1); c = [x.strip() for x in c.split(' ; ')]; c = c[-1] if ME == 'f' else c[0]
    if c == '-': continue
    m = re.fullmatch(r'(?:([cfp]):)?(?:(\w+)/)?(.+?)([+*~]?)([0-9a-f]{6})?', c)
    t, d, n, op = m.group(1) or ME, m.group(2) or 'apps', m.group(3), m.group(4) + (m.group(5) or '')
    if n == 'steam+': n, op = n.rstrip('+') + '++', ''  # steam++ 名字里本来就有加号
    h = real(f'{W}/' + UP[t][1].format(d=d, n=n))
    if not h: bad.append(f'第 {no} 行没有这个图标：{c}'); continue
    f = 'i-' + re.sub(r'[^a-z0-9._-]+', '-', os.path.basename(h)[:-4].lower()).strip('-')
    while f in icons and icons[f][:3] != (t, h, op): f += '-2'
    ks = [k.strip() for k in ks.split(',')]
    icons.setdefault(f, (t, h, op, ks[0]))
    if ks[0][0] == '#':
        if ks[0][1:] not in SYS: bad.append(f'第 {no} 行：{ks[0]}')
        sysm.append((ks[0][1:], f)); continue
    for k in ks:
        q = re.sub(r'\.exe$', '', k.lower())
        if q in seen: bad.append(f'第 {no} 行重复的名字：{k}')
        seen.add(q)
    apps.append((ks, f))
if bad: sys.exit('\n'.join(bad))
for f, (t, h, op, _) in icons.items(): io.open(f'{OUT}/svg/{f}.svg', 'w', encoding='utf-8').write(adapt(io.open(h, encoding='utf-8').read(), op))
subprocess.run(['node', f'{HERE}/render.mjs', W, f'{OUT}/svg', f'{OUT}/png', '256'], check=True)

# 渲染结果：空白的、碰到边被裁的
png = {}
for f in icons:
    im = Image.open(f'{OUT}/png/{f}.png').convert('RGBA')
    # 上游有几张画布略高，多出来的是空的
    if im.size != (256, 256): im = im.crop((0, 0, 256, 256)); im.save(f'{OUT}/png/{f}.png', optimize=True)
    png[f] = im
for f, im in png.items():
    a = im.getchannel('A'); b = a.point(lambda v: 255 * (v > 40)).getbbox()
    if im.size != (256, 256) or not b or (b[2] - b[0]) * (b[3] - b[1]) < 256 * 256 * .3: print('太小或空白', f, im.size, b)
    elif min(b[0], b[1], 256 - b[2], 256 - b[3]) < 1: print('碰到边', f, b)

def zinfo(n): z = zipfile.ZipInfo(n, (1980, 1, 1, 0, 0, 0)); z.compress_type = zipfile.ZIP_DEFLATED; z.external_attr = 0o644 << 16; return z
with zipfile.ZipFile(f'{REPO}/icons.zip', 'w') as z:
    for f in sorted(icons): z.writestr(zinfo(f + '.png'), open(f'{OUT}/png/{f}.png', 'rb').read(), compresslevel=9)
name, cnt = UP[ME][0], len(icons)
def write(n, s): io.open(f'{REPO}/{n}', 'w', encoding='utf-8', newline='\n').write(s)
# Fluent 的图标形状不一，默认的「统一图标形状」会给它们垫方形底板，所以先关掉，留个开关
TILE = ['set=tile | 给图标垫上统一的方形底板 | switch 0', 'set.en=tile | Same rounded-square tile behind every icon | switch 0', 'look_tile={@tile}'] if ME == 'f' else []
write('plugin.ini', '\n'.join([f'# {name} 风格图标包，由 tools/build.py 生成；不运行任何程序，停用后恢复原样', f'name={name} 图标包', f'name.en={name} icons',
    f'desc={STYLE[0]}图标，换掉系统应用和常用软件的图标，共 {cnt} 个', f'desc.en={STYLE[1]} icons for Windows and popular apps, {cnt} in total',
    '# 图标由 vinceliuice 等人绘制，perfree 整理', 'author=vinceliuice、perfree', 'tag=主题', 'version=1.0.0', 'api=6', 'icon=E790', '# 图标许可证 GPL-3.0，来源见 NOTICE.txt', 'icons=icons.zip'] + TILE
    + [f'icon_app={", ".join(k)} | {f}.png' for k, f in apps] + [f'icon_sys={k} | {f}.png' for k, f in sysm]) + '\n')
def of(t, op=None): return sorted(f for f, v in icons.items() if v[0] == t and (op is None or v[2] == op))
other = [t for t in 'cfp' if t != ME and of(t)]
notes = ''.join(f'来自 {UP[t][0]} 的 {len(of(t))} 个：{", ".join(of(t))}\n' for t in other)
ops = {'+': '缩小后放在 Colloid 的底板上', '*': '裁成 Colloid 的圆角底板形状', '~': '去掉 Colloid 的阴影和明暗，圆角改小，整体略微缩小，和 Fluent 的方底一致'}
chg = ''.join(f'- {t}：{", ".join(v)}\n' for op, t in ops.items() if (v := sorted(f for f, i in icons.items() if i[2][:1] == op)))
write('NOTICE.txt', f'图标来自下面几个项目，许可证均为 GPL-3.0（全文见 LICENSE.txt）：\n\n' + ''.join(f'{UP[t][0]} icon theme  {UP[t][2]}\n  版本 {UP[t][3]}\n' for t in [ME] + other)
    + f'\n{notes}其余 {len(of(ME))} 个都来自 {name}。\n\n改动：从 SVG 渲染成 256 像素 PNG 并改了文件名。除了下面这些，图案没有改：\n{chg}\n图标的 SVG 源文件在上面各项目的对应版本里，对照表和生成脚本在本仓库的 tools/：\nhttps://github.com/perfree/deskglaze-{ID}\n\n各应用的名称和标志归各自的权利人所有。\n')
shutil.copyfile(f'{W}/{name.lower()}/{UP[ME][4]}', f'{REPO}/LICENSE')

by = {k.lower(): f for ks, f in apps for k in ks}
def grid(im, names, cols, x0, y0, step, a):
    for i, n in enumerate(names): q = png[by[n]].resize((a, a), Image.LANCZOS); im.paste(q, (x0 + i % cols * step - a // 2, y0 + i // cols * step - a // 2), q)
pv = Image.new('RGB', (720, 360), '#dee5ed')
grid(pv, '文件资源管理器 设置 计算器 记事本 终端 画图 照片 chrome msedge firefox 微信 qq 飞书 钉钉 qq音乐 word excel powerpoint telegram steam docker'.replace(' docker', '|docker desktop').replace(' ', '|').replace('docker|desktop', 'docker desktop').split('|'), 7, 72, 84, 96, 76)
pv.save(f'{REPO}/preview.jpg', quality=93, subsampling=0)
ic = Image.new('RGBA', (256, 256)); grid(ic, ['文件资源管理器', '微信', 'chrome', 'qq音乐'], 2, 66, 66, 124, 122); ic.save(f'{REPO}/icon.png', optimize=True)

# 核对用的拼图：橙底是别处来的或改过底板的
F, C, H = ImageFont.truetype('msyh.ttc', 13), 124, 132
fs, per = list(icons), 80
for s in range(0, cnt, per):
    im = Image.new('RGB', (10 * C, 8 * H), '#aab0ba'); g = ImageDraw.Draw(im)
    for i, f in enumerate(fs[s:s + per]):
        x, y = i % 10 * C, i // 10 * H; q = png[f].resize((92, 92), Image.LANCZOS); im.paste(q, (x + 16, y + 4), q); t, h, op, k = icons[f]
        if t != ME: g.rectangle((x + 2, y + 98, x + C - 2, y + 128), fill='#ffd9a0')
        for j, v in enumerate((os.path.basename(h)[:-4][:16] + op, k[:15])): g.text((x + C / 2, y + 105 + j * 15), v, font=F, fill='#000', anchor='mm')
    im.save(f'{OUT}/sheet-{s // per + 1}.png')
print(f'{name}：{cnt} 张图标，{len(seen)} 个应用名（{len(apps)} 个应用），内置 {[k for k, _ in sysm]}；', '，'.join(f'{UP[t][0]} {len(of(t))}' for t in [ME] + other), f'；icons.zip {os.path.getsize(f"{REPO}/icons.zip") / 1e6:.1f} MB')
