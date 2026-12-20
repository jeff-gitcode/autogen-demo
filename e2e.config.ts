import type { E2EConfig } from 'e2e';
import { web } from '@e2e-dev/web';
import { allureReporter } from './e2e.allure-reporter.js';

export default {
  video: 'on',
  trace: 'on',
  reporters: ['list', allureReporter],
  targets: [{
    engine: web(),
    app: {
      url: process.env.APP_URL ?? 'http://localhost:3000',
      // Or let the runner start the dev server:
      // command: { executable: 'npm', args: ['run', 'dev'] },
    },
  }],
} satisfies E2EConfig;
