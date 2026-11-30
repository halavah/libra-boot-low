<template>
  <nav class="pagination" aria-label="商品列表分页"><el-pagination :current-page="pageNo" :page-size="pageSize" :total="total" layout="total, prev, pager, next" @update:current-page="change" /></nav>
</template>
<script setup>
defineProps({ pageNo: Number, pageSize: Number, total: Number })
const emit = defineEmits(['update:pageNo', 'get-list'])
function change(page) { emit('update:pageNo', page); emit('get-list') }
</script>
