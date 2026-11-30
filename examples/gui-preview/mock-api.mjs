// Only the local preview uses these synthetic, in-memory product records.
export function demoApi() {
  const products = [
    ['无线静音鼠标', 'SKU-1001', 1, 129, 86, 1],
    ['多口快充充电器', 'SKU-1002', 1, 159, 124, 1],
    ['桌面收纳盒', 'SKU-1003', 2, 39.9, 268, 1],
    ['轻巧保温杯', 'SKU-1004', 2, 89, 156, 1],
    ['纯色笔记本', 'SKU-1005', 3, 24.9, 320, 1],
    ['便携文件夹', 'SKU-1006', 3, 18.5, 194, 1],
    ['磁吸手机支架', 'SKU-1007', 1, 69, 72, 1],
    ['柔光阅读台灯', 'SKU-1008', 2, 199, 48, 0],
    ['无线键盘', 'SKU-1009', 1, 229, 63, 1],
    ['桌面理线夹', 'SKU-1010', 2, 15.9, 405, 1],
    ['彩色便利贴', 'SKU-1011', 3, 12, 280, 1],
    ['帆布手提袋', 'SKU-1012', 2, 29.9, 92, 0]
  ].map(([name, sku, category, price, stock, status], index) => ({
    id: String(index + 1), name, sku, category, price, stock, status,
    createTime: '2026-01-01 10:00:00'
  }))
  let nextId = products.length + 1
  const fields = ['name', 'sku', 'category', 'price', 'stock', 'status']
  const selectedFields = value => Object.fromEntries(fields.filter(key => value[key] !== undefined).map(key => [key, value[key]]))
  return {
    name: 'local-product-demo-api',
    configureServer(server) {
      server.middlewares.use(async (request, response, next) => {
        const url = new URL(request.url, 'http://127.0.0.1')
        const base = '/layer/v1/sys-service/shop/products/'
        if (!url.pathname.startsWith(base)) return next()
        const send = (value, status = 200) => {
          response.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' })
          response.end(JSON.stringify(value))
        }
        try {
          let text = ''
          for await (const chunk of request) {
            text += chunk
            if (Buffer.byteLength(text) > 65536) return send({ message: '请求过大' }, 413)
          }
          const body = text ? JSON.parse(text) : {}
          const action = url.pathname.slice(base.length)
          if (request.method === 'GET' && action === 'list') {
            const filtered = products.filter(product => fields.every(field => {
              const value = url.searchParams.get(field)
              if (!value) return true
              return ['name', 'sku'].includes(field)
                ? product[field].toLowerCase().includes(value.toLowerCase())
                : String(product[field]) === value
            }))
            const size = Math.max(1, Math.min(100, Number(url.searchParams.get('size')) || 10))
            const page = Math.max(1, Number(url.searchParams.get('current')) || 1)
            return send({ records: filtered.slice((page - 1) * size, page * size), total: filtered.length })
          }
          if (request.method === 'GET' && action === 'detail') {
            const product = products.find(item => item.id === url.searchParams.get('id'))
            return product ? send(product) : send({ message: '商品不存在' }, 404)
          }
          if (request.method !== 'POST') return send({ message: '不支持的请求' }, 405)
          if (action === 'add') {
            if (!body.name || !body.sku) return send({ message: '商品名称和编码必填' }, 400)
            const product = { ...selectedFields(body), id: String(nextId++), createTime: '2026-01-01 10:00:00' }
            products.push(product)
            return send(product)
          }
          if (action === 'update' || action === 'toggle') {
            const product = products.find(item => item.id === String(body.id))
            if (!product) return send({ message: '商品不存在' }, 404)
            if (action === 'toggle') {
              if (body.field !== 'status' || ![0, 1].includes(Number(body.value))) return send({ message: '无效状态' }, 400)
              product.status = Number(body.value)
            } else Object.assign(product, selectedFields(body))
            return send(product)
          }
          if (['remove', 'physical-remove', 'batch-delete', 'batch-physical-delete'].includes(action)) {
            if (!Array.isArray(body)) return send({ message: '商品编号必须为数组' }, 400)
            const ids = body.map(String)
            for (let index = products.length - 1; index >= 0; index--) {
              if (ids.includes(products[index].id)) products.splice(index, 1)
            }
            return send({ success: true })
          }
          return send({ message: '预览仅支持商品查询、新增、编辑、删除和状态切换' }, 501)
        } catch {
          return send({ message: '无效的预览请求' }, 400)
        }
      })
    }
  }
}
