import { existsSync, copyFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const scriptDirectory = dirname(fileURLToPath(import.meta.url));
const repositoryRoot = resolve(scriptDirectory, '..');
const frontendDirectory = join(repositoryRoot, 'frontend');
const frontendPackage = join(frontendDirectory, 'package.json');
const frontendLock = join(frontendDirectory, 'package-lock.json');
const expoPackage = join(frontendDirectory, 'node_modules', 'expo', 'package.json');
const environmentFile = join(frontendDirectory, '.env');
const environmentExample = join(frontendDirectory, '.env.example');
const requestedTask = process.argv[2] ?? 'start:web';
const npmCli = process.env.npm_execpath;

if (!npmCli) {
  console.error('npm could not be located. Run this through "npm start".');
  process.exit(1);
}

const [nodeMajor, nodeMinor] = process.versions.node
  .split('.')
  .map((part) => Number(part));
if (nodeMajor < 20 || (nodeMajor === 20 && nodeMinor < 19)) {
  console.error(
    `Node.js ${process.versions.node} is unsupported. Use Node.js 20.19 or newer.`,
  );
  process.exit(1);
}

if (!existsSync(frontendPackage) || !existsSync(frontendLock)) {
  console.error('frontend/package.json or package-lock.json is missing.');
  process.exit(1);
}

function runNpm(argumentsList) {
  const result = spawnSync(process.execPath, [npmCli, ...argumentsList], {
    cwd: repositoryRoot,
    env: process.env,
    stdio: 'inherit',
  });
  if (result.error) {
    console.error(result.error.message);
    process.exit(1);
  }
  if (result.status !== 0) {
    process.exit(result.status ?? 1);
  }
}

if (!existsSync(expoPackage)) {
  console.log('Installing the locked frontend dependencies...');
  runNpm([
    '--prefix',
    frontendDirectory,
    'ci',
    '--no-audit',
    '--no-fund',
  ]);
}

if (!existsSync(environmentFile)) {
  copyFileSync(environmentExample, environmentFile);
  console.log('Created frontend/.env from frontend/.env.example.');
}

if (requestedTask === 'setup') {
  console.log('WeaX frontend setup is complete.');
  process.exit(0);
}

const taskCommands = new Map([
  ['start:web', ['--prefix', frontendDirectory, 'run', 'start:web']],
  ['start:mobile', ['--prefix', frontendDirectory, 'run', 'start:mobile']],
  ['test', ['--prefix', frontendDirectory, 'test']],
  ['lint', ['--prefix', frontendDirectory, 'run', 'lint']],
]);
if (!taskCommands.has(requestedTask)) {
  console.error(`Unknown frontend task: ${requestedTask}`);
  process.exit(1);
}

runNpm(taskCommands.get(requestedTask));
