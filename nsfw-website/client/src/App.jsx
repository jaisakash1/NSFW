import { useState, useEffect } from 'react';
import './index.css';

const API_URL = 'https://jaisakash1-nsfw-detector.hf.space/api';

function App() {
  const [url, setUrl] = useState('');
  const [status, setStatus] = useState('idle'); // idle | loading | done | error
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loadingStep, setLoadingStep] = useState(0);

  // Animate loading steps
  useEffect(() => {
    if (status !== 'loading') return;
    const timers = [
      setTimeout(() => setLoadingStep(1), 1500),
      setTimeout(() => setLoadingStep(2), 5000),
    ];
    return () => timers.forEach(clearTimeout);
  }, [status]);

  const isValidUrl = (str) => {
    try {
      const u = new URL(str);
      return u.protocol === 'http:' || u.protocol === 'https:';
    } catch {
      return false;
    }
  };

  const handleScan = async () => {
    const trimmed = url.trim();

    if (!trimmed) {
      setError('Please enter a URL');
      return;
    }

    // Auto-prepend https:// if missing protocol
    const finalUrl = trimmed.match(/^https?:\/\//) ? trimmed : `https://${trimmed}`;

    if (!isValidUrl(finalUrl)) {
      setError('Enter a valid URL (e.g. https://example.com)');
      return;
    }

    setUrl(finalUrl);
    setError('');
    setStatus('loading');
    setLoadingStep(0);

    try {
      const res = await fetch(`${API_URL}/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: finalUrl }),
      });

      const data = await res.json();

      if (!res.ok) {
        throw new Error(data.error || 'Server error');
      }

      setResult(data);
      setStatus('done');
    } catch (err) {
      setError(err.message || 'Failed to analyze website');
      setStatus('error');
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && status !== 'loading') handleScan();
  };

  const handleReset = () => {
    setStatus('idle');
    setResult(null);
    setError('');
    setUrl('');
  };

  const getScoreLevel = (score) => {
    if (score >= 0.7) return 'high';
    if (score >= 0.3) return 'medium';
    return 'low';
  };

  const formatLabel = (label) =>
    label.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());

  return (
    <>
      <div className="bg-grid" />
      <div className="app">
        {/* Navbar */}
        <nav className="navbar">
          <div className="navbar-brand" onClick={handleReset} style={{ cursor: 'pointer' }}>
            <div className="navbar-icon">🛡️</div>
            <div className="navbar-title">
              <span>NSFW</span> Detector
            </div>
          </div>
          <div className="navbar-badge">Multimodal Analysis</div>
        </nav>

        {/* ── IDLE STATE ── */}
        {status === 'idle' && (
          <section className="hero">
            <div className="hero-tag">🔍 AI-Powered Content Analysis</div>
            <h1>
              Detect <span className="gradient-text">Unsafe Content</span> on
              Any Website
            </h1>
            <p className="hero-subtitle">
              Enter a website URL and our AI will crawl, extract, and analyze
              the text and images for toxicity, hate speech, and NSFW material.
            </p>

            <div className="input-group">
              <div className="url-input-wrapper">
                <span className="url-input-icon">🌐</span>
                <input
                  id="url-input"
                  className="url-input"
                  type="text"
                  placeholder="Enter website URL, e.g. example.com"
                  value={url}
                  onChange={(e) => { setUrl(e.target.value); setError(''); }}
                  onKeyDown={handleKeyDown}
                  autoFocus
                />
                <button
                  id="scan-btn"
                  className="scan-btn"
                  onClick={handleScan}
                  disabled={status === 'loading'}
                >
                  🔎 <span className="btn-label">Check for NSFW</span>
                </button>
              </div>
              {error && <div className="input-error">{error}</div>}
            </div>

            <div className="features">
              <div className="feature-item">
                <div className="feature-icon">🤖</div>
                Multimodal AI
              </div>
              <div className="feature-item">
                <div className="feature-icon">📸</div>
                Computer Vision
              </div>
              <div className="feature-item">
                <div className="feature-icon">⚡</div>
                Real-Time Results
              </div>
            </div>
          </section>
        )}

        {/* ── LOADING STATE ── */}
        {status === 'loading' && (
          <section className="loading-section">
            <div className="loading-card">
              <div className="spinner-ring" />
              <h3>Analyzing Website…</h3>
              <p>
                This may take a moment while we crawl the page
                and run the AI classifiers.
              </p>
              <div className="loading-url">{url}</div>
              <div className="loading-steps">
                <div className={`loading-step ${loadingStep >= 0 ? 'active' : ''} ${loadingStep >= 1 ? 'done' : ''}`}>
                  {loadingStep >= 1 ? '✅' : '⏳'} Launching headless browser…
                </div>
                <div className={`loading-step ${loadingStep >= 1 ? 'active' : ''} ${loadingStep >= 2 ? 'done' : ''}`}>
                  {loadingStep >= 2 ? '✅' : loadingStep >= 1 ? '⏳' : '⬜'} Extracting text & downloading images…
                </div>
                <div className={`loading-step ${loadingStep >= 2 ? 'active' : ''}`}>
                  {loadingStep >= 2 ? '⏳' : '⬜'} Running PyTorch & NLP models…
                </div>
              </div>
            </div>
          </section>
        )}

        {/* ── ERROR STATE ── */}
        {status === 'error' && (
          <section className="results-section">
            <button className="result-back-btn" onClick={handleReset}>
              ← Scan Another
            </button>
            <div className="error-banner">
              <h3>❌ Analysis Failed</h3>
              <p>{error}</p>
            </div>
          </section>
        )}

        {/* ── RESULTS STATE ── */}
        {status === 'done' && result && (
          <section className="results-section">
            <button className="result-back-btn" onClick={handleReset}>
              ← Scan Another
            </button>

            {/* Verdict - NOW USES OVERALL result.is_nsfw TO INCLUDE IMAGES */}
            <div className={`verdict-banner ${result.is_nsfw ? 'nsfw' : 'safe'}`}>
              <div className="verdict-icon">
                {result.is_nsfw ? '⚠️' : '✅'}
              </div>
              <div className="verdict-info">
                <h2>{result.is_nsfw ? 'NSFW Content Detected' : 'Content Appears Safe'}</h2>
                <p>{result.url}</p>
              </div>
              <div className="verdict-confidence">
                <div className="confidence-value">
                  {/* Shows the highest threat level out of both Text and Images */}
                  {(Math.max(
                    result.text_analysis?.confidence || 0, 
                    result.image_analysis?.max_image_score || 0
                  ) * 100).toFixed(1)}%
                </div>
                <div className="confidence-label">Max Threat Level</div>
              </div>
            </div>

        {/* Detailed Text Scores */}
            {result.text_analysis.detailed_scores &&
              Object.keys(result.text_analysis.detailed_scores).length > 0 && (
                <>
                  <div className="scores-title">Text Toxicity Breakdown</div>
                  <div className="scores-grid">
                    {Object.entries(result.text_analysis.detailed_scores)
                      // Sort numbers highest to lowest, leave strings alone
                      .sort(([, a], [, b]) => (typeof b === 'number' && typeof a === 'number' ? b - a : 0))
                      .map(([label, score]) => {
                        
                        // ---> NEW: Handle both Numbers (BERT) and Strings (Dictionary) <---
                        const isNumber = typeof score === 'number';
                        const level = isNumber ? getScoreLevel(score) : 'high'; // Default to red for dict matches
                        const displayValue = isNumber ? `${(score * 100).toFixed(1)}%` : score; 
                        const barWidth = isNumber ? `${(score * 100).toFixed(1)}%` : '100%';

                        return (
                          <div className="score-card" key={label}>
                            <div className="score-card-header">
                              <span className="score-label">{formatLabel(label)}</span>
                              <span className={`score-value ${level}`}>{displayValue}</span>
                            </div>
                            <div className="score-bar-bg">
                              <div
                                className={`score-bar-fill ${level}`}
                                style={{ width: barWidth }}
                              />
                            </div>
                          </div>
                        );
                      })}
                  </div>
                </>
              )}

            {/* ---> NEW: Image Analysis Breakdown <--- */}
            {result.image_analysis && result.image_analysis.scanned_count > 0 && (
              <>
                <div className="scores-title" style={{ marginTop: '2rem' }}>Vision & Image Analysis</div>
                <div className="scores-grid">
                  
                  {/* Image Score Card */}
                  <div className="score-card">
                    <div className="score-card-header">
                      <span className="score-label">Max Image Toxicity</span>
                      <span className={`score-value ${getScoreLevel(result.image_analysis.max_image_score)}`}>
                        {(result.image_analysis.max_image_score * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="score-bar-bg">
                      <div
                        className={`score-bar-fill ${getScoreLevel(result.image_analysis.max_image_score)}`}
                        style={{ width: `${(result.image_analysis.max_image_score * 100).toFixed(1)}%` }}
                      />
                    </div>
                  </div>

                  {/* Image Verdict Card */}
                  <div className="score-card">
                    <div className="score-card-header">
                      <span className="score-label">Image Verdict</span>
                      <span className="score-value" style={{ color: result.image_analysis.has_nsfw_images ? '#ff4d4f' : '#4ade80' }}>
                        {result.image_analysis.has_nsfw_images ? 'NSFW Found ⚠️' : 'Images Clean ✅'}
                      </span>
                    </div>
                    <div className="score-bar-bg">
                      <div
                        className="score-bar-fill"
                        style={{ 
                          width: '100%', 
                          backgroundColor: result.image_analysis.has_nsfw_images ? '#ff4d4f' : '#4ade80' 
                        }}
                      />
                    </div>
                  </div>

                </div>
              </>
            )}

            {/* Content Stats */}
            {result.extracted_content && (
              <div className="content-stats" style={{ marginTop: '2rem' }}>
                <div className="stat-item">
                  <span className="stat-value">{result.extracted_content.headings_count}</span>
                  <span className="stat-label">Headings</span>
                </div>
                <div className="stat-item">
                  <span className="stat-value">{result.extracted_content.paragraphs_count}</span>
                  <span className="stat-label">Paragraphs</span>
                </div>
                <div className="stat-item">
                  <span className="stat-value">{result.extracted_content.images_count}</span>
                  <span className="stat-label">Images Scanned</span>
                </div>
              </div>
            )}
          </section>
        )}
      </div>
    </>
  );
}

export default App;