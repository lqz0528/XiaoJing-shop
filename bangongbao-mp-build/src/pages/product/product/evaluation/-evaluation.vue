<template>
  <view class="ln-sec">
    <view class="ln-sec-head" @click="toComment(goodsDetail.goodsId, goodsDetail.grade)">
      <text class="ln-sec-title">评价</text>
      <text class="ln-sec-index">01</text>
      <text class="ln-sec-meta">{{ count ? count + ' 条' : '' }}{{ count ? ' · 好评率 ' + (grade || '100') + '%' : '' }}</text>
      <u-icon name="arrow-right" size="22" color="#b6bcc6"></u-icon>
    </view>

    <view v-if="count" class="ln-reviews">
      <view class="ln-review" v-for="(commItem, commIndex) in commDetail.records.slice(0, 2)" :key="commIndex">
        <view class="ln-review-head">
          <u-avatar mode="circle" size="44" class="ln-review-avatar" :src="commItem.memberProfile"></u-avatar>
          <text class="ln-review-name">{{ commItem.memberName | noPassByName }}</text>
        </view>
        <u-read-more ref="uReadMore" color="#1b2430" font-size="26rpx">
          <rich-text @load="parseLoaded" :nodes="commItem.content" class="ln-review-text"></rich-text>
        </u-read-more>
        <scroll-view scroll-x class="scroll-x" v-if="commItem.image">
          <view class="ln-review-imgs">
            <u-image class="ln-review-img" width="150rpx" height="150rpx" v-for="(item, index) in commItem.image.split(',')" :src="item" :key="index" @click.stop="previewImg(commItem.image, index)"></u-image>
          </view>
        </scroll-view>
        <text class="ln-review-goods">{{ commItem.goodsName }}</text>
      </view>
    </view>

    <!-- 没有评价时只用一行字，不放大插图 -->
    <view v-else class="ln-empty" @click="toComment(goodsDetail.goodsId, goodsDetail.grade)">暂无评价</view>

    <view v-if="count" class="ln-more" @click="toComment(goodsDetail.goodsId, goodsDetail.grade)">
      查看全部评价
      <u-icon name="arrow-right" size="20" color="#b6bcc6"></u-icon>
    </view>
  </view>
</template>

<script>
import * as API_Members from "@/api/members.js";
export default {
  data() {
    return {
      // 评论集合
      commDetail: [],
      grade: "",
      // 评论分页提交数据
      params: {
        pageNumber: 1,
        pageSize: 10,
        grade: "",
      },
    };
  },
  computed: {
    count() {
      return (this.commDetail && this.commDetail.records && this.commDetail.records.length) || 0;
    },
  },
  props: {
    goodsDetail: {
      default: {},
      type: Object,
    },
  },

  watch: {
    goodsDetail: {
      handler(val) {
        this.grade = val.grade;
        this.getGoodsCommentsMethods();
      },
      deep: true,
      immediate: true,
    },
  },
  methods: {
    parseLoaded() {
      this.$refs.uReadMore && this.$refs.uReadMore.init();
    },

    // 获取商品评论
    getGoodsCommentsMethods() {
      API_Members.getGoodsComments(this.goodsDetail.goodsId, this.params).then(
        (res) => {
          this.commDetail = res.data.result;
        }
      );
    },
    toComment(id, grade) {
      uni.navigateTo({
        url: `/pages/product/comment?id=${id}&grade=${grade}`,
      });
    },
    /**
     * 点击图片放大或保存
     */
    previewImg(url, index) {
      uni.previewImage({
        urls: url,
        indicator: "number",
        current: index,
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
  align-items: center;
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
  margin-left: 16rpx;
  font-size: 22rpx;
  color: $ln-faint;
  letter-spacing: 2rpx;
}
.ln-sec-meta {
  flex: 1;
  text-align: right;
  font-size: 22rpx;
  color: $ln-faint;
}
.ln-empty {
  padding: 0 $ln-pad 32rpx;
  font-size: 24rpx;
  color: $ln-faint;
}
.ln-more {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 80rpx;
  font-size: 24rpx;
  color: $ln-mute;
}

.ln-reviews {
  padding: 0 $ln-pad;
}
.ln-review {
  padding: 16rpx 0 24rpx;
  border-top: 2rpx solid $ln-wash;
}
.ln-review-head {
  display: flex;
  align-items: center;
  margin-bottom: 12rpx;
}
.ln-review-avatar {
  flex-shrink: 0;
  margin-right: 16rpx;
}
.ln-review-name {
  font-size: 24rpx;
  color: $ln-ink;
}
.ln-review-text {
  font-size: 26rpx;
  line-height: 44rpx;
  color: $ln-ink;
}
.ln-review-imgs {
  display: flex;
}
.ln-review-img {
  margin: 12rpx 12rpx 0 0;
}
.ln-review-goods {
  display: block;
  margin-top: 12rpx;
  font-size: 22rpx;
  color: $ln-faint;
}
.scroll-x {
  white-space: nowrap;
  -webkit-overflow-scrolling: touch;
  overflow-x: auto;
}
</style>
