import assert from "node:assert/strict";
import test from "node:test";
import { scrubEvent, scrubLog, shouldAllowTelemetry } from "../src/lib/sentryPrivacy.ts";

test("Sentry errors exclude user, request, document, and local path data", () => {
  const event = {
    event_id: "event-id",
    timestamp: 1,
    platform: "javascript",
    message: "Private document text",
    request: { url: "http://127.0.0.1/api/documents?token=secret" },
    user: { id: "local-user" },
    extra: { document: "account-123" },
    exception: {
      values: [
        {
          type: "Error",
          value: "Private document text",
          stacktrace: {
            frames: [
              {
                filename: "C:\\Users\\person\\archive.pdf",
                abs_path: "C:\\Users\\person\\archive.pdf",
                function: "renderDocument",
                module: "src.views.document",
                lineno: 12,
                colno: 4,
                in_app: true,
                vars: { documentText: "account-123" },
              },
            ],
          },
        },
      ],
    },
  };

  assert.equal(scrubEvent(event), event);
  const serialized = JSON.stringify(event);
  assert.ok(serialized.includes('"type":"Error"'));
  assert.ok(serialized.includes('"value":"<redacted>"'));
  assert.ok(serialized.includes('"function":"renderDocument"'));
  assert.ok(!serialized.includes("Private document"));
  assert.ok(!serialized.includes("archive.pdf"));
  assert.ok(!serialized.includes("account-123"));
  assert.ok(!serialized.includes("token=secret"));
});

test("Sentry logs allow only the static startup message", () => {
  const log = {
    level: "info",
    message: "frontend.started",
    severityNumber: 9,
    attributes: { documentText: "private" },
  };

  assert.equal(scrubLog(log), log);
  assert.deepEqual(log.attributes, {});
  assert.equal(scrubLog({ level: "info", message: "opened archive.pdf" }), null);
});

test("Telemetry stays disabled before Gate setup completes and respects opt-out", () => {
  assert.equal(shouldAllowTelemetry(undefined), false);
  assert.equal(shouldAllowTelemetry(null), false);
  assert.equal(shouldAllowTelemetry({ state: "setup", telemetry_enabled: true }), false);
  assert.equal(shouldAllowTelemetry({ state: "setup", telemetry_enabled: false }), false);
  assert.equal(shouldAllowTelemetry({ state: "locked", telemetry_enabled: true }), true);
  assert.equal(shouldAllowTelemetry({ state: "locked", telemetry_enabled: false }), false);
  assert.equal(shouldAllowTelemetry({ state: "ready", telemetry_enabled: true }), true);
  assert.equal(shouldAllowTelemetry({ state: "ready", telemetry_enabled: false }), false);
});
