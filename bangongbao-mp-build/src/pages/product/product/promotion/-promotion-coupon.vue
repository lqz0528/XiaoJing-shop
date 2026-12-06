<template>
	<view class="wrapper">
		<view class="coupon-empty" v-if="!couponRes.length">暂无优惠券</view>
		<view class="coupon-item" v-for="(item, index) in couponRes" :key="index">
			<view class="top">
				<view class="price">
					<span v-if="item.couponType == 'DISCOUNT'">{{ item.couponDiscount }}折</span>
					<span v-else>￥{{ item.price | unitPrice }}</span>
				</view>
				<view class="text">
					<view class="coupon-title">
						<span v-if="item.scopeType == 'ALL' && item.storeId == '0'">全平台</span>
						<span v-else-if="item.scopeType == 'PORTION_GOODS_CATEGORY'">仅限品类</span>
						<text v-else>{{ item.storeName == "platform" ? "全平台" : item.storeName + "店铺" }}使用</text>
					</view>
					<view>满{{ item.consumeThreshold | unitPrice }}可用</view>
				</view>
				<view class="lingqu-btn" :class="{ 'is-done': yhqFlag[index] }" @click="getCoupon(item, index)">
					<text>{{ yhqFlag[index] ? "已领取" : "领取" }}</text>
				</view>
			</view>
			<view class="time">{{ item.startTime / 1000 | unixToDate }} - {{ item.endTime / 1000 | unixToDate }}</view>
		</view>
	</view>
</template>

<script>
	export default {
		data() {
			return {
				yhqFlag: [], //获取优惠券判断是否点击
				couponRes: [],
			};
		},
		props: {
			res: {
				type: null,
				default: "",
			},
		},
		watch: {
			res: {
				handler() {
					if (this.res && this.res.length != 0) {
						Object.keys(this.res).forEach((item) => {
							let key = item.split("-")[0];
							if (key === "COUPON") {
								this.couponRes.push(this?.res[item]);

							}
						});
					}
				},
				immediate: true,
			},
		},
		methods: {
			// 提交优惠券
			getCoupon(item, index) {
				this.yhqFlag[index] = true;
				this.$emit("getCoupon", item);
			},
		},
	};
</script>

<style lang="scss" scoped>
	@import "../theme.scss";
	// 优惠券：白底细线卡片，中间一条虚线，不用色块
	.coupon-empty {
		padding: 24rpx 0 48rpx;
		font-size: 26rpx;
		color: $ln-faint;
	}

	.coupon-item {
		display: flex;
		flex-direction: column;
		margin: 8rpx 0 24rpx;
		padding: 0 28rpx;
		border: 2rpx solid $ln-line;
		border-radius: $ln-radius;
		background: #fff;
	}

	.top {
		height: 132rpx;
		display: flex;
		align-items: center;

		.price {
			flex: none;
			width: 200rpx;
			color: $ln-ink;
			font-size: 44rpx;
			font-weight: 600;
		}

		.text {
			flex: 1;
			display: flex;
			flex-direction: column;
			justify-content: center;
			font-size: 24rpx;
			color: $ln-mute;

			.coupon-title {
				font-size: 28rpx;
				color: $ln-ink;
			}
		}

		.lingqu-btn {
			flex: none;
			margin-left: 20rpx;
			padding: 0 24rpx;
			height: 52rpx;
			border: 2rpx solid $ln-ink;
			border-radius: $ln-radius;
			color: $ln-ink;
			font-size: 24rpx;
			line-height: 48rpx;

			&.is-done {
				border-color: $ln-line;
				color: $ln-faint;
			}
		}
	}

	.time {
		height: 64rpx;
		display: flex;
		align-items: center;
		border-top: 2rpx dashed $ln-line;
		font-size: 22rpx;
		color: $ln-faint;
	}
</style>
