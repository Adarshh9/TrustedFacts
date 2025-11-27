import React from 'react';

function EvidenceSources({ sources }) {
    if (!sources || sources.length === 0) {
        return (
            <div className="glass-card text-center py-12">
                <svg
                    className="mx-auto h-16 w-16 text-gray-400 mb-4"
                    fill="none"
                    viewBox="0 0 24 24"
                    stroke="currentColor"
                >
                    <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                    />
                </svg>
                <p className="text-gray-400">No evidence sources available</p>
                <p className="text-sm text-gray-500 mt-2">
                    The verification was performed without external sources
                </p>
            </div>
        );
    }

    const getReliabilityLabel = (score) => {
        if (score >= 0.9) return 'Highly Reliable';
        if (score >= 0.8) return 'Very Reliable';
        if (score >= 0.7) return 'Reliable';
        if (score >= 0.6) return 'Moderately Reliable';
        return 'Low Reliability';
    };

    const getReliabilityColor = (score) => {
        if (score >= 0.8) return 'text-green-400';
        if (score >= 0.6) return 'text-yellow-400';
        return 'text-orange-400';
    };

    return (
        <div className="space-y-4">
            <h2 className="text-2xl font-bold mb-4">Evidence Sources</h2>

            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
                {sources.map((source, index) => (
                    <div
                        key={index}
                        className="glass-card group hover:scale-105 transition-transform duration-200"
                    >
                        {/* Source Header */}
                        <div className="flex items-start justify-between mb-3">
                            <div className="flex-1">
                                <a
                                    href={source.url}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="text-lg font-semibold text-blue-400 hover:text-blue-300 transition-colors line-clamp-2 group-hover:underline"
                                >
                                    {source.title}
                                </a>
                            </div>
                            <svg
                                className="w-5 h-5 text-gray-400 flex-shrink-0 ml-2"
                                fill="none"
                                viewBox="0 0 24 24"
                                stroke="currentColor"
                            >
                                <path
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    strokeWidth={2}
                                    d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"
                                />
                            </svg>
                        </div>

                        {/* Domain */}
                        <div className="flex items-center gap-2 mb-3">
                            <svg
                                className="w-4 h-4 text-gray-400"
                                fill="none"
                                viewBox="0 0 24 24"
                                stroke="currentColor"
                            >
                                <path
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    strokeWidth={2}
                                    d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9-3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9m-9 9a9 9 0 019-9"
                                />
                            </svg>
                            <span className="text-sm text-gray-300">{source.domain}</span>
                        </div>

                        {/* Reliability Score */}
                        <div className="mb-3">
                            <div className="flex items-center justify-between mb-1">
                                <span className="text-xs text-gray-400">Reliability</span>
                                <span className={`text-xs font-semibold ${getReliabilityColor(source.reliability_score)}`}>
                                    {getReliabilityLabel(source.reliability_score)}
                                </span>
                            </div>
                            <div className="w-full bg-white/10 rounded-full h-2">
                                <div
                                    className={`h-full rounded-full transition-all duration-500 ${source.reliability_score >= 0.8
                                            ? 'bg-green-500'
                                            : source.reliability_score >= 0.6
                                                ? 'bg-yellow-500'
                                                : 'bg-orange-500'
                                        }`}
                                    style={{ width: `${source.reliability_score * 100}%` }}
                                />
                            </div>
                        </div>

                        {/* Snippet */}
                        {source.snippet && (
                            <div className="mt-3 pt-3 border-t border-white/10">
                                <p className="text-sm text-gray-300 line-clamp-3">
                                    {source.snippet}
                                </p>
                            </div>
                        )}

                        {/* Publisher */}
                        {source.publisher && (
                            <div className="mt-3 text-xs text-gray-400">
                                Published by <span className="text-gray-300">{source.publisher}</span>
                            </div>
                        )}
                    </div>
                ))}
            </div>

            {/* Summary */}
            <div className="glass bg-white/5 rounded-xl p-4 mt-6">
                <div className="flex items-start gap-3">
                    <svg
                        className="w-5 h-5 text-blue-400 flex-shrink-0 mt-0.5"
                        fill="none"
                        viewBox="0 0 24 24"
                        stroke="currentColor"
                    >
                        <path
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            strokeWidth={2}
                            d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
                        />
                    </svg>
                    <div>
                        <p className="text-sm text-gray-300">
                            Found <span className="font-semibold text-white">{sources.length}</span> evidence
                            sources with an average reliability score of{' '}
                            <span className="font-semibold text-blue-400">
                                {Math.round(
                                    (sources.reduce((acc, s) => acc + s.reliability_score, 0) / sources.length) *
                                    100
                                )}
                                %
                            </span>
                        </p>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default EvidenceSources;
