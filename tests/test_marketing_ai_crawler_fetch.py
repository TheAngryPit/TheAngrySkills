import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/mirrors-marketing/marketing-ai-seo/scripts/check-ai-crawlers.mjs"
TEST_PROGRAM = r"""
import assert from 'node:assert/strict';
import test from 'node:test';

const { parseArgs, runAudit } = await import(process.argv[1]);
const site = 'https://site.invalid';
const options = flags => parseArgs([site, '--bots', 'GPTBot', ...flags]);
const robotsText = 'User-agent: *\nDisallow: /hidden\n';

function watchedBody(chunk) {
  let pulls = 0;
  let cancelled = 0;
  const stream = new ReadableStream({
    pull(controller) {
      pulls++;
      controller.enqueue(new TextEncoder().encode(chunk));
    },
    cancel() { cancelled++; },
  });
  return { stream, counts: () => ({ pulls, cancelled }) };
}

test('relative redirects keep the selected origin, timeout and user agent', async () => {
  const calls = [];
  const redirected = watchedBody('redirect body');
  const output = await runAudit(options(['--path', '/hidden']), {
    fetchImpl: async (url, opts) => {
      calls.push({ url, opts });
      return calls.length === 1
        ? new Response(redirected.stream, { status: 301, headers: { location: '/robots-current.txt' } })
        : new Response(robotsText);
    },
  });
  assert.equal(redirected.counts().cancelled, 1);
  assert.deepEqual(calls.map(x => x.url), [site + '/robots.txt', site + '/robots-current.txt']);
  assert.ok(calls.every(x => x.opts.redirect === 'manual'));
  assert.equal(calls[0].opts.signal, calls[1].opts.signal);
  assert.equal(calls[0].opts.headers['user-agent'], calls[1].opts.headers['user-agent']);
  assert.equal(output.results[0].robots.status, 'disallowed');
});

test('out-of-origin and non-HTTP redirects are findings without a second request', async () => {
  for (const location of ['https://other.invalid/', 'http://site.invalid/', 'blob:https://site.invalid/example']) {
    const calls = [];
    const output = await runAudit(options([]), {
      fetchImpl: async url => {
        calls.push(url);
        return new Response(null, { status: 302, headers: { location } });
      },
    });
    assert.deepEqual(calls, [site + '/robots.txt']);
    assert.equal(output.robots.outcome, 'fetch-error');
    assert.match(output.robots.error, /Redirect left the explicitly selected origin/);
    assert.equal(output.results[0].robots.status, 'unknown');
  }
});

test('redirect chains stop after five follows', async () => {
  let calls = 0;
  const output = await runAudit(options([]), {
    fetchImpl: async () => {
      calls++;
      return new Response(null, { status: 307, headers: { location: '/robots.txt' } });
    },
  });
  assert.equal(calls, 6);
  assert.match(output.robots.error, /Too many redirects/);
});

test('a remote robots body must fit completely even without a size header', async () => {
  const body = watchedBody('x'.repeat(256 * 1024));
  const output = await runAudit(options([]), {
    fetchImpl: async () => new Response(body.stream),
  });
  assert.match(output.robots.error, /robots.txt exceeds 512000 bytes/);
  assert.equal(output.results[0].robots.status, 'unknown');
  assert.equal(body.counts().cancelled, 1);
});

test('a missing robots file stays an implicit allow and its response is discarded', async () => {
  const body = watchedBody('ignored error page');
  const output = await runAudit(options([]), {
    fetchImpl: async () => new Response(body.stream, { status: 404 }),
  });
  assert.equal(output.robots.outcome, 'missing');
  assert.equal(output.results[0].robots.status, 'allowed');
  assert.equal(body.counts().cancelled, 1);
});

test('page probes inspect the first 4 KiB and cancel the remaining stream', async () => {
  const body = watchedBody('verify you are human' + 'x'.repeat(4096));
  const output = await runAudit(options(['--robots-file', 'fixture.txt', '--probe-url', 'https://sample.invalid/']), {
    readFileImpl: () => robotsText,
    fetchImpl: async (url, opts) => {
      assert.equal(url, 'https://sample.invalid/');
      assert.equal(opts.redirect, 'manual');
      return new Response(body.stream);
    },
  });
  assert.equal(output.results[0].probe.outcome, 'challenged');
  assert.equal(output.results[0].discrepancy, true);
  assert.equal(body.counts().cancelled, 1);
  assert.ok(body.counts().pulls <= 2);
});

test('unsupported URL protocols and credentials fail before any request', async () => {
  const noFetch = { fetchImpl: () => assert.fail('Unexpected request') };
  await assert.rejects(runAudit(options(['--url', 'https://name:fixture@site.invalid/']), noFetch), /Target URL must not include credentials/);
  await assert.rejects(runAudit(options(['--url', 'ftp://site.invalid/']), noFetch), /Unsupported URL protocol/);
});

test('a timed-out fetch is a finding', async () => {
  const output = await runAudit(options(['--timeout', '10']), {
    fetchImpl: async (url, { signal }) => new Promise((resolve, reject) => {
      signal.addEventListener('abort', () => reject(signal.reason), { once: true });
    }),
  });
  assert.equal(output.robots.outcome, 'fetch-error');
  assert.match(output.robots.error, /timeout after 10ms/);
});
"""


def test_generated_ai_crawler_enforces_fetch_limits():
    result = subprocess.run(
        ["node", "--input-type=module", "--eval", TEST_PROGRAM, SCRIPT.as_uri()],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stdout + result.stderr
