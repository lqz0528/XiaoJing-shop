<template>
  <view class="ln-page">
    <!-- 状态栏留白：H5 高度为 0；小程序是自定义导航，要留出「状态栏 + 导航栏」，免得和右上角的胶囊重叠 -->
    <view class="status_bar" :style="statusBarStyle"></view>

    <!-- 个人信息 -->
    <view class="ln-head" @click="userDetail">
      <view class="ln-avatar">
        <image :src="userInfo.face || userImage" mode="aspectFill"></image>
      </view>
      <view class="ln-who">
        <view class="ln-name">{{ userInfo.id ? userInfo.nickName : '登录/注册' }}</view>
        <view class="ln-sub">{{ userInfo.id ? '查看个人资料' : '登录后查看订单与资产' }}</view>
      </view>
      <u-icon name="arrow-right" size="24" color="#b6bcc6"></u-icon>
    </view>

    <!-- 预存款，优惠券，足迹 -->
    <view class="ln-stats">
      <view class="ln-stat" @click="navigateTo('/pages/mine/deposit/operation')">
        <text class="ln-stat-label">预存款</text>
        <text class="ln-stat-value">{{ walletNum | unitPrice }}</text>
      </view>
      <view class="ln-stat" @click="navigateTo('/pages/cart/coupon/myCoupon')">
        <text class="ln-stat-label">优惠券</text>
        <text class="ln-stat-value">{{ couponNum || 0 }}</text>
      </view>
      <view class="ln-stat" @click="navigateTo('/pages/mine/myTracks')">
        <text class="ln-stat-label">足迹</text>
        <text class="ln-stat-value">{{ footNum || 0 }}</text>
      </view>
    </view>

    <!-- 我的订单 -->
    <view class="ln-sec">
      <view class="ln-sec-head">
        <text class="ln-sec-index">01</text>
        <text class="ln-sec-title">我的订单</text>
        <view class="ln-more" @click="navigateTo('/pages/order/myOrder?status=0')">
          <text class="ln-more-text">全部订单</text>
          <u-icon name="arrow-right" size="20" color="#b6bcc6"></u-icon>
        </view>
      </view>
      <view class="ln-orders">
        <view class="ln-order" v-for="entry in orders" :key="entry.label" @click="navigateTo(entry.url)">
          <view class="ln-order-icon">
            <u-icon :name="entry.icon" size="46" color="#1b2430"></u-icon>
          </view>
          <text class="ln-order-label">{{ entry.label }}</text>
        </view>
      </view>
    </view>

    <!-- 常用工具 -->
    <tool />

    <view class="ln-end"></view>
  </view>
</template>
<script>
import tool from "@/pages/tabbar/user/utils/tool.vue";
import { getCouponsNum, getFootprintNum } from "@/api/members.js";
import { getUserWallet } from "@/api/members";

// 未登录时显示的线条头像（scripts/render_ui_art.py 画的）
const GUEST_AVATAR = "/static/line/avatar.svg";

// 订单入口:名称、线条图标、去向
const ORDERS = [
  { label: "待付款", icon: "bag", url: "/pages/order/myOrder?status=1" },
  { label: "待收货", icon: "car", url: "/pages/order/myOrder?status=3" },
  { label: "待评价", icon: "star", url: "/pages/order/evaluate/myEvaluate" },
  { label: "售后", icon: "kefu-ermai", url: "/pages/order/afterSales/afterSales" },
];

export default {
  components: {
    tool,
  },
  data() {
    return {
      userImage: GUEST_AVATAR,
      orders: ORDERS,
      userInfo: {},
      couponNum: "",
      footNum: "",
      walletNum: "",
    };
  },
  onLoad() { },
  onShow() {
    this.userInfo = this.$options.filters.isLogin() || {};
    if (this.$options.filters.isLogin("auth")) {
      this.getUserOrderNum();
    } else {
      this.walletNum = 0;
      this.couponNum = 0;
      this.footNum = 0;
    }
  },
  onPullDownRefresh() {
    this.getUserOrderNum();
    this.userInfo = this.$options.filters.isLogin();
  },
  computed: {
    // 小程序里 --status-bar-height 是写死的 25px，和真机对不上，所以用实际高度：
    // 状态栏 + 44px 导航栏（和 u-navbar 一样高），页面内容从这里往下排
    statusBarStyle() {
      // #ifdef MP-WEIXIN
      return { height: uni.getSystemInfoSync().statusBarHeight + 44 + "px" };
      // #endif
    },
  },
  // #ifndef MP
  onNavigationBarButtonTap(e) {
    const index = e.index;
    if (index === 0) {
      this.navigateTo("/pages/mine/set/setUp");
    }
  },
  // #endif

  methods: {
    /**
     * 统一跳转接口,拦截未登录路由
     * navigator标签现在默认没有转场动画，所以用view
     */
    navigateTo(url) {
      uni.navigateTo({
        url,
      });
    },
    userDetail() {
      this.userInfo.id
        ? this.navigateTo("/pages/mine/set/personMsg")
        : this.$options.filters.navigateToLogin();
    },
    async getUserOrderNum() {
      uni.stopPullDownRefresh();

      Promise.all([
        getCouponsNum(), //优惠券
        getFootprintNum(), //浏览数量
        getUserWallet(), //预存款
      ]).then((res) => {
        this.couponNum = res[0].data.result;
        this.footNum = res[1].data.result;
        this.walletNum = res[2].data.result.memberWallet;
      });
    },
  },
};
</script>

<style lang="scss">
// 页面背景要写在非 scoped 的样式里才会作用到页面根节点
page {
  background: #ffffff;
}
</style>
<style lang="scss" scoped>
@import "@/pages/product/product/theme.scss";

.ln-page {
  min-height: 100%;
  background: #ffffff;
  color: $ln-ink;
}

/* 状态栏留白：H5 没有状态栏（高度 0）；APP 用系统的 --status-bar-height；
   小程序的高度由 statusBarStyle 按真机给出（行内样式优先） */
.status_bar {
  // #ifndef H5
  height: var(--status-bar-height);
  // #endif
}

/* 个人信息 */
.ln-head {
  display: flex;
  align-items: center;
  // 状态栏的高度由上面的 .status_bar 留出，这里不再加
  padding: 24rpx $ln-pad 40rpx;
}
.ln-avatar {
  flex-shrink: 0;
  width: 128rpx;
  height: 128rpx;
  border-radius: 50%;
  border: 2rpx solid $ln-line;
  background: $ln-wash;
  overflow: hidden;

  image {
    display: block;
    width: 100%;
    height: 100%;
  }
}
.ln-who {
  flex: 1;
  min-width: 0;
  margin-left: 24rpx;
}
.ln-name {
  font-size: 38rpx;
  font-weight: 600;
  color: $ln-ink;
}
.ln-sub {
  margin-top: 10rpx;
  font-size: 24rpx;
  color: $ln-mute;
}

/* 预存款，优惠券，足迹 */
.ln-stats {
  display: flex;
  border-top: 2rpx solid $ln-line;
  border-bottom: 2rpx solid $ln-line;
}
.ln-stat {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 28rpx 0;

  & + & {
    border-left: 2rpx solid $ln-line;
  }
}
.ln-stat-label {
  font-size: 24rpx;
  color: $ln-mute;
}
.ln-stat-value {
  margin-top: 8rpx;
  font-size: 34rpx;
  font-weight: 600;
  color: $ln-ink;
}

/* 小节标题，和详情页、分类页同一个样式 */
.ln-sec-head {
  display: flex;
  align-items: baseline;
  height: 100rpx;
  padding: 12rpx $ln-pad 0;
}
.ln-sec-index {
  width: 60rpx;
  font-size: 22rpx;
  letter-spacing: 2rpx;
  color: $ln-faint;
}
.ln-sec-title {
  flex: 1;
  font-size: 30rpx;
  font-weight: 600;
  color: $ln-ink;
}
.ln-more {
  display: flex;
  align-items: center;
}
.ln-more-text {
  margin-right: 6rpx;
  font-size: 24rpx;
  color: $ln-mute;
}

/* 订单入口 */
.ln-orders {
  display: flex;
  padding: 8rpx 16rpx 40rpx;
}
.ln-order {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.ln-order-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 96rpx;
  height: 96rpx;
  border: 2rpx solid $ln-line;
  border-radius: 50%;
  background: #ffffff;
}
.ln-order-label {
  margin-top: 12rpx;
  font-size: 24rpx;
  color: $ln-ink;
}

.ln-end {
  height: 40rpx;
}
</style>
