// Read-only Shopify queries. Never calls appFromIdentifiers, activeAppVersionRawResult,
// deploy, release, or any mutation. Stored metadata contains hashes, not config bodies.
import {Y as getClient} from '../node_modules/@shopify/cli/dist/chunk-F5HCSUXC.js';
import fs from 'node:fs/promises';
import path from 'node:path';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';

const args = process.argv.slice(2);
function option(flag, fallback) {
  const index = args.indexOf(flag);
  if (index < 0) return fallback;
  if (!args[index + 1] || args[index + 1].startsWith('--')) throw new Error(`Missing value for ${flag}`);
  return args[index + 1];
}
const baselineTag = option('--baseline-tag', 'delivery-dates-live-20261024');
const candidateTag = option('--candidate-tag', null);
const output = option('--output', null);
const expectedHandle = 'celeste-b2g1f-per-product';
const app = {id: 'gid://shopify/App/416899530753', organizationId: '190245340'};
const stable = value => value && typeof value === 'object'
  ? Array.isArray(value) ? value.map(stable)
    : Object.fromEntries(Object.keys(value).sort().map(key => [key, stable(value[key])]))
  : value;
const digest = value => crypto.createHash('sha256').update(JSON.stringify(stable(value))).digest('hex');

function sanitized(version) {
  return {
    versionTag: version.versionTag,
    versionId: version.uuid,
    modules: version.appModuleVersions.map(module => ({
      handle: module.registrationTitle,
      uid: module.registrationId,
      uuid: module.registrationUuid,
      type: module.type,
      target: module.target,
      configSha256: digest(module.config ?? {}),
      configKeySha256: Object.fromEntries(Object.entries(module.config ?? {})
        .sort(([a], [b]) => a.localeCompare(b)).map(([key, value]) => [key, digest(value)])),
    })).sort((a, b) => a.handle.localeCompare(b.handle)),
  };
}

const client = getClient();
const baseline = sanitized(await client.appVersionByTag(app, baselineTag));
let result = {observedAt: new Date().toISOString(), remoteReadOnly: true, baseline};
let failed = false;
if (candidateTag) {
  const candidate = sanitized(await client.appVersionByTag(app, candidateTag));
  const before = new Map(baseline.modules.map(module => [module.handle, module]));
  const after = new Map(candidate.modules.map(module => [module.handle, module]));
  const added = candidate.modules.filter(module => !before.has(module.handle)).map(module => module.handle);
  const removed = baseline.modules.filter(module => !after.has(module.handle)).map(module => module.handle);
  const changed = candidate.modules.filter(module => before.has(module.handle)).flatMap(module => {
    const previous = before.get(module.handle);
    const changedFields = ['uid', 'uuid', 'type', 'target', 'configSha256']
      .filter(key => previous[key] !== module[key]);
    if (!changedFields.length) return [];
    const configKeys = [...new Set([...Object.keys(previous.configKeySha256), ...Object.keys(module.configKeySha256)])]
      .filter(key => previous.configKeySha256[key] !== module.configKeySha256[key]).sort();
    return [{handle: module.handle, changedFields, changedConfigKeys: configKeys}];
  });
  const unexpectedChanges = changed.filter(module => module.handle !== expectedHandle);
  const expectedFunctionChanged = changed.some(module => module.handle === expectedHandle);
  const passes = added.length === 0 && removed.length === 0 && unexpectedChanges.length === 0 && expectedFunctionChanged;
  result = {...result, candidate, comparison: {expectedHandle, added, removed, changed,
    unexpectedChanges, expectedFunctionChanged, passes,
    note: 'A changed module_id or script_path is reported, never silently ignored. Review any generated-asset differences before release.'}};
  failed = !passes;
}
if (output) {
  const outputPath = path.resolve(path.dirname(fileURLToPath(import.meta.url)), output);
  await fs.writeFile(outputPath, JSON.stringify(result, null, 2) + '\n');
  console.log(JSON.stringify({output: outputPath, baseline: baseline.versionTag,
    baselineModuleCount: baseline.modules.length, ...(result.comparison ?? {})}, null, 2));
} else {
  console.log(JSON.stringify(result, null, 2));
}
if (failed) process.exitCode = 2;
