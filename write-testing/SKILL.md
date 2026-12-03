---
name: write-testing
description: Write or revise tests. Test observable outcomes and public contracts, especially when choosing assertions, mocks, or tests that must survive refactoring or routine data changes.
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
