<template>
  <view class="ln-sec">
    <view class="ln-sec-head">
      <text class="ln-sec-index">02</text>
      <text class="ln-sec-title">常用工具</text>
    </view>
    <view class="ln-tools">
      <view class="ln-tool" v-for="tool in tools" :key="tool.label" @click="open(tool)">
        <u-icon :name="tool.icon" size="46" color="#1b2430"></u-icon>
        <text class="ln-tool-label">{{ tool.label }}</text>
      </view>
    </view>

    <u-popup v-model="sharingShow" mode="bottom" border-radius="14">
      <view style="margin: 10px; text-align: center;"> 请邀请用户扫描二维码或者将地址复制转发给其他用户 </view>
      <view class="qrcode">
        <uqrcode ref="uqrcode" canvas-id="qrcode" :value="sharingLink" :options="{ margin: 10 }">
        </uqrcode>
      </view>
      <view class="copy-text" @click="getDetail(sharingLink)">
        {{ sharingLink }}
      </view>
      <view class="confrim-btn">
        <u-button @click="sharingShow = false;">关闭</u-button>
      </view>
    </u-popup>
  </view>
</template>

<script>
import { distribution } from "@/api/goods";
import configs from "@/config/config";
import storage from "@/utils/storage";

// 每个工具:名称、线条图标、去向（页面路径；"distribution" 是分销入口，要先查分销资格）
const TOOLS = [
  { label: "地址管理", icon: "map", url: "/pages/mine/address/addressManage" },
  { label: "我的足迹", icon: "clock", url: "/pages/mine/myTracks" },
  { label: "我的评价", icon: "edit-pen", url: "/pages/order/evaluate/myEvaluate" },
  { label: "我的关注", icon: "heart", url: "/pages/mine/myCollect" },
  { label: "我的积分", icon: "integral", url: "/pages/mine/point/myPoint" },
  { label: "我的分销", icon: "share", action: "distribution" },
  { label: "我的投诉", icon: "error", url: "/pages/order/complain/complainList" },
  { label: "优惠券", icon: "coupon", url: "/pages/cart/coupon/myCoupon" },
  { label: "每日签到", icon: "calendar", url: "/pages/mine/signIn" },
  { label: "领券中心", icon: "gift", url: "/pages/cart/coupon/couponCenter" },
  { label: "砍价记录", icon: "cut", url: "/pages/promotion/bargain/log" },
  { label: "意见反馈", icon: "chat", url: "/pages/mine/set/feedBack" },
  { label: "关于", icon: "info-circle", url: "/pages/mine/set/editionIntro" },
  { label: "店铺入驻", icon: "account", url: "/pages/passport/entry/seller/index" },
  { label: "设置", icon: "setting", url: "/pages/mine/set/setUp" },
];

// 不用登录就能打开的页面
const OPEN_WITHOUT_LOGIN = ["/pages/mine/set/setUp", "/pages/mine/set/editionIntro", "/pages/mine/set/feedBack"];

export default {
  data() {
    return {
      configs,
      storage,
      tools: TOOLS,
      repayingShow: false, //分销清退弹框
      sharingShow: false,
      sharingLink: "",
    };
  },

  methods: {
    open(tool) {
      if (tool.action === "distribution") {
        this.distribution();
        return;
      }
      if (OPEN_WITHOUT_LOGIN.includes(tool.url) || this.$options.filters.tipsToLogin("normal")) {
        this.navigateTo(tool.url);
      }
    },

    navigateTo(url) {
      uni.navigateTo({
        url,
      });
    },

    inviter() {
      if (storage.getUserInfo().id) {
        this.sharingLink = this.configs.shareLink + "?inviter=" + this.storage.getUserInfo().id;
        this.sharingShow = true;
      } else {
        uni.showToast({
          title: "请先登录",
          duration: 2000,
          icon: "none",
        });
      }
    },

    distribution() {
      distribution().then((res) => {
        if (res.data.result) {
          let type = res.data.result.distributionStatus;
          if (type == "PASS") {
            uni.navigateTo({
              url: "/pages/mine/distribution/home",
            });
          } else if (type == "REFUSE") {
            uni.navigateTo({
              url: "/pages/mine/distribution/auth",
            });
          } else if (type == "RETREAT") {
            uni.showToast({
              title: "您的分销资格已被清退。请联系管理员！",
              duration: 2000,
              icon: "none",
            });
          } else {
            uni.showToast({
              title: "您的信息正在审核",
              duration: 2000,
              icon: "none",
            });
          }
        } else if (!res.data.success && res.data.code == 22000) {
          uni.showToast({
            title: "分销功能暂未开启",
            duration: 2000,
            icon: "none",
          });
        } else {
          // 没有资格申请 先去实名认证
          uni.navigateTo({
            url: "/pages/mine/distribution/auth",
          });
        }
      });
    },
  },
};
</script>

<style lang="scss" scoped>
@import "@/pages/product/product/theme.scss";

.ln-sec {
  border-top: 2rpx solid $ln-line;
}
.ln-sec-head {
  display: flex;
  align-items: baseline;
  height: 88rpx;
  padding: 0 $ln-pad;
}
.ln-sec-index {
  width: 60rpx;
  font-size: 22rpx;
  letter-spacing: 2rpx;
  color: $ln-faint;
}
.ln-sec-title {
  font-size: 30rpx;
  font-weight: 600;
  color: $ln-ink;
}

.ln-tools {
  display: flex;
  flex-wrap: wrap;
  padding: 8rpx 16rpx 24rpx;
}
.ln-tool {
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 25%;
  padding: 28rpx 8rpx;
}
.ln-tool-label {
  margin-top: 10rpx;
  font-size: 24rpx;
  color: $ln-ink;
}

.copy-text {
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 10px;
  line-break: anywhere;
}
.qrcode {
  margin: 0 auto;
  width: 200px;
}
</style>
