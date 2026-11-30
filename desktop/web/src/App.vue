<script setup>
import { computed, nextTick, onMounted, ref } from 'vue'
import { Desktop } from './mygo'

const config = ref('')
const presets = ref([])
const presetID = ref('')
const presetGroups = computed(() => {
  const groups = new Map()
  for (const preset of presets.value) {
    if (!groups.has(preset.group)) groups.set(preset.group, [])
    groups.get(preset.group).push(preset)
  }
  return Array.from(groups, ([name, options]) => ({ name, options }))
})

const output = ref('')
const result = ref(null)
const ready = ref(false)
const busy = ref(false)
const error = ref('')
const status = ref('')
const invalid = ref('')
const previewResult = ref(true)
const errorSummary = ref(null)
const configButton = ref(null)
const outputButton = ref(null)

async function showError(message) {
  error.value = message
  await nextTick()
  errorSummary.value?.focus()
}

async function choose(kind, action, id = "") {
  const field = kind === "config" ? config : output
  busy.value = true
  try {
    const selection = await action()
    if (selection.confirmed) {
      field.value = selection.path
      if (kind === "config") presetID.value = id
      ready.value = false
      result.value = null
      status.value = ''
      error.value = ''
      invalid.value = ''
    }
  } catch (failure) {
    await showError(String(failure))
  } finally {
    busy.value = false
  }
}

async function switchPreset(event) {
  const select = event.target
  const id = select.value
  await choose("config", () => Desktop.choosePreset(id), id)
  select.value = presetID.value
}

onMounted(async () => {
  try {
    presets.value = await Desktop.presets()
    await choose("config", () => Desktop.choosePreset("t1000"), "t1000")
  } catch (failure) {
    await showError(String(failure))
  }
})

async function run(isPreview) {
  error.value = ''
  if (!config.value || !output.value) {
    invalid.value = config.value ? 'output' : 'config'
    error.value = invalid.value === 'config' ? '请选择 YAML 文件。' : '请选择一个空目录。'
    await nextTick()
    const picker = invalid.value === 'config' ? configButton : outputButton
    picker.value?.focus()
    return
  }
  invalid.value = ''
  ready.value = false
  result.value = null
  previewResult.value = isPreview
  busy.value = true
  status.value = isPreview ? '正在预览…' : '正在生成…'
  try {
    result.value = await (isPreview ? Desktop.preview() : Desktop.generate())
    const success = result.value.status === 'success'
    ready.value = isPreview && success
    if (success) {
      const count = result.value.paths?.length ?? 0
      status.value = isPreview ? `可生成 ${count} 个文件。请核对后确认。` : `已生成 ${count} 个文件。`
    } else {
      status.value = isPreview ? '预览未通过' : result.value.status === 'partial_failure' ? '生成部分失败' : '生成失败'
      const fallback = '请查看模块结果，处理后重新预览。'
      await showError(result.value.message || fallback)
    }
  } catch (failure) {
    status.value = isPreview ? '预览未通过' : '生成失败'
    await showError(String(failure))
  } finally {
    busy.value = false
  }
}

async function revealOutput() {
  try {
    await Desktop.openOutput()
  } catch (failure) {
    await showError(String(failure))
  }
}
</script>

<template>
  <header class="topbar">Libra Boot Low</header>
  <main>
    <h1>从 YAML 生成代码</h1>
    <form class="panel settings" aria-labelledby="settings-title" @submit.prevent="run(true)">
      <h2 id="settings-title">生成配置</h2>
      <div class="field">
        <label for="preset-choice">YAML 配置</label>
        <select id="preset-choice" name="preset" :value="presetID" :disabled="busy || !presets.length"
          :aria-describedby="invalid === 'config' ? 'run-error' : undefined" @change="switchPreset">
          <option value="" disabled>{{ config ? '自备 YAML' : '选择内置样例' }}</option>
          <optgroup v-for="group in presetGroups" :key="group.name" :label="group.name">
            <option v-for="preset in group.options" :key="preset.id" :value="preset.id">{{ preset.label }} · {{ preset.id }}</option>
          </optgroup>
        </select>
        <button id="config-picker" aria-label="选文件，YAML 配置" ref="configButton" type="button" :disabled="busy"
          :aria-describedby="invalid === 'config' ? 'run-error' : !presetID && config ? 'config-path' : undefined" @click="choose('config', Desktop.chooseConfig)">选文件</button>
        <output v-if="!presetID && config" id="config-path" for="config-picker" class="path custom-path">{{ config }}</output>
      </div>
      <div class="field">
        <label for="output-picker">输出目录</label>
        <output id="output-path" for="output-picker" class="path" :class="{ missing: invalid === 'output', empty: !output }">{{ output || '请选择空目录' }}</output>
        <button id="output-picker" aria-label="选目录，输出目录" ref="outputButton" type="button" :disabled="busy"
          :aria-describedby="invalid === 'output' ? 'output-path run-error' : 'output-path'" @click="choose('output', Desktop.chooseOutput)">选目录</button>
      </div>
      <div class="actions">
        <button type="submit" :class="{ primary: !ready }" :disabled="busy">预览生成</button>
        <button type="button" :class="{ primary: ready }" :disabled="!ready || busy" @click="run(false)">确认生成</button>
      </div>
    </form>
    <section class="panel results" aria-labelledby="results-title">
      <div class="result-head">
        <h2 id="results-title">生成结果</h2>
        <button v-if="output" type="button" :disabled="busy" @click="revealOutput">打开输出目录</button>
      </div>
      <p class="status" role="status">{{ status || (!result && !error ? '选择配置和目录后，预览生成文件。' : '') }}</p>
      <p v-if="error" id="run-error" class="error" role="alert" tabindex="-1" ref="errorSummary">{{ error }}</p>
      <ul v-if="result?.modules?.length" class="modules">
        <li v-for="(item, index) in result.modules" :key="index">
          <strong>{{ item.module }}</strong><span :class="{ failed: !item.success }">{{ item.message }}</span>
        </li>
      </ul>
      <details v-if="result?.paths?.length" open>
        <summary>{{ previewResult ? '计划文件' : '已生成文件' }}（{{ result.paths.length }}）</summary>
        <ul class="files">
          <li v-for="path in result.paths" :key="path">{{ path }}</li>
        </ul>
      </details>
      <p v-if="result?.report" class="report">生成报告 {{ result.report }}</p>
    </section>
  </main>
</template>
