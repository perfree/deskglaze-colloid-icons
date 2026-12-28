# Colloid 图标包

[DeskGlaze](https://github.com/perfree/deskglaze) 插件：把系统应用和常用软件换成圆角方块图标，微信、QQ、WPS 这些国内软件也有。没有脚本，不联网，不需要任何权限。

![预览](preview.jpg)

需要 DeskGlaze 0.2.4 或更新的版本。在「设置 → 插件 → 插件商店」里安装，启用后 Dock、应用面板、通知和顶栏托盘的图标都会换，停用后恢复原样。

- 没有对应图标的软件保留它自己的，不会拿别家的顶替
- 自己选过图标的应用不受影响；同时启用几个图标包时，先启用的优先

## 重新生成

`icons.zip`、`plugin.ini`、`NOTICE.txt`、`LICENSE`、`icon.png`、`preview.jpg` 都由 `tools/build.py` 按 `tools/map.txt` 生成，不要手改。要换图标或加应用，改 `map.txt`，格式写在它开头。

需要 Windows、Node.js 22.2 以上、Python 3.9 以上和 Pillow。先准备一个素材文件夹（不要放进仓库），取到固定的版本：

```
mkdir work && cd work
npm i @resvg/resvg-js@2.6.2
git clone https://github.com/vinceliuice/Colloid-icon-theme colloid
git -C colloid checkout ceac6608ecd0e40025cbc2ebbd32bf0e0f4ebc6a
git clone https://github.com/vinceliuice/Fluent-icon-theme fluent
git -C fluent checkout c8a244f571ef8fb47812bdc9dbce76546cedce69
git clone https://github.com/PapirusDevelopmentTeam/papirus-icon-theme papirus
git -C papirus checkout e37bfc3183379430e26bf46769c7e8cd715a8c10
```

再回到仓库：

```
python tools/build.py 素材文件夹
node tools/package.mjs
```

`素材文件夹/out-colloid-icons/` 里的 `sheet-*.png` 是标了应用名的拼图，改完要逐张核对图标和应用对不对得上。

Colloid 和 Fluent 两个图标包共用 `build.py`、`render.mjs` 和 `map.txt`，改了一边要复制到另一边。

## 发布新版本

版本号写在 `tools/build.py` 里，改好后重新生成并提交，推送同样版本的标签，例如 `git tag v1.0.1 && git push origin v1.0.1`。商店会自动收录。

## 许可证

GPL-3.0。图标来自 [Colloid](https://github.com/vinceliuice/Colloid-icon-theme)、[Fluent](https://github.com/vinceliuice/Fluent-icon-theme) 和 [Papirus](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme)，具体见 [NOTICE.txt](NOTICE.txt)。各应用的名称和标志归各自的权利人所有。
