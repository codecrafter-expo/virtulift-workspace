// Local-only validation. No Shopify requests, deployment, or file mutation outside this folder.
import {readFileSync, writeFileSync, readdirSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
import {resolve} from 'node:path';
import {spawnSync} from 'node:child_process';

const here = fileURLToPath(new URL('.', import.meta.url));
const app = resolve(here, '../../../../celeste-checkout-functions');
const original = resolve(app, 'extensions/celeste-b2g1f-per-product');
const require = createRequire(resolve(app, 'package.json'));
const {buildSchema, parse, validate} = require('graphql');
const sha = path => createHash('sha256').update(readFileSync(path)).digest('hex');
const baselineFiles = ['index.js','cart_lines_discounts_generate_run.js','mixmatch.mjs','v10-bundles.mjs'];
const unchanged = baselineFiles.map(file => ({
  file, originalSha256: sha(resolve(original,'src',file)), stagedSha256: sha(resolve(here,'src',file)),
}));
const schema = buildSchema(readFileSync(resolve(original, 'schema.graphql'), 'utf8'));
const query = parse(readFileSync(resolve(here, 'src/cart_lines_discounts_generate_run.graphql'), 'utf8'));
const queryErrors = validate(schema, query).map(e => e.message);
const files = readdirSync(resolve(here,'tests')).filter(f=>f.endsWith('.test.mjs')).map(f=>resolve(here,'tests',f));
const tests = spawnSync(process.execPath, ['--test', '--test-reporter=tap', ...files], {encoding:'utf8', cwd:here});
writeFileSync(resolve(here,'test-results.tap'), tests.stdout + tests.stderr, 'utf8');
const report = {
  validatedAt: new Date().toISOString(),
  scope: 'Local staged source and snapshots only; not a remote deployment or checkout test',
  productId: 'gid://shopify/Product/8065696399411',
  trustedVariantCount: 99,
  graphqlSchemaValidation: {passed: queryErrors.length === 0, errors:queryErrors},
  copiedBaselineFiles: unchanged,
  baselineFilesUnchanged: unchanged.every(x=>x.originalSha256===x.stagedSha256),
  tests: {exitCode:tests.status, summary:tests.stdout.split('\n').filter(line=>/^# (tests|pass|fail|skipped|cancelled) /.test(line))},
  originalRunSha256: sha(resolve(original,'src/run.mjs')),
  originalQuerySha256: sha(resolve(original,'src/cart_lines_discounts_generate_run.graphql')),
  runtimeFiles: ['run.mjs','tank-trio.mjs','tank-trio-config.mjs','cart_lines_discounts_generate_run.graphql'].map(file=>({file,sha256:sha(resolve(here,'src',file))})),
  fulfillment: {rows:99, status:'UNVERIFIED_IN_AUTODS'},
  deployed:false,
};
report.passed = report.graphqlSchemaValidation.passed && report.baselineFilesUnchanged && tests.status === 0;
writeFileSync(resolve(here,'validation.json'), JSON.stringify(report,null,2)+'\n','utf8');
console.log(JSON.stringify({passed:report.passed, graphqlErrors:queryErrors, tests:report.tests, unchangedBaselineFiles:report.baselineFilesUnchanged},null,2));
process.exitCode = report.passed ? 0 : 1;
