/**
 * Curio — Backend URL configuration tests
 *
 * Covers normalization/validation of the user-configurable backend URL and
 * the streaming client's resolution of it (no port-5000 guessing).
 */

import { describe, it, beforeEach } from 'node:test';
import assert from 'node:assert/strict';

import {
  normalizeBackendUrl,
  validateSettings,
  DEFAULT_BACKEND_URL,
  SETTINGS_STORAGE_KEY,
} from '../../src/shared/services/settingsService.js';

describe('normalizeBackendUrl', () => {
  it('strips trailing slashes and whitespace', () => {
    assert.equal(normalizeBackendUrl(' http://localhost:3000/ '), 'http://localhost:3000');
    assert.equal(normalizeBackendUrl('https://api.example.com/curio//'), 'https://api.example.com/curio');
  });

  it('assumes http:// when no scheme is given', () => {
    assert.equal(normalizeBackendUrl('localhost:8000'), 'http://localhost:8000');
  });

  it('rejects non-http schemes, credentials and junk', () => {
    for (const bad of ['javascript:alert(1)', 'ftp://host', 'http://user:pw@host', '', '   ', null, 42]) {
      assert.equal(normalizeBackendUrl(bad), null, `expected ${JSON.stringify(bad)} to be rejected`);
    }
  });

  it('drops query strings and fragments', () => {
    assert.equal(normalizeBackendUrl('http://localhost:3000/?x=1#y'), 'http://localhost:3000');
  });
});

describe('validateSettings backendUrl', () => {
  it('defaults to the Django backend port', () => {
    assert.equal(validateSettings({}).backendUrl, DEFAULT_BACKEND_URL);
    assert.equal(DEFAULT_BACKEND_URL, 'http://localhost:3000');
  });

  it('falls back to default for invalid values and keeps valid ones', () => {
    assert.equal(validateSettings({ backendUrl: 'javascript:void(0)' }).backendUrl, DEFAULT_BACKEND_URL);
    assert.equal(validateSettings({ backendUrl: 'http://127.0.0.1:8000/' }).backendUrl, 'http://127.0.0.1:8000');
  });
});

describe('streamingClient getBackendBaseUrl', () => {
  let store;

  beforeEach(() => {
    store = {};
    globalThis.chrome = {
      storage: {
        local: {
          get: async (keys) => {
            const out = {};
            for (const k of [].concat(keys)) if (k in store) out[k] = store[k];
            return out;
          },
          set: async (obj) => Object.assign(store, obj),
          remove: async (keys) => [].concat(keys).forEach((k) => delete store[k]),
        },
      },
    };
  });

  it('uses the configured backend URL from settings', async () => {
    store[SETTINGS_STORAGE_KEY] = { backendUrl: 'http://localhost:8123/' };
    const { getBackendBaseUrl } = await import('../../src/content/overlay/streamingClient.js');
    assert.equal(await getBackendBaseUrl(), 'http://localhost:8123');
  });

  it('defaults to port 3000 and never to 5000', async () => {
    const { getBackendBaseUrl } = await import('../../src/content/overlay/streamingClient.js');
    assert.equal(await getBackendBaseUrl(), 'http://localhost:3000');
  });

  it('honours the legacy override key only when the setting is untouched', async () => {
    store.curio_backend_url = 'http://legacy.local:4000';
    const { getBackendBaseUrl } = await import('../../src/content/overlay/streamingClient.js');
    assert.equal(await getBackendBaseUrl(), 'http://legacy.local:4000');

    store[SETTINGS_STORAGE_KEY] = { backendUrl: 'http://localhost:9000' };
    assert.equal(await getBackendBaseUrl(), 'http://localhost:9000');
  });
});
