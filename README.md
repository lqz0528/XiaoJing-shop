# 办公宝 · 企业办公用品商城（XiaoJing Shop）

基于开源商城 [lilishop](https://gitee.com/beijing_hongye_huicheng/lilishop)（AGPL-3.0）二次开发的 B2B 办公用品采购商城，包含 Java 后端、手机端 H5、桌面端网页和本地联调脚本。

| 手机端 H5 | 桌面端 PC |
| --- | --- |
| ![H5 首页](docs/images/h5-home.png) | ![PC 首页](docs/images/pc-home.png) |

## 目录结构

| 目录 | 说明 |
| --- | --- |
| `lilishop/` | Spring Boot 3 后端。`buyer-api`（买家端，:8888）、`manager-api`（管理端，:8887）、`framework`（公共模块）、`im-api`（客服） |
| `lilishop-uniapp/` | uni-app 手机端源码，可打包小程序或 H5 |
| `bangongbao-mp-build/` | 手机端 H5 构建工作区，`npm run build:h5` 后产物在 `dist/build/h5` |
| `pc-web/` | 桌面端前台，Vue 3 全局构建 + 手写样式，不需要打包，直接静态托管 |
| `scripts/` | 本地启停、PC 预览服务、易支付 mock、商品图生成等脚本 |
| `lilishop/DB/` | 数据库说明与版本升级 SQL |
| `docs/images/` | 项目截图 |

## 功能概览

- 办公设备与耗材的分类导航、搜索、商品详情、购物车、下单
- 企业采购服务展示：正品行货、极速发货、企业开票、售后无忧
- 易支付（epay）收银台与异步通知，自带本地 mock 网关用于联调
- 管理后台沿用 lilishop manager
- 手机端与桌面端两套独立前台，共用同一套买家端接口

## 端口约定

| 服务 | 端口 |
| --- | --- |
| buyer-api 买家端 | 8888 |
| manager-api 管理端 | 8887 |
| MySQL | 3306 |
| Redis | 6379 |
| H5 预览 | 8100 |
| PC 预览 | 8200 |
| 易支付 mock | 9099 |

## 本地运行

### 1. 环境

JDK 21、Maven、MySQL 8、Redis、Node.js（16/18）、Python 3。

### 2. 初始化数据库

先按 `lilishop/DB/README.md` 的说明获取与版本一致的初始化 SQL，再按需执行 `lilishop/DB/升级sql/` 下的升级脚本。

然后修改 `lilishop/config/application.yml`：

- `spring.datasource`：数据库地址、账号、密码
- `spring.data.redis`：Redis 地址与密码
- `lili.local-file.path`：上传文件目录（默认 `data/uploads`）
- `logging.file.path`：日志目录

### 3. 启动后端

```bash
cd lilishop
mvn -DskipTests package
bash ../scripts/stack-ctl.sh start all   # 启动 MySQL、manager-api、buyer-api
bash ../scripts/stack-ctl.sh status
```

也可以只启动某个服务：`bash scripts/stack-ctl.sh start buyer-api`。

### 4. 手机端 H5

```bash
cd bangongbao-mp-build
npm install
npm run build:h5
python3 -m http.server 8100 --directory dist/build/h5
```

访问 `http://127.0.0.1:8100/#/pages/tabbar/home/index`。

### 5. 桌面端 PC

```bash
python3 scripts/serve-pc-web.py 8200
```

访问 `http://127.0.0.1:8200/`。该脚本会把 `/buyer`、`/files`、`/upload`、`/im` 同源转发到 buyer-api，否则图片与接口会跨域。

### 6. 支付联调

```bash
python3 scripts/mock-epay-gateway.py   # 监听 9099
```

## 说明

- 后端基于 lilishop（AGPL-3.0），保留其 `LICENSE`。二次开发部分同样遵循 AGPL-3.0。
- 仓库中的配置沿用上游演示值（如 `jasypt.encryptor.password`、腾讯位置服务 `lbs` key）。正式部署前请替换为自己的密钥，不要把生产密钥提交到仓库。
- 仓库不包含 `node_modules`、`target`、`dist`、运行日志、数据库备份等依赖或本地数据，克隆后按上面的步骤构建即可。
- 商品数据、图片、订单都保存在本地 MySQL 与 `lilishop/data/uploads` 中；`data/uploads` 已随仓库提交，便于直接看到商品图。
