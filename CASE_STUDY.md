# Case Study: Python Backend Bug-Fixing Demonstration

## Project type
Self-initiated portfolio demonstration

## Overview
This project demonstrates a small task-management API built with Python,
FastAPI, and Pydantic. The focus is not on claiming a real client repair;
it is on showing a repeatable debugging and verification workflow.

## Problems addressed in the demo
The API is designed to guard against common backend defects:

1. **Whitespace-only input** — a title containing only spaces should not be
   accepted as a meaningful task.
2. **Invalid state values** — task status must be one of the supported values:
   `todo`, `in_progress`, or `done`.
3. **Missing records** — requesting or changing a nonexistent task should
   return a clear `404` response instead of an unhandled server error.
4. **Unsafe pagination values** — negative offsets and invalid page sizes
   should be rejected.
5. **Regression risk** — changes should be checked with automated tests.

## Implementation
- Added Pydantic request models to validate incoming data.
- Normalized titles and descriptions before storing them.
- Used explicit `404` errors for missing task IDs.
- Constrained pagination with query parameter validation.
- Added tests for expected success and failure cases.

## Verification
A pytest suite is included in `tests/test_main.py`. It checks health status,
creation, validation, missing records, pagination, updates, and deletion.

**Important:** Run `pytest -q` in the project environment before claiming
that the tests pass. No client outcome, performance gain, or production
deployment is claimed by this demonstration.

## Technologies
Python, FastAPI, Pydantic, pytest, HTTPX

## Limitations and next improvements
This demo uses in-memory storage. A production-ready version would require
persistent database storage, authentication and authorization, structured
logging, configuration management, rate limiting, and deployment monitoring.
