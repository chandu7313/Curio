import React, { useEffect, useMemo, useState } from 'react';
import {
  Sparkles,
  Settings,
  ExternalLink,
  Power,
  RefreshCw,
  BookOpen,
  MousePointerClick,
  ChevronRight,
  CircleDot,
} from 'lucide-react';
import { DEFAULT_SETTINGS } from '../shared/types/index.js';
import { getStoredSettings, saveStoredSettings } from '../shared/utils/storage.js';
import { sendToBackground } from '../shared/utils/messaging.js';
import { getLearningStats } from '../shared/services/learningService.js';

const UNDERSTANDING_STYLES = {
  understood: { dot: 'bg-emerald-400', label: 'Understood' },
  reviewing: { dot: 'bg-amber-400', label: 'Learning' },
  learning: { dot: 'bg-amber-400', label: 'Learning' },
  need_explanation: { dot: 'bg-rose-400', label: 'Needs review' },
  needs_revision: { dot: 'bg-rose-400', label: 'Needs review' },
};

function timeAgo(ts) {
  if (!ts) return '';
  const diff = Math.max(0, Date.now() - ts);
  const mins = Math.round(diff / 60000);
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.round(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.round(hrs / 24);
  return `${days}d ago`;
}

function Stat({ value, label, tone = 'text-zinc-100' }) {
  return (
    <div className="flex-1 rounded-xl bg-zinc-900/70 border border-zinc-800/80 px-2.5 py-2">
      <div className={`text-base font-semibold leading-none tabular-nums ${tone}`}>{value}</div>
      <div className="mt-1 text-[10px] text-zinc-500">{label}</div>
    </div>
  );
}

export const App = () => {
  const [settings, setSettings] = useState(DEFAULT_SETTINGS);
  const [status, setStatus] = useState(null);
  const [learningStats, setLearningStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [triggering, setTriggering] = useState(false);
  const [feedback, setFeedback] = useState(null);

  useEffect(() => {
    loadState();
  }, []);

  const loadState = async () => {
    setLoading(true);
    const [loadedSettings, statsData] = await Promise.all([
      getStoredSettings(),
      getLearningStats(),
    ]);
    setSettings(loadedSettings);
    setLearningStats(statsData);

    const statusResp = await sendToBackground({ type: 'GET_STATUS' });
    if (statusResp.success && statusResp.data) {
      setStatus(statusResp.data);
    }
    setLoading(false);
  };

  const handleToggleEnable = async () => {
    const updated = { ...settings, enabled: !settings.enabled };
    setSettings(updated);
    await saveStoredSettings({ enabled: updated.enabled });
  };

  const handleTriggerExplanation = async () => {
    setTriggering(true);
    setFeedback(null);

    const resp = await sendToBackground({ type: 'TRIGGER_SELECTION_FLOW' });
    if (resp.success) {
      // The overlay opens on the page; get out of the way.
      window.close();
    } else {
      setFeedback({ tone: 'warn', text: resp.error || 'Could not reach this tab. Try refreshing the page.' });
      setTimeout(() => setFeedback(null), 3500);
    }
    setTriggering(false);
  };

  const openOptionsPage = (hash = '#settings') => {
    chrome.tabs.create({ url: chrome.runtime.getURL(`options.html${hash}`) });
  };

  const openShortcutsConfig = () => {
    chrome.tabs.create({ url: 'chrome://extensions/shortcuts' });
  };

  const recent = useMemo(() => {
    const list = learningStats?.recentlyExplored || [];
    return [...list]
      .sort((a, b) => (b.lastExploredAt || 0) - (a.lastExploredAt || 0))
      .slice(0, 3);
  }, [learningStats]);

  const enabled = settings.enabled !== false;
  const total = learningStats?.totalConcepts || 0;
  const mastery = learningStats?.masteryPercentage || 0;
  const connected = Boolean(status?.contentScriptInjected);
  const host = status?.tabUrl ? status.tabUrl.replace(/^https?:\/\//, '').split('/')[0] : '';
  const shortcut = settings.shortcut || 'Alt+Shift+E';

  return (
    <div className="w-[360px] bg-zinc-950 text-zinc-100 font-sans select-none">
      {/* Header */}
      <div className="flex items-center justify-between px-4 pt-4 pb-3">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-zinc-900 border border-zinc-800 flex items-center justify-center p-1.5">
            <img
              src={typeof chrome !== 'undefined' && chrome.runtime?.getURL ? chrome.runtime.getURL('icons/icon-48.png') : '/icons/icon-48.png'}
              alt="Curio logo"
              className="w-full h-full object-contain"
              onError={(e) => {
                e.currentTarget.style.display = 'none';
              }}
            />
          </div>
          <div>
            <h1 className="font-semibold text-sm leading-tight tracking-tight">Curio</h1>
            <p className="text-[11px] text-zinc-500 leading-tight">Understand anything as you read</p>
          </div>
        </div>

        <div className="flex items-center gap-1">
          <button
            onClick={handleToggleEnable}
            title={enabled ? 'Pause Curio' : 'Resume Curio'}
            aria-pressed={enabled}
            className={`flex items-center gap-1.5 pl-1.5 pr-2 py-1 rounded-lg text-[11px] font-medium border transition-colors ${
              enabled
                ? 'text-brand-300 border-brand-500/30 bg-brand-500/10 hover:bg-brand-500/20'
                : 'text-zinc-400 border-zinc-800 bg-zinc-900 hover:text-zinc-200'
            }`}
          >
            <Power className="w-3.5 h-3.5" />
            {enabled ? 'On' : 'Paused'}
          </button>
          <button
            onClick={() => openOptionsPage('#settings')}
            title="Settings"
            className="p-1.5 text-zinc-400 hover:text-zinc-100 hover:bg-zinc-800 rounded-lg transition-colors"
          >
            <Settings className="w-4 h-4" />
          </button>
        </div>
      </div>

      <div className="px-4 pb-4 space-y-3">
        {/* Primary action */}
        <div className="rounded-2xl border border-zinc-800 bg-gradient-to-b from-zinc-900 to-zinc-950 p-3 space-y-2.5">
          <button
            onClick={handleTriggerExplanation}
            disabled={triggering || !enabled}
            className="w-full py-2.5 px-3 rounded-xl bg-brand-500 hover:bg-brand-400 active:bg-brand-600 disabled:bg-zinc-800 disabled:text-zinc-500 disabled:cursor-not-allowed font-semibold text-xs text-zinc-950 flex items-center justify-center gap-2 transition-colors"
          >
            {triggering ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Sparkles className="w-3.5 h-3.5" />}
            {triggering ? 'Opening…' : enabled ? 'Explain my selection' : 'Curio is paused'}
          </button>

          <div className="flex items-start gap-2 text-[11px] text-zinc-400 leading-snug">
            <MousePointerClick className="w-3.5 h-3.5 mt-px shrink-0 text-zinc-500" />
            <span>
              Highlight text on any page, then click <span className="text-zinc-200 font-medium">Explain</span> or press{' '}
              <button
                onClick={openShortcutsConfig}
                title="Change shortcut"
                className="inline-flex items-center px-1.5 py-px rounded-md border border-zinc-700 bg-zinc-900 font-mono text-[10px] text-brand-300 hover:border-brand-500/50"
              >
                {shortcut}
              </button>
            </span>
          </div>

          <div className="flex items-center gap-1.5 text-[10px] text-zinc-500">
            {loading ? (
              <>
                <RefreshCw className="w-3 h-3 animate-spin" /> Checking this tab…
              </>
            ) : (
              <>
                <CircleDot className={`w-3 h-3 ${connected ? 'text-emerald-400' : 'text-amber-400'}`} />
                <span className="truncate">
                  {connected
                    ? `Ready on ${host || 'this tab'}`
                    : host
                    ? `Not available on ${host} — try refreshing`
                    : 'Open a web page to use Curio'}
                </span>
              </>
            )}
          </div>

          {feedback && (
            <div className="text-[11px] text-amber-200 bg-amber-950/40 border border-amber-900/60 rounded-lg px-2 py-1.5">
              {feedback.text}
            </div>
          )}
        </div>

        {/* Learning progress */}
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <span className="text-[11px] font-semibold uppercase tracking-wider text-zinc-500">Your learning</span>
            <span className="text-[11px] text-zinc-400 tabular-nums">{mastery}% mastered</span>
          </div>

          <div className="h-1.5 rounded-full bg-zinc-900 overflow-hidden" aria-hidden="true">
            <div
              className="h-full rounded-full bg-gradient-to-r from-brand-600 to-brand-400 transition-all"
              style={{ width: `${mastery}%` }}
            />
          </div>

          <div className="flex gap-2">
            <Stat value={total} label="Explored" />
            <Stat value={learningStats?.understoodCount || 0} label="Understood" tone="text-emerald-300" />
            <Stat value={learningStats?.savedCount || 0} label="Saved" tone="text-amber-300" />
          </div>
        </div>

        {/* Recent concepts */}
        <div className="rounded-2xl border border-zinc-800/80 bg-zinc-900/40 overflow-hidden">
          {recent.length === 0 ? (
            <div className="px-3 py-4 text-center text-[11px] text-zinc-500">
              Concepts you explore will show up here.
            </div>
          ) : (
            <ul className="divide-y divide-zinc-800/70">
              {recent.map((c) => {
                const st = UNDERSTANDING_STYLES[c.understandingLevel] || UNDERSTANDING_STYLES.reviewing;
                return (
                  <li key={c.id}>
                    <button
                      onClick={() => openOptionsPage('#learning')}
                      className="w-full flex items-center gap-2.5 px-3 py-2 text-left hover:bg-zinc-800/50 transition-colors"
                      title={`${st.label} · open in Learning Hub`}
                    >
                      <span className={`w-1.5 h-1.5 rounded-full shrink-0 ${st.dot}`} />
                      <span className="flex-1 min-w-0">
                        <span className="block text-xs text-zinc-200 truncate">{c.term || c.selectedText}</span>
                        <span className="block text-[10px] text-zinc-500 truncate">
                          {c.category}
                          {c.lastExploredAt ? ` · ${timeAgo(c.lastExploredAt)}` : ''}
                        </span>
                      </span>
                      <ChevronRight className="w-3.5 h-3.5 text-zinc-600" />
                    </button>
                  </li>
                );
              })}
            </ul>
          )}
          <button
            onClick={() => openOptionsPage('#learning')}
            className="w-full flex items-center justify-center gap-1.5 px-3 py-2 border-t border-zinc-800/70 text-[11px] font-medium text-brand-300 hover:bg-brand-500/10 transition-colors"
          >
            <BookOpen className="w-3.5 h-3.5" />
            Open Learning Hub
            <ExternalLink className="w-3 h-3" />
          </button>
        </div>
      </div>

      <div className="px-4 py-2 border-t border-zinc-900 flex items-center justify-between text-[10px] text-zinc-600">
        <span>v{status?.version || '1.0.0'}</span>
        <button onClick={() => openOptionsPage('#settings')} className="hover:text-zinc-300 transition-colors">
          AI & privacy settings
        </button>
      </div>
    </div>
  );
};
