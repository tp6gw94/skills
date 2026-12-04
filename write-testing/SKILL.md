---
name: write-testing
description: Write or revise tests. Assert observable contracts, choose mocks, and stabilize flaky asynchronous, streaming, or subprocess tests.
---

# Outcome testing

Test the outcome: what a caller or user can observe. Internal structure may change; the contract should not.

1. Identify the contract: inputs, observable result, side effect, or error.
   - Completion: state the expected outcome without referring to internal functions, calls, or state.

2. Exercise the public interface and assert that outcome.
   - Test returned values, visible state, persisted data, emitted events, or errors as the contract requires.
   - Mock only external boundaries such as network, database, clock, or third-party services.
   - Assert an interaction only when that interaction is itself the contract.
   - Completion: the test fails when the contract changes and passes after an equivalent refactor.

3. If a test depends on private methods, call counts, call order, or internal state, rewrite it around the observable contract.
   - Completion: an implementation change that preserves the outcome does not require changing the test.

4. Separate the rule from the data it consumes.
   - If configuration or reference data can change without changing the contract, supply a small test-owned dataset and assert the resulting behavior. For a skip list, test that all matching paths skip the check and a mixed set still runs it; do not copy the production list into assertions.
   - Assert production values only when the values themselves are an explicit guarantee. If an assertion would only detect an intentional data edit, test a different observable consequence or omit the assertion. Do not disable a regression test to hide a failure.
   - Completion: an allowed data-only edit does not require changing the test, but a broken rule still fails it.

## Async and subprocess tests

1. To verify an in-flight state, pause the producer before completion. Wait for a public event or poll an observable condition with a deadline. Fail with the unmet condition on timeout instead of returning the last unmatched response. A sleep may pace polling but cannot establish readiness.
2. Keep I/O draining while a producer waits for release. If the test releases the producer only after seeing output, a blocking wait can strand buffered writes and deadlock both sides. In `finally`, release or abort the fixture and await cleanup so a failed assertion cannot strand the child.
3. Put timing, replay, failure, and volume in separate tests when they need different setup. Use only enough output to prove live delivery; stress pagination or throughput separately so a timing test does not depend on buffer capacity.
4. For a CI-only failure, reproduce it in a CI-like environment or directly force the suspected schedule. Run the same reproduction before and after the fix. Temporarily break the claimed behavior in an isolated copy and check that the revised test fails for that reason; repeated green runs alone do not prove the test catches the regression.
