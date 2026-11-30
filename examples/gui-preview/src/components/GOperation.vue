<template><el-button @click="$emit('call-back-data', 7)">刷新</el-button></template>
<script setup>
defineProps({ showLeft: Boolean, tableHeader: Object })
defineEmits(['call-back-data'])
</script>
