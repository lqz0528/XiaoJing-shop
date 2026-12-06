/**
 * base    : 基础业务API
 * buyer   : 买家API
 *
 * 本地 lilishop 已无独立 common-api：滑块/地区/短信/上传都在 buyer-api 的 /buyer/common/*。
 * 微信开发者工具请勾选「不校验合法域名、web-view、TLS」后使用下面的 http 地址。
 * 真机预览必须配可访问的 HTTPS 合法域名；同一 Wi-Fi 下可先试局域网 http://10.212.41.216:8888。
 */
// 线上部署：留空表示同源，页面和接口由同一个 nginx 端口提供（/buyer 反代到 buyer-api）。
// 本地开发要改回 "http://127.0.0.1:8888"。
const LOCAL_BUYER = "";
// const LOCAL_BUYER = "http://10.212.41.216:8888"; // 局域网（真机/其他电脑）

// 开发环境
const dev = {
  im: "https://im-api.pickmall.cn",
  common: LOCAL_BUYER + "/buyer",
  buyer: LOCAL_BUYER,
};
// 生产环境（小程序 / App 条件编译走这里，本地联调必须一并改掉，否则仍会打到 pickmall.cn）
const prod = {
  im: "https://im-api.pickmall.cn",
  common: LOCAL_BUYER + "/buyer",
  buyer: LOCAL_BUYER,
};

//默认生产环境
let api = dev;
//如果是开发环境
if (process.env.NODE_ENV == "development") {
  api = dev;
} else {
  api = prod;
}
//微信小程序，app的打包方式建议为生产环境，所以这块直接条件编译赋值
// #ifdef MP-WEIXIN || APP-PLUS
api = prod;
// #endif

api.buyer += "/buyer";
api.im += "/im";
// buyer-api 的公共接口前缀已是 /buyer；call site 会再拼 /common/...
// 因此这里不再追加 /common（旧版独立 common-api 才需要）。
// 注意：同源部署时 common 就是 "/buyer"，不能按 ":8888" 判断，否则会拼成 /buyer/common/common/*。
export default {
  ...api,
};
