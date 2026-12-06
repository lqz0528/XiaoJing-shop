<template>
  <!-- 根节点保留：主页面靠挂在它上的 id 计算页签滚动位置 -->
  <view v-if="res && res.length">
    <goods-strip title="相关推荐" :index="index" :list="res" />
  </view>
</template>

<script>
import goodsStrip from "./-goods-strip";
export default {
  props: {
    res: [Array, String],
    index: { type: String, default: "03" }, // 小节序号，由主页面按实际显示的小节传入
  },
  components: { goodsStrip },
};
</script>
