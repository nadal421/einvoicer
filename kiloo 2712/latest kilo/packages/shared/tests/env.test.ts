import { describe, it, expect } from "vitest";
import { loadEnv, validateEnv, DEFAULT_LOCAL_AI_URL } from "../src/env";

describe("env", () => {
  it("defaults LOCAL_AI_URL", () => {
    expect(loadEnv({}).localAiUrl).toBe(DEFAULT_LOCAL_AI_URL);
  });
  it("validates ok", () => {
    expect(validateEnv({ localAiUrl: DEFAULT_LOCAL_AI_URL }).ok).toBe(true);
  });
  it("rejects invalid", () => {
    expect(validateEnv({ localAiUrl: "not-a-url" }).ok).toBe(false);
  });
});
