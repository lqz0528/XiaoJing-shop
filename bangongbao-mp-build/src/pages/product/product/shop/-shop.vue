<template>
  <view v-if="storeDetail">
    <!-- 店铺：一行带过去，点整行进店 -->
    <view class="ln-sec">
      <view class="ln-store" @click="tostorePage(goodsDetail)">
        <view class="ln-store-text">
          <view class="ln-store-name">
            {{ storeDetail.storeName }}
            <text v-if="storeDetail.selfOperated == 1" class="ln-tag">自营</text>
          </view>
          <view class="ln-store-meta">{{ storeDetail.collectionNum || 0 }} 人关注 · {{ storeDetail.goodsNum || 0 }} 件商品</view>
        </view>
        <view class="ln-store-btn">
          进店
          <u-icon name="arrow-right" size="20" color="#1b2430"></u-icon>
        </view>
      </view>
    </view>
    <!-- 店铺没有设置推荐商品时，这一节整节不显示 -->
    <goods-strip v-if="res && res.length" title="店内其他商品" index="02" :list="res" />
  </view>
</template>

<script>
import goodsStrip from "../goods/-goods-strip";
export default {
  components: { goodsStrip },
  props: ["res", "goodsDetail", "storeDetail"],
  methods: {
    tostorePage(val) {
      uni.navigateTo({
        url: "../product/shopPage?id=" + val.storeId,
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
.ln-store {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 120rpx;
  padding: 12rpx $ln-pad 24rpx;
}
.ln-store-text {
  min-width: 0;
}
.ln-store-name {
  display: flex;
  align-items: center;
  font-size: 28rpx;
  font-weight: 600;
  color: $ln-ink;
}
.ln-tag {
  margin-left: 12rpx;
  padding: 2rpx 10rpx;
  border: 2rpx solid $ln-line;
  border-radius: $ln-radius;
  font-size: 20rpx;
  font-weight: 400;
  color: $ln-mute;
}
.ln-store-meta {
  margin-top: 8rpx;
  font-size: 22rpx;
  color: $ln-faint;
}
.ln-store-btn {
  flex: none;
  display: flex;
  align-items: center;
  margin-left: 24rpx;
  padding: 0 20rpx;
  height: 52rpx;
  border: 2rpx solid $ln-ink;
  border-radius: $ln-radius;
  font-size: 24rpx;
  color: $ln-ink;
}
</style>
