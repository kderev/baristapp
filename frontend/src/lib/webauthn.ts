/** Zero-dependency browser WebAuthn / Passkey helpers (Face ID, Touch ID, Security Keys). */

export function isWebAuthnSupported(): boolean {
  return (
    typeof window !== "undefined" &&
    Boolean(window.isSecureContext) &&
    typeof window.PublicKeyCredential !== "undefined" &&
    typeof navigator !== "undefined" &&
    typeof navigator.credentials !== "undefined"
  );
}

function base64urlToArrayBuffer(b64url: string): ArrayBuffer {
  const pad = "=".repeat((4 - (b64url.length % 4)) % 4);
  const b64 = (b64url + pad).replace(/-/g, "+").replace(/_/g, "/");
  const raw = window.atob(b64);
  const bytes = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) {
    bytes[i] = raw.charCodeAt(i);
  }
  return bytes.buffer;
}

function arrayBufferToBase64url(buf: ArrayBuffer): string {
  const bytes = new Uint8Array(buf);
  let binary = "";
  for (let i = 0; i < bytes.byteLength; i++) {
    binary += String.fromCharCode(bytes[i]);
  }
  return window.btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/g, "");
}

export async function createPasskeyCredential(
  serverOptions: Record<string, unknown>
): Promise<Record<string, unknown>> {
  const opts = structuredClone(serverOptions) as Record<string, any>;
  opts.challenge = base64urlToArrayBuffer(opts.challenge);
  if (opts.user?.id) {
    opts.user.id = base64urlToArrayBuffer(opts.user.id);
  }
  if (Array.isArray(opts.excludeCredentials)) {
    opts.excludeCredentials = opts.excludeCredentials.map((c: any) => ({
      ...c,
      id: base64urlToArrayBuffer(c.id),
    }));
  }

  const cred = (await navigator.credentials.create({
    publicKey: opts as PublicKeyCredentialCreationOptions,
  })) as PublicKeyCredential | null;

  if (!cred) {
    throw new Error("Passkey creation cancelled.");
  }

  const response = cred.response as AuthenticatorAttestationResponse;
  const transports =
    typeof response.getTransports === "function" ? response.getTransports() : [];

  return {
    id: cred.id,
    rawId: arrayBufferToBase64url(cred.rawId),
    type: cred.type,
    response: {
      attestationObject: arrayBufferToBase64url(response.attestationObject),
      clientDataJSON: arrayBufferToBase64url(response.clientDataJSON),
      transports,
    },
  };
}

export async function getPasskeyAssertion(
  serverOptions: Record<string, unknown>
): Promise<Record<string, unknown>> {
  const opts = structuredClone(serverOptions) as Record<string, any>;
  opts.challenge = base64urlToArrayBuffer(opts.challenge);
  if (Array.isArray(opts.allowCredentials)) {
    opts.allowCredentials = opts.allowCredentials.map((c: any) => ({
      ...c,
      id: base64urlToArrayBuffer(c.id),
    }));
  }

  const cred = (await navigator.credentials.get({
    publicKey: opts as PublicKeyCredentialRequestOptions,
  })) as PublicKeyCredential | null;

  if (!cred) {
    throw new Error("Passkey sign-in cancelled.");
  }

  const response = cred.response as AuthenticatorAssertionResponse;
  return {
    id: cred.id,
    rawId: arrayBufferToBase64url(cred.rawId),
    type: cred.type,
    response: {
      authenticatorData: arrayBufferToBase64url(response.authenticatorData),
      clientDataJSON: arrayBufferToBase64url(response.clientDataJSON),
      signature: arrayBufferToBase64url(response.signature),
      userHandle: response.userHandle ? arrayBufferToBase64url(response.userHandle) : null,
    },
  };
}
