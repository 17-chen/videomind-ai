import { spawn } from 'node:child_process';
import { lstat, cp, mkdtemp, mkdir, readdir, realpath, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { origins, browserEnvironment, copyBrowserSource } from './browser-sandbox.mjs';

const source = await realpath(fileURLToPath(new URL('..', import.meta.url)));
const sandbox = await mkdtemp(path.join(tmpdir(), 'videomind-browser-'));
if ((await realpath(sandbox)).startsWith(source + path.sep)) {
  await rm(sandbox, { recursive: true, force: true });
  throw new Error('Browser temporary directory must be outside the frontend source');
}
let artifacts = await mkdtemp(path.join(tmpdir(), 'videomind-browser-report-'));
if (process.env.VIDEOMIND_BROWSER_ARTIFACT_DIR) {
  const parent = path.resolve(process.env.VIDEOMIND_BROWSER_ARTIFACT_DIR);
  await mkdir(parent, { recursive: true });
  artifacts = await mkdtemp(path.join(parent, 'run-'));
}
const env = browserEnvironment(process.env, sandbox, artifacts);
const journey = process.argv.includes('--journey');
if (journey) Object.assign(env, {
  NEXT_PUBLIC_API_BASE_URL: '/api/v1', PREVIEW_ORIGIN: origins.appOrigin, PREVIEW_READ_ONLY: 'false',
  VIDEOMIND_JOURNEY: '1', PREVIEW_LOGIN_ONLY: 'true', NEXT_PUBLIC_SUPABASE_URL: origins.apiOrigin,
  NEXT_PUBLIC_SUPABASE_ANON_KEY: 'synthetic-only',
});
const npm = process.platform === 'win32' ? 'npm.cmd' : 'npm';
let active, interrupted = false;
const stop = signal => { interrupted = true; active?.kill(signal); };
process.on('SIGINT', stop);
process.on('SIGTERM', stop);
async function run(args, executable = npm) {
  if (interrupted) throw new Error('Browser checks interrupted');
  await new Promise((resolve, reject) => {
    active = spawn(executable, args, { cwd: sandbox, env, stdio: 'inherit' });
    active.once('error', reject);
    active.once('close', code => {
      active = undefined;
      if (code === 0 && !interrupted) resolve();
      else reject(new Error(`Browser check phase failed: ${args[0]} (${code})`));
    });
  });
}
try {
  await copyBrowserSource(source, sandbox);
  console.log(`Isolated browser workspace: ${sandbox}`);
  await run(['ci', '--no-audit', '--no-fund']);
  await run(['exec', '--no', '--', 'playwright', 'install', 'chromium', '--only-shell']);
  const unitFiles = (await readdir(path.join(sandbox, 'scripts')))
    .filter(name => name.endsWith('.test.mjs')).map(name => 'scripts/' + name);
  await run(['--test', ...unitFiles], process.execPath);
  await run(['run', 'build']);
  await run(['run', 'typecheck']);
  await run(['run', 'lint']);
  await cp(path.join(sandbox, '.next/static'), path.join(sandbox, '.next/standalone/.next/static'), { recursive: true });
  try {
    await cp(path.join(sandbox, 'public'), path.join(sandbox, '.next/standalone/public'), { recursive: true });
  } catch (error) { if (error.code !== 'ENOENT') throw error; }
  if (journey) {
    const backend = path.join(source, '..', 'backend');
    for (const name of ['app', 'scripts/video_worker.py', 'tests/browser_stack.py']) {
      await cp(path.join(backend, name), path.join(sandbox, 'backend', name), {
        recursive: true, filter: async file => !path.basename(file).startsWith('.env') &&
          path.basename(file) !== '__pycache__' && !(await lstat(file)).isSymbolicLink(),
      });
    }
  }
  await run(['exec', '--no', '--', 'playwright', 'test']);
  console.log(`Browser checks passed. Synthetic report: ${artifacts}`);
  await rm(sandbox, { recursive: true, force: true });
} catch (error) {
  console.error(error.message);
  console.error(`Isolated workspace retained for diagnosis: ${sandbox}`);
  process.exitCode = 1;
} finally {
  process.off('SIGINT', stop);
  process.off('SIGTERM', stop);
}
