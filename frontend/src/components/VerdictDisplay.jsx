import React from 'react';

function VerdictDisplay({ result }) {
    const getVerdictIcon = (verdict) => {
        switch (verdict) {
            case 'True':
                return (
                    <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 20 20">
                        <path
                            fillRule="evenodd"
                            d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                            clipRule="evenodd"
                        />
                    </svg>
                );
            case 'False':
                return (
                    <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 20 20">
                        <path
                            fillRule="evenodd"
                            d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                            clipRule="evenodd"
                        />
                    </svg>
                );
            case 'Uncertain':
                return (
                    <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 20 20">
                        <path
                            fillRule="evenodd"
                            d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z"
                            clipRule="evenodd"
                        />
                    </svg>
                );
            default:
                return (
                    <svg className="w-8 h-8" fill="currentColor" viewBox="0 0 20 20">
                        <path
                            fillRule="evenodd"
                            d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                            clipRule="evenodd"
                        />
                    </svg>
                );
        }
    };

    const getVerdictClass = (verdict) => {
        switch (verdict) {
            case 'True':
                return 'verdict-true';
            case 'False':
                return 'verdict-false';
            case 'Uncertain':
                return 'verdict-uncertain';
            default:
                return 'verdict-unverifiable';
        }
    };

    const formatDate = (dateString) => {
        const date = new Date(dateString);
        return date.toLocaleString('en-US', {
            month: 'short',
            day: 'numeric',
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
        });
    };

    const confidencePercentage = Math.round(result.confidence * 100);

    return (
        <div className="glass-card space-y-6">
            {/* Verdict Header */}
            <div className="text-center">
                <div className={`verdict-badge ${getVerdictClass(result.verdict)} inline-flex mx-auto animate-scale-in`}>
                    {getVerdictIcon(result.verdict)}
                    <span>Verdict: {result.verdict}</span>
                </div>
            </div>

            {/* Confidence Score */}
            <div>
                <div className="flex justify-between items-center mb-2">
                    <span className="text-sm font-medium">Confidence Score</span>
                    <span className="text-lg font-bold text-blue-400">{confidencePercentage}%</span>
                </div>
                <div className="w-full bg-white/10 rounded-full h-3 overflow-hidden">
                    <div
                        className="h-full bg-gradient-to-r from-blue-500 to-purple-500 rounded-full transition-all duration-1000 ease-out"
                        style={{ width: `${confidencePercentage}%` }}
                    />
                </div>
                <p className="text-xs text-gray-400 mt-2">
                    Based on {result.api_used ? 'Fact Check API' : 'ML model analysis'} and source credibility
                </p>
            </div>

            {/* Claim */}
            <div>
                <h3 className="text-sm font-medium mb-2 text-gray-300">Claim Analyzed</h3>
                <div className="bg-white/5 rounded-xl p-4 border border-white/10">
                    <p className="text-white leading-relaxed">{result.claim}</p>
                </div>
            </div>

            {/* Metadata */}
            <div className="grid grid-cols-2 gap-4 pt-4 border-t border-white/10">
                <div>
                    <p className="text-xs text-gray-400 mb-1">Verification Method</p>
                    <p className="text-sm font-medium">{result.methodology}</p>
                </div>
                <div>
                    <p className="text-xs text-gray-400 mb-1">Verified At</p>
                    <p className="text-sm font-medium">{formatDate(result.timestamp)}</p>
                </div>
                <div>
                    <p className="text-xs text-gray-400 mb-1">Input Type</p>
                    <p className="text-sm font-medium capitalize">{result.input_type}</p>
                </div>
                <div>
                    <p className="text-xs text-gray-400 mb-1">Sources Found</p>
                    <p className="text-sm font-medium">{result.sources.length} sources</p>
                </div>
            </div>
        </div>
    );
}

export default VerdictDisplay;
