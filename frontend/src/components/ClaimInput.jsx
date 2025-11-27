import React, { useState } from 'react';

function ClaimInput({ onSubmit }) {
    const [activeTab, setActiveTab] = useState('text');
    const [textClaim, setTextClaim] = useState('');
    const [url, setUrl] = useState('');
    const [image, setImage] = useState(null);
    const [imagePreview, setImagePreview] = useState(null);

    const handleImageChange = (e) => {
        const file = e.target.files[0];
        if (file) {
            if (!file.type.startsWith('image/')) {
                alert('Please upload an image file');
                return;
            }
            setImage(file);

            // Create preview
            const reader = new FileReader();
            reader.onloadend = () => {
                setImagePreview(reader.result);
            };
            reader.readAsDataURL(file);
        }
    };

    const handleDrop = (e) => {
        e.preventDefault();
        const file = e.dataTransfer.files[0];
        if (file && file.type.startsWith('image/')) {
            setImage(file);

            const reader = new FileReader();
            reader.onloadend = () => {
                setImagePreview(reader.result);
            };
            reader.readAsDataURL(file);
        }
    };

    const handleDragOver = (e) => {
        e.preventDefault();
    };

    const handleSubmit = (e) => {
        e.preventDefault();

        const formData = new FormData();

        if (activeTab === 'text') {
            if (!textClaim.trim()) {
                alert('Please enter a claim');
                return;
            }
            formData.append('claim', textClaim);
        } else if (activeTab === 'url') {
            if (!url.trim()) {
                alert('Please enter a URL');
                return;
            }
            formData.append('url', url);
        } else if (activeTab === 'image') {
            if (!image) {
                alert('Please upload an image');
                return;
            }
            formData.append('image', image);
        }

        onSubmit(formData);
    };

    const clearForm = () => {
        setTextClaim('');
        setUrl('');
        setImage(null);
        setImagePreview(null);
    };

    return (
        <div className="glass-card">
            <h2 className="text-2xl font-bold mb-6">Submit a Claim to Verify</h2>

            {/* Tab Navigation */}
            <div className="flex gap-2 mb-6 border-b border-white/20">
                <button
                    className={`px-6 py-3 font-semibold transition-all ${activeTab === 'text'
                            ? 'text-blue-400 border-b-2 border-blue-400'
                            : 'text-gray-400 hover:text-white'
                        }`}
                    onClick={() => setActiveTab('text')}
                >
                    Text
                </button>
                <button
                    className={`px-6 py-3 font-semibold transition-all ${activeTab === 'url'
                            ? 'text-blue-400 border-b-2 border-blue-400'
                            : 'text-gray-400 hover:text-white'
                        }`}
                    onClick={() => setActiveTab('url')}
                >
                    URL
                </button>
                <button
                    className={`px-6 py-3 font-semibold transition-all ${activeTab === 'image'
                            ? 'text-blue-400 border-b-2 border-blue-400'
                            : 'text-gray-400 hover:text-white'
                        }`}
                    onClick={() => setActiveTab('image')}
                >
                    Image
                </button>
            </div>

            {/* Form */}
            <form onSubmit={handleSubmit} className="space-y-6">
                {/* Text Input */}
                {activeTab === 'text' && (
                    <div className="animate-fade-in">
                        <label className="block text-sm font-medium mb-2">
                            Enter your claim
                        </label>
                        <textarea
                            value={textClaim}
                            onChange={(e) => setTextClaim(e.target.value)}
                            className="input-field min-h-[150px] resize-y"
                            placeholder="E.g., COVID-19 vaccines are effective at preventing severe illness..."
                            rows={6}
                        />
                        <p className="text-xs text-gray-400 mt-2">
                            Enter the statement or claim you want to verify
                        </p>
                    </div>
                )}

                {/* URL Input */}
                {activeTab === 'url' && (
                    <div className="animate-fade-in">
                        <label className="block text-sm font-medium mb-2">
                            Enter article or post URL
                        </label>
                        <input
                            type="url"
                            value={url}
                            onChange={(e) => setUrl(e.target.value)}
                            className="input-field"
                            placeholder="https://example.com/article"
                        />
                        <p className="text-xs text-gray-400 mt-2">
                            We'll extract the main claim from the URL content
                        </p>
                    </div>
                )}

                {/* Image Upload */}
                {activeTab === 'image' && (
                    <div className="animate-fade-in">
                        <label className="block text-sm font-medium mb-2">
                            Upload an image with text
                        </label>

                        {!imagePreview ? (
                            <div
                                onDrop={handleDrop}
                                onDragOver={handleDragOver}
                                className="border-2 border-dashed border-white/30 rounded-xl p-8 text-center hover:border-blue-400 transition-colors cursor-pointer"
                            >
                                <input
                                    type="file"
                                    accept="image/*"
                                    onChange={handleImageChange}
                                    className="hidden"
                                    id="image-upload"
                                />
                                <label htmlFor="image-upload" className="cursor-pointer">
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
                                            d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"
                                        />
                                    </svg>
                                    <p className="text-lg">
                                        Drop an image here or <span className="text-blue-400">browse</span>
                                    </p>
                                    <p className="text-sm text-gray-400 mt-2">
                                        Supports JPG, PNG, WEBP (max 10MB)
                                    </p>
                                </label>
                            </div>
                        ) : (
                            <div className="relative">
                                <img
                                    src={imagePreview}
                                    alt="Preview"
                                    className="w-full max-h-96 object-contain rounded-xl border border-white/20"
                                />
                                <button
                                    type="button"
                                    onClick={() => {
                                        setImage(null);
                                        setImagePreview(null);
                                    }}
                                    className="absolute top-4 right-4 bg-red-500 hover:bg-red-600 text-white p-2 rounded-full transition-colors"
                                >
                                    <svg
                                        className="w-6 h-6"
                                        fill="none"
                                        viewBox="0 0 24 24"
                                        stroke="currentColor"
                                    >
                                        <path
                                            strokeLinecap="round"
                                            strokeLinejoin="round"
                                            strokeWidth={2}
                                            d="M6 18L18 6M6 6l12 12"
                                        />
                                    </svg>
                                </button>
                            </div>
                        )}
                        <p className="text-xs text-gray-400 mt-2">
                            We'll extract text from the image using OCR
                        </p>
                    </div>
                )}

                {/* Action Buttons */}
                <div className="flex gap-4">
                    <button type="submit" className="btn-primary flex-1">
                        <svg
                            className="inline-block w-5 h-5 mr-2"
                            fill="none"
                            viewBox="0 0 24 24"
                            stroke="currentColor"
                        >
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                strokeWidth={2}
                                d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                            />
                        </svg>
                        Verify Claim
                    </button>
                    <button
                        type="button"
                        onClick={clearForm}
                        className="px-6 py-3 bg-white/10 hover:bg-white/20 rounded-xl font-semibold transition-all"
                    >
                        Clear
                    </button>
                </div>
            </form>
        </div>
    );
}

export default ClaimInput;
