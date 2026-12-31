// Only the pinned, reviewed test modules are staged next to this entry point.
// A broken subject must fail before the suite, never count as a detection.
import './subject.mjs';

try {
  await import('./test.mjs');
} catch {
  process.exitCode = 42;
}
