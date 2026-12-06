# 办公宝前端构建说明（微信小程序与 H5）

本目录是从 HBuilderX 版 `lilishop-uniapp` 拷出的 **Vue2 webpack CLI 构建副本**，用于在 Linux 上编译微信小程序和 H5。不要改原来的 `/home/bruceleeu/文档/萧靖/lilishop-uniapp`。

## 产物路径

打开微信开发者工具时导入这个目录：

```
/home/bruceleeu/文档/萧靖/bangongbao-mp-build/dist/build/mp-weixin
```

- 小程序名称：办公宝
- `mp-weixin.appid`：`wx6f10f29075dc1b0b`（沿用源项目里 lilishop 的 AppID，不是游客号）
- `project.config.json` 里 `urlCheck` 已为 `false`，便于本地 `http://127.0.0.1:8888` 接口
- 接口指向本地 buyer-api：`http://127.0.0.1:8888`（`/buyer/goods/goods/search`，不是旧的 `/goods/goods/es`）

## 重新编译

```bash
export PATH="$HOME/.local/node22-backup/bin:$PATH"
cd /home/bruceleeu/文档/萧靖/bangongbao-mp-build
npm run build:mp-weixin
```

脚本里已带 `NODE_OPTIONS=--openssl-legacy-provider`（Node 22 + webpack 4 需要）。

首次或依赖丢失时先装依赖（只用本目录，不要全局安装）：

```bash
export PATH="$HOME/.local/node22-backup/bin:$PATH"
cd /home/bruceleeu/文档/萧靖/bangongbao-mp-build
npm install --no-fund --no-audit
npm run build:mp-weixin
```

请使用 Node **v22.14.0**（`~/.local/node22-backup`），不要用默认的 Node 24。`.npmrc` 只对本项目使用 npmmirror。

开发期监听编译：

```bash
npm run dev:mp-weixin
```

## 本副本里做过的编译修复

1. 从 HBuilderX 工程脚手架出 Vue2 `@dcloudio/*@2.0.2-5030320261023001` + `@vue/cli-service@4.5` + `sass` / `sass-loader@8`，源码拷到 `src/`（保留本地 API 的 `config/api.js`、`api/common.js`、`api/goods.js`）。
2. `vue.config.js`：`transpileDependencies: ['uview-ui']`。
3. **`src/pages/order/invoice/invoiceDetail.vue`**：两处 `/deep/` 改为 `::v-deep`。现代 Dart Sass 不认 `/deep/`，否则报 `SassError: expected selector`。原仓库未改。

编译时还有 Sass `@import` / legacy JS API 的弃用警告，以及 `myPoint.vue` 里 `end` 建议改成 `flex-end` 的 PostCSS 警告，不影响出包，未改业务代码。

## H5 与小程序共用这份源码

`src/` 同时是 H5 和小程序的源码，改了之后两端都要重新出包，否则两边的页面会不一致（2026-11-26 之前小程序包还是 11-16 的，比 H5 少了整套线条极简主题）。

| 端 | 产物 | 谁在用 |
| --- | --- | --- |
| H5 | `dist/build/h5` | `python3 -m http.server 8000`（在这个目录里启动） |
| 微信小程序 | `dist/build/mp-weixin` | 微信开发者工具导入 |

H5 没有现成脚本，出包命令：

```bash
export PATH="$HOME/.local/node22-backup/bin:$PATH"
cd /home/bruceleeu/文档/萧靖/bangongbao-mp-build
NODE_OPTIONS=--openssl-legacy-provider NODE_ENV=production UNI_PLATFORM=h5 \
UNI_OUTPUT_DIR="$PWD/dist/build/h5-new" \
node node_modules/@vue/cli-service/bin/vue-cli-service.js uni-build
```

小程序要出到旁边的目录时同理：`UNI_OUTPUT_DIR="$PWD/dist/build/mp-weixin-new" npm run build:mp-weixin`。

**换包流程**（两端一样）：先把正式目录打包放进 `../backups/` → 编到旁边的 `*-new` 目录 → 检查（见下）→ `rsync -a --delete 新目录/ 正式目录/` → 删掉新目录。H5 不要用改名的方式换：`http.server` 的工作目录在 `h5/` 里面，改名后它还在往外发旧文件。

## 两端的主题是同一套（2026-11-26）

线条极简主题（墨色 `#1b2430`、灰 `#76808f`、细线 `#e3e6ea`）在两端都覆盖：商品详情页和它的弹层、分类、购物车、我的、标签栏。样式写在共用的源码里，只有下面几处是小程序和 H5 表现不一样、用条件编译（`// #ifdef MP-WEIXIN`）单独处理的：

1. **状态栏**。H5 没有；小程序是自定义导航，要在内容上面留出「状态栏 + 44px」。`var(--status-bar-height)` 在小程序里会被编译成写死的 `25px`，和真机对不上，所以我的页和分类页用 `uni.getSystemInfoSync().statusBarHeight` 通过行内样式给高度。
2. **标签栏**。小程序的是原生的，不占 `100vh`；H5 的占 50px。分类页内容区（`category.vue` 的 `contentStyle`）和购物车空状态（`.empty`）的高度因此按平台分开写。
3. **`page {}` 写在 scoped 样式里，在小程序里不生效**（会被加上作用域类，匹配不到页面根节点）。要作用到页面根节点的样式（比如页面背景）另开一个不带 scoped 的 `<style>`，购物车和我的页就是这么写的。
4. **组件标签和组件根节点是两个元素**。H5 上 `<u-navbar class="header">` 的 class 就落在组件根节点上；小程序里 `.header` 落在外层标签上，里面还包着组件自己的根节点。详情页滚动后导航栏的底边线因此写成 `.header ::v-deep .u-navbar`。父组件的 `::v-deep` 样式在小程序里能进到子组件里（uni-app 给组件开了 `addGlobalClass`）。
5. **底部操作栏**。小程序里带 `.mp-iphonex-bottom` 的元素（定义在 `App.vue`）高度是自动的、另加上内边距和底部安全区，详情页把 100rpx 的栏高写在里面的 `.ln-bar` 上。
6. **只在小程序端引入的样式文件**：`pages/tabbar/cart/mp-carui.scss`、`components/m-share/mp-share.scss`。它们来自原仓库的旧主题，改主题时要一起看，否则会把旧样式盖回来。`pages/product/product/mp-goods.scss` 里的 `.showBack` 已经没有元素在用。

模板里的方法调用（`{{ indexText(i) }}`、`$options.filters.xxx()`）在小程序里由 uni-app 预先算好再交给 WXML，可以照常用。

## 出包前后的检查

```bash
export PATH="$HOME/.local/node22-backup/bin:$PATH"
cd /home/bruceleeu/文档/萧靖/bangongbao-mp-build
# 出包前：单独编译改过的文件，几秒钟
NODE_PATH="$PWD/node_modules" node ../scripts/check_vue.js pages/product/goods.vue ...

cd /home/bruceleeu/文档/萧靖
# 出包后：小程序包的页面/组件/图片是否齐全、wxml 是否配平、样式、标签栏、包体积。
# 有 mp-weixin-new 时检查它，并和正式包比页面列表
python3 scripts/check_mp_weixin.py
```

H5 改动前后的对比（旧包起在 8002、新包起在 8001，再启动一个无头 Chrome；截图放在 `~/.cache/xj-shots/`）：

```bash
google-chrome --headless=new --remote-debugging-port=9333 --user-data-dir=/tmp/xj-chrome --no-first-run --hide-scrollbars about:blank &
node scripts/h5_shot.js old category=http://127.0.0.1:8002/#/pages/tabbar/category/category ...
node scripts/h5_shot.js new category=http://127.0.0.1:8001/#/pages/tabbar/category/category ...
python3 scripts/h5_diff_shots.py old new
```

截图必须走这个手机仿真（390px 宽、2 倍）。直接 `google-chrome --screenshot` 会被限制在约 500px 宽的窗口里，页面排出来是错的。

## 微信开发者工具（本机状态）

Linux 版（msojocs wechat-web-devtools-linux）**未安装**。本机只有 Windows 安装包：

`/home/bruceleeu/下载/wechat_devtools_2.02.2609250_win32_x64.exe`

装好开发者工具后：导入 `dist/build/mp-weixin`，勾选「不校验合法域名、web-view、TLS」，并保证本机 `http://127.0.0.1:8888` 的 buyer-api 已启动。若没有 `wx6f10f29075dc1b0b` 的开发权限，在工具里改成自己的 AppID 或测试号即可预览。

## 还没验证的

- **小程序包没有在微信开发者工具或真机上跑过**（本机装不了）。做过的只有：编译通过、`scripts/check_mp_weixin.py` 的静态检查、以及上面「两端的主题」里逐项处理过的差异。打开后请先看这几处：我的页顶部留白、分类页左栏底线是否贴到标签栏、详情页底栏和滚动后导航栏的底边线、分享弹层的图标。
- 接口和商品图都指向 `http://127.0.0.1:8888`，只能在开发者工具里用；真机预览要把 `src/config/api.js` 里的地址改成局域网 IP 后重新出包。
- 页面里的图标是 uView 的字体图标（从 `at.alicdn.com` 下载），需要能联网；标签栏图标是 PNG，不依赖网络。
- 商品图和两张界面插图（空购物车、未登录头像）都是 SVG，微信 `image` 组件支持这种格式。
