import { ElMessage } from 'element-plus'

async function request(method, url, data) {
  const target = new URL(url, location.origin)
  if (method === 'GET') {
    for (const [key, value] of Object.entries(data || {})) {
      if (value !== '' && value !== null && value !== undefined) target.searchParams.set(key, String(value))
    }
  }
  const response = await fetch(target, {
    method, headers: { 'Content-Type': 'application/json' },
    body: method === 'POST' ? JSON.stringify(data) : undefined
  })
  const result = await response.json()
  if (!response.ok) {
    ElMessage.error(result.message || '预览请求失败')
    throw new Error(result.message || '预览请求失败')
  }
  return result
}
export default {
  get: (url, data) => request('GET', url, data),
  post: (url, data) => request('POST', url, data),
  export: async () => {
    ElMessage.info('当前为内存预览，文件导出需要接入业务后端')
    return { data: null }
  }
}
