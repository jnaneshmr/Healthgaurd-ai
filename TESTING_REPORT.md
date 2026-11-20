# HealthGuard AI — Testing and Quality Audit

**Audit date:** 2026-11-20  
**Environment:** Windows, Python 3.12.9, repository dependencies installed  
**Scope:** Repository inspection, automated tests, isolated FastAPI runtime, Streamlit browser flows, saved model inference, SQLite persistence, and security review. Synthetic inputs only.

> Research prototype. Not a medical device. Not for clinical use.

## Executive summary

The application starts and both saved prediction pipelines load. The 35-test suite passed on all three runs. All documented API operations were exercised, and both synthetic browser assessments returned model predictions and explanations that were stored in an isolated QA database. The home page, assessment pages, model comparison, model cards, and roadmap rendered in a real browser. Mobile and tablet checks found no horizontal overflow.

This is suitable for a **controlled local demonstration using synthetic data**. It is not ready for deployment with real health information: the API has no authentication or authorization, and prediction inputs are stored in plain SQLite. Existing model reports also show low diabetes recall at the deployed 0.5 cutoff.

### Test totals

- **Automated:** 35 test cases run three times = 105 executions, all passed.
- **Manual/runtime/browser:** 36 checks, all passed.
- **Total:** 141 checks passed, 0 test assertion failures.
- **Unique automated tests:** 35.
- **Coverage:** Not measured; a coverage tool was not configured or run.

The first attempt to launch a second API on port 8000 could not bind because that port was already occupied. The existing listener returned successful read-only responses. I ran the audit instance on port 8001 with an isolated QA database. A transient browser connection error occurred while restarting the UI; the app recovered and the final page checks succeeded.

## Project overview

| Area | Finding |
|---|---|
| Frontend | Streamlit multi-page application; pages for home, cardiovascular risk, diabetes risk, model comparison, model cards, and roadmap. |
| Backend | FastAPI with typed Pydantic request/response schemas. |
| ML | Joblib cardiovascular scikit-learn pipeline and diabetes pipeline containing a PyTorch MLP. Both saved artifacts loaded and produced finite probabilities. |
| Database | SQLAlchemy with SQLite table `prediction_logs`; predictions are inserted with inputs, output, score, label, version, and UTC timestamp. |
| Frontend/backend flow | The Streamlit API client calls FastAPI over HTTP and has an in-process fallback. |
| Planned scope | Modules 3 and 4 are labeled as planned; no fake implementation was observed. |
| Authentication/history | No login, authorization, or prediction-history retrieval endpoint was found. The database is write-only through the exposed API. |

The README and UI describe the active models as calibrated cardiovascular logistic regression and a diabetes MLP. Those descriptions match the artifacts and model registry observed in this audit. Model metrics below are copied from existing report files; they were not recomputed from held-out datasets during this audit.

## API and backend results

An isolated FastAPI process started successfully on `127.0.0.1:8001`. All endpoint groups were exercised:

| Operation | Result |
|---|---|
| `GET /health`, `GET /models` | 200; both models reported loaded and the database health check succeeded. |
| `POST /predict/cardio`, `POST /predict/diabetes` | 200 for valid synthetic inputs; response fields and probability range were valid. |
| `GET` and `POST /explain/cardio`, `GET` and `POST /explain/diabetes` | 200; global and instance explanations returned. |
| Missing request fields | 422 for prediction and instance-explanation requests. |
| Incorrect type and out-of-range values | 422. |
| OpenAPI | 200; schema document available. |
| Inference exception | Simulated internal exception returned 500 with generic `Inference failed.` detail; internal exception text was not sent to the caller. |
| CORS preflight | Allowed configured local UI origin; rejected an unrelated origin with 400. |

The API input schemas enforce numeric bounds and categorical ranges. SQL persistence uses SQLAlchemy ORM rather than building queries from submitted feature values. No SQL injection path was found in the implemented API operations tested.

## Frontend and end-to-end results

The application was opened in a real browser. Home, both assessment pages, model comparison (including the diabetes tab), model cards, and roadmap rendered. Both assessment forms were submitted with synthetic values.

- Cardiovascular assessment: prediction and explanation displayed; the response probability was finite and in `[0, 1]`.
- Diabetes assessment: prediction and explanation displayed; the response probability was finite and in `[0, 1]`.
- For both journeys, the backend received the HTTP requests and persisted one row per module in the isolated QA SQLite database.
- Desktop, 375×812 mobile, and 768×1024 tablet checks showed no document-width overflow on the assessment page.
- No login or registration flow exists. No history/dashboard retrieval feature exists, so that portion of the requested journey could not be exercised.
- One browser `Connection failed with status 0` console entry was observed during a service restart; the page recovered. No continuing failure was seen in the final route checks.

## ML results

Both saved artifacts loaded in the automated pipeline tests and the live API. Pipeline tests checked probability shape, finiteness/range, class output, and cardiovascular handling of implausible zero values. API inference and the browser journeys also completed successfully.

The checked-in metric reports record:

| Module/model | CV AUROC | Test AUROC (95% CI) | Brier score | Additional note |
|---|---:|---:|---:|---|
| Cardiovascular logistic regression | 0.8809 | 0.8972 (0.8539–0.9404) | 0.1316 | Cross-site report records recall 0.5909 on the Hungarian cohort. |
| Diabetes PyTorch MLP | 0.8229 | 0.8271 (0.8164–0.8375) | 0.0985 | Existing report records recall 0.0912 at the 0.5 cutoff. |

These are technical results from repository artifacts, not claims of clinical accuracy. The diabetes recall is a significant limitation for any high-sensitivity screening use. This audit did not retrain models, independently recompute these metrics, or validate clinical performance.

## Database results and data handling incident

The end-to-end predictions were written only to `.qa_runtime_prediction_log.db`, created for this audit, and that temporary database was removed after testing. Valid prediction calls were not sent to the listener already occupying port 8000. At final inspection, `prediction_log.db` contained its `prediction_logs` table and 12 rows; it was not queried for patient values or used for valid prediction requests.

**Important incident:** the original API test fixture used the persistent file `test_prediction_log.db` and ran `Base.metadata.drop_all()` during teardown. That file existed before the audit. The first two test-suite runs therefore removed its tables and records. I found no backup or SQLite WAL file from which to restore the prior contents. The file remains present but has no tables; its original records could not be recovered. I changed the fixture to use an in-memory SQLite database (`StaticPool`) and reran the suite successfully. Future runs will not write to the persistent test database. This audit did not capture a pre-run copy or hash, so the exact prior contents are unknown.

## Security and reliability findings

### Bugs found and fixes applied

| Severity | Finding | Resolution |
|---|---|---|
| Medium | CORS allowed every origin while allowing credentials. | Restricted defaults to local UI origins and added `CORS_ALLOWED_ORIGINS` for explicit deployment configuration. |
| Medium | `/health` always claimed the database was connected without checking it. | Added a read-only `SELECT 1`; health now degrades when a model or database is unavailable. |
| Medium | Unexpected inference exception text was included in HTTP responses. | Responses now use generic details and log the exception server-side. Prediction logging failures use logging instead of `print`. |
| Medium | Home page showed a stale `29/29` test claim and called the API production-ready. | Replaced these with live API/database health and a neutral FastAPI label. |
| Low | `.streamlit/secrets.toml` was not excluded from version control. The file contained no key/value entries during inspection. | Added the file to `.gitignore`. |
| High | API test teardown dropped tables from an existing on-disk test database. | Changed the fixture to an in-memory database. Prior contents of `test_prediction_log.db` were not recoverable. |

No non-empty API keys or secret values were found in `.streamlit/secrets.toml`; the file was empty. `pip check` reported no broken requirements. `pip-audit` was unavailable, so package vulnerability status was not verified.

### Remaining issues and limitations

- **High for real-data use:** no authentication or authorization protects prediction endpoints. The app’s default launcher binds to localhost, but a network-exposed deployment would need access controls.
- **High for real-data use:** health features are stored as plain JSON in SQLite, without encryption, retention controls, or a user-facing deletion/history mechanism. Use synthetic inputs for demonstrations.
- **Medium:** no API endpoint or UI exists for reading prediction history; dashboard/history behavior is unimplemented.
- **Medium:** the existing diabetes report’s 9.12% recall at threshold 0.5 makes the default classification unsuitable for high-sensitivity screening without further validated threshold work.
- **Low:** two deprecation warnings remain (Starlette test-client integration and pandas `groupby.apply`). They did not fail tests.
- Dependency vulnerabilities were not audited because `pip-audit` was not installed; passing `pip check` only establishes dependency consistency.

## Bugs and demonstration readiness

- **Bugs found:** 6.
- **Code/config issues corrected:** 6; one correction prevents future test-database destruction, but cannot restore the lost prior records.
- **Unresolved data issue:** prior contents of `test_prediction_log.db` were lost and no backup was available.
- **Remaining critical application issues:** none observed in the tested local flows. High security limitations remain for any real-data or network-exposed use.
- **Demonstration readiness:** Yes, for a controlled local demonstration with synthetic data, after restarting services to load the code changes. Not ready for clinical use or handling real patient data.

## Recommendations

1. Keep all demonstrations synthetic and local; do not expose the API to a network until authentication, authorization, and data-protection controls are added.
2. Keep test databases ephemeral. The API tests now use in-memory SQLite; retain this isolation and avoid teardown operations on user data files.
3. Add a history API only if the product needs it, with explicit ownership and access rules before exposing stored health inputs.
4. Review diabetes threshold behavior on held-out data before any screening-oriented demonstration, and present the recall limitation alongside AUROC.
5. Run a dependency vulnerability audit in an environment with an approved audit tool, and address the existing deprecation warnings.
