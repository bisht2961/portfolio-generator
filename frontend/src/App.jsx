import React, { useState, useRef } from "react";
import {
  Upload,
  Download,
  Eye,
  Code,
  Sparkles,
  FileText,
  Palette,
  Zap, 
  X
} from "lucide-react";

import { motion } from "framer-motion";
import { generatePortfolio } from "./lib/api";
import DynamicComponentRenderer from "./components/DynamicComponentRenderer";

const App = () => {
  const [resume, setResume] = useState(null);
  const [theme, setTheme] = useState("");
  const [portfolio, setPortfolio] = useState(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [viewMode, setViewMode] = useState("preview"); // 'preview' | 'code'
  const fileInputRef = useRef(null);

  const handleCancelUpload = () => {
    setResume(null);
    if (fileInputRef.current) {
      fileInputRef.current.value = ""; // reset input
    }
  };
  const handleFileUpload = (event) => {
    const file = event.target.files[0];
    if (file && file.type === "application/pdf") {
      setResume(file);
    } else {
      alert("Please upload a PDF file");
    }
  };

  const handleGenerate = async () => {
    if (!resume) return;

    setIsGenerating(true);

    try {
      const result = await generatePortfolio(resume, theme);
      console.log("Html:", result.html);
      console.log("Data Model:", result.data_model);
      // For demo purposes, using mock data
      // setPortfolio(mockPortfolio);
      setPortfolio({ html: result.html, dataModel: result.data_model });
      setIsGenerating(false);
    } catch (error) {
      console.error("Error generating portfolio:", error);
    } finally {
      setIsGenerating(false);
    }
  };

  const handleDownload = () => {
    if (!portfolio) return;
    const blob = new Blob([portfolio.html], { type: "text/html" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "portfolio.html";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-900 via-blue-900 to-indigo-900">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <h1 className="text-5xl font-bold text-white mb-4 flex items-center justify-center gap-3">
            <Sparkles className="text-yellow-400" />
            AI Portfolio Generator
          </h1>
          <p className="text-xl text-purple-200 max-w-2xl mx-auto">
            Transform your resume into a stunning portfolio website with
            AI-powered design
          </p>
        </motion.div>

        {/* Main Content */}
        <div className="grid lg:grid-cols-2 gap-8">
          {/* Input Panel */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 border border-white/20"
          >
            <h2 className="text-2xl font-bold text-white mb-6 flex items-center gap-2">
              <FileText className="text-blue-400" />
              Upload Your Resume
            </h2>

            {/* File Upload */}
            <div className="mb-6">
              <div
                className="relative border-2 border-dashed border-purple-300 rounded-xl p-8 text-center cursor-pointer hover:border-purple-400 transition-colors"
                onClick={() => fileInputRef.current?.click()}
              >
                <Upload className="mx-auto text-purple-400 mb-3" size={48} />
                <p className="text-white font-medium">
                  {resume ? resume.name : "Click to upload your resume"}
                </p>
                <p className="text-purple-300 text-sm mt-2">
                  PDF format only, max 10MB
                </p>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf"
                  onChange={handleFileUpload}
                  className="hidden"
                />

                {/* Cancel Button */}
                {resume && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation(); // prevent triggering file picker
                      setResume(null);
                      if (fileInputRef.current) {
                        fileInputRef.current.value = ""; // reset input
                      }
                    }}
                    className="absolute top-3 right-3 p-2 bg-red-600 hover:bg-red-700 text-white rounded-full shadow-lg transition"
                  >
                    <X size={18} />
                  </button>
                )}
              </div>
            </div>

            {/* Theme Input */}
            <div className="mb-8">
              <label className=" text-purple-200 text-sm font-medium mb-3 flex items-center gap-2">
                <Palette className="text-pink-400" />
                Portfolio Theme (Optional)
              </label>
              <textarea
                value={theme}
                onChange={(e) => setTheme(e.target.value)}
                placeholder="Describe your desired portfolio style..."
                className="w-full h-32 bg-white/10 border border-white/20 rounded-xl px-4 py-3 text-white placeholder-purple-300 focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent resize-none"
              />
            </div>

            {/* Generate Button */}
            <button
              onClick={handleGenerate}
              disabled={isGenerating || !resume}
              className="w-full bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 disabled:from-gray-600 disabled:to-gray-700 text-white font-bold py-4 px-6 rounded-xl transition-all duration-300 flex items-center justify-center gap-3 disabled:cursor-not-allowed"
            >
              {isGenerating ? (
                <>
                  <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white"></div>
                  Generating Portfolio...
                </>
              ) : (
                <>
                  <Zap className="text-yellow-300" />
                  Generate Portfolio
                </>
              )}
            </button>
          </motion.div>

          {/* Preview Panel */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            className="bg-white/10 backdrop-blur-lg rounded-2xl p-8 border border-white/20"
          >
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-white flex items-center gap-2">
                <Eye className="text-green-400" />
                Portfolio Preview
              </h2>

              {portfolio && (
                <div className="flex gap-2">
                  <button
                    onClick={() => setViewMode("preview")}
                    className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                      viewMode === "preview"
                        ? "bg-purple-600 text-white"
                        : "bg-white/10 text-purple-200 hover:bg-white/20"
                    }`}
                  >
                    <Eye size={16} className="inline mr-1" /> Preview
                  </button>
                  <button
                    onClick={() => setViewMode("code")}
                    className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                      viewMode === "code"
                        ? "bg-purple-600 text-white"
                        : "bg-white/10 text-purple-200 hover:bg-white/20"
                    }`}
                  >
                    <Code size={16} className="inline mr-1" /> Code
                  </button>
                  <button
                    onClick={handleDownload}
                    className="px-4 py-2 bg-green-600 hover:bg-green-700 text-white rounded-lg font-medium transition-colors flex items-center gap-1"
                  >
                    <Download size={16} /> Download
                  </button>
                </div>
              )}
            </div>

            {/* Preview Content */}
            <div className="h-[600px] bg-black/20 rounded-xl border border-white/10 overflow-hidden">
              {isGenerating ? (
                <div className="h-full flex items-center justify-center">
                  <div className="text-center">
                    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-purple-400 mx-auto mb-4"></div>
                    <p className="text-white text-lg">
                      AI is crafting your portfolio...
                    </p>
                    <p className="text-purple-300 text-sm mt-2">
                      This usually takes 10-15 seconds
                    </p>
                  </div>
                </div>
              ) : portfolio ? (
                viewMode === "preview" ? (
                  <DynamicComponentRenderer code={portfolio.html} dataModel={portfolio.dataModel}/>
                ) : (
                  <div className="h-full overflow-auto">
                    <pre className="text-green-400 text-sm p-4 bg-gray-900 h-full whitespace-pre-wrap">
                      {portfolio.html}
                    </pre>
                  </div>
                )
              ) : (
                <div className="h-full flex items-center justify-center text-purple-300">
                  <div className="text-center">
                    <Sparkles size={48} className="mx-auto mb-4 opacity-50" />
                    <p className="text-lg">
                      Your generated portfolio will appear here
                    </p>
                    <p className="text-sm mt-2">
                      Upload a resume and click generate to get started
                    </p>
                  </div>
                </div>
              )}
            </div>
          </motion.div>
        </div>
      </div>
    </div>
  );
};

export default App;
