// Read-only remote verification; writes only a local hash report.
import {Y as getClient} from '../node_modules/@shopify/cli/dist/chunk-F5HCSUXC.js';
import fs from 'node:fs/promises';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const app = {id: 'gid://shopify/App/416899530753', organizationId: '190245340'};
const tags = ['delivery-dates-live-20261024', 'v10-cart-20261110'];
const client = getClient();
const versions = await Promise.all(tags.map(tag => client.appVersionByTag(app, tag)));
const stable = value => value && typeof value === 'object'
  ? Array.isArray(value) ? value.map(stable)
    : Object.fromEntries(Object.keys(value).sort().map(key => [key, stable(value[key])]))
  : value;
const equal = (a, b) => JSON.stringify(stable(a)) === JSON.stringify(stable(b));
const sha256 = value => crypto.createHash('sha256').update(value).digest('hex');

function normalized(value, versionTag, key = '') {
  if (typeof value === 'string' && ['script_path', 'compressed_script_path'].includes(key)) {
    if (!value.startsWith('partners-extensions-scripts-bucket/ui_extension/handle/') ||
        !value.includes(`/version/${versionTag}/`)) throw new Error(`Unexpected ${key} structure`);
    return value.replace(`/version/${versionTag}/`, '/version/__VERSION__/');
  }
  if (Array.isArray(value)) return value.map(item => normalized(item, versionTag));
  if (value && typeof value === 'object') return Object.fromEntries(Object.entries(value)
    .map(([childKey, child]) => [childKey, normalized(child, versionTag, childKey)]));
  return value;
}

async function getAsset(relativePath) {
  const url = new URL(relativePath, 'https://extensions.shopifycdn.com/');
  if (url.origin !== 'https://extensions.shopifycdn.com') throw new Error('Unexpected asset origin');
  const response = await fetch(url, {headers: {'Accept-Encoding': 'identity'}, signal: AbortSignal.timeout(30000)});
  if (!response.ok) throw new Error(`Asset HTTP ${response.status}`);
  if (new URL(response.url).origin !== url.origin) throw new Error('Unexpected asset redirect');
  const data = Buffer.from(await response.arrayBuffer());
  return {bytes: data.length, sha256: sha256(data), contentType: response.headers.get('content-type'),
    contentEncoding: response.headers.get('content-encoding')};
}

const activeUI = versions[0].appModuleVersions.filter(module => module.type === 'ui_extension');
const candidateUI = versions[1].appModuleVersions.filter(module => module.type === 'ui_extension');
const missing = activeUI.filter(module => !candidateUI.some(other => other.registrationTitle === module.registrationTitle));
const unexpected = candidateUI.filter(module => !activeUI.some(other => other.registrationTitle === module.registrationTitle));
const results = [];
// Two modules at a time, four source downloads per batch.
for (let index = 0; index < activeUI.length; index += 2) {
  results.push(...await Promise.all(activeUI.slice(index, index + 2).map(async before => {
    const after = candidateUI.find(module => module.registrationTitle === before.registrationTitle);
    if (!after) return {handle: before.registrationTitle, passes: false, reason: 'missing candidate module'};
    const identityEqual = ['registrationId', 'registrationUuid', 'type', 'target']
      .every(key => before[key] === after[key]);
    const configOnlyVersionPathChanged = equal(normalized(before.config, tags[0]), normalized(after.config, tags[1]));
    const [activeAsset, candidateAsset] = await Promise.all([
      getAsset(before.config.script_path), getAsset(after.config.script_path),
    ]);
    const sourceBytesEqual = activeAsset.bytes === candidateAsset.bytes && activeAsset.sha256 === candidateAsset.sha256;
    const basenameEqual = before.config.script_path.split('/').pop() === after.config.script_path.split('/').pop();
    return {handle: before.registrationTitle, identityEqual, configOnlyVersionPathChanged, basenameEqual,
      activeAsset, candidateAsset, sourceBytesEqual,
      passes: identityEqual && configOnlyVersionPathChanged && basenameEqual && sourceBytesEqual};
  })));
}
const report = {observedAt: new Date().toISOString(), remoteReadOnly: true,
  baseline: {tag: versions[0].versionTag, id: versions[0].uuid},
  candidate: {tag: versions[1].versionTag, id: versions[1].uuid},
  normalization: 'Only exact version tag segment in script_path/compressed_script_path fields, recursively including extension_points.',
  missing: missing.map(module => module.registrationTitle), unexpected: unexpected.map(module => module.registrationTitle),
  results, passes: !missing.length && !unexpected.length && results.every(result => result.passes)};
const output = new URL('./ui-asset-relocation-audit.json', import.meta.url);
await fs.writeFile(output, JSON.stringify(report, null, 2) + '\n');
console.log(JSON.stringify({output: fileURLToPath(output), moduleCount: results.length,
  passes: report.passes, results: results.map(result => ({handle: result.handle, passes: result.passes,
    sourceBytesEqual: result.sourceBytesEqual, configOnlyVersionPathChanged: result.configOnlyVersionPathChanged}))}, null, 2));
if (!report.passes) process.exitCode = 2;
