# 寄往 2027

一个无需后端的静态新年互动页。四幕结构：暗号门禁、年度碎片与照片墙、新年签盲盒、碎碎念与落款。纯 HTML / CSS / ES Module，推送到 GitHub Pages 即可运行。

## 文件结构

```text
new-year-letter/
├─ index.html
├─ 本地预览.bat           ← 双击启动本地服务器并打开浏览器
├─ 生成暗号哈希.bat       ← 双击输入暗号，生成/写入 SHA-256
├─ assets/
│  ├─ css/style.css
│  ├─ img/memories/  ← 15 张照片的 4:5 缩略图与 WebP 大图
│  └─ js/
│     ├─ config.js   ← 所有文案、暗号哈希、礼物内容都在这里
│     └─ app.js      ← 交互逻辑，日常改字不用碰
├─ tools/
│  ├─ preview.py
│  └─ hash_passcode.py
├─ robots.txt        ← 禁止搜索引擎收录
├─ README.md
├─ .gitignore
└─ .nojekyll
```

## 本地预览

**不要直接双击 `index.html`。** 双击会变成 `file:///...`，浏览器会拦掉 ES Module 和 Web Crypto，门禁自然打不开。

最简单的方式：

1. 双击项目根目录的 `本地预览.bat`。
2. 它会用 Python 启动本地服务器，并自动打开 `http://127.0.0.1:8080/`。
3. 保持黑色命令行窗口开着；关掉窗口或按 `Ctrl+C` 就停止预览。
4. 如果 8080 被别的程序占用，脚本会自动尝试 8081、8082……并在窗口里打印实际地址。以窗口显示的地址为准。

手动启动也可以：

```bash
cd D:\dsh\new-year-letter
python tools\preview.py
```

如果 Python 不存在，先安装 Python 3 并勾选 **Add Python to PATH**。

## 换成自己的暗号

网页不会保存明文暗号。它保存的是暗号的 SHA-256「指纹」：

1. 你输入暗号。
2. 浏览器当场算出一个 64 位十六进制哈希。
3. 跟 `config.js` 里的 `passcodeSha256` 比较，一样就开门。

哈希不可逆，无法从哈希反推出原暗号，所以明文不用写进代码。也正因如此，暗号自己要另外记好。

### 方法一：双击工具（推荐）

1. 双击项目根目录的 `生成暗号哈希.bat`。
2. 输入新暗号，输完按回车（为了方便核对，屏幕上会显示你输入的内容；明文不会被保存）。
3. 再输入一次确认。
4. 工具会打印 64 位哈希，并问你是否自动写入。
5. 输入 `y` 回车，它会直接更新 `assets/js/config.js`。
6. 关掉已打开站点的所有标签页，再重新打开预览地址，用新暗号测试。

### 方法二：手动改

打开 `assets/js/config.js`，只改这一行：

```js
passcodeSha256: '你的 64 位 SHA-256 哈希',
```

下面的命令可以生成哈希（需要 Node.js），把「你的暗号」替换成真正的暗号：

```bash
node -e "const c=require('node:crypto');const s='你的暗号'.normalize('NFKC').trim();console.log(c.createHash('sha256').update(s,'utf8').digest('hex'))"
```

也可以直接用 Python：

```bash
cd D:\dsh\new-year-letter
python tools\hash_passcode.py
```

网页和两个工具都会先对输入执行 `trim()` 和 `NFKC` 规范化，再计算 SHA-256，所以结果一致。

更换暗号后，已解锁过的标签页需要关闭重开，或在开发者工具里删除 sessionStorage 的 `letter-unlocked-v1`。

初始暗号只在交付消息里说明，不写进项目文件。

> 说明：这是一道前端门禁，用于避免页面被随手打开，不等同于真正的服务端权限控制。静态站源码对所有访问者可见，请勿放入身份证、住址、银行卡等敏感信息。

> 照片尤其注意：GitHub Pages 是公开静态托管，门禁只挡页面入口，不能保护图片文件本身。知道 `assets/img/memories/...` 地址的人仍可直接打开图片。若照片非常私人，请改用私有仓库或带访问控制的托管，或者不要把这些照片部署到公网。

## 改文案与内容

只编辑 `assets/js/config.js`：

- `gate`：门禁页文字、暗号哈希、提示语
- `hero` / `memories`：第一幕标题与 4 张年度卡片
- `photos`：第一幕照片墙、初始显示数量、照片说明与查看器
- `draw`：第二幕签文、抽满第几次触发隐藏款、隐藏礼物券内容
- `whispers`：第三幕便签池（默认 12 条，自动不重复、抽完重洗）
- `closing`：落款、年份与页脚

没有构建步骤。保存后刷新即可，不需要再同步修改 `index.html`。

### 隐藏礼物

`draw.hiddenAfter` 默认是 `3`，即抽到第 3 支签时弹出隐藏款。`draw.gift.fields` 可填兑换说明、快递单号、有效期限等，字段数量可自行增减。

### 照片墙

15 张照片全部放在 `assets/img/memories/`：

- `frame-XX-thumb.webp`：800 × 1000，页面照片网格用；
- `frame-XX-full.webp`：最长边 1800，点开大图时加载；
- 默认先显示 6 张，点击「展开全部」再显示其余 9 张；
- 点击照片进入全屏查看器，支持左右箭头、Esc 关闭和键盘方向键。

照片条目、顺序、说明、标签、Alt 文字都在 `config.js` 的 `photos.items` 里。想换图时，保持两个尺寸的文件名对应，改掉 `thumb` / `src` / `caption` / `alt` 即可。原始照片保存在项目外的 `new-year-letter-originals/` 目录，没有上传进仓库。

## 部署到 GitHub Pages

1. 新建一个 GitHub 仓库，把本目录内的文件放到仓库根目录（`index.html` 必须在根目录）。
2. 提交并推送到 `main` 分支。
3. 打开仓库 **Settings → Pages**。
4. **Build and deployment** 选择 **Deploy from a branch**，Branch 选 `main`，目录选 `/ (root)`，保存。
5. 等 Actions 完成，访问 `https://你的用户名.github.io/仓库名/`。

页面里的相对路径全部可以在这类子路径下正常工作。GitHub Pages 默认提供 HTTPS，Web Crypto 可直接使用。

`index.html` 已加入 `noindex, nofollow`，仓库根目录也放置了禁止收录的 `robots.txt`。

## 兼容与降级

- 移动端优先，已处理 `viewport-fit=cover`、`dvh`、iOS/Android 微信安全区与横向滚动。
- 字体：Google Fonts 采用非阻塞加载；加载失败时依次降级到 Songti SC / STSong / SimSun 等系统衬线体，版式和交互不受影响。
- 动效：尊重 `prefers-reduced-motion`。Canvas 尘埃在后台标签页自动暂停，DPR 最高按 2 倍渲染。
- 门禁、抽签、隐藏款、便签、照片查看器均带键盘与屏幕阅读器状态。

## 自查清单

- 暗号错误：输入框轻晃并显示提示；正确后帷幕上移。
- 抽签：首次点击翻面；再次点击会先回到背面再抽下一支，签文在一轮内不重复。
- 隐藏款：第 3 支签后出现金边与礼物券，只在本次页面生命周期内触发一次。
- 便签：每轮 12 条不重复，抽完自动重洗，计数从 `001` 开始。
- 触控：主要按钮不小于 44 × 44 px；横向模块使用原生 scroll-snap。
- 照片：默认显示 6 张，展开/收起正常；查看器可切换 15 张，大图加载完成后淡入。
