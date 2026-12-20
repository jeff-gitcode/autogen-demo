import type { FinishedRun, Reporter, ReportFile } from 'e2e';
import fs from 'node:fs';
import path from 'node:path';

function label(name: string, value: string) {
  return { name, value };
}

function allureStatus(status: string): string {
  switch (status) {
    case 'passed': return 'passed';
    case 'failed': return 'failed';
    case 'skipped': return 'skipped';
    case 'interrupted': return 'broken';
    case 'flaky': return 'passed';
    default: return 'broken';
  }
}

function sizeOf(file: string): string | undefined {
  try { return `${fs.statSync(file).size} bytes`; } catch { return undefined; }
}

function attachmentsFor(run: FinishedRun, resultId: string): object[] {
  const out: object[] = [];
  const trace = run.traces.get(resultId);
  if (trace) {
    const file = path.resolve(run.projectRoot, trace);
    out.push({ name: 'e2e trace', type: 'text/markdown', source: `trace-${resultId.slice(0, 8)}.md` });
  }
  // e2e names result directories <slug>-<first 16 chars of result id>.
  const prefix = resultId.slice(0, 16);
  const dirs = fs.existsSync(run.artifactsRoot)
    ? fs.readdirSync(run.artifactsRoot).filter((entry) => entry.endsWith(`-${prefix}`))
    : [];
  for (const dir of dirs) {
    const root = path.join(run.artifactsRoot, dir);
    for (const attempt of fs.readdirSync(root)) {
      const videoDir = path.join(root, attempt, 'video');
      if (!fs.existsSync(videoDir)) continue;
      for (const entry of fs.readdirSync(videoDir)) {
        if (entry.endsWith('.webm') || entry.endsWith('.mp4')) {
          const file = path.join(videoDir, entry);
          out.push({
            name: `video ${entry}`,
            type: entry.endsWith('.mp4') ? 'video/mp4' : 'video/webm',
            source: `video-${resultId.slice(0, 8)}${path.extname(file)}`,
          });
        }
      }
    }
  }
  return out;
}

function resultToAllure(run: FinishedRun, result: any) {
  const first = result.attempts?.[0];
  const last = result.attempts?.at(-1);
  const start = first?.startedAt ?? run.report.run.startedAt;
  const stopMs = (Date.parse(start) || Date.parse(run.report.run.startedAt)) + (last?.durationMs ?? 0);
  const fail = last?.error;
  return {
    uuid: result.id,
    historyId: result.testId,
    testCaseId: result.testId,
    name: result.titlePath.join(' > '),
    fullName: `${result.file}::${result.titlePath.join(' > ')}`,
    status: allureStatus(result.status),
    statusDetails: fail ? { message: `${fail.code ?? ''}: ${fail.message ?? ''}`.trim() } : undefined,
    stage: 'finished',
    start: Date.parse(start),
    stop: stopMs,
    description: `Target: ${result.targetId} · file: ${result.file}`,
    labels: [
      label('suite', result.file),
      label('framework', 'e2e'),
      label('language', 'TypeScript'),
      label('target', String(result.targetId)),
      ...result.tags.map((tag: string) => label('tag', tag)),
    ],
    links: [],
    attachments: attachmentsFor(run, result.id),
  };
}

export const allureReporter: Reporter = {
  name: 'allure',
  reportFiles(run: FinishedRun): readonly ReportFile[] {
    const files: ReportFile[] = [];
    // Copy video attachments into outputDir so Allure resolves their sources.
    for (const result of (run.report.run as any).results ?? []) {
      if (result.kind !== 'test') continue;
      const prefix = String(result.id).slice(0, 16);
      const traceRel = run.traces.get(result.id);
      if (traceRel) {
        const src = path.resolve(run.projectRoot, traceRel);
        const dest = path.resolve(run.projectRoot, 'allure-results', `trace-${String(result.id).slice(0, 8)}.md`);
        fs.mkdirSync(path.dirname(dest), { recursive: true });
        if (fs.existsSync(src)) fs.copyFileSync(src, dest);
      }
      for (const dir of fs.existsSync(run.artifactsRoot) ? fs.readdirSync(run.artifactsRoot).filter((e) => e.endsWith(`-${prefix}`)) : []) {
        const root = path.join(run.artifactsRoot, dir);
        for (const attempt of fs.readdirSync(root)) {
          const vdir = path.join(root, attempt, 'video');
          if (!fs.existsSync(vdir)) continue;
          for (const entry of fs.readdirSync(vdir).filter((e) => e.endsWith('.webm') || e.endsWith('.mp4'))) {
            const dest = path.resolve(run.projectRoot, 'allure-results', `video-${String(result.id).slice(0, 8)}${path.extname(entry)}`);
            fs.mkdirSync(path.dirname(dest), { recursive: true });
            fs.copyFileSync(path.join(vdir, entry), dest);
          }
        }
      }
    }
    const results = (run.report.run as any).results ?? [];
    for (const result of results) {
      if (result.kind !== 'test') continue;
      const json = JSON.stringify(resultToAllure(run, result), null, 2);
      files.push({ path: `allure-results/${result.id}-result.json`, content: json });
    }
    if (files.length) {
      files.push({ path: 'allure-results/executor.json', content: JSON.stringify({
        name: 'e2e', type: 'e2e', buildName: `e2e ${run.report.run.id}`,
        reportName: 'AutoGen Todo user journey', status: run.status,
      }, null, 2) });
    }
    return files;
  },
  onSummary(rows, run) {
    const count = ((run.report.run as any).results ?? []).filter((r: any) => r.kind === 'test').length;
    if (count) console.log(`  allure   ${count} result(s) written to allure-results/${sizeOf('allure-results') ?? ''}`);
  },
};
