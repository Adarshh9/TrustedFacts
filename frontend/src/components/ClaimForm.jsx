import { useState } from "react";

const MAX_TEXT_LENGTH = 800;

function ClaimForm({ onSubmit, loading }) {
  const [claimText, setClaimText] = useState("");
  const [claimUrl, setClaimUrl] = useState("");
  const [imageFile, setImageFile] = useState(null);

  const handleSubmit = (event) => {
    event.preventDefault();
    if (!claimText && !claimUrl && !imageFile) {
      alert("Please provide text, a URL, or an image to analyze.");
      return;
    }
    onSubmit({ claimText, claimUrl, imageFile });
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="space-y-6 rounded-2xl bg-slate-900/60 p-6 shadow-lg"
    >
      <div>
        <label htmlFor="claimText" className="block text-sm font-semibold text-slate-200">
          Claim text
        </label>
        <textarea
          id="claimText"
          name="claimText"
          rows={5}
          maxLength={MAX_TEXT_LENGTH}
          placeholder="Example: The WHO declared COVID-19 is no longer a pandemic."
          className="mt-2 w-full rounded-xl border border-slate-700 bg-slate-800/70 p-3 text-slate-100 focus:border-accent focus:outline-none"
          value={claimText}
          onChange={(e) => setClaimText(e.target.value)}
        />
        <p className="mt-1 text-xs text-slate-400">{claimText.length}/{MAX_TEXT_LENGTH} characters</p>
      </div>

      <div>
        <label htmlFor="claimUrl" className="block text-sm font-semibold text-slate-200">
          Claim URL
        </label>
        <input
          id="claimUrl"
          type="url"
          placeholder="https://example.com/news"
          className="mt-2 w-full rounded-xl border border-slate-700 bg-slate-800/70 p-3 text-slate-100 focus:border-accent focus:outline-none"
          value={claimUrl}
          onChange={(e) => setClaimUrl(e.target.value)}
        />
      </div>

      <div>
        <label className="block text-sm font-semibold text-slate-200">Image upload</label>
        <input
          type="file"
          accept="image/*"
          className="mt-2 block w-full text-sm text-slate-300"
          onChange={(e) => setImageFile(e.target.files?.[0] ?? null)}
        />
        <p className="mt-1 text-xs text-slate-500">Images are processed with on-device OCR; no data is stored.</p>
      </div>

      <button
        type="submit"
        disabled={loading}
        className="w-full rounded-xl bg-accent px-5 py-3 text-base font-semibold text-slate-900 transition hover:bg-teal-300 disabled:cursor-not-allowed disabled:opacity-60"
      >
        {loading ? "Analyzing..." : "Verify claim"}
      </button>
    </form>
  );
}

export default ClaimForm;
