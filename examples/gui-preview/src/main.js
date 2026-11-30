import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import * as icons from '@element-plus/icons-vue'
import 'element-plus/dist/index.css'
import zhCn from 'element-plus/es/locale/lang/zh-cn'
import App from './App.vue'
import GFormSearch from './components/GFormSearch.vue'
import GFormAdd from './components/GFormAdd.vue'
import GTable from './components/GTable.vue'
import GPagination from './components/GPagination.vue'
import GOperation from './components/GOperation.vue'
import GBack from './components/GBack.vue'
import './style.css'

const app = createApp(App).use(ElementPlus, { locale: zhCn })
for (const [name, component] of Object.entries(icons)) app.component(name, component)
for (const [name, component] of Object.entries({ GFormSearch, GFormAdd, GTable, GPagination, GOperation, GBack })) {
  app.component(name, component)
}
app.mount('#app')
