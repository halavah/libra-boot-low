import { spawnSync } from 'node:child_process'
import { fileURLToPath } from 'node:url'
import { dirname, resolve } from 'node:path'

const directory = dirname(fileURLToPath(import.meta.url))
const result = spawnSync(process.env.PYTHON || 'python3', [
  resolve(directory, '../../generator.py'),
  resolve(directory, 'catalog.yml'),
  resolve(directory, 'generated')
], { cwd: directory, stdio: 'inherit' })
process.exitCode = result.status ?? 1
