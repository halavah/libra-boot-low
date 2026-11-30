<template>
  <header class="preview-header">
    <div><p class="brand">LIBRA BOOT LOW</p><h1>商品管理</h1><p>维护商品信息、库存与上架状态</p></div>
    <span class="preview-status">生成页面预览 · 本地模拟数据</span>
  </header>
  <main><GeneratedProducts /></main>
  <footer>由 YAML 配置生成列表、新增与详情页面 · 内存数据在重启后重置</footer>
</template>
<script setup>
import GeneratedProducts from '../generated/shop/products/05-web/views/index.vue'
</script>
