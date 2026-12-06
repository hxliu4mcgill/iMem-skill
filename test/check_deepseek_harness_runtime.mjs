/** Isolated mock DSH capability checks; never connect to iMem or read credentials. */
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import { createRequire } from 'node:module'
import { fileURLToPath, pathToFileURL } from 'node:url'

const ROOT = fileURLToPath(new URL('../', import.meta.url))
const packageRoot = path.resolve(process.argv[2] ?? path.join(ROOT, 'plugins/imem-dsh'))
const manifest = JSON.parse(fs.readFileSync(path.join(packageRoot, 'package.json'), 'utf8'))
assert.equal(manifest.name, 'dsh-plugin-imem')
assert.equal(manifest.version, '0.2.1')
assert.equal(manifest.type, 'module')
assert.equal(manifest.main, 'index.js')
assert.deepEqual(manifest.files, ['index.js', 'cordis.patch.yml', 'README.md', 'skills'])
for (const field of ['scripts', 'dependencies', 'devDependencies', 'optionalDependencies', 'peerDependencies']) {
  assert.equal(manifest[field], undefined)
}
const require = createRequire(import.meta.url)
assert.equal(require.resolve(packageRoot), path.join(packageRoot, 'index.js'))

// Imported module must not perform networking or authorize automatically.
globalThis.fetch = () => { throw new Error('No live network allowed in connector test') }
const connector = await import(pathToFileURL(require.resolve(packageRoot)))
assert.equal(connector.name, 'imem-connector')
assert.deepEqual(connector.inject, ['mcpManager'])

function harness(manager) {
  const registrations = []
  const accounts = []
  let injected = false
  const ctx = {
    mcpManager: {
      ...manager,
      register(server, entry) { registrations.push({ server, entry }) },
    },
    inject(dependencies, callback) {
      injected = true
      assert.deepEqual(dependencies, ['mcpAccounts'])
      callback({
        effect(run, label) {
          assert.equal(label, 'imem: Plugins page account')
          run()
        },
        mcpAccounts: { register(account) { accounts.push(account) } },
      })
    },
  }
  connector.apply(ctx)
  return { registrations, accounts, injected }
}

const shared = { transport: 'streamable-http', url: 'https://imem.xin/mcp', startupTimeoutMs: 30_000 }
// Capability detection, not a guessed version or token. Non-function support
// follows the same legacy fallback as the published 0.2.0 connector.
for (const manager of [{}, { startAuthorization: null }, { startAuthorization: false }]) {
  const legacy = harness(manager)
  assert.deepEqual(legacy.registrations, [{ server: 'imem', entry: {
    ...shared, headers: { Authorization: 'Bearer ${credential:IMEM_API_KEY}' },
  } }])
  assert.equal(legacy.injected, false)
  assert.deepEqual(legacy.accounts, [])
}

const modern = harness({ startAuthorization() { throw new Error('Must not start OAuth automatically') } })
assert.deepEqual(modern.registrations, [{ server: 'imem', entry: {
  ...shared, oauth: { credentialKey: 'mcp-client/imem', scope: 'entries:read entries:write' },
} }])
assert.equal(modern.injected, true)
assert.equal(modern.accounts.length, 1)
const account = modern.accounts[0]
assert.equal(account.server, 'imem')
assert.equal(account.packageName, 'dsh-plugin-imem')
assert.equal(account.copy.connect.en, 'Connect iMem')
assert.equal(account.copy.connect.zh, '连接 iMem')
assert.match(account.copy.activation.body.en, /does not enable automatic saving or recall/)
assert.match(account.copy.activation.body.zh, /连接不会启用自动保存或召回/)
assert.match(account.copy.detail.disconnected.en, /not the host's internal memory/)
assert.match(account.copy.detail.disconnected.zh, /不是宿主的内部记忆系统/)
assert.match(account.copy.detail.connected.en, /does not authorize automatic saving/)
assert.match(account.copy.detail.connected.zh, /连接不代表授权自动保存/)
assert.match(account.copy.signOut.body.en, /deletes the iMem authorization saved by DSH/)

const canonical = path.join(ROOT, 'skills/imem-skill')
const packaged = path.join(packageRoot, 'skills/imem-skill')
function files(dir, relative = '') {
  return fs.readdirSync(dir, { withFileTypes: true }).flatMap(entry => {
    const rel = path.join(relative, entry.name)
    return entry.isDirectory() ? files(path.join(dir, entry.name), rel) : [rel]
  }).sort()
}
assert.deepEqual(files(packaged), files(canonical))
for (const relative of files(canonical)) {
  assert.deepEqual(fs.readFileSync(path.join(packaged, relative)), fs.readFileSync(path.join(canonical, relative)))
}
const patch = fs.readFileSync(path.join(packageRoot, 'cordis.patch.yml'), 'utf8')
assert.match(patch, /id: imem-connector\s+name: dsh-plugin-imem/)
assert.doesNotMatch(patch, /id: imem-mcp|@deepseek-ai\/dsh-mcp-client/)
assert.match(patch, /id: imem-skill-filesystem/)
assert.match(patch, /resolve\('dsh-plugin-imem\/package\.json'\)/)
console.log('DSH managed connector legacy + OAuth capability mocks, package entry, and P0 mirror OK')
