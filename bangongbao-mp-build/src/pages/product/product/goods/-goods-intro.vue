<template>
  <view class="ln-sec">
    <view class="ln-sec-head">
      <text class="ln-sec-title">商品信息</text>
      <text class="ln-sec-index">{{ index }}</text>
    </view>

    <view class="ln-intro" v-if="res.mobileIntro">
      <u-parse
        class="vhtml"
        :lazy-load="true"
        :use-cache="true"
        :show-with-animation="true"
        :html="res.mobileIntro"
        :tag-style="style"
      ></u-parse>
    </view>

    <view class="ln-table" v-if="goodsParams && goodsParams.length">
      <view class="ln-tr" v-for="(param, index) in goodsParams" :key="index">
        <text class="ln-th">{{ param.paramName }}</text>
        <text class="ln-td">{{ param.paramValue }}</text>
      </view>
    </view>

    <!-- 没有录入介绍和参数时，用接口里现成的事实拼一张信息表，不留空块 -->
    <view class="ln-table" v-else>
      <view class="ln-tr" v-if="res.sn">
        <text class="ln-th">货号</text>
        <text class="ln-td">{{ res.sn }}</text>
      </view>
      <view class="ln-tr" v-if="res.quantity != undefined">
        <text class="ln-th">库存</text>
        <text class="ln-td">{{ res.quantity }} 件</text>
      </view>
      <view class="ln-tr" v-if="res.storeName">
        <text class="ln-th">商家</text>
        <text class="ln-td">{{ res.storeName }}</text>
      </view>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      style: {
        img: "display:block",
      },
    };
  },
  props: {
    res: Object,
    goodsId: String,
    goodsParams: { type: Array, default: () => [] },
    index: { type: String, default: "02" }, // 小节序号，由主页面按实际显示的小节传入
  },
};
</script>

<style lang="scss" scoped>
@import "../theme.scss";
.ln-sec {
  padding: 24rpx 0 40rpx;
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
.ln-intro {
  padding: 8rpx $ln-pad 24rpx;
  overflow: hidden;
  width: 100%;
  box-sizing: border-box;
}
.vhtml ::v-deep img {
  display: block !important;
  width: 100%;
}
// 信息表：只用横线分隔，不画格子
.ln-table {
  padding: 0 $ln-pad;
}
.ln-tr {
  display: flex;
  align-items: flex-start;
  padding: 18rpx 0;
  border-top: 2rpx solid $ln-wash;
  font-size: 24rpx;
  line-height: 36rpx;
}
.ln-th {
  flex: none;
  width: 140rpx;
  color: $ln-faint;
}
.ln-td {
  flex: 1;
  color: $ln-ink;
  word-break: break-all;
}
</style>
