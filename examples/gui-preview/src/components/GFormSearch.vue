<template>
  <el-form class="search-panel" :model="formData" label-width="100px" @submit.prevent="$emit('call-back-data')">
    <DemoFields :fields="formDataInfo" :model="formData" prefix="search" />
    <div class="search-actions"><el-button native-type="submit" type="primary">查询</el-button><el-button @click="reset">重置</el-button></div>
  </el-form>
</template>
<script setup>
import DemoFields from './DemoFields.vue'
const props = defineProps({ formData: Object, formDataInfo: Array })
const emit = defineEmits(['call-back-data'])
function reset() {
  for (const key of Object.keys(props.formData)) props.formData[key] = ''
  emit('call-back-data')
}
</script>
