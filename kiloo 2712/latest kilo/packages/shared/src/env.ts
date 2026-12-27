export const DEFAULT_LOCAL_AI_URL = "http://127.0.0.1:1235/v1";

export interface EnvConfig {
  localAiUrl: string;
}

export function loadEnv(env: Record<string, string | undefined> = process.env as Record<string, string | undefined>): EnvConfig {
  const localAiUrl = env.LOCAL_AI_URL ?? DEFAULT_LOCAL_AI_URL;
  return { localAiUrl };
}

export function validateEnv(config: EnvConfig): { ok: boolean; errors: string[] } {
  const errors: string[] = [];
  try {
    const u = new URL(config.localAiUrl);
    if (!u.protocol.startsWith("http")) errors.push("LOCAL_AI_URL must use http(s)");
  } catch {
    errors.push("LOCAL_AI_URL is not a valid URL");
  }
  return { ok: errors.length === 0, errors };
}
