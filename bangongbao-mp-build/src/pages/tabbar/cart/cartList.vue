<template>
  <div class="wrapper">
    <u-navbar :is-back="false" title="购物车" :title-color="ink">
      <div slot="right">
        <div class="edit" v-if="hasGoods" @click="isEdit = !isEdit">{{ !isEdit ? '编辑' : '完成'}}</div>
      </div>
    </u-navbar>
    <!-- 空白页-->
    <view v-if="!loading && !hasGoods" class="empty">
      <image class="empty-art" src="/static/line/empty-cart.svg" mode="aspectFit"></image>
      <view class="empty-tips">
        购物车还是空的
        <navigator class="navigator" url="/pages/tabbar/home/index" open-type="switchTab">去逛逛 ›</navigator>
      </view>
    </view>
    <!-- 店铺商品信息 -->
    <div class="content">
      <div class="box box2" :class="{ invalid: isInvalid(item) }" v-for="(item, index) in cartDetail.cartList"
        :key="index">
        <view class="tab">
          <view class="store-line">
            <u-checkbox-group class="store-line-check">
              <!-- #ifndef MP-WEIXIN -->
              <u-checkbox shape="square" :active-color="ink" v-model="item.checked"
                @change="checkboxChangeDP(item)"></u-checkbox>
              <!-- #endif -->
              <!-- 微信小程序这里 v-model出现问题，改用:value -->
              <!-- #ifdef MP-WEIXIN -->
              <u-checkbox shape="square" :active-color="ink" :value="item.checked"
                @change="checkboxChangeDP(item)"></u-checkbox>
              <!-- #endif -->
            </u-checkbox-group>
            <span class="store-name wes store-line-desc" @click.stop="navigateToStore(item)">{{
              item.storeName
            }}</span>
            <u-icon @click="navigateToStore(item)" size="24" style="margin-left:10rpx;" name="arrow-right"></u-icon>
          </view>
          <view class="right-col" v-if="item.canReceiveCoupon" @click="navigateToCoupon(item)">
            <span>领券</span>
          </view>
        </view>
        <u-swipe-action :show="skuItem.selected" @open="openAction(skuItem)" :options="options" bg-color="#fff"
          ref="swiperAction" class="cart-item" v-for="(skuItem, i) in item.skuList" :index="i" :key="skuItem.goodsSku.id"
          @click="changeActionTab(skuItem)" @longpress="changeActionTab(skuItem)">
          <!-- 满减活动 -->
          <div v-if="Object.keys(skuItem.promotionMap).length != 0">
            <div v-if="getPromotion(skuItem).includes('FULL_DISCOUNT')">
              <div class="promotion-notice" v-if="item.promotionNotice">
                <span class="tips">满减</span>
                <span style="flex:10;">{{item.promotionNotice}}</span>
              </div>
            </div>
          </div>
          <view class="goods-row" :class="{ invalid: isInvalid(skuItem) }">
            <view class="goods-config">
              <view>
                <u-checkbox-group v-if="skuItem.invalid == 0 && !skuItem.errorMessage">
                  <!-- #ifndef MP-WEIXIN -->
                  <u-checkbox shape="square" :active-color="ink" class="c-left" v-model="skuItem.checked"
                    @change="checkboxChange(skuItem)"></u-checkbox>
                  <!-- #endif -->
                  <!-- 微信小程序这里 v-model出现问题，改用:value -->
                  <!-- #ifdef MP-WEIXIN -->
                  <u-checkbox shape="square" :active-color="ink" class="c-left" :value="skuItem.checked"
                    @change="checkboxChange(skuItem)"></u-checkbox>
                  <!-- #endif -->
                </u-checkbox-group>
                <span class="invalid" v-else style="font-size: 24rpx">失效</span>
              </view>
              <u-image border-radius="6" :fade="true" @click="navigateToGoods(skuItem)" width="160rpx" height="160rpx"
                :src="skuItem.goodsSku.thumbnail" />
            </view>
            <view class="goods-content">
              <!-- 商品名称 -->
              <p class="sp-name" @click="navigateToGoods(skuItem)">
                {{ skuItem.goodsSku.goodsName }}
              </p>
              <!-- 规格 -->
              <p class="sp-type" style="width:300rpx">{{skuItem.goodsSku.simpleSpecs}}</p>
              <p class="sp-type" v-if="skuItem.goodsSku.salesModel == 'WHOLESALE'">批发商品</p>
              <p class="sp-number">
                <view class="sp-price">
                  <div class="sp-amount">
                    ￥<span>{{ $options.filters.goodsFormatPrice(skuItem.goodsSku.price)[0] }}</span>
                    <span>.{{ $options.filters.goodsFormatPrice(skuItem.goodsSku.price)[1] }}</span>
                  </div>
                </view>
                <view>
                  <uni-number-box class="uNumber" :min="1" :max="999"  @change="numChange(skuItem)"	 v-model="skuItem.num"></uni-number-box>
                </view>
                <!-- 如果当有促销并且促销是 限时抢购 -->
                <!-- promotions -->
                <div class="promotions-list" v-if="Object.keys(skuItem.promotionMap).length != 0"
                >
                  <div class="promotions-item-seckill" v-if="getPromotion(skuItem).includes('SECKILL')">
                    距秒杀结束: <u-count-down show-border :hide-zero-day="true" :color="$mainColor" border-color="#ededed"
                      font-size="24" :timestamp="getCountDownTime(skuItem)">
                    </u-count-down>
                  </div>
                </div>

                <!-- 此处先隐藏 对于预估到手价来说 前端无法真正的计算出来，光靠促销模式进行展示可能有些不妥。所以暂且隐藏 -->
                <!-- 如果有活动 并且是选中的状态,显示预估到手价格 -->
                <!-- <div class="priceDetail-flowPrice" :class="{'main-color':skuItem.priceDetailDTO}"
                  v-if="skuItem.priceDetailDTO && skuItem.invalid == 0  && Object.keys(skuItem.promotionMap).length != 0 && skuItem.checked && skuItem.checked">
                  预估到手价 ￥<span>{{ $options.filters.goodsFormatPrice(skuItem.priceDetailDTO.flowPrice)[0]}}</span>
                  <span>.{{ $options.filters.goodsFormatPrice(skuItem.priceDetailDTO.flowPrice)[1] }} </span>
                </div> -->
                <div style='margin-left: 20rpx;' v-if="!skuItem.checked && skuItem.errorMessage">
                  {{skuItem.errorMessage}}
                </div>
              </p>

            </view>
          </view>
        </u-swipe-action>
      </div>
    </div>
    <u-modal v-model="deleteShow" :confirm-style="{'color':ink}" @confirm="deleteConfirm" show-cancel-button
      :content="deleteContent" :async-close="true"></u-modal>
    <!-- 结账 -->
    <div class="box box6" v-if="hasGoods">
      <view class="navL">
        <u-checkbox shape="square" :active-color="ink" v-model="checkout" @change="checkOut()" label-size="24">全选
        </u-checkbox>
        <view class="total">
          <view class="total-price">
            <text class="total-label">合计</text>
            <text class="total-sign">¥</text><text class="total-int">{{ total[0] }}</text><text class="total-dec">.{{ total[1] }}</text>
          </view>
          <view class="total-off" v-if="discount" @click="discountDetails">
            <text>已优惠 ¥{{ discount | unitPrice }}</text>
            <text class="discount-details">优惠明细</text>
          </view>
        </view>
      </view>
      <!-- 优惠详情 -->
      <u-popup z-index="3" close mode="bottom" height="50%" closeable v-model="discountDetailsFlag" border-radius="20">
        <div class="discount-list">
          <view class="discount-title">优惠明细</view>
          <div class="discount-way">
            <div class="discount-item" v-if="cartDetail.priceDetailDTO">
              <span>商品总额</span>
              <span>￥{{cartDetail.priceDetailDTO.goodsPrice | unitPrice}}</span>

            </div>
            <div class="discount-item" v-if="cartDetail.priceDetailDTO">
              <span>优惠券</span>
              <span>-￥{{cartDetail.priceDetailDTO.couponPrice | unitPrice}}</span>
            </div>
            <div class="discount-item" v-if="cartDetail.priceDetailDTO">
              <span>其他优惠</span>
              <span>-￥{{cartDetail.priceDetailDTO.discountPrice | unitPrice}}</span>
            </div>
          </div>
        </div>
      </u-popup>

      <view v-if="isEdit" @click="deleteGoods()">
        <div class="settlement is-outlined">删除</div>
      </view>

      <view v-else @click="submitOrder()">
        <div class="settlement">去结算</div>
      </view>
    </div>
    <u-toast ref="uToast" />
  </div>
</template>
<script>
import * as API_Trade from "@/api/trade";
import { debounce } from "@/utils/tools.js";
import uniNumberBox from '@/components/uni-number-box'

// 主题里的墨色：勾选框、删除按钮、结算按钮都用它
const INK = "#1b2430";

export default {
  components:{uniNumberBox}, // 数量加减组件
  data() {
    return {
      ink: INK,
      loading:false,
      discountDetailsFlag: false, //优惠明细开关
      // 商品栏右侧滑动按钮
      options: [
        {
          text: "删除",
          style: {
            backgroundColor: INK, //高亮颜色
          },
        },
      ],
      isInvalid(val) {
        //是否无效商品/没库存商品
        if (val.invalid == 1 || (!val.checked && val.errorMessage)) {
          return true;
        } else {
          return false;
        }
      },
      deleteShow: false, //右滑删除
      deleteContent: "删除该商品？", //删除显示的信息
      cartDetail: "", //购物车详情
      goodsVal: "", //单个商品详情
      isEdit: false, // 是否是编辑
      checkout: false, //全选按钮
      WEIXIN_num: "", //购物车兼容微信步进器
    };
  },
  computed: {
    //购物车里有没有商品（没登录、还没取到数据、取到空的，都算没有）
    hasGoods() {
      return !!(this.cartDetail && this.cartDetail.cartList && this.cartDetail.cartList.length);
    },
    //合计，分成整数和小数两段
    total() {
      const detail = this.cartDetail && this.cartDetail.priceDetailDTO;
      return this.$options.filters.goodsFormatPrice(detail ? detail.flowPrice : 0);
    },
    //一共优惠了多少
    discount() {
      const detail = this.cartDetail && this.cartDetail.priceDetailDTO;
      return detail ? detail.goodsPrice - detail.flowPrice : 0;
    },
  },

  mounted() {
    // #ifdef MP-WEIXIN
    // 小程序默认分享
    uni.showShareMenu({ withShareTicket: true });
    // #endif
  },
  onPullDownRefresh(){
    this.getCardData();
  },
  /**
   * 初始化信息
   */
  onShow() {
    this.deleteShow ? (this.deleteShow = false) : true;
    if (this.$refs.swiperAction) {
      this.$refs.swiperAction.forEach((item, index) => {
        item.show = false;
      });

      this.getCardData();
    } else {
      this.getCardData();
    }
  },
  methods: {
    /**
			 * 倒数计时
			 */
    getCountDownTime(val) {
      if (val.promotionMap) {
        let key = Object.keys(val.promotionMap).find((child, index) => {
          return child.split("-")[0] == 'SECKILL'
        });
        return val.promotionMap[key].endTime / 1000 - (new Date().getTime() / 1000)
      }
    },

    /**
     * 优惠明细开关
     */
    discountDetails() {
      this.discountDetailsFlag = true;
    },
    /**
     * 左滑打开删除
     */
    openAction(skuItem) {
      /**循环父级有多少个店铺 */
      this.cartDetail.cartList.forEach((cartItem) => {
        if (cartItem.skuList) {
          cartItem.skuList.forEach((sku) => {
            this.$set(sku, "selected", false);
          });
        }
      });
      this.$set(skuItem, "selected", true);
    },

    /**
     * 滑动删除
     */
    changeActionTab(val) {
      this.deleteShow = true;
      this.goodsVal = val;
    },

    /**
     * 点击删除
     */
    deleteConfirm() {
      API_Trade.deleteSkuItem(this.goodsVal.goodsSku.id).then((res) => {
        if (res.statusCode == 200) {
          uni.showToast({
            title: "此商品删除成功",
            duration: 2000,
          });
          this.deleteShow = false;
          this.getCardData();
        }
      });
    },

    /**
     * 删除商品
     */
    deleteGoods() {
      if (this.whetherChecked()) {
        var delGoodsData = [];
        this.cartDetail.cartList.forEach((item) => {
          item.skuList.forEach((goodsItem) => {
            if (goodsItem.checked) {
              delGoodsData.push(goodsItem.goodsSku.id);
            }
          });
        });
        if (delGoodsData && delGoodsData.length > 0) {
          // 执行删除
          API_Trade.deleteSkuItem(delGoodsData).then((res) => {
            if (res.data.success) {
              uni.showToast({
                title: "删除成功!",
                icon: "none",
              });
              this.getCardData();
            }
          });
        } else {
          uni.showToast({
            title: "请选择删除商品，如果商品失效，请左滑无效商品删除",
            icon: "none",
          });
        }
      }
    },

    /**
     * 跳转到店铺
     */
    navigateToStore(val) {
      uni.navigateTo({
        url: "/pages/product/shopPage?id=" + val.storeId,
      });
    },

    /**
     * 跳转到优惠券
     */
    navigateToCoupon(val) {
      uni.navigateTo({
        url: "/pages/cart/coupon/couponCenter?storeId=" + val.storeId,
      });
    },

    /**
     * 跳转到商品
     */
    navigateToGoods(val) {
      uni.navigateTo({
        url:
          "/pages/product/goods?id=" +
          val.goodsSku.id +
          "&goodsId=" +
          val.goodsSku.goodsId,
      });
    },

    /**
     * 点击步进器回调
     */
    numChange: debounce(function (val) {
      this.updateSkuNumFun(val.goodsSku.id, val.num);
    }, 1000),
    /**
     * 去结算
     */
    submitOrder() {
      if (this.whetherChecked()) {
        this.navigateTo("/pages/order/fillorder?way=CART");
      }
    },

    /**
     * 验证是否选中商品
     */
    whetherChecked() {
      this.$options.filters.forceLogin()

      let canBuy = false;
      this.cartDetail.cartList.forEach((item) => {
        if (item.checked) {
          canBuy = true;
        } else {
          item.skuList.forEach((skuItem) => {
            if (skuItem.checked) {
              canBuy = true;
            }
          });
        }
      });
      if (!canBuy) {
        uni.showToast({
          title: "您还没有选择商品",
          duration: 2000,
          icon: "none",
        });
        return false;
      } else {
        return true;
      }
    },

    /**
     * 跳转
     */
    navigateTo(url) {
      uni.navigateTo({
        url,
      });
    },

    /**
     * 全选
     */
    checkOut() {
      API_Trade.checkAll(this.checkout).then((result) => {
        if (result.data.success) {
          this.getCardData();
          return true;
        }
      });
    },

    /**
     * 获取店铺选中信息
     */
    checkStoreFun(skuId, num) {
      API_Trade.checkStore(skuId, num).then((result) => {
        if (result.data.success) {
          this.getCardData();
        }
      });
    },

    /**
     * 店铺点击
     */
    checkboxChangeDP(e) {
      // #ifdef MP-WEIXIN
      e.checked = !e.checked;
      // #endif
      this.checkStoreFun(e.storeId, e.checked);
    },

    /**
     * 获取购物车选中信息
     */
    updateSkuCheckedFun(skuId, num) {
      API_Trade.updateSkuChecked(skuId, num).then((result) => {
        if (result.data.success) {
          this.getCardData();
        }
      });
    },

    /**
     * 更新商品购物车数量
     */
    updateSkuNumFun(skuId, num) {
      API_Trade.updateSkuNum(skuId, num).then((result) => {
        if (result.statusCode == 200) {
          this.getCardData();
        } else {
          let _this = this;
          setTimeout(() => {
            _this.getCardData();
          }, 1000);
        }
      });
    },

    // 数据去重一下
    getPromotion(item) {
        return Object.keys(item.promotionMap).map((child) => {
          return child.split("-")[0]
        });
    },

    /**
     * 获取购物车数据
     */
    getCardData() {
      if (this.$options.filters.isLogin("auth")) {
        this.loading = true; //取到数据之前不显示“购物车是空的”
        uni.showLoading({
          title: "加载中",
        });
        API_Trade.getCarts()
          .then((result) => {
            this.loading = false;
            uni.stopPullDownRefresh();
            if (result.data.success) {
              this.cartDetail = result.data.result;
              let checkOuted = true;
              for (let i = 0; i < this.cartDetail.cartList.length; i++) {
                let item = this.cartDetail.cartList[i];
                console.log(item);
                // 循环出当前商品是否全选
                if (item.checked == 0) {
                  checkOuted = false;
                }
                // 如果有拼团活动顺便删除
                item.skuList &&
                  item.skuList.forEach((sku) => {
                    if (sku.checked == 0) {
                      checkOuted = false;
                    }
                    if(Object.keys(sku.promotionMap).length != 0)
                    {
                      Object.keys(sku.promotionMap).forEach((pro, proIndex) => {
                        pro = pro.split('-')[0]
                        if (pro == "PINTUAN" ) {
                           Object.keys(sku.promotionMap).splice(proIndex, 1);
                        }
                      });
                    }

                  });
              }
              this.checkout = checkOuted;
              uni.stopPullDownRefresh();
            }
          })
          .catch((err) => {this.loading = false;});
         if (this.$store.state.isShowToast){ uni.hideLoading() };
      } else {
         this.loading = false;
         if (this.$store.state.isShowToast){ uni.hideLoading() };
      }
    },

    /**
     *  选中某个复选框时，由checkbox时触发
     */
    checkboxChange(e) {
      // #ifdef MP-WEIXIN
      e.checked = !e.checked;
      // #endif
      this.updateSkuCheckedFun(e.goodsSku.id, e.checked);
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
<style scoped lang="scss">
// #ifdef MP-WEIXIN
@import "./mp-carui.scss";
// #endif
@import "@/pages/product/product/theme.scss";

.edit{
  padding-right: 32rpx;
  font-size: 28rpx;
  color: $ln-ink;
}

/* 空白页 */
.empty {
  // 去掉顶部导航栏和底部标签栏的高度，让插图落在屏幕正中
  min-height: calc(100vh - 94px);
  // #ifdef MP-WEIXIN
  // 小程序的标签栏是原生的、不占 100vh；自定义导航栏比 H5 多一个状态栏的高度
  min-height: calc(100vh - var(--status-bar-height) - 44px);
  // #endif
  padding-bottom: 60rpx;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;

  .empty-art {
    width: 320rpx;
    height: 320rpx;
  }

  .empty-tips {
    display: flex;
    align-items: center;
    margin-top: 16rpx;
    font-size: 28rpx;
    color: $ln-mute;

    .navigator {
      color: $ln-ink;
      margin-left: 16rpx;
    }
  }
}

.content {
  padding: 0 0 120rpx; //底部结算栏是浮在页面上的，留出它的高度
}

/* 店铺 */
.box2 {
  padding: 0 24rpx 0 32rpx;
}
.tab {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 32rpx 0 12rpx;
}
.store-line {
  flex: 10;
  display: flex;
  align-items: center;
  overflow: hidden;
}
.store-name {
  font-weight: 600;
  font-size: 28rpx;
  color: $ln-ink;
}
.right-col {
  padding: 2rpx 16rpx;
  border: 2rpx solid $ln-line;
  border-radius: 6rpx;
  font-size: 22rpx;
  color: $ln-ink;
}

/* 商品 */
.goods-row {
  display: flex;
  align-items: center;
  padding: 28rpx 0;
  border-top: 2rpx solid $ln-line;
}
.goods-config {
  display: flex;
  align-items: center;
  flex-shrink: 0;
}
.goods-content {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  padding-left: 20rpx;
}
.sp-name {
  display: -webkit-box;
  font-size: 26rpx;
  line-height: 36rpx;
  color: $ln-ink;
  white-space: normal;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.sp-type {
  margin-top: 6rpx;
  font-size: 22rpx;
  color: $ln-mute;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.sp-number {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 16rpx;
}
.sp-amount {
  color: $ln-ink;
  line-height: 1;

  span:nth-of-type(1) {
    font-size: 34rpx;
    font-weight: 600;
  }
  span:nth-of-type(2) {
    font-size: 22rpx;
  }
}

// 数量步进器：浅灰底、墨色字
::v-deep .uni-numbox-btns,
::v-deep .uni-numbox__value {
  background: $ln-wash !important;
  color: $ln-ink !important;
  border-radius: 4rpx !important;
}

// 失效商品
.invalid {
  filter: grayscale(1);
  color: $ln-mute;
}

.promotion-notice {
  margin-top: 20rpx;
  padding: 6rpx 12rpx;
  display: flex;
  align-items: center;
  font-size: 22rpx;
  color: $ln-mute;
  background: $ln-wash;
  border-radius: 6rpx;

  .tips {
    margin-right: 10rpx;
    padding: 0 10rpx;
    border-radius: 100rpx;
    background: $ln-ink;
    color: #fff;
  }
}
.promotions-list {
  margin-left: 20rpx;

  > .promotions-item-seckill {
    display: inline;
    padding: 0 10rpx;
    font-size: 22rpx;
    color: $ln-mute;
  }
}

/* 结账栏 */
.box6 {
  position: fixed;
  left: 0;
  // #ifdef APP-PLUS || MP-WEIXIN
  bottom: 0;
  // #endif
  // #ifdef H5
  bottom: var(--window-bottom);
  // #endif
  z-index: 99;
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  height: 100rpx;
  border-top: 2rpx solid $ln-line;
  background: #ffffff;
  color: $ln-ink;

  > .navL {
    flex: 1;
    min-width: 0;
    display: flex;
    align-items: center;
    padding: 0 32rpx;
  }
}
.total {
  margin-left: 20rpx;
}
.total-price {
  display: flex;
  align-items: baseline;
}
.total-label {
  margin-right: 8rpx;
  font-size: 24rpx;
  color: $ln-mute;
}
.total-sign,
.total-dec {
  font-size: 22rpx;
  color: $ln-ink;
}
.total-int {
  font-size: 36rpx;
  font-weight: 600;
  color: $ln-ink;
}
.total-off {
  display: flex;
  align-items: center;
  margin-top: 4rpx;
  font-size: 22rpx;
  color: $ln-mute;
}
.discount-details {
  margin-left: 10rpx;
  padding: 0 12rpx;
  border: 2rpx solid $ln-line;
  border-radius: 100rpx;
}

.settlement {
  width: 200rpx;
  height: 76rpx;
  margin-right: 24rpx;
  border-radius: 6rpx;
  background: $ln-ink;
  line-height: 76rpx;
  text-align: center;
  font-size: 28rpx;
  color: #fff;

  // 编辑状态下的“删除”：描边，不铺色
  &.is-outlined {
    box-sizing: border-box;
    background: #ffffff;
    border: 2rpx solid $ln-ink;
    color: $ln-ink;
  }
}

/* 优惠明细 */
.discount-list {
  width: 100%;
  padding: 0 32rpx 40rpx;
  box-sizing: border-box;
}
.discount-title {
  margin-top: 24rpx;
  text-align: center;
  font-size: 32rpx;
  font-weight: 600;
  color: $ln-ink;
}
.discount-way {
  margin-top: 16rpx;
}
.discount-item {
  display: flex;
  justify-content: space-between;
  padding: 28rpx 0;
  border-bottom: 2rpx solid $ln-line;
  font-size: 26rpx;

  > span:nth-of-type(1) {
    color: $ln-mute;
  }
  > span:nth-of-type(2) {
    font-weight: 600;
    color: $ln-ink;
  }
}
</style>
