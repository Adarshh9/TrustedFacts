import React, { useState, useEffect } from 'react';

function LoadingSpinner() {
    const [message, setMessage] = useState('Analyzing claim...');
    const [progress, setProgress] = useState(0);

    useEffect(() => {
        const messages = [
            'Analyzing claim...',
            'Searching for evidence...',
            'Consulting fact-check databases...',
            'Evaluating source credibility...',
            'Computing confidence score...',
            'Finalizing results...',
        ];

        let messageIndex = 0;
        let progressValue = 0;

        const messageInterval = setInterval(() => {
            messageIndex = (messageIndex + 1) % messages.length;
            setMessage(messages[messageIndex]);
        }, 3000);

        const progressInterval = setInterval(() => {
            progressValue += Math.random() * 15;
            if (progressValue > 90) progressValue = 90; // Cap at 90% until actual completion
            setProgress(Math.round(progressValue));
        }, 500);

        return () => {
            clearInterval(messageInterval);
            clearInterval(progressInterval);
        };
    }, []);

    return (
        <div className="glass-card text-center py-12">
            {/* Spinner */}
            <div className="relative w-24 h-24 mx-auto mb-6">
                <div className="absolute inset-0 rounded-full border-4 border-white/10"></div>
                <div className="absolute inset-0 rounded-full border-4 border-t-blue-500 border-r-transparent border-b-transparent border-l-transparent animate-spin"></div>
                <div className="absolute inset-2 rounded-full border-4 border-t-transparent border-r-purple-500 border-b-transparent border-l-transparent animate-spin" style={{ animationDirection: 'reverse', animationDuration: '1s' }}></div>
            </div>

            {/* Message */}
            <h3 className="text-2xl font-semibold mb-2 animate-pulse-slow">
                {message}
            </h3>

            {/* Progress Bar */}
            <div className="max-w-md mx-auto mt-6">
                <div className="w-full bg-white/10 rounded-full h-2 overflow-hidden">
                    <div
                        className="h-full bg-gradient-to-r from-blue-500 to-purple-500 rounded-full transition-all duration-500"
                        style={{ width: `${progress}%` }}
                    />
                </div>
                <p className="text-sm text-gray-400 mt-2">{progress}% complete</p>
            </div>

            {/* Info */}
            <p className="text-gray-400 mt-6 max-w-lg mx-auto">
                This may take up to 60 seconds depending on claim complexity and available evidence
            </p>

            {/* Animated dots */}
            <div className="flex justify-center gap-2 mt-4">
                <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }}></div>
                <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }}></div>
                <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }}></div>
            </div>
        </div>
    );
}

export default LoadingSpinner;
