# GLOBAL FUTURE INTELLIGENCE (GFI) V1.0

Starter source package for a global + Sri Lanka event monitoring and forecasting platform.

## Architecture
- `backend/`: FastAPI API, PostgreSQL schema, source/event/prediction endpoints.
- `frontend/`: Flutter application targeting Android APK and Windows EXE.
- `deployment/`: Docker Compose for API + PostgreSQL + Redis.
- `scripts/`: one-click build helpers for Windows.

## Important
This is the initial runnable foundation, not a completed operational forecasting product.
Live predictions require configured data-source credentials, validated ingestion connectors,
historical datasets, trained/calibrated models, and ongoing evaluation. Probability values
must not be invented or displayed as verified forecasts.

## Quick start (Windows)
1. Install Python 3.11+, Docker Desktop, Flutter SDK, and Git.
2. Copy `backend/.env.example` to `backend/.env`.
3. Run `scripts/START_BACKEND.bat`.
4. In another terminal, run `scripts/START_FRONTEND.bat`.
5. Configure API URL in `frontend/lib/config.dart`.

## Build
- Android: `scripts/BUILD_ANDROID_APK_ONE_CLICK.bat`
- Windows: `scripts/BUILD_WINDOWS_EXE_ONE_CLICK.bat`

These scripts compile only when Flutter SDK and required platform toolchains are installed.
They do not bundle or create a working installer automatically.

## Security
Set a strong `GFI_SECRET_KEY`, restrict CORS in production, use HTTPS, keep API keys
outside source control, and use managed backups. Do not expose PostgreSQL publicly.

## GitHub Actions
See `GITHUB_BUILD_GUIDE_SI.md`. The workflow in `.github/workflows/build-release.yml` builds Android APK and Windows EXE artifacts on manual run or version tag push.
