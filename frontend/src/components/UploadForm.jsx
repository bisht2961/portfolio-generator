import { useState } from "react";

export default function UploadForm({ onResult }) {
  const [file, setFile] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!file) return;

    setIsLoading(true);

    try {
      const formData = new FormData();
      formData.append("resume", file);

      const response = await fetch("/api/generate-portfolio", {
        method: "POST",
        body: formData,
      });

      const result = await response.json();
      // Pass HTML + data model back to App.js
      onResult(result.html, result.data_model);
    } catch (error) {
      console.error("Error generating portfolio:", error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="bg-white/10 border border-white/20 p-6 rounded-xl shadow-md"
    >
      <div className="flex items-center gap-4">
        <input
          type="file"
          accept=".pdf,.doc,.docx"
          onChange={(e) => setFile(e.target.files[0])}
          className="flex-1 text-sm text-white bg-transparent border border-white/20 p-2 rounded"
        />
        <button
          type="submit"
          disabled={!file || isLoading}
          className="bg-purple-600 hover:bg-purple-700 text-white px-6 py-2 rounded-lg transition disabled:opacity-50"
        >
          {isLoading ? "Generating..." : "Generate"}
        </button>
      </div>
    </form>
  );
}
