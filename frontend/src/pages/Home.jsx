import Navbar from "../components/Navbar";
import { motion } from "framer-motion";

function Home() {
  return (
    <div className="min-h-screen bg-slate-950 text-white overflow-x-hidden">
      <Navbar />

      {/* Hero Section */}
      <section className="relative pt-32 pb-24 px-6">
        <div className="max-w-7xl mx-auto grid lg:grid-cols-2 gap-12 items-center">

          {/* Left Content */}
          <div>

            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full border border-blue-500/30 bg-blue-500/10 text-blue-400 text-sm mb-6">
              Data Cleaning & Analytics Platform
            </div>

            <h1 className="text-5xl md:text-7xl font-bold leading-tight">
              Transform
              <span className="block bg-gradient-to-r from-blue-500 to-purple-500 bg-clip-text text-transparent">
                Raw Data
              </span>
              Into Insights
            </h1>

            <p className="mt-6 text-slate-400 text-lg max-w-xl">
              Upload CSV, TXT, and LOG files.
              Automatically validate, clean,
              remove duplicates, generate metrics,
              and export professional reports.
            </p>

            <div className="mt-8 flex flex-wrap gap-4">
              <button className="px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 transition font-semibold">
                Upload File
              </button>

              <button className="px-6 py-3 rounded-xl border border-slate-700 hover:border-slate-500 transition">
                View Dashboard
              </button>
            </div>
          </div>

          {/* Right Content */}
          <div>

            <div className="bg-slate-900 border border-slate-800 rounded-3xl p-6 shadow-2xl">

              <div className="grid grid-cols-2 gap-4">

                <div className="bg-slate-800 rounded-2xl p-5">
                  <p className="text-slate-400 text-sm">
                    Success Rate
                  </p>
                  <h3 className="text-3xl font-bold text-green-400">
                    98%
                  </h3>
                </div>

                <div className="bg-slate-800 rounded-2xl p-5">
                  <p className="text-slate-400 text-sm">
                    Duplicates Removed
                  </p>
                  <h3 className="text-3xl font-bold text-blue-400">
                    1,204
                  </h3>
                </div>

                <div className="bg-slate-800 rounded-2xl p-5">
                  <p className="text-slate-400 text-sm">
                    Warnings
                  </p>
                  <h3 className="text-3xl font-bold text-yellow-400">
                    43
                  </h3>
                </div>

                <div className="bg-slate-800 rounded-2xl p-5">
                  <p className="text-slate-400 text-sm">
                    Files Processed
                  </p>
                  <h3 className="text-3xl font-bold text-purple-400">
                    12K+
                  </h3>
                </div>

              </div>

              <div className="mt-6 h-52 rounded-2xl bg-gradient-to-r from-blue-500/20 to-purple-500/20 flex items-center justify-center border border-slate-700">
                <p className="text-slate-400">
                  Dashboard Preview
                </p>
              </div>

            </div>

          </div>

        </div>
      </section>

        {/* Upload Section */}
        <section className="py-24 px-6">

        <div className="max-w-6xl mx-auto">

            <div className="text-center mb-12">
            <h2 className="text-4xl md:text-5xl font-bold">
                Upload Your Data
            </h2>

            <p className="text-slate-400 mt-4 max-w-2xl mx-auto">
                Upload CSV, TXT, or LOG files and let MetricFlow
                automatically validate, clean, analyze, and generate
                actionable insights.
            </p>
            </div>

            <div className="border-2 border-dashed border-slate-700 rounded-3xl p-16 text-center bg-slate-900/50 hover:border-blue-500 transition">

            <div className="text-6xl mb-6">
                📁
            </div>

            <h3 className="text-2xl font-semibold mb-3">
                Drag & Drop Files Here
            </h3>

            <p className="text-slate-400 mb-6">
                Supported formats: CSV, TXT, LOG
            </p>

            <button className="px-6 py-3 rounded-xl bg-blue-600 hover:bg-blue-700 transition">
                Browse Files
            </button>

            <div className="flex justify-center gap-4 mt-8">

                <span className="px-4 py-2 rounded-lg bg-slate-800">
                CSV
                </span>

                <span className="px-4 py-2 rounded-lg bg-slate-800">
                TXT
                </span>

                <span className="px-4 py-2 rounded-lg bg-slate-800">
                LOG
                </span>

            </div>

            </div>

        </div>

        </section>

        {/* Workflow Pipeline */}
        <section className="py-32 px-6">

        <div className="max-w-7xl mx-auto">

            <div className="text-center mb-20">

            <h2 className="text-5xl font-bold mb-4">
                Data Processing Pipeline
            </h2>

            <p className="text-slate-400 text-lg">
                Watch how MetricFlow transforms raw files into actionable insights.
            </p>

            </div>

            <div className="relative">

            {/* Animated Line */}
            <div className="absolute top-12 left-0 w-full h-[2px] bg-slate-800">

                <motion.div
                className="h-full bg-blue-500"
                initial={{ width: "0%" }}
                whileInView={{ width: "100%" }}
                transition={{ duration: 2 }}
                viewport={{ once: true }}
                />

            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-8 gap-6">

                {[
                "Upload",
                "Validate",
                "Parse",
                "Clean",
                "Deduplicate",
                "Metrics",
                "Dashboard",
                "Export",
                ].map((step, index) => (

                <motion.div
                    key={step}
                    initial={{ opacity: 0, y: 40 }}
                    whileInView={{ opacity: 1, y: 0 }}
                    transition={{
                    delay: index * 0.15,
                    duration: 0.5,
                    }}
                    viewport={{ once: true }}
                    whileHover={{
                    y: -10,
                    }}
                    className="relative"
                >

                    {/* Circle */}
                    <div className="w-24 h-24 mx-auto rounded-full bg-slate-900 border border-slate-700 flex items-center justify-center mb-6 relative z-10">

                    <span className="text-blue-400 font-bold text-xl">
                        {index + 1}
                    </span>

                    </div>

                    {/* Label */}
                    <div className="text-center">

                    <h3 className="font-semibold text-lg">
                        {step}
                    </h3>

                    </div>

                </motion.div>

                ))}

            </div>

            </div>

        </div>

        </section>

        {/* Features Section */}
        <section className="py-28 px-6">

        <div className="max-w-7xl mx-auto">

            <div className="text-center mb-16">

            <h2 className="text-5xl font-bold">
                Powerful Features
            </h2>

            <p className="text-slate-400 mt-4 text-lg">
                Everything needed to transform raw files into meaningful insights.
            </p>

            </div>

            <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">

            {[
                {
                title: "File Upload",
                desc: "Drag and drop CSV, TXT, and LOG files.",
                },
                {
                title: "Validation",
                desc: "Verify structure and data integrity instantly.",
                },
                {
                title: "Parsing",
                desc: "Convert raw data into structured records.",
                },
                {
                title: "Data Cleaning",
                desc: "Standardize formats and remove anomalies.",
                },
                {
                title: "Duplicate Detection",
                desc: "Automatically identify duplicate entries.",
                },
                {
                title: "Status Classification",
                desc: "Categorize records into meaningful states.",
                },
                {
                title: "Analytics Dashboard",
                desc: "Interactive charts and KPI metrics.",
                },
                {
                title: "Report Export",
                desc: "Generate shareable reports and summaries.",
                },
            ].map((feature) => (

                <div
                key={feature.title}
                className="bg-slate-900 border border-slate-800 rounded-3xl p-6 hover:border-blue-500 hover:-translate-y-2 transition duration-300"
                >
                <h3 className="text-xl font-semibold mb-3">
                    {feature.title}
                </h3>

                <p className="text-slate-400">
                    {feature.desc}
                </p>
                </div>

            ))}

            </div>

        </div>

        </section>

        {/* Dashboard Showcase */}
        <section className="py-32 px-6">

        <div className="max-w-7xl mx-auto">

            <div className="text-center mb-16">

            <h2 className="text-5xl font-bold">
                Interactive Analytics Dashboard
            </h2>

            <p className="text-slate-400 mt-4 text-lg max-w-3xl mx-auto">
                Visualize success rates, failures, duplicates, warnings,
                and processing metrics through an intuitive dashboard.
            </p>

            </div>

            <div className="bg-slate-900 border border-slate-800 rounded-3xl p-8">

            {/* KPI Cards */}
            <div className="grid md:grid-cols-4 gap-4 mb-8">

                <div className="bg-slate-800 rounded-2xl p-5">
                <p className="text-slate-400 text-sm">Records</p>
                <h3 className="text-3xl font-bold">12,542</h3>
                </div>

                <div className="bg-slate-800 rounded-2xl p-5">
                <p className="text-slate-400 text-sm">Success</p>
                <h3 className="text-3xl font-bold text-green-400">98%</h3>
                </div>

                <div className="bg-slate-800 rounded-2xl p-5">
                <p className="text-slate-400 text-sm">Duplicates</p>
                <h3 className="text-3xl font-bold text-blue-400">1,204</h3>
                </div>

                <div className="bg-slate-800 rounded-2xl p-5">
                <p className="text-slate-400 text-sm">Warnings</p>
                <h3 className="text-3xl font-bold text-yellow-400">43</h3>
                </div>

            </div>

            {/* Charts Area */}
            <div className="grid lg:grid-cols-2 gap-6">

                {/* Bar Chart Mockup */}
                <div className="bg-slate-800 rounded-2xl p-6">

                <h3 className="mb-6 text-lg font-semibold">
                    Processing Overview
                </h3>

                <div className="flex items-end gap-4 h-64">

                    <div className="bg-blue-500 w-full rounded-t-xl h-[40%]" />
                    <div className="bg-blue-500 w-full rounded-t-xl h-[80%]" />
                    <div className="bg-blue-500 w-full rounded-t-xl h-[60%]" />
                    <div className="bg-blue-500 w-full rounded-t-xl h-[95%]" />
                    <div className="bg-blue-500 w-full rounded-t-xl h-[70%]" />

                </div>

                </div>

                {/* Pie Chart Mockup */}
                <div className="bg-slate-800 rounded-2xl p-6">

                <h3 className="mb-6 text-lg font-semibold">
                    Status Distribution
                </h3>

                <div className="flex justify-center items-center h-64">

                    <div className="w-48 h-48 rounded-full border-[18px] border-green-500 relative">

                    <div className="absolute top-0 right-0 w-20 h-20 border-[18px] border-yellow-500 rounded-full"></div>

                    </div>

                </div>

                </div>

            </div>

            </div>

        </div>

        </section>
    </div>
  );
}

export default Home;