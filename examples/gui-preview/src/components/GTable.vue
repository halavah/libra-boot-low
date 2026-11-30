<template>
  <div v-loading="loading" class="table-scroll" tabindex="0" role="region" aria-label="商品目录，可横向滚动">
    <table>
      <caption>商品目录</caption>
      <thead><tr>
        <th v-if="tableInfo?.isSelect" scope="col" class="selection"><span class="sr-only">选择</span></th>
        <th v-for="column in tableHeader" :key="column.prop" scope="col">{{ column.label }}</th>
        <th scope="col">操作</th>
      </tr></thead>
      <tbody>
        <tr v-for="row in tableData" :key="row.id">
          <td v-if="tableInfo?.isSelect" class="selection"><input type="checkbox" :aria-label="`选择${row.name}`" :checked="selected.has(row.id)" @change="toggle(row, $event.target.checked)"></td>
          <component :is="index === 0 ? 'th' : 'td'" v-for="(column, index) in tableHeader" :key="column.prop" :scope="index === 0 ? 'row' : undefined">
            <slot :name="column.prop" :row="row">{{ row[column.prop] ?? '—' }}</slot>
          </component>
          <td class="row-actions"><slot name="operateColumn" :row="row" /></td>
        </tr>
        <tr v-if="!tableData.length"><td :colspan="tableHeader.length + 2" class="empty">暂无商品</td></tr>
      </tbody>
    </table>
  </div>
</template>
<script setup>
import { ref } from 'vue'
defineProps({ loading: Boolean, tableData: Array, tableHeader: Array, tableInfo: Object, pageNo: Number, pageSize: Number })
const emit = defineEmits(['selection-change'])
const selected = ref(new Map())
function toggle(row, checked) {
  checked ? selected.value.set(row.id, row) : selected.value.delete(row.id)
  emit('selection-change', [...selected.value.values()])
}
function clearSelection() { selected.value.clear(); emit('selection-change', []) }
defineExpose({ clearSelection })
</script>
