type JsonRecord = Record<string, unknown>;

const SAFE_EVENT_FIELDS = new Set([
  "event_id",
  "timestamp",
  "platform",
  "level",
  "release",
  "environment",
  "sdk",
  "exception",
]);
const SAFE_FRAME_FIELDS = ["function", "module", "lineno", "colno", "in_app"];
const SAFE_LOG_FIELDS = new Set(["level", "message", "attributes", "severityNumber"]);

function asRecord(value: unknown): JsonRecord | null {
  return typeof value === "object" && value !== null && !Array.isArray(value)
    ? (value as JsonRecord)
    : null;
}

function scrubFrame(value: unknown): JsonRecord | null {
  const frame = asRecord(value);
  if (!frame) return null;

  const safeFrame: JsonRecord = {};
  for (const key of SAFE_FRAME_FIELDS) {
    const field = frame[key];
    if (typeof field === "string" || typeof field === "number" || typeof field === "boolean") {
      safeFrame[key] = field;
    }
  }
  return safeFrame;
}

export function scrubEvent<T>(event: T): T | null {
  const record = asRecord(event);
  const exception = record ? asRecord(record.exception) : null;
  if (!record || !exception || !Array.isArray(exception.values)) return null;

  const safeValues: JsonRecord[] = [];
  for (const rawValue of exception.values) {
    const value = asRecord(rawValue);
    if (!value) continue;

    const safeValue: JsonRecord = {};
    if (typeof value.type === "string") safeValue.type = value.type;
    safeValue.value = "<redacted>";

    const stacktrace = asRecord(value.stacktrace);
    if (stacktrace) {
      const frames = Array.isArray(stacktrace.frames) ? stacktrace.frames : [];
      safeValue.stacktrace = {
        frames: frames.map(scrubFrame).filter((frame): frame is JsonRecord => frame !== null),
      };
    }
    safeValues.push(safeValue);
  }
  if (safeValues.length === 0) return null;

  record.exception = { values: safeValues };
  for (const key of Object.keys(record)) {
    if (!SAFE_EVENT_FIELDS.has(key)) delete record[key];
  }
  return event;
}

export function shouldAllowTelemetry(
  status?: { state?: string; telemetry_enabled?: boolean } | null,
): boolean {
  if (!status || status.state === "setup") return false;
  return Boolean(status.telemetry_enabled);
}

export function scrubLog<T>(log: T): T | null {
  const record = asRecord(log);
  if (!record || record.message !== "frontend.started") return null;

  record.level = "info";
  record.message = "frontend.started";
  record.severityNumber = 9;
  record.attributes = {};
  for (const key of Object.keys(record)) {
    if (!SAFE_LOG_FIELDS.has(key)) delete record[key];
  }
  return log;
}
