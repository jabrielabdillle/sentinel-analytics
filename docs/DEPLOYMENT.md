# Free deployment

GitHub Pages serves the React dashboard and a synthetic holdout snapshot. The Pages workflow regenerates data, trains models, builds the site and runs Playwright before uploading. Only main deploys. Repository Settings → Pages → Source must be GitHub Actions.

Expected URL after successful deployment: https://jabrielabdillle.github.io/sentinel-analytics/. A written URL is not deployment evidence; verify the completed workflow and live page.

PostgreSQL and FastAPI are local-only services. Browser investigation decisions are session-only; the public site does not persist cases to a backend. Model inference in the dashboard uses exported scores. The API separately supports scoring supplied pre-event features.

No Azure resources are provisioned. Azure Database for PostgreSQL and always-on compute cannot be assumed permanently free; an Azure deployment is deliberately deferred. Docker Compose is the portable local alternative. GitHub public-repository Actions and Pages are used without paid services.

A future production deployment needs authentication, authorization, encrypted secrets, retention controls, operational monitoring and independent model validation. This project does not claim those guarantees.

Verified 2026-12-12: main deployment run 48938047677 succeeded and the live dashboard loaded in Chrome. Setting capacity to zero produced zero reviews and zero modeled benefit.
