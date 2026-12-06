<template>
  <!-- 细线风格的一节：标题行 + 横向滑动的商品条 -->
  <view class="ln-sec">
    <view class="ln-sec-head">
      <text class="ln-sec-title">{{ title }}</text>
      <text class="ln-sec-index" v-if="index">{{ index }}</text>
    </view>
    <scroll-view class="ln-strip" scroll-x :show-scrollbar="false">
      <view class="ln-strip-inner">
        <view class="ln-card" v-for="(item, i) in list" :key="i" @click="open(item)">
          <u-image class="ln-card-img" :src="item.thumbnail" width="200rpx" height="200rpx" mode="aspectFit" :fade="false">
            <u-loading slot="loading"></u-loading>
          </u-image>
          <view class="ln-card-name">{{ item.goodsName }}</view>
          <view class="ln-card-price" v-if="item.price != undefined">
            <text class="ln-card-sign">¥</text><text class="ln-card-int">{{ $options.filters.goodsFormatPrice(item.price)[0] }}</text><text class="ln-card-dec">.{{ $options.filters.goodsFormatPrice(item.price)[1] }}</text>
          </view>
        </view>
      </view>
    </scroll-view>
  </view>
</template>

<script>
// 详情页专用的横向商品条，取代原来看起来很“电商”的宫格
export default {
  props: {
    title: String,
    index: { type: String, default: "" }, // 可选的小节序号，显示在标题行右端
    list: { type: [Array, String], default: () => [] },
  },
  methods: {
    open(item) {
      uni.navigateTo({
        url: `/pages/product/goods?id=${item.id}&goodsId=${item.goodsId}`,
      });
    },
  },
};
</script>

<style lang="scss" scoped>
@import "../theme.scss";
.ln-sec {
  padding-top: 24rpx;
  border-top: 2rpx solid $ln-line;
}
.ln-sec-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  height: 72rpx;
  padding: 0 $ln-pad;
}
.ln-sec-title {
  font-size: 28rpx;
  font-weight: 600;
  color: $ln-ink;
  letter-spacing: 1rpx;
}
.ln-sec-index {
  font-size: 22rpx;
  color: $ln-faint;
  letter-spacing: 2rpx;
}

.ln-strip {
  width: 100%;
  white-space: nowrap;
}
.ln-strip-inner {
  display: inline-flex;
  padding: 8rpx $ln-pad 32rpx;
}
.ln-card {
  flex: none;
  width: 200rpx;
  margin-right: 28rpx;
}
.ln-card-img {
  width: 200rpx;
  height: 200rpx;
  border-radius: $ln-radius;
  overflow: hidden;
}
.ln-card-name {
  margin-top: 12rpx;
  height: 64rpx;
  font-size: 22rpx;
  line-height: 32rpx;
  color: $ln-ink;
  white-space: normal;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.ln-card-price {
  margin-top: 6rpx;
  color: $ln-ink;
  line-height: 1;
}
.ln-card-sign,
.ln-card-dec {
  font-size: 20rpx;
}
.ln-card-int {
  font-size: 28rpx;
  font-weight: 600;
}
</style>
