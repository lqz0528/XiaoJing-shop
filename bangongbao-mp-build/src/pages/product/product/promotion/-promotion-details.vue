<template>
  <view class="wrapper" v-if="res">
    <view v-for="(prom, index) in Object.keys(res)" :key="index">
      <view>
        <view v-if="prom.split('-')[0] == 'FULL_DISCOUNT'">
          <div class="res_prom_item" v-if="res[prom].fullMinus">
            <text class="ln-tag">满减</text>
            <!-- TODO 后续将优化为可点击的商品以及优惠券显示明细 -->
            <span class="pro-text"
              >满{{ res[prom].fullMoney }}元 立减现金
              <span class="price">{{ res[prom].fullMinus }}元</span>
              <span v-if="res[prom].couponFlag"> 赠送<span>优惠券</span></span>
              <span v-if="res[prom].pointFlag"> 赠送{{ res[prom].point }}积分</span>
              <span v-if="res[prom].giftFlag"> 赠送商品</span>
              <span v-if="res[prom].freeFreightFlag">赠送包邮服务</span>
            </span>
          </div>
          <div class="res_prom_item" v-if="res[prom].fullRate && res[prom].fullRateFlag">
            <text class="ln-tag">打折</text>
            <span class="pro-text"
              >满{{ res[prom].fullMoney }}元，立享<span class="price"
                >{{ res[prom].fullRate }}折</span
              >优惠</span
            >
          </div>
        </view>

        <view v-if="prom.split('-')[0] == 'PINTUAN'">
          <div class="res_prom_item" v-if="res[prom].requiredNum">
            <text class="ln-tag">拼团</text>
            <span class="pro-text"
              >{{ res[prom].requiredNum }}人拼团 限购<span class="price"
                >{{ res[prom].limitNum }}件</span
              ></span
            >
          </div>
        </view>

        <view v-if="prom.split('-')[0] == 'SECKILL'">
          <div class="res_prom_item">
            <text class="ln-tag">限时抢购</text>
            <span class="pro-text">限时抢购</span>
          </div>
        </view>

        <view v-if="prom.split('-')[0] == 'POINTS_GOODS'">
          <div class="res_prom_item">
            <text class="ln-tag">积分活动</text>
            <span class="pro-text">当前商品参与积分活动。<span @click="handClickToJoinPromotion(prom)" class="href">点击此处参与活动</span></span>
          </div>
        </view>

         <view v-if="prom.split('-')[0] == 'KANJIA'">
          <div class="res_prom_item">
            <text class="ln-tag">砍价活动</text>
            <span class="pro-text">当前商品参与砍价活动。<span @click="handClickToJoinPromotion(prom)" class="href">点击此处参与活动</span></span>
          </div>
        </view>
      </view>
    </view>
    <view v-if="!res">暂无促销活动</view>
  </view>
</template>
<script>
export default {
  data() {
    return {};
  },
  watch: {
    res: {
      handler() {
        if (this.res && this.res.length != 0) {
          Object.keys(this.res).forEach((item) => {
            if (item != "COUPON") {
              let key = item.split("-")[0];
              this.res[item]._key = key;
            }
          });
        }
      },

      immediate: true,
    },
  },

  props: {
    // 父组件传递回来的数据
    res: {
      type: null,
      default: "",
    },
  },
  mounted() {},
  methods: {
    // 跳转到参与商品活动的详情列表中
    handClickToJoinPromotion(val){
    
      const promotion = {
        "POINTS_GOODS": `/pages/promotion/point/detail?id=${this.res[val].id}`,
        "KANJIA": `/pages/promotion/bargain/detail?id=${this.res[val].id}`,
      }

      uni.navigateTo({
        url:promotion[val.split('-')[0]]
      })

    }
  },
};
</script>
<style lang="scss" scoped>
@import "../theme.scss";
.ln-tag {
  flex: none;
  margin-right: 16rpx;
  padding: 2rpx 8rpx;
  border: 2rpx solid $ln-line;
  border-radius: 4rpx;
  font-size: 20rpx;
  line-height: 30rpx;
  color: $ln-mute;
}
.pro-text {
  font-size: 26rpx;
  font-weight: 400;
  text-align: left;
  color: $ln-ink;
  margin-left: 0;
  > span {
    margin-right: 15rpx;
  }
}

.wrapper {
  display: block;
}

.res_prom_item {
  display: flex;
  align-items: flex-start;
  margin: 4rpx 0 28rpx;
}

.price_image {
  display: block;
}
.href{
  color: $ln-ink;
  text-decoration: underline;
}
</style>
