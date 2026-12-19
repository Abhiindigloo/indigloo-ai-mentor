# Firebase Android development bootstrap

This is configuration staging for the existing Kotlin app (`co.indigloo.mentor`), not a network release. Use a dedicated **development** Firebase project and a registered Android app with that package name. Never reuse the LoopRush project or place real learner data in development.

## Stage an environment-specific configuration locally

From the canonical repository root, with the Firebase CLI authenticated as an authorized developer:

```bash
npx -y firebase-tools@latest apps:list --project <DEV_PROJECT_ID>
(
  set -eu
  umask 077
  config="$(mktemp)"
  trap 'rm -f "$config"' EXIT
  npx -y firebase-tools@latest apps:sdkconfig ANDROID <ANDROID_FIREBASE_APP_ID> --project <DEV_PROJECT_ID> > "$config"
  python3 scripts/install_firebase_android_config.py \
    --config "$config" \
    --project-id <DEV_PROJECT_ID> \
    --app-id <ANDROID_FIREBASE_APP_ID>
)
```

Replace all placeholders with the values from the dedicated development project. The helper checks the returned project's ID, Firebase app ID, and Android package before staging `apps/android/app/google-services.json`. It refuses to overwrite a different configuration; an identical retry is safe. Delete the downloaded temporary file after installation. The generated config is intentionally gitignored: do not commit it, service account keys, or App Check debug tokens. Keep production configuration separate.

Validation (no network or credentials required):

```bash
python3 -m unittest discover -s scripts -p test_install_firebase_android_config.py
```

## Runtime integration is a separate gated change

- Do not restore `INTERNET` or `ACCESS_NETWORK_STATE` in this bootstrap. The default build still needs no Firebase configuration file and must run offline, including inference, lessons and local persistence.
- Before adding the Google services Gradle plugin, resolve and pin its current compatible version from [Google Maven metadata](https://dl.google.com/dl/android/maven2/com/google/gms/google-services/maven-metadata.xml); verify compatibility with the repository's Android Gradle Plugin and Kotlin versions. Resolve and pin any Firebase BoM from official Google Maven metadata as well. Don't add unverified dependency versions or make public/offline CI depend on environment-specific config.
- Do not introduce a second identity system or replace the existing FastAPI account/sync contract without an approved architecture decision. If Firebase Auth is selected, design and test ID token verification, learner identity mapping, token storage, deletion and consent handling first. Keep a usable offline guest path.
- Gate G-NET must pass before network-enabled releases; Gate G4 must pass before any pilot with real students. Explicitly review merged manifest permissions and WebView restrictions; no student PII, raw prompts, OCR images, access tokens or model outputs should be sent to diagnostics by default.
- Only initialize the chosen synchronization datastore and authentication providers once the data model and security rules are reviewed. Default deny, user/tenant isolation, emulator tests, and App Check enforcement are required before student data is accepted. Crash reporting/analytics and remote configuration need privacy and cost review; keep disabled until explicitly approved.

## Acceptance criteria for this bootstrap

- Correct Firebase project/app/package validation and fail-closed handling of incorrect configurations.
- No environment-specific Firebase config or private credentials committed.
- No changes to the existing network permissions, Gradle dependencies, inference path, account logic, or offline build behavior.
- Future runtime PR is tested against both offline and explicitly authorized development builds before a human merge.

See [Migration plan](MIGRATION_PLAN.md) and [pre-pilot safety](SAFETY.md).
