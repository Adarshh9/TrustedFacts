import React, { useState } from 'react';
import './index.css';
import ClaimInput from './components/ClaimInput';
import VerdictDisplay from './components/VerdictDisplay';
import EvidenceSources from './components/EvidenceSources';
import LoadingSpinner from './components/LoadingSpinner';
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

function App() {
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState(null);

    const handleSubmit = async (formData) => {
        setLoading(true);
        setError(null);
        setResult(null);

        try {
            const response = await axios.post(`${API_BASE_URL}/verify`, formData, {
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
                timeout: 60000, // 60 second timeout
            });

            setResult(response.data);
        } catch (err) {
            console.error('Verification error:', err);

            if (err.code === 'ECONNABORTED') {
                setError('Request timed out. The claim verification took too long. Please try again.');
            } else if (err.response) {
                setError(err.response.data.detail || 'Verification failed. Please try again.');
            } else if (err.request) {
                setError('Could not connect to the server. Please ensure the backend is running.');
            } else {
                setError('An unexpected error occurred. Please try again.');
            }
        } finally {
            setLoading(false);
        }
    };

    const handleReset = () => {
        setResult(null);
        setError(null);
    };

    return (
        <div className="min-h-screen py-8 px-4">
            <div className="max-w-6xl mx-auto">
                {/* Header */}
                <header className="text-center mb-12 animate-fade-in">
                    <h1 className="text-6xl font-bold mb-4 text-gradient">
                        TrustedFact
                    </h1>
                    <p className="text-xl text-gray-300">
                        AI-Powered Fact Verification with Evidence-Based Analysis
                    </p>
                    <p className="text-sm text-gray-400 mt-2">
                        Submit claims via text, URL, or image for instant verification
                    </p>
                </header>

                {/* Main Content */}
                <div className="space-y-8">
                    {/* Input Section */}
                    {!result && !loading && (
                        <div className="animate-scale-in">
                            <ClaimInput onSubmit={handleSubmit} />
                        </div>
                    )}

                    {/* Loading State */}
                    {loading && (
                        <div className="animate-scale-in">
                            <LoadingSpinner />
                        </div>
                    )}

                    {/* Error State */}
                    {error && (
                        <div className="glass-card border-red-500/50 animate-slide-up">
                            <div className="flex items-start gap-4">
                                <div className="flex-shrink-0">
                                    <svg
                                        className="w-8 h-8 text-red-400"
                                        fill="none"
                                        viewBox="0 0 24 24"
                                        stroke="currentColor"
                                    >
                                        <path
                                            strokeLinecap="round"
                                            strokeLinejoin="round"
                                            strokeWidth={2}
                                            d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                                        />
                                    </svg>
                                </div>
                                <div className="flex-1">
                                    <h3 className="text-xl font-semibold text-red-400 mb-2">
                                        Verification Failed
                                    </h3>
                                    <p className="text-gray-300">{error}</p>
                                    <button
                                        onClick={handleReset}
                                        className="mt-4 btn-primary"
                                    >
                                        Try Again
                                    </button>
                                </div>
                            </div>
                        </div>
                    )}

                    {/* Results */}
                    {result && (
                        <div className="space-y-6 animate-slide-up">
                            <VerdictDisplay result={result} />
                            <EvidenceSources sources={result.sources} />

                            {/* Try Another Button */}
                            <div className="text-center">
                                <button
                                    onClick={handleReset}
                                    className="btn-primary"
                                >
                                    Verify Another Claim
                                </button>
                            </div>
                        </div>
                    )}
                </div>

                {/* Footer */}
                <footer className="mt-16 text-center text-gray-400 text-sm">
                    <p>
                        TrustedFact uses Google Fact Check API, web scraping, and local ML models
                        to verify claims.
                    </p>
                    <p className="mt-2">
                        Results should be used as guidance. Always verify critical information
                        from multiple sources.
                    </p>
                </footer>
            </div>
        </div>
    );
}

export default App;
