<template>
  <view class="category-wrap">
    <u-navbar class="navbar" :is-back="false">
      <view class="nav-title">分类</view>
      <!-- #ifdef H5 -->
      <u-search class="nav-search" @click.native="search" placeholder="搜索商品" :show-action="false"
        shape="square" bg-color="#ffffff" border-color="#e3e6ea" search-icon-color="#76808f" placeholder-color="#b6bcc6"></u-search>
      <!-- #endif -->
      <!-- #ifndef H5 -->
      <u-search class="nav-search" disabled @click.native="search" placeholder="搜索商品" :show-action="false"
        shape="square" bg-color="#ffffff" border-color="#e3e6ea" search-icon-color="#76808f" placeholder-color="#b6bcc6"></u-search>
      <!-- #endif -->
    </u-navbar>

    <view class="content" :style="contentStyle">
      <!-- 左：一级分类 -->
      <scroll-view scroll-y class="left-aside">
        <view v-for="item in tabList" :key="item.id" class="ln-tab" :class="{ 'is-on': item.id === currentId }" @click="tabtap(item)">
          <text>{{ item.name }}</text>
        </view>
      </scroll-view>

      <!-- 右：当前一级分类下的每一节（二级分类）连同它的商品 -->
      <scroll-view scroll-y class="right-aside" :scroll-top="scrollTop">
        <view class="ln-body">
          <view class="ln-head">
            <text class="ln-head-name">{{ current.name }}</text>
            <text class="ln-head-count" v-if="goods.length">{{ goods.length }} 件</text>
          </view>

          <view class="ln-sec" v-for="(sec, i) in visibleSections" :key="sec.id">
            <view class="ln-sec-head">
              <text class="ln-sec-index">{{ indexText(i) }}</text>
              <text class="ln-sec-title">{{ sec.name }}</text>
              <text class="ln-sec-count">{{ sec.goods.length }} 件</text>
            </view>
            <view class="ln-grid">
              <view class="ln-cell" v-for="item in sec.goods" :key="item.id" @click="open(item)">
                <view class="ln-tile">
                  <u-image :src="item.small || item.thumbnail" width="166rpx" height="166rpx" mode="aspectFit" :fade="false">
                    <u-loading slot="loading"></u-loading>
                  </u-image>
                </view>
                <view class="ln-name">{{ item.goodsName }}</view>
                <view class="ln-price">
                  <text class="ln-sign">¥</text><text>{{ $options.filters.goodsFormatPrice(item.price)[0] }}</text><text class="ln-dec">.{{ $options.filters.goodsFormatPrice(item.price)[1] }}</text>
                </view>
              </view>
            </view>
          </view>

          <view class="ln-tip" v-if="loading" @click="retry">正在载入</view>
          <view class="ln-tip" v-else-if="failed" @click="retry">没有载出来，点这里重试</view>
          <view class="ln-tip" v-else-if="!goods.length">暂无商品</view>
          <view class="ln-end"></view>
        </view>
      </scroll-view>
    </view>
  </view>
</template>

<script>
import { getCategoryList, getGoodsList } from "@/api/goods.js";

// 搜索接口的 pageSize 上限是 100（超出会被悄悄压到 100）；一件商品只属于一个一级分类，最多 43 件，一页足够
const PAGE_SIZE = 100;

export default {
  data() {
    return {
      tabList: [], //一级分类
      currentId: "",
      scrollTop: 0,
      goodsCache: {}, //一级分类 id -> 该分类下已取到的商品
      state: "loading", // loading | ready | failed
      stateOf: "", // state 说的是哪一次请求（一级分类 id，或整棵分类树）
    };
  },
  computed: {
    current() {
      return this.tabList.find((item) => item.id === this.currentId) || {};
    },
    goods() {
      return this.goodsCache[this.currentId] || [];
    },
    loading() {
      return this.state === "loading" && (this.stateOf === this.currentId || !this.tabList.length);
    },
    failed() {
      return this.state === "failed" && (this.stateOf === this.currentId || !this.tabList.length);
    },
    // 每一节是一个二级分类加上落在它下面的商品。后端只给一级分类排序，二级分类这里自己按排序值排。
    // 还没有商品的一级分类只留节标题，取到商品后节里才有内容。
    sections() {
      const groups = this.current.children && this.current.children.length
        ? this.current.children.slice().sort((a, b) => a.sortOrder - b.sortOrder)
        : [{ id: this.current.id, name: this.current.name, sortOrder: 0 }];
      return groups.map((group) => {
        const goods = this.goods.filter((item) => String(item.categoryPath || "").split(",").pop() === group.id);
        return Object.assign({}, group, { goods });
      });
    },
    visibleSections() {
      return this.sections.filter((sec) => sec.goods.length);
    },
    // 内容区的高度要正好填满导航栏和标签栏之间：H5 用样式里的 calc(100vh - 94px)。
    // 小程序的标签栏是原生的、不占 100vh，导航栏多出状态栏的高度，而 --status-bar-height 在小程序里
    // 是写死的 25px，和真机对不上（短了左栏底线悬空，长了最后一行被标签栏盖住），所以按实际高度算
    contentStyle() {
      // #ifdef MP-WEIXIN
      const statusBarHeight = uni.getSystemInfoSync().statusBarHeight;
      return { height: `calc(100vh - ${statusBarHeight + 44}px)` };
      // #endif
    },
  },
  onLoad() {
    this.loadData();
    // #ifdef MP-WEIXIN
    // 小程序默认分享
    uni.showShareMenu({ withShareTicket: true });
    // #endif
  },
  methods: {
    indexText(i) {
      // 01、02 …
      return (i < 9 ? "0" : "") + (i + 1);
    },

    search() {
      uni.navigateTo({
        url: "/pages/navigation/search/searchPage",
      });
    },

    async loadData() {
      this.state = "loading";
      this.stateOf = "";
      try {
        const list = await getCategoryList(0);
        if (!list.data.success || !(list.data.result || []).length) {
          throw new Error(list.data.message || "no categories");
        }
        this.tabList = list.data.result;
        this.currentId = this.tabList[0].id;
        this.loadGoods(this.currentId);
      } catch (e) {
        this.state = "failed";
        this.stateOf = "";
      }
    },

    /**
     * 取某个一级分类下的全部商品（取过一次就留着，切回来不用再取），按货号从小到大排
     */
    async loadGoods(id) {
      if (this.goodsCache[id]) return;
      this.state = "loading";
      this.stateOf = id;
      try {
        const res = await getGoodsList({ categoryId: id, pageNumber: 1, pageSize: PAGE_SIZE });
        if (!res.data.success) {
          throw new Error(res.data.message || "search failed");
        }
        const records = (res.data.result && res.data.result.records) || [];
        records.sort((a, b) => (a.goodsId < b.goodsId ? -1 : a.goodsId > b.goodsId ? 1 : 0));
        this.$set(this.goodsCache, id, records);
        if (this.stateOf === id) this.state = "ready";
      } catch (e) {
        if (this.stateOf === id) this.state = "failed";
      }
    },

    /**
     * 一级分类点击
     */
    tabtap(item) {
      if (item.id === this.currentId) return;
      this.currentId = item.id;
      // 回到顶部：scroll-top 的值要变一下才会生效
      this.scrollTop = 1;
      this.$nextTick(() => {
        this.scrollTop = 0;
      });
      this.loadGoods(item.id);
    },

    retry() {
      if (!this.tabList.length) {
        this.loadData();
      } else {
        this.loadGoods(this.currentId);
      }
    },

    open(item) {
      uni.navigateTo({
        url: `/pages/product/goods?id=${item.id}&goodsId=${item.goodsId}`,
      });
    },
  },
};
</script>

<style lang="scss" scoped>
@import "@/pages/product/product/theme.scss";

page {
  height: 100%;
  background-color: #fff;
}
/* 解决小程序和app滚动条的问题 */
/* #ifdef MP-WEIXIN || APP-PLUS */
::-webkit-scrollbar {
  display: none;
}
/* #endif */
/* 解决H5 的问题 */
/* #ifdef H5 */
uni-scroll-view .uni-scroll-view::-webkit-scrollbar {
  /* 隐藏滚动条，但依旧具备可以滚动的功能 */
  display: none;
}
/* #endif */

.navbar {
  border-bottom: 2rpx solid $ln-line;
}
.nav-title {
  width: 128rpx;
  padding-left: 16rpx;
  font-size: 34rpx;
  font-weight: 600;
  color: $ln-ink;
}
.nav-search {
  flex: 1;
  padding-left: 12rpx !important;
  padding-right: 24rpx !important;
}

.category-wrap {
  height: 100%;
}
.content {
  display: flex;
  height: calc(100vh - 94px);
  color: $ln-ink;
}

/* 左栏：一级分类 */
.left-aside {
  flex-shrink: 0;
  box-sizing: border-box;
  width: 176rpx;
  height: 100%;
  border-right: 2rpx solid $ln-line;
}
.ln-tab {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 96rpx;
  font-size: 26rpx;
  color: $ln-mute;
}
.ln-tab.is-on {
  color: $ln-ink;
  font-weight: 600;

  &::before {
    content: "";
    position: absolute;
    left: 0;
    top: 30rpx;
    bottom: 30rpx;
    width: 6rpx;
    background: $ln-ink;
    border-radius: 0 6rpx 6rpx 0;
  }
}

/* 右栏：左栏 176 + 左右留白 52 = 228，剩 522rpx 放三格，格间 12rpx，每格 166rpx */
.right-aside {
  flex: 1;
  min-width: 0;
  height: 100%;
}
.ln-body {
  padding: 0 24rpx 40rpx 28rpx;
}
.ln-head {
  display: flex;
  align-items: baseline;
  padding: 32rpx 0 20rpx;
}
.ln-head-name {
  font-size: 38rpx;
  font-weight: 600;
  letter-spacing: 2rpx;
  color: $ln-ink;
}
.ln-head-count {
  margin-left: 16rpx;
  font-size: 24rpx;
  color: $ln-faint;
}

.ln-sec {
  padding-top: 24rpx;
  border-top: 2rpx solid $ln-line;
}
.ln-sec-head {
  display: flex;
  align-items: baseline;
  height: 48rpx;
}
.ln-sec-index {
  width: 60rpx;
  font-size: 22rpx;
  letter-spacing: 2rpx;
  color: $ln-faint;
}
.ln-sec-title {
  flex: 1;
  font-size: 28rpx;
  font-weight: 600;
  letter-spacing: 1rpx;
  color: $ln-ink;
}
.ln-sec-count {
  font-size: 22rpx;
  color: $ln-faint;
}

.ln-grid {
  display: flex;
  flex-wrap: wrap;
  margin: 16rpx -6rpx 0;
}
.ln-cell {
  box-sizing: border-box;
  width: 33.3333%;
  padding: 0 6rpx 32rpx;
}
.ln-tile {
  width: 166rpx;
  height: 166rpx;
  border-radius: $ln-radius;
  overflow: hidden;
}
.ln-name {
  display: -webkit-box;
  margin-top: 10rpx;
  height: 60rpx;
  font-size: 22rpx;
  line-height: 30rpx;
  color: $ln-ink;
  white-space: normal;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.ln-price {
  margin-top: 4rpx;
  font-size: 22rpx;
  line-height: 1;
  color: $ln-mute;
}
.ln-sign {
  margin-right: 2rpx;
  font-size: 18rpx;
}
.ln-dec {
  font-size: 18rpx;
}

.ln-tip {
  padding: 64rpx 0;
  text-align: center;
  font-size: 24rpx;
  color: $ln-mute;
}
.ln-end {
  height: 24rpx;
}
</style>
