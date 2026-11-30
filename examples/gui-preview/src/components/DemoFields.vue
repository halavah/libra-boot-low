<template>
  <div class="fields-grid">
    <el-form-item v-for="field in fields" :key="field.prop" :label="field.label" :prop="field.prop" :for="`${prefix}-${field.prop}`">
      <el-select v-if="field.type === 'select'" :id="`${prefix}-${field.prop}`" v-model="model[field.prop]" clearable :placeholder="prefix === 'search' ? '全部' : '请选择'">
        <el-option v-for="option in field.options || []" :key="option.value" :label="option.label" :value="option.value" />
      </el-select>
      <el-input-number v-else-if="field.type === 'number'" :id="`${prefix}-${field.prop}`" v-model="model[field.prop]" :min="0" :step="field.prop === 'price' ? 0.01 : 1" :precision="field.prop === 'price' ? 2 : 0" controls-position="right" />
      <el-input v-else :id="`${prefix}-${field.prop}`" v-model="model[field.prop]" :type="field.type === 'textarea' ? 'textarea' : 'text'" clearable />
    </el-form-item>
  </div>
</template>
<script setup>
defineProps({ fields: Array, model: Object, prefix: String })
</script>
