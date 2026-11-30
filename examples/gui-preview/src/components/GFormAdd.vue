<template>
  <el-form ref="form" :model="formData" :rules="formRules" label-width="110px" @submit.prevent="submit">
    <DemoFields :fields="formDataInfo" :model="formData" prefix="edit" />
    <div v-if="showFooter" class="form-actions"><el-button @click="$emit('call-back-data', null)">取消</el-button><el-button type="primary" native-type="submit">保存</el-button></div>
  </el-form>
</template>
<script setup>
import { ref } from 'vue'
import DemoFields from './DemoFields.vue'
const props = defineProps({ formData: Object, formDataInfo: Array, formRules: Object, showFooter: Boolean })
const emit = defineEmits(['call-back-data'])
const form = ref()
async function submit() {
  if (await form.value.validate().catch(() => false)) emit('call-back-data', { ...props.formData })
}
defineExpose({ validate: (...args) => form.value.validate(...args) })
</script>
