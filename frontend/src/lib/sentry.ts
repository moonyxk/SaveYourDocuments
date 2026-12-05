import * as Sentry from "@sentry/react";
import packageJson from "../../package.json";
import { scrubEvent, scrubLog } from "./sentryPrivacy";

const DEFAULT_DSN =
  "https://ae8dc9378d430e447a527c882c31904d@o4512549862637568.ingest.de.sentry.io/4512551500578897";
const dsn = import.meta.env.VITE_SENTRY_DSN ?? (import.meta.env.PROD ? DEFAULT_DSN : "");
const spotlightUrl = import.meta.env.VITE_SENTRY_SPOTLIGHT;
const release = `save-your-documents@${packageJson.version}`;

if (dsn || spotlightUrl) {
  Sentry.init({
    dsn: dsn || undefined,
    release,
    environment: import.meta.env.MODE,
    integrations: spotlightUrl
      ? [Sentry.spotlightBrowserIntegration({ sidecarUrl: spotlightUrl })]
      : [],
    maxBreadcrumbs: 0,
    beforeBreadcrumb: () => null,
    beforeSend: scrubEvent,
    beforeSendLog: scrubLog,
    dataCollection: {
      userInfo: false,
      cookies: false,
      httpHeaders: false,
      httpBodies: [],
      urlQueryParams: false,
      graphQL: { document: false, variables: false },
      genAI: { inputs: false, outputs: false },
      mcp: { inputs: false, outputs: false },
      databaseQueryData: false,
      queues: false,
      stackFrameVariables: false,
      frameContextLines: 0,
    },
  });
  Sentry.logger.info("frontend.started");
}
