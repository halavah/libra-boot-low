<template><div class="back-heading"><el-button @click="$emit('go-back')">返回列表</el-button><h2>{{ title }}</h2></div></template>
<script setup>
defineProps({ title: String })
defineEmits(['go-back'])
</script>
